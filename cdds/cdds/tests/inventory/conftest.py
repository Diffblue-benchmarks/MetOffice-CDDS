# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Pytest configuration for inventory module tests.
"""
import sys
import os
import tempfile

# Add the parent directory to the path so imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

# Set required environment variables for testing
if 'CDDS_ETC' not in os.environ:
    os.environ['CDDS_ETC'] = tempfile.gettempdir()
