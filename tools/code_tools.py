"""
Code Tools for code generation, refactoring, and bug fixing.
"""
import os
import re
import ast
import subprocess
from typing import Optional, Dict, Any, List, Tuple
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.llm_client import LLMClient
from config import Config


class CodeTools:
    """Tools for code operations."""

    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        Initialize CodeTools.

        Args:
            llm_client: Optional LLM client instance.
        """
        self.llm = llm_client or LLMClient()

    def generate_code(
        self,
        description: str,
        language: str = "python",
        include_tests: bool = False,
        include_docstrings: bool = True
    ) -> Dict[str, Any]:
        """
        Generate code from a natural language description.

        Args:
            description: What the code should do.
            language: Programming language.
            include_tests: Whether to include unit tests.
            include_docstrings: Whether to include docstrings.

        Returns:
            Dict with 'code', 'explanation', and optionally 'tests'.
        """
        prompt = f"""Generate {language} code for the following requirement:

{description}

Requirements:
- Write clean, production-ready code
- {"Include comprehensive docstrings" if include_docstrings else "Minimal comments only"}
- Follow {language} best practices and conventions
- Include type hints where applicable
{"- Also generate unit tests for the code" if include_tests else ""}

Provide your response in the following format:
## Code
```{language}
<your code here>
```

## Explanation
<brief explanation of the code>

{"## Tests" if include_tests else ""}
{f"```{language}" if include_tests else ""}
{f"<test code here>" if include_tests else ""}
{f"```" if include_tests else ""}
"""
        response = self.llm.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt=f"You are an expert {language} developer."
        )

        result = self._parse_code_response(response, language, include_tests)
        return result

    def _parse_code_response(
        self,
        response: str,
        language: str,
        include_tests: bool
    ) -> Dict[str, Any]:
        """Parse the LLM response to extract code sections."""
        result = {"code": "", "explanation": "", "raw_response": response}

        # Extract code blocks
        code_pattern = rf"```{language}?\n(.*?)```"
        code_matches = re.findall(code_pattern, response, re.DOTALL | re.IGNORECASE)

        if code_matches:
            result["code"] = code_matches[0].strip()
            if include_tests and len(code_matches) > 1:
                result["tests"] = code_matches[-1].strip()

        # Extract explanation
        explanation_pattern = r"## Explanation\n(.*?)(?=##|$)"
        explanation_match = re.search(explanation_pattern, response, re.DOTALL)
        if explanation_match:
            result["explanation"] = explanation_match.group(1).strip()

        return result

    def refactor_code(
        self,
        code: str,
        refactor_type: str = "general",
        instructions: str = ""
    ) -> Dict[str, Any]:
        """
        Refactor code based on specified type.

        Args:
            code: The code to refactor.
            refactor_type: Type of refactoring (general, performance, readability, security).
            instructions: Additional specific instructions.

        Returns:
            Dict with 'refactored_code', 'changes', and 'explanation'.
        """
        refactor_prompts = {
            "general": "Improve overall code quality, structure, and maintainability.",
            "performance": "Optimize for performance and efficiency.",
            "readability": "Improve code readability and clarity.",
            "security": "Fix security vulnerabilities and improve security practices.",
            "dry": "Apply DRY (Don't Repeat Yourself) principles.",
            "solid": "Apply SOLID principles where applicable."
        }

        focus = refactor_prompts.get(refactor_type, refactor_prompts["general"])

        prompt = f"""Refactor the following code:

```
{code}
```

Focus: {focus}
{f"Additional instructions: {instructions}" if instructions else ""}

Provide your response in the following format:
## Refactored Code
```
<refactored code>
```

## Changes Made
- <list each change>

## Explanation
<detailed explanation of improvements>
"""

        response = self.llm.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt="You are an expert code refactoring specialist."
        )

        return self._parse_refactor_response(response)

    def _parse_refactor_response(self, response: str) -> Dict[str, Any]:
        """Parse refactoring response."""
        result = {"refactored_code": "", "changes": [], "explanation": "", "raw_response": response}

        # Extract refactored code
        code_pattern = r"```\w*\n(.*?)```"
        code_match = re.search(code_pattern, response, re.DOTALL)
        if code_match:
            result["refactored_code"] = code_match.group(1).strip()

        # Extract changes
        changes_pattern = r"## Changes Made\n(.*?)(?=##|$)"
        changes_match = re.search(changes_pattern, response, re.DOTALL)
        if changes_match:
            changes_text = changes_match.group(1)
            result["changes"] = [
                line.strip().lstrip("-").strip()
                for line in changes_text.split("\n")
                if line.strip().startswith("-")
            ]

        # Extract explanation
        explanation_pattern = r"## Explanation\n(.*?)(?=##|$)"
        explanation_match = re.search(explanation_pattern, response, re.DOTALL)
        if explanation_match:
            result["explanation"] = explanation_match.group(1).strip()

        return result

    def fix_bugs(
        self,
        code: str,
        error_message: str = "",
        expected_behavior: str = "",
        actual_behavior: str = ""
    ) -> Dict[str, Any]:
        """
        Identify and fix bugs in code.

        Args:
            code: The buggy code.
            error_message: Error message if any.
            expected_behavior: What the code should do.
            actual_behavior: What the code actually does.

        Returns:
            Dict with 'fixed_code', 'bugs_found', and 'fixes_applied'.
        """
        prompt = f"""Debug and fix the following code:

