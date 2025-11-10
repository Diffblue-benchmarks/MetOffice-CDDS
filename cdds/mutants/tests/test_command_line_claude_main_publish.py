# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`main_publish` in :mod:`cdds.archive.command_line`.
"""
import unittest

import pytest

from cdds.archive.command_line import main_publish


class TestMainPublish(unittest.TestCase):
    """
    Tests for :func:`main_publish` in :mod:`cdds.archive.command_line`.
    """

    def test_main_publish_not_implemented(self):
        """Test that main_publish raises NotImplementedError."""
        with self.assertRaises(NotImplementedError):
            main_publish()

    def test_main_publish_not_implemented_with_arguments(self):
        """Test that main_publish raises NotImplementedError even with arguments."""
        with self.assertRaises(NotImplementedError):
            main_publish(['test_request.cfg'])

    def test_main_publish_not_implemented_with_none_arguments(self):
        """Test that main_publish raises NotImplementedError with None arguments."""
        with self.assertRaises(NotImplementedError):
            main_publish(None)


if __name__ == '__main__':
    unittest.main()
