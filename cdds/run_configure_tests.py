#!/usr/bin/env python
"""
Simple test runner to validate the configure tests.
"""
import sys
import os

# Add the parent directory to the path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Try importing the test modules to check for syntax errors
try:
    print("Importing test modules...")
    from cdds.tests.configure import test_claude_user_config
    print("  - test_claude_user_config: OK")
    from cdds.tests.configure import test_claude_variables
    print("  - test_claude_variables: OK")
    from cdds.tests.configure import test_claude_request
    print("  - test_claude_request: OK")
    print("\nAll test modules imported successfully!")
    print("\nTest classes found:")

    # Count test classes and methods
    for module_name, module in [
        ('test_claude_user_config', test_claude_user_config),
        ('test_claude_variables', test_claude_variables),
        ('test_claude_request', test_claude_request)
    ]:
        classes = [name for name in dir(module) if name.startswith('Test')]
        print(f"\n{module_name}:")
        for cls_name in classes:
            cls = getattr(module, cls_name)
            methods = [m for m in dir(cls) if m.startswith('test_')]
            print(f"  - {cls_name}: {len(methods)} test methods")

    sys.exit(0)
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)
except SyntaxError as e:
    print(f"Syntax error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"Unexpected error: {e}")
    sys.exit(1)
