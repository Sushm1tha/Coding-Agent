"""
LLM Client for interacting with Ollama, OpenAI, and Anthropic APIs.
"""
import json
import requests
from typing import Optional, List, Dict, Any
from config import Config

# Timeout settings (in seconds)
OLLAMA_TIMEOUT = 300  # 5 minutes for complex tasks


class LLMClient:
    """Unified client for LLM API interactions."""

    def __init__(self, provider: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize the LLM client.

        Args:
            provider: LLM provider ('ollama', 'openai', or 'anthropic').
            model: Model name to use. Uses config default if not specified.
        """
        self.provider = provider or Config.LLM_PROVIDER
        self.model = model
        self.client = self._initialize_client()

    def _initialize_client(self):
        """Initialize the appropriate API client."""
        if self.provider == "ollama":
            # Ollama uses REST API, no client needed
            if not self.model:
                self.model = Config.OLLAMA_MODEL
            return None
        elif self.provider == "openai":
            try:
                from openai import OpenAI
                if not self.model:
                    self.model = Config.OPENAI_MODEL
                return OpenAI(api_key=Config.OPENAI_API_KEY)
            except ImportError:
                raise ImportError("OpenAI package not installed. Run: pip install openai")
        elif self.provider == "anthropic":
            try:
                import anthropic
                if not self.model:
                    self.model = Config.ANTHROPIC_MODEL
                return anthropic.Anthropic(api_key=Config.ANTHROPIC_API_KEY)
            except ImportError:
                raise ImportError("Anthropic package not installed. Run: pip install anthropic")
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None
    ) -> str:
        """
        Send a chat completion request.

        Args:
            messages: List of message dicts with 'role' and 'content'.
            system_prompt: Optional system prompt.
            max_tokens: Maximum tokens in response.
            temperature: Sampling temperature.

        Returns:
            The assistant's response text.
        """
        max_tokens = max_tokens or Config.MAX_TOKENS
        temperature = temperature or Config.TEMPERATURE

        if self.provider == "ollama":
            return self._ollama_chat(messages, system_prompt, max_tokens, temperature)
        elif self.provider == "openai":
            return self._openai_chat(messages, system_prompt, max_tokens, temperature)
        elif self.provider == "anthropic":
            return self._anthropic_chat(messages, system_prompt, max_tokens, temperature)

    def _ollama_chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str],
        max_tokens: int,
        temperature: float
    ) -> str:
        """Handle Ollama chat completion with streaming for reliability."""
        all_messages = []

        if system_prompt:
            all_messages.append({"role": "system", "content": system_prompt})

        all_messages.extend(messages)

        payload = {
            "model": self.model,
            "messages": all_messages,
            "stream": True,  # Use streaming to avoid timeout
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }

        try:
            # Use streaming to handle long responses without timeout
            response = requests.post(
                f"{Config.OLLAMA_BASE_URL}/api/chat",
                json=payload,
                stream=True,
                timeout=OLLAMA_TIMEOUT
            )
            response.raise_for_status()

            # Collect streamed response
            full_response = ""
            for line in response.iter_lines():
                if line:
                    try:
                        chunk = json.loads(line.decode('utf-8'))
                        if 'message' in chunk and 'content' in chunk['message']:
                            full_response += chunk['message']['content']
                        if chunk.get('done', False):
                            break
                    except json.JSONDecodeError:
                        continue

            return full_response

        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"Cannot connect to Ollama at {Config.OLLAMA_BASE_URL}. "
                "Please make sure Ollama is running (ollama serve)."
            )
        except requests.exceptions.Timeout:
            raise TimeoutError(
                f"Ollama request timed out after {OLLAMA_TIMEOUT} seconds. "
                "Try using a smaller/faster model or simplifying your request."
            )
        except Exception as e:
            raise Exception(f"Ollama API error: {str(e)}")

    def _openai_chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str],
        max_tokens: int,
        temperature: float
    ) -> str:
        """Handle OpenAI chat completion."""
        all_messages = []

        if system_prompt:
            all_messages.append({"role": "system", "content": system_prompt})

        all_messages.extend(messages)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=all_messages,
            max_tokens=max_tokens,
            temperature=temperature
        )

        return response.choices[0].message.content

    def _anthropic_chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str],
        max_tokens: int,
        temperature: float
    ) -> str:
        """Handle Anthropic chat completion."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system_prompt or "",
            messages=messages,
            temperature=temperature
        )

        return response.content[0].text

    def generate_code(self, prompt: str, language: str = "python") -> str:
        """
        Generate code based on a prompt.

        Args:
            prompt: Description of the code to generate.
            language: Programming language.

        Returns:
            Generated code.
        """
        system_prompt = f"""You are an expert {language} programmer. Generate clean, efficient,
and well-documented code based on the user's requirements. Only output the code without
any explanations unless specifically asked. Include appropriate comments in the code."""

        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, system_prompt=system_prompt)

    def refactor_code(self, code: str, instructions: str = "") -> str:
        """
        Refactor the provided code.

        Args:
            code: The code to refactor.
            instructions: Specific refactoring instructions.

        Returns:
            Refactored code with explanations.
        """
        system_prompt = """You are an expert code refactoring specialist. Analyze the provided code
and improve it following best practices. Focus on:
- Code readability and clarity
- Performance optimization
- Following language-specific conventions
- Reducing complexity
- Improving maintainability

Provide the refactored code and explain the changes made."""

        prompt = f"Refactor the following code:\n\n```\n{code}\n```"
        if instructions:
            prompt += f"\n\nSpecific instructions: {instructions}"

        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, system_prompt=system_prompt)

    def fix_bugs(self, code: str, error_message: str = "", context: str = "") -> str:
        """
        Identify and fix bugs in the code.

        Args:
            code: The buggy code.
            error_message: Any error messages received.
            context: Additional context about the issue.

        Returns:
            Fixed code with explanations.
        """
        system_prompt = """You are an expert debugger. Analyze the provided code, identify bugs,
and fix them. Provide:
1. A list of bugs found
2. The corrected code
3. Explanation of each fix"""

        prompt = f"Fix the bugs in this code:\n\n```\n{code}\n```"
        if error_message:
            prompt += f"\n\nError message: {error_message}"
        if context:
            prompt += f"\n\nAdditional context: {context}"

        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, system_prompt=system_prompt)

    def explain_code(self, code: str) -> str:
        """
        Explain what the code does.

        Args:
            code: The code to explain.

        Returns:
            Detailed explanation of the code.
        """
        system_prompt = """You are an expert code explainer. Provide clear, detailed explanations
of code that would be understandable to developers of all levels. Include:
- Overall purpose of the code
- Step-by-step breakdown
- Key concepts used
- Any potential issues or improvements"""

        messages = [{"role": "user", "content": f"Explain this code:\n\n```\n{code}\n```"}]
        return self.chat(messages, system_prompt=system_prompt)

    def analyze_data(self, data_description: str, analysis_request: str) -> str:
        """
        Generate code for data analysis.

        Args:
            data_description: Description of the data structure.
            analysis_request: What analysis to perform.

        Returns:
            Python code for the analysis.
        """
        system_prompt = """You are a data analysis expert. Generate Python code using pandas,
numpy, and other appropriate libraries to analyze data. The code should be:
- Well-documented
- Efficient
- Include error handling
- Print or return meaningful results"""

        prompt = f"""Data description: {data_description}

Analysis request: {analysis_request}

Generate Python code to perform this analysis."""

        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, system_prompt=system_prompt)

    @staticmethod
    def get_available_models(provider: str) -> List[str]:
        """Get available models for a provider."""
        if provider == "ollama":
            return Config.get_available_ollama_models()
        elif provider == "openai":
            return ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"]
        elif provider == "anthropic":
            return ["claude-sonnet-4-20250514", "claude-opus-4-20250514", "claude-3-5-sonnet-20241022"]
        return []

    @staticmethod
    def test_connection(provider: str, model: str = None) -> Dict[str, Any]:
        """Test connection to a provider."""
        try:
            client = LLMClient(provider=provider, model=model)
            response = client.chat(
                messages=[{"role": "user", "content": "Say 'hello' in one word."}],
                max_tokens=10
            )
            return {"success": True, "response": response}
        except Exception as e:
            return {"success": False, "error": str(e)}
