#!/usr/bin/env python
"""Simple test runner script to verify convert tests"""
import sys
import pytest

if __name__ == '__main__':
    # Run tests with verbose output
    exit_code = pytest.main([
        'cdds/tests/convert/',
        '-v',
        '--tb=short',
        '--no-header',
        '-q'
    ])
    sys.exit(exit_code)