```
{code}
```

{f"Error message: {error_message}" if error_message else ""}
{f"Expected behavior: {expected_behavior}" if expected_behavior else ""}
{f"Actual behavior: {actual_behavior}" if actual_behavior else ""}

Provide your response in the following format:
## Bugs Found
- <list each bug found>

## Fixed Code
```
<fixed code>
```

## Fixes Applied
- <describe each fix>

## Root Cause Analysis
<explain why the bugs occurred>
"""

        response = self.llm.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt="You are an expert debugger with deep knowledge of common programming bugs and their solutions."
        )

        return self._parse_bugfix_response(response)

    def _parse_bugfix_response(self, response: str) -> Dict[str, Any]:
        """Parse bug fix response."""
        result = {
            "fixed_code": "",
            "bugs_found": [],
            "fixes_applied": [],
            "root_cause": "",
            "raw_response": response
        }

        # Extract fixed code
        code_pattern = r"```\w*\n(.*?)```"
        code_match = re.search(code_pattern, response, re.DOTALL)
        if code_match:
            result["fixed_code"] = code_match.group(1).strip()

        # Extract bugs found
        bugs_pattern = r"## Bugs Found\n(.*?)(?=##|$)"
        bugs_match = re.search(bugs_pattern, response, re.DOTALL)
        if bugs_match:
            bugs_text = bugs_match.group(1)
            result["bugs_found"] = [
                line.strip().lstrip("-").strip()
                for line in bugs_text.split("\n")
                if line.strip().startswith("-")
            ]

        # Extract fixes applied
        fixes_pattern = r"## Fixes Applied\n(.*?)(?=##|$)"
        fixes_match = re.search(fixes_pattern, response, re.DOTALL)
        if fixes_match:
            fixes_text = fixes_match.group(1)
            result["fixes_applied"] = [
                line.strip().lstrip("-").strip()
                for line in fixes_text.split("\n")
                if line.strip().startswith("-")
            ]

        # Extract root cause
        root_cause_pattern = r"## Root Cause Analysis\n(.*?)(?=##|$)"
        root_cause_match = re.search(root_cause_pattern, response, re.DOTALL)
        if root_cause_match:
            result["root_cause"] = root_cause_match.group(1).strip()

        return result

    def analyze_code(self, code: str, analysis_type: str = "full") -> Dict[str, Any]:
        """
        Analyze code for various aspects.

        Args:
            code: The code to analyze.
            analysis_type: Type of analysis (full, complexity, security, performance).

        Returns:
            Analysis results.
        """
        analysis_prompts = {
            "full": "Provide a comprehensive analysis covering structure, quality, potential issues, and improvements.",
            "complexity": "Analyze the code complexity, including cyclomatic complexity and cognitive complexity.",
            "security": "Perform a security audit identifying vulnerabilities and security concerns.",
            "performance": "Analyze performance characteristics and identify optimization opportunities."
        }

        focus = analysis_prompts.get(analysis_type, analysis_prompts["full"])

        prompt = f"""Analyze the following code:

```
{code}
```

{focus}

Provide your response in the following format:
## Summary
<brief summary>

## Findings
- <list findings>

## Recommendations
- <list recommendations>

## Score
<rate the code quality from 1-10 with justification>
"""

        response = self.llm.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt="You are an expert code analyst and reviewer."
        )

        return {"analysis": response, "type": analysis_type}

    def explain_code(self, code: str, detail_level: str = "medium") -> str:
        """
        Explain what code does.

        Args:
            code: The code to explain.
            detail_level: Level of detail (brief, medium, detailed).

        Returns:
            Explanation string.
        """
        detail_prompts = {
            "brief": "Provide a brief, one-paragraph explanation.",
            "medium": "Provide a clear explanation with key points highlighted.",
            "detailed": "Provide a detailed, line-by-line explanation suitable for beginners."
        }

        detail = detail_prompts.get(detail_level, detail_prompts["medium"])

        return self.llm.explain_code(code)

    def convert_code(
        self,
        code: str,
        source_language: str,
        target_language: str
    ) -> Dict[str, Any]:
        """
        Convert code from one language to another.

        Args:
            code: The source code.
            source_language: Original programming language.
            target_language: Target programming language.

        Returns:
            Dict with 'converted_code' and 'notes'.
        """
        prompt = f"""Convert the following {source_language} code to {target_language}:

