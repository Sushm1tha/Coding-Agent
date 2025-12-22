#!/usr/bin/env python3
"""
Smart Coding Agent - CLI Interface

A powerful AI-powered coding assistant for code generation, refactoring,
bug fixing, and data file operations.
"""
import argparse
import sys
from pathlib import Path
from typing import Optional

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.coding_agent import CodingAgent
from tools.code_tools import CodeTools
from tools.file_tools import FileTools
from config import Config


def print_banner():
    """Print the application banner."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                   🤖 Smart Coding Agent                      ║
║                                                              ║
║  Your AI-powered assistant for:                              ║
║  • Code Generation       • Bug Fixing                        ║
║  • Code Refactoring      • Code Analysis                     ║
║  • Test Generation       • Data Processing                   ║
║                                                              ║
║  Type 'help' for commands or 'quit' to exit                  ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_help():
    """Print available commands."""
    help_text = """
Available Commands:
───────────────────────────────────────────────────────────────
  help              - Show this help message
  quit / exit       - Exit the application
  clear             - Clear conversation history

  /generate <desc>  - Generate code from description
  /refactor         - Refactor code (paste code after)
  /fix              - Fix bugs in code (paste code after)
  /analyze          - Analyze code quality (paste code after)
  /explain          - Explain code (paste code after)
  /test             - Generate tests (paste code after)
  /document         - Add documentation (paste code after)
  /convert          - Convert code between languages

  /read <filepath>  - Read and analyze a data file
  /file <filepath>  - Process a code file

  /save <filepath>  - Save conversation session
  /load <filepath>  - Load a previous session

