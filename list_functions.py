#!/usr/bin/env python3
"""
Script to find all Python files in a directory and list functions by file.
"""
import ast
import os
import sys
from pathlib import Path


def get_functions_from_file(filepath):
    """Parse a Python file and extract all function names."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            tree = ast.parse(f.read(), filename=filepath)

        functions = []
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                functions.append(node.name)

        return functions
    except Exception as e:
        print(f"Error parsing {filepath}: {e}", file=sys.stderr)
        return []


def list_functions_in_directory(directory='.'):
    """Find all Python files in directory and list their functions."""
    directory = Path(directory)

    if not directory.exists():
        print(f"Directory '{directory}' does not exist")
        return

    # Find all Python files
    python_files = sorted(directory.rglob('*.py'))

    if not python_files:
        print(f"No Python files found in '{directory}'")
        return

    print(f"Scanning {len(python_files)} Python file(s) in '{directory}':\n")

    for py_file in python_files:
        functions = get_functions_from_file(py_file)

        # Show relative path from search directory
        relative_path = py_file.relative_to(directory)

        if functions:
            print(f"{relative_path}:")
            for func in functions:
                print(f"  - {func}")
            print()
        else:
            print(f"{relative_path}: (no functions found)\n")


if __name__ == '__main__':
    # Use directory from command line argument, or current directory
    target_dir = sys.argv[1] if len(sys.argv) > 1 else '.'
    list_functions_in_directory(target_dir)
