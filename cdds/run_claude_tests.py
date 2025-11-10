#!/usr/bin/env python
"""
Simple script to run the Claude-generated tests for the prepare module.
"""
import sys
import subprocess

test_files = [
    'cdds/tests/prepare/test_claude_mapping_status.py',
    'cdds/tests/prepare/test_claude_user_variable.py',
    'cdds/tests/prepare/test_claude_alter.py',
    'cdds/tests/prepare/test_claude_parameters.py',
    'cdds/tests/prepare/test_claude_generate.py',
    'cdds/tests/prepare/test_claude_directory_structure.py',
]

print("Running Claude-generated tests for cdds/prepare module...")
print("=" * 70)

result = subprocess.run(
    [sys.executable, '-m', 'pytest'] + test_files + ['-v', '--tb=short'],
    capture_output=False
)

sys.exit(result.returncode)
