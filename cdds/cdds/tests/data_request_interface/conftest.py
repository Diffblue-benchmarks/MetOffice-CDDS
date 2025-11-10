# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Pytest configuration for data_request_interface module tests.
"""
import sys
from unittest.mock import Mock

# Mock dreqPy module before it's imported
sys.modules['dreqPy'] = Mock()
sys.modules['dreqPy.dreq'] = Mock()
