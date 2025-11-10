#!/usr/bin/env python
"""
Simple test runner to verify the request module tests
"""
import sys
import subprocess

test_files = [
    'cdds/tests/common/test_claude_request.py',
    'cdds/tests/common/test_claude_request_sections.py',
    'cdds/tests/common/test_claude_request_validations.py'
]

print("Running pytest on request module tests...")
print("=" * 80)

for test_file in test_files:
    print(f"\n{'='*80}")
    print(f"Testing: {test_file}")
    print('='*80)

    result = subprocess.run(
        ['python', '-m', 'pytest', test_file, '-v', '--tb=short'],
        capture_output=True,
        text=True
    )

    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)

    print(f"\nReturn code: {result.returncode}")

print("\n" + "="*80)
print("Test run complete!")
print("="*80)
