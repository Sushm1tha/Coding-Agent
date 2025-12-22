#!/usr/bin/env python3
"""
Example usage of the Smart Coding Agent.

This script demonstrates various capabilities of the coding agent.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.coding_agent import CodingAgent
from tools.code_tools import CodeTools
from tools.file_tools import FileTools


def example_code_generation():
    """Example: Generate code from a description."""
    print("\n" + "="*60)
    print("Example 1: Code Generation")
    print("="*60)

    agent = CodingAgent()

    # Generate a Python function
    response = agent.chat(
        "Generate a Python function that validates email addresses using regex"
    )
    print(response)


def example_refactoring():
    """Example: Refactor existing code."""
    print("\n" + "="*60)
    print("Example 2: Code Refactoring")
    print("="*60)

    code_tools = CodeTools()

    # Code that needs refactoring
    messy_code = '''
def calc(x,y,z):
    if x>0:
        if y>0:
            if z>0:
                return x+y+z
            else:
                return x+y
        else:
            return x
    else:
        return 0
'''

    result = code_tools.refactor_code(
        code=messy_code,
        refactor_type="readability"
    )

    print("Original code:")
    print(messy_code)
    print("\nRefactored code:")
    print(result['refactored_code'])
    print("\nChanges made:")
    for change in result['changes']:
        print(f"  - {change}")


def example_bug_fixing():
    """Example: Fix bugs in code."""
    print("\n" + "="*60)
    print("Example 3: Bug Fixing")
    print("="*60)

    code_tools = CodeTools()

    # Buggy code
    buggy_code = '''
def divide_numbers(a, b):
    return a / b

def find_element(lst, target):
    for i in range(len(lst)):
        if lst[i] = target:  # Bug: using = instead of ==
            return i
    return -1

def calculate_average(numbers):
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)  # Bug: division by zero if empty list
'''

    result = code_tools.fix_bugs(
        code=buggy_code,
        error_message="SyntaxError and potential runtime errors"
    )

    print("Buggy code:")
    print(buggy_code)
    print("\nBugs found:")
    for bug in result['bugs_found']:
        print(f"  - {bug}")
    print("\nFixed code:")
    print(result['fixed_code'])


def example_code_analysis():
    """Example: Analyze code quality."""
    print("\n" + "="*60)
    print("Example 4: Code Analysis")
    print("="*60)

    code_tools = CodeTools()

    code_to_analyze = '''
import os
import sys

class DataProcessor:
    def __init__(self, data):
        self.data = data
        self.processed = False

    def process(self):
        result = []
        for item in self.data:
            if item is not None:
                result.append(item * 2)
        self.processed = True
        return result

    def get_stats(self):
        if not self.processed:
            self.process()
        return {
            'count': len(self.data),
            'sum': sum(self.data) if self.data else 0
        }
'''

    result = code_tools.analyze_code(code_to_analyze, analysis_type="full")
    print(result['analysis'])


def example_test_generation():
    """Example: Generate unit tests."""
    print("\n" + "="*60)
    print("Example 5: Test Generation")
    print("="*60)

    code_tools = CodeTools()

    code_to_test = '''
def fibonacci(n):
    """Calculate the nth Fibonacci number."""
    if n <= 0:
        raise ValueError("n must be positive")
    if n <= 2:
        return 1
    return fibonacci(n-1) + fibonacci(n-2)

def is_prime(n):
    """Check if a number is prime."""
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True
'''

    result = code_tools.generate_tests(code_to_test, test_framework="pytest")
    print("Generated tests:")
    print(result['tests'])


def example_data_operations():
    """Example: Work with data files."""
    print("\n" + "="*60)
    print("Example 6: Data File Operations")
    print("="*60)

    file_tools = FileTools()

    # Create sample data
    import pandas as pd

    sample_data = pd.DataFrame({
        'name': ['Alice', 'Bob', 'Charlie', 'Diana'],
        'age': [25, 30, 35, 28],
        'city': ['New York', 'Los Angeles', 'Chicago', 'Houston'],
        'salary': [50000, 60000, 75000, 55000]
    })

    # Save to CSV
    csv_path = '/tmp/sample_data.csv'
    sample_data.to_csv(csv_path, index=False)
    print(f"Created sample CSV at: {csv_path}")

    # Read and analyze
    result = file_tools.read_csv(csv_path)
    if result['success']:
        print(f"\nFile info:")
        print(f"  Rows: {result['shape'][0]}")
        print(f"  Columns: {result['columns']}")
        print(f"\nColumn statistics for 'salary':")
        stats = file_tools.get_column_stats(csv_path, 'salary')
        print(f"  Mean: ${stats['mean']:,.2f}")
        print(f"  Min: ${stats['min']:,.2f}")
        print(f"  Max: ${stats['max']:,.2f}")


def example_interactive_chat():
    """Example: Interactive chat with the agent."""
    print("\n" + "="*60)
    print("Example 7: Interactive Chat")
    print("="*60)

    agent = CodingAgent()

    # Multi-turn conversation
    conversations = [
        "Create a simple Python class for a Bank Account",
        "Now add a method to calculate interest",
        "Can you add input validation to prevent negative deposits?"
    ]

    for message in conversations:
        print(f"\nUser: {message}")
        response = agent.chat(message)
        print(f"\nAgent: {response[:500]}...")  # Truncate for readability


def main():
    """Run all examples."""
    print("Smart Coding Agent - Example Usage")
    print("="*60)
    print("Note: These examples require API keys to be configured.")
    print("Please set up your .env file before running.")
    print("="*60)

    # Uncomment the examples you want to run:

    # example_code_generation()
    # example_refactoring()
    # example_bug_fixing()
    # example_code_analysis()
    # example_test_generation()
    # example_data_operations()
    # example_interactive_chat()

    print("\nTo run examples, uncomment the desired function calls in main()")


if __name__ == "__main__":
    main()