```{source_language}
{code}
```

Requirements:
- Maintain the same functionality
- Use idiomatic {target_language} patterns
- Include equivalent error handling
- Add comments where the translation is not straightforward

Provide your response in the following format:
## Converted Code
```{target_language}
<converted code>
```

## Translation Notes
- <any important notes about the translation>
"""

        response = self.llm.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt=f"You are an expert in both {source_language} and {target_language}."
        )

        # Extract converted code
        code_pattern = rf"```{target_language}?\n(.*?)```"
        code_match = re.search(code_pattern, response, re.DOTALL | re.IGNORECASE)
        converted_code = code_match.group(1).strip() if code_match else ""

        return {
            "converted_code": converted_code,
            "source_language": source_language,
            "target_language": target_language,
            "raw_response": response
        }

    def generate_tests(self, code: str, test_framework: str = "pytest") -> Dict[str, Any]:
        """
        Generate unit tests for code.

        Args:
            code: The code to test.
            test_framework: Testing framework to use.

        Returns:
            Dict with 'tests' and 'coverage_notes'.
        """
        prompt = f"""Generate comprehensive unit tests for the following code using {test_framework}:

```
{code}
```

Requirements:
- Test all public functions/methods
- Include edge cases and error scenarios
- Use descriptive test names
- Include setup/teardown if needed
- Add comments explaining test purpose

Provide your response in the following format:
## Tests
```python
<test code>
```

## Coverage Notes
- <what is covered>
- <any limitations or suggestions>
"""

        response = self.llm.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt=f"You are an expert in test-driven development and {test_framework}."
        )

        # Extract test code
        code_pattern = r"```python\n(.*?)```"
        code_match = re.search(code_pattern, response, re.DOTALL)
        tests = code_match.group(1).strip() if code_match else ""

        return {
            "tests": tests,
            "framework": test_framework,
            "raw_response": response
        }

    def add_documentation(self, code: str, doc_style: str = "google") -> Dict[str, Any]:
        """
        Add or improve documentation in code.

        Args:
            code: The code to document.
            doc_style: Documentation style (google, numpy, sphinx).

        Returns:
            Dict with 'documented_code'.
        """
        style_descriptions = {
            "google": "Google style docstrings",
            "numpy": "NumPy style docstrings",
            "sphinx": "Sphinx/reStructuredText style docstrings"
        }

        style = style_descriptions.get(doc_style, style_descriptions["google"])

        prompt = f"""Add comprehensive documentation to the following code using {style}:

```
{code}
```

Requirements:
- Add docstrings to all functions, classes, and methods
- Include parameter descriptions and types
- Include return value descriptions
- Add usage examples where helpful
- Add module-level docstring if missing

Provide the fully documented code:
```
<documented code>
```
"""

        response = self.llm.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt="You are an expert technical writer specializing in code documentation."
        )

        # Extract documented code
        code_pattern = r"```\w*\n(.*?)```"
        code_match = re.search(code_pattern, response, re.DOTALL)
        documented_code = code_match.group(1).strip() if code_match else ""

        return {
            "documented_code": documented_code,
            "style": doc_style,
            "raw_response": response
        }

    def validate_python_syntax(self, code: str) -> Dict[str, Any]:
        """
        Validate Python code syntax.

        Args:
            code: Python code to validate.

        Returns:
            Dict with 'valid', 'errors'.
        """
        try:
            ast.parse(code)
            return {"valid": True, "errors": []}
        except SyntaxError as e:
            return {
                "valid": False,
                "errors": [{
                    "line": e.lineno,
                    "offset": e.offset,
                    "message": e.msg,
                    "text": e.text
                }]
            }

    def run_python_code(
        self,
        code: str,
        timeout: int = 30,
        capture_output: bool = True
    ) -> Dict[str, Any]:
        """
        Execute Python code and capture output.

        Args:
            code: Python code to run.
            timeout: Execution timeout in seconds.
            capture_output: Whether to capture stdout/stderr.

        Returns:
            Dict with 'success', 'output', 'error', 'return_code'.
        """
        try:
            result = subprocess.run(
                ["python", "-c", code],
                capture_output=capture_output,
                text=True,
                timeout=timeout
            )
            return {
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "return_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "output": "",
                "error": f"Execution timed out after {timeout} seconds",
                "return_code": -1
            }
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e),
                "return_code": -1
            }
