"""
Main Coding Agent that orchestrates all coding capabilities.
"""
import json
import re
from typing import Optional, Dict, Any, List
from pathlib import Path
from datetime import datetime

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.llm_client import LLMClient
from tools.code_tools import CodeTools
from tools.file_tools import FileTools
from config import Config


class CodingAgent:
    """
    Smart Coding Agent that helps with code generation, refactoring,
    bug fixing, and data file operations.
    """

    SYSTEM_PROMPT = """You are a highly skilled coding assistant with expertise in:
- Code generation in multiple programming languages
- Code refactoring and optimization
- Bug identification and fixing
- Code review and analysis
- Data analysis with CSV/Excel files
- Test generation
- Documentation

When helping users:
1. Analyze their request carefully
2. Ask clarifying questions if needed
3. Provide clear, well-documented solutions
4. Explain your reasoning and any trade-offs
5. Follow best practices for the specific language/framework

Available tools:
- generate_code: Create new code from descriptions
- refactor_code: Improve existing code
- fix_bugs: Debug and fix issues
- analyze_code: Review code quality
- explain_code: Explain how code works
- convert_code: Translate between languages
- generate_tests: Create unit tests
- add_documentation: Add/improve docs
- read_csv/excel: Load data files
- write_csv/excel: Save data files
- analyze_data: Generate data analysis code

Always provide practical, working solutions."""

    def __init__(self, provider: Optional[str] = None):
        """
        Initialize the Coding Agent.

        Args:
            provider: LLM provider to use ('openai' or 'anthropic').
        """
        self.llm = LLMClient(provider)
        self.code_tools = CodeTools(self.llm)
        self.file_tools = FileTools(self.llm)
        self.conversation_history: List[Dict[str, str]] = []
        self.context: Dict[str, Any] = {}

    def chat(self, message: str) -> str:
        """
        Have a conversation with the coding agent.

        Args:
            message: User's message.

        Returns:
            Agent's response.
        """
        # Add to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": message
        })

        # Analyze intent and route to appropriate handler
        intent = self._analyze_intent(message)

        if intent["type"] == "generate":
            response = self._handle_generation(message, intent)
        elif intent["type"] == "refactor":
            response = self._handle_refactoring(message, intent)
        elif intent["type"] == "fix":
            response = self._handle_bugfix(message, intent)
        elif intent["type"] == "explain":
            response = self._handle_explanation(message, intent)
        elif intent["type"] == "analyze":
            response = self._handle_analysis(message, intent)
        elif intent["type"] == "data":
            response = self._handle_data_operation(message, intent)
        elif intent["type"] == "test":
            response = self._handle_test_generation(message, intent)
        elif intent["type"] == "convert":
            response = self._handle_conversion(message, intent)
        elif intent["type"] == "document":
            response = self._handle_documentation(message, intent)
        else:
            # General conversation
            response = self._handle_general(message)

        # Add response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response
        })

        return response

    def _analyze_intent(self, message: str) -> Dict[str, Any]:
        """Analyze the user's intent from their message."""
        message_lower = message.lower()

        # Intent patterns
        patterns = {
            "generate": [
                r"generate", r"create", r"write", r"make", r"build",
                r"implement", r"code for", r"function that", r"class that"
            ],
            "refactor": [
                r"refactor", r"improve", r"optimize", r"clean up",
                r"restructure", r"simplify", r"make.*better"
            ],
            "fix": [
                r"fix", r"debug", r"error", r"bug", r"issue",
                r"not working", r"broken", r"fails", r"problem"
            ],
            "explain": [
                r"explain", r"what does", r"how does", r"understand",
                r"what is", r"tell me about", r"describe"
            ],
            "analyze": [
                r"analyze", r"review", r"check", r"evaluate",
                r"assess", r"audit"
            ],
            "data": [
                r"csv", r"excel", r"xlsx", r"data file", r"spreadsheet",
                r"read file", r"load data", r"parse", r"\.csv", r"\.xlsx"
            ],
            "test": [
                r"test", r"unit test", r"pytest", r"testing",
                r"write tests", r"generate tests"
            ],
            "convert": [
                r"convert", r"translate", r"transform.*to",
                r"from.*to", r"rewrite in"
            ],
            "document": [
                r"document", r"docstring", r"add comments",
                r"documentation", r"add docs"
            ]
        }

        # Check each pattern
        for intent_type, patterns_list in patterns.items():
            for pattern in patterns_list:
                if re.search(pattern, message_lower):
                    return {
                        "type": intent_type,
                        "confidence": "high",
                        "matched_pattern": pattern
                    }

        return {"type": "general", "confidence": "low"}

    def _extract_code_from_message(self, message: str) -> Optional[str]:
        """Extract code block from message."""
        # Look for code blocks
        code_pattern = r"```[\w]*\n(.*?)```"
        match = re.search(code_pattern, message, re.DOTALL)
        if match:
            return match.group(1).strip()

        # Look for indented code
        lines = message.split("\n")
        code_lines = [l for l in lines if l.startswith("    ") or l.startswith("\t")]
        if code_lines:
            return "\n".join(l.lstrip() for l in code_lines)

        return None

    def _extract_language(self, message: str) -> str:
        """Extract programming language from message."""
        languages = {
            "python": ["python", "py"],
            "javascript": ["javascript", "js", "node"],
            "typescript": ["typescript", "ts"],
            "java": ["java"],
            "cpp": ["c++", "cpp"],
            "c": ["c language", " c "],
            "go": ["golang", " go "],
            "rust": ["rust"],
            "ruby": ["ruby"],
            "php": ["php"],
            "swift": ["swift"],
            "kotlin": ["kotlin"],
            "scala": ["scala"],
            "r": [" r ", "r language"],
            "sql": ["sql"]
        }

        message_lower = message.lower()
        for lang, keywords in languages.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return lang

        return "python"  # Default

    def _handle_generation(self, message: str, intent: Dict) -> str:
        """Handle code generation requests."""
        language = self._extract_language(message)
        include_tests = "test" in message.lower()

        result = self.code_tools.generate_code(
            description=message,
            language=language,
            include_tests=include_tests
        )

        response = f"Here's the generated {language} code:\n\n"
        response += f"```{language}\n{result['code']}\n```\n\n"

        if result.get('explanation'):
            response += f"**Explanation:**\n{result['explanation']}\n"

        if result.get('tests'):
            response += f"\n**Tests:**\n```{language}\n{result['tests']}\n```"

        return response

    def _handle_refactoring(self, message: str, intent: Dict) -> str:
        """Handle code refactoring requests."""
        code = self._extract_code_from_message(message)

        if not code:
            return "Please provide the code you'd like me to refactor. You can paste it in a code block using triple backticks (```)."

        # Determine refactor type
        refactor_type = "general"
        if "performance" in message.lower() or "optimize" in message.lower():
            refactor_type = "performance"
        elif "readable" in message.lower() or "clean" in message.lower():
            refactor_type = "readability"
        elif "security" in message.lower() or "secure" in message.lower():
            refactor_type = "security"

        result = self.code_tools.refactor_code(
            code=code,
            refactor_type=refactor_type
        )

        response = f"Here's the refactored code:\n\n"
        response += f"```\n{result['refactored_code']}\n```\n\n"

        if result.get('changes'):
            response += "**Changes made:**\n"
            for change in result['changes']:
                response += f"- {change}\n"

        if result.get('explanation'):
            response += f"\n**Explanation:**\n{result['explanation']}"

        return response

    def _handle_bugfix(self, message: str, intent: Dict) -> str:
        """Handle bug fixing requests."""
        code = self._extract_code_from_message(message)

        if not code:
            return "Please provide the code with the bug. You can paste it in a code block using triple backticks (```)."

        # Extract error message if present
        error_pattern = r"error[:\s]*(.*?)(?:\n|$)"
        error_match = re.search(error_pattern, message, re.IGNORECASE)
        error_message = error_match.group(1) if error_match else ""

        result = self.code_tools.fix_bugs(
            code=code,
            error_message=error_message,
            context=message
        )

        response = ""

        if result.get('bugs_found'):
            response += "**Bugs identified:**\n"
            for bug in result['bugs_found']:
                response += f"- {bug}\n"
            response += "\n"

        response += f"**Fixed code:**\n```\n{result['fixed_code']}\n```\n\n"

        if result.get('fixes_applied'):
            response += "**Fixes applied:**\n"
            for fix in result['fixes_applied']:
                response += f"- {fix}\n"

        if result.get('root_cause'):
            response += f"\n**Root cause:**\n{result['root_cause']}"

        return response

    def _handle_explanation(self, message: str, intent: Dict) -> str:
        """Handle code explanation requests."""
        code = self._extract_code_from_message(message)

        if not code:
            return "Please provide the code you'd like me to explain. You can paste it in a code block using triple backticks (```)."

        explanation = self.code_tools.explain_code(code)
        return f"**Code Explanation:**\n\n{explanation}"

    def _handle_analysis(self, message: str, intent: Dict) -> str:
        """Handle code analysis requests."""
        code = self._extract_code_from_message(message)

        if not code:
            return "Please provide the code you'd like me to analyze. You can paste it in a code block using triple backticks (```)."

        # Determine analysis type
        analysis_type = "full"
        if "security" in message.lower():
            analysis_type = "security"
        elif "performance" in message.lower():
            analysis_type = "performance"
        elif "complexity" in message.lower():
            analysis_type = "complexity"

        result = self.code_tools.analyze_code(code, analysis_type)
        return f"**Code Analysis ({analysis_type}):**\n\n{result['analysis']}"

    def _handle_data_operation(self, message: str, intent: Dict) -> str:
        """Handle data file operations."""
        # Extract file path from message
        file_pattern = r'["\']?([^\s"\']+\.(csv|xlsx|xls))["\']?'
        file_match = re.search(file_pattern, message, re.IGNORECASE)

        if not file_match:
            return """I can help with CSV and Excel files. Please provide:
1. The file path (e.g., 'data.csv' or '/path/to/file.xlsx')
2. What you'd like to do with the data

Examples:
- "Read data from sales.csv and show summary"
- "Analyze trends in report.xlsx"
- "Filter customers.csv where age > 30"
"""

        file_path = file_match.group(1)

        # Check if file exists
        if not Path(file_path).exists():
            return f"File not found: {file_path}. Please check the path and try again."

        # Determine operation type
        if "read" in message.lower() or "load" in message.lower() or "show" in message.lower():
            if file_path.endswith('.csv'):
                result = self.file_tools.read_csv(file_path)
            else:
                result = self.file_tools.read_excel(file_path)

            if result.get('success'):
                response = f"**File loaded successfully:** {file_path}\n\n"
                response += f"- **Rows:** {result['shape'][0]}\n"
                response += f"- **Columns:** {result['shape'][1]}\n"
                response += f"- **Column names:** {', '.join(result['columns'])}\n\n"
                response += "**Data types:**\n"
                for col, dtype in result['dtypes'].items():
                    response += f"- {col}: {dtype}\n"
                return response
            else:
                return f"Error reading file: {result.get('error')}"

        elif "analyze" in message.lower():
            analysis_request = message.replace(file_path, "").strip()
            result = self.file_tools.analyze_data(file_path, analysis_request)

            if result.get('success'):
                return f"**Analysis code for {file_path}:**\n\n{result['code']}"
            else:
                return f"Error: {result.get('error')}"

        else:
            # Generate appropriate data code
            result = self.file_tools.generate_data_transformation_code(
                file_path,
                message
            )

            if result.get('success'):
                return f"**Code to process {file_path}:**\n\n{result['code']}"
            else:
                return f"Error: {result.get('error')}"

    def _handle_test_generation(self, message: str, intent: Dict) -> str:
        """Handle test generation requests."""
        code = self._extract_code_from_message(message)

        if not code:
            return "Please provide the code you'd like me to generate tests for. You can paste it in a code block using triple backticks (```)."

        # Determine test framework
        framework = "pytest"
        if "unittest" in message.lower():
            framework = "unittest"
        elif "jest" in message.lower():
            framework = "jest"
        elif "mocha" in message.lower():
            framework = "mocha"

        result = self.code_tools.generate_tests(code, framework)

        response = f"**Generated {framework} tests:**\n\n"
        response += f"```python\n{result['tests']}\n```"
        return response

    def _handle_conversion(self, message: str, intent: Dict) -> str:
        """Handle code conversion requests."""
        code = self._extract_code_from_message(message)

        if not code:
            return "Please provide the code you'd like me to convert. You can paste it in a code block using triple backticks (```)."

        # Extract source and target languages
        languages = ["python", "javascript", "typescript", "java", "cpp", "c", "go", "rust", "ruby", "php"]

        source_lang = "python"
        target_lang = "javascript"

        message_lower = message.lower()
        for lang in languages:
            if f"from {lang}" in message_lower:
                source_lang = lang
            if f"to {lang}" in message_lower:
                target_lang = lang

        result = self.code_tools.convert_code(code, source_lang, target_lang)

        response = f"**Converted from {source_lang} to {target_lang}:**\n\n"
        response += f"```{target_lang}\n{result['converted_code']}\n```"
        return response

    def _handle_documentation(self, message: str, intent: Dict) -> str:
        """Handle documentation requests."""
        code = self._extract_code_from_message(message)

        if not code:
            return "Please provide the code you'd like me to document. You can paste it in a code block using triple backticks (```)."

        # Determine doc style
        doc_style = "google"
        if "numpy" in message.lower():
            doc_style = "numpy"
        elif "sphinx" in message.lower() or "rst" in message.lower():
            doc_style = "sphinx"

        result = self.code_tools.add_documentation(code, doc_style)

        response = f"**Documented code ({doc_style} style):**\n\n"
        response += f"```\n{result['documented_code']}\n```"
        return response

    def _handle_general(self, message: str) -> str:
        """Handle general conversation."""
        response = self.llm.chat(
            messages=self.conversation_history,
            system_prompt=self.SYSTEM_PROMPT
        )
        return response

    def process_file(self, file_path: str, operation: str) -> Dict[str, Any]:
        """
        Process a code file with a specific operation.

        Args:
            file_path: Path to the code file.
            operation: Operation to perform (refactor, fix, analyze, document, test).

        Returns:
            Operation result.
        """
        # Read the file
        file_result = self.file_tools.read_code_file(file_path)

        if not file_result.get('success'):
            return file_result

        code = file_result['content']

        # Perform operation
        if operation == "refactor":
            return self.code_tools.refactor_code(code)
        elif operation == "fix":
            return self.code_tools.fix_bugs(code)
        elif operation == "analyze":
            return self.code_tools.analyze_code(code)
        elif operation == "document":
            return self.code_tools.add_documentation(code)
        elif operation == "test":
            return self.code_tools.generate_tests(code)
        else:
            return {"error": f"Unknown operation: {operation}"}

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        self.context = {}

    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history."""
        return self.conversation_history

    def save_session(self, file_path: str) -> bool:
        """Save the current session to a file."""
        try:
            session_data = {
                "timestamp": datetime.now().isoformat(),
                "conversation_history": self.conversation_history,
                "context": self.context
            }
            with open(file_path, 'w') as f:
                json.dump(session_data, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving session: {e}")
            return False

    def load_session(self, file_path: str) -> bool:
        """Load a session from a file."""
        try:
            with open(file_path, 'r') as f:
                session_data = json.load(f)
            self.conversation_history = session_data.get("conversation_history", [])
            self.context = session_data.get("context", {})
            return True
        except Exception as e:
            print(f"Error loading session: {e}")
            return False