Tips:
───────────────────────────────────────────────────────────────
• For multi-line code, use triple backticks (```) to wrap your code
• You can also just describe what you want in natural language
• Example: "Create a Python function to sort a list of dictionaries by key"
"""
    print(help_text)


def run_interactive_mode(agent: CodingAgent):
    """Run the agent in interactive mode."""
    print_banner()
    print(f"Using {Config.LLM_PROVIDER.upper()} as the LLM provider.\n")

    multiline_mode = False
    multiline_buffer = []

    while True:
        try:
            if multiline_mode:
                prompt = "... "
            else:
                prompt = "\n🧑 You: "

            user_input = input(prompt)

            # Handle multiline input
            if "```" in user_input and not multiline_mode:
                multiline_mode = True
                multiline_buffer = [user_input]
                if user_input.count("```") >= 2:
                    # Complete code block in one line
                    multiline_mode = False
                    user_input = "\n".join(multiline_buffer)
                    multiline_buffer = []
                else:
                    continue

            if multiline_mode:
                multiline_buffer.append(user_input)
                if "```" in user_input:
                    multiline_mode = False
                    user_input = "\n".join(multiline_buffer)
                    multiline_buffer = []
                else:
                    continue

            # Handle empty input
            if not user_input.strip():
                continue

            # Handle commands
            command = user_input.strip().lower()

            if command in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye! Happy coding!")
                break

            elif command == 'help':
                print_help()
                continue

            elif command == 'clear':
                agent.clear_history()
                print("✅ Conversation history cleared.")
                continue

            elif user_input.startswith('/save '):
                filepath = user_input[6:].strip()
                if agent.save_session(filepath):
                    print(f"✅ Session saved to {filepath}")
                else:
                    print(f"❌ Failed to save session")
                continue

            elif user_input.startswith('/load '):
                filepath = user_input[6:].strip()
                if agent.load_session(filepath):
                    print(f"✅ Session loaded from {filepath}")
                else:
                    print(f"❌ Failed to load session")
                continue

            elif user_input.startswith('/read '):
                filepath = user_input[6:].strip()
                user_input = f"Read and show summary of the data file: {filepath}"

            elif user_input.startswith('/file '):
                parts = user_input[6:].strip().split()
                if len(parts) >= 1:
                    filepath = parts[0]
                    operation = parts[1] if len(parts) > 1 else "analyze"
                    result = agent.process_file(filepath, operation)
                    print(f"\n🤖 Agent:\n{result}")
                    continue

            # Get response from agent
            print("\n🤖 Agent: ", end="")
            response = agent.chat(user_input)
            print(response)

        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!")
            break
        except EOFError:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            continue


def run_single_command(agent: CodingAgent, command: str, args: argparse.Namespace):
    """Run a single command."""
    if command == "generate":
        prompt = args.prompt or input("Describe what you want to generate: ")
        result = agent.code_tools.generate_code(
            description=prompt,
            language=args.language or "python",
            include_tests=args.tests
        )
        print(f"\n{result['code']}")
        if result.get('explanation'):
            print(f"\nExplanation: {result['explanation']}")

    elif command == "refactor":
        if args.file:
            result = agent.process_file(args.file, "refactor")
        else:
            print("Paste the code to refactor (end with an empty line):")
            code_lines = []
            while True:
                line = input()
                if line == "":
                    break
                code_lines.append(line)
            code = "\n".join(code_lines)
            result = agent.code_tools.refactor_code(code)
        print(f"\n{result.get('refactored_code', result)}")

    elif command == "fix":
        if args.file:
            result = agent.process_file(args.file, "fix")
        else:
            print("Paste the buggy code (end with an empty line):")
            code_lines = []
            while True:
                line = input()
                if line == "":
                    break
                code_lines.append(line)
            code = "\n".join(code_lines)
            error_msg = input("Error message (optional, press Enter to skip): ")
            result = agent.code_tools.fix_bugs(code, error_message=error_msg)
        print(f"\n{result.get('fixed_code', result)}")

    elif command == "analyze":
        if args.file:
            result = agent.process_file(args.file, "analyze")
        else:
            print("Paste the code to analyze (end with an empty line):")
            code_lines = []
            while True:
                line = input()
                if line == "":
                    break
                code_lines.append(line)
            code = "\n".join(code_lines)
            result = agent.code_tools.analyze_code(code)
        print(f"\n{result.get('analysis', result)}")

    elif command == "data":
        if not args.file:
            args.file = input("Enter the data file path: ")
        file_tools = FileTools()
        if args.file.endswith('.csv'):
            result = file_tools.read_csv(args.file)
        else:
            result = file_tools.read_excel(args.file)
        if result.get('success'):
            print(f"\nLoaded: {result['shape'][0]} rows, {result['shape'][1]} columns")
            print(f"Columns: {result['columns']}")
        else:
            print(f"Error: {result.get('error')}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Smart Coding Agent - AI-powered coding assistant"
    )
    parser.add_argument(
        "--provider", "-p",
        choices=["openai", "anthropic"],
        default=None,
        help="LLM provider to use"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode (default if no command given)"
    )

    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Generate command
    gen_parser = subparsers.add_parser("generate", help="Generate code")
    gen_parser.add_argument("prompt", nargs="?", help="Code description")
    gen_parser.add_argument("--language", "-l", default="python", help="Programming language")
    gen_parser.add_argument("--tests", "-t", action="store_true", help="Include tests")

    # Refactor command
    ref_parser = subparsers.add_parser("refactor", help="Refactor code")
    ref_parser.add_argument("--file", "-f", help="Code file to refactor")

    # Fix command
    fix_parser = subparsers.add_parser("fix", help="Fix bugs in code")
    fix_parser.add_argument("--file", "-f", help="Code file to fix")

    # Analyze command
    ana_parser = subparsers.add_parser("analyze", help="Analyze code")
    ana_parser.add_argument("--file", "-f", help="Code file to analyze")

    # Data command
    data_parser = subparsers.add_parser("data", help="Work with data files")
    data_parser.add_argument("--file", "-f", help="Data file path")

    args = parser.parse_args()

    # Initialize agent
    try:
        agent = CodingAgent(provider=args.provider)
    except Exception as e:
        print(f"Error initializing agent: {e}")
        print("Please check your API keys in the .env file.")
        sys.exit(1)

    # Run appropriate mode
    if args.command:
        run_single_command(agent, args.command, args)
    else:
        run_interactive_mode(agent)


if __name__ == "__main__":
    main()
