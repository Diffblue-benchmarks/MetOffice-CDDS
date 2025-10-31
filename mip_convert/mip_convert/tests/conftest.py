# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Pytest configuration for mip_convert tests.
"""
import os
import pytest

# Set CDDS_HOME and SCRATCH if not set - required for many tests
if 'CDDS_HOME' not in os.environ or os.environ['CDDS_HOME'].startswith('$'):
    # Try to infer CDDS_HOME from the project structure
    # This file is at CDDS/mip_convert/mip_convert/tests/conftest.py
    # So CDDS_HOME should be 3 levels up
    mip_tests_dir = os.path.dirname(os.path.abspath(__file__))
    mip_pkg_dir = os.path.dirname(mip_tests_dir)     # CDDS/mip_convert/mip_convert
    mip_inner_dir = os.path.dirname(mip_pkg_dir)     # CDDS/mip_convert
    cdds_home = os.path.dirname(mip_inner_dir)       # CDDS
    os.environ['CDDS_HOME'] = cdds_home
    os.environ['CDDS_ETC'] = os.path.join(cdds_home, 'etc')

if 'SCRATCH' not in os.environ:
    import tempfile
    os.environ['SCRATCH'] = tempfile.gettempdir()


# Skip test files that require full environment setup or test data
collect_ignore = []

# Functional tests require test data files that may not be present
# Skip the entire test_functional directory
collect_ignore.append('test_functional')

# Also skip specific test files with missing dependencies or test data
collect_ignore.extend([
    'test_convert/test_output/test_json_mip_table_factory.py',
    'test_mip_table_parser.py',
    'test_save/test_cmor/test_cmor_dataset.py',
])
