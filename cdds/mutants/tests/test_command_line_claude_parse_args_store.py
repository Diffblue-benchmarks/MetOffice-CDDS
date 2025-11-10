# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`parse_args_store` in :mod:`cdds.archive.command_line`.
"""
import unittest

import pytest

from cdds.archive.command_line import parse_args_store


class TestParseArgsStore(unittest.TestCase):
    """
    Tests for :func:`parse_args_store` in :mod:`cdds.archive.command_line`.
    """

    def setUp(self):
        """Set up test fixtures."""
        self.request_path = '/path/to/request.cfg'
        self.default_log_name = 'cdds_store'

    def test_parse_args_store_minimal_arguments(self):
        """Test parse_args_store with only required argument."""
        arguments = [self.request_path]
        args = parse_args_store(arguments, self.default_log_name)

        self.assertEqual(args.request, self.request_path)
        self.assertEqual(args.log_name, self.default_log_name)
        self.assertEqual(args.mip_approved_variables_path, '')
        self.assertIsNone(args.stream)

    def test_parse_args_store_with_stream(self):
        """Test parse_args_store with stream argument."""
        arguments = [self.request_path, '--stream', 'ap5']
        args = parse_args_store(arguments, self.default_log_name)

        self.assertEqual(args.request, self.request_path)
        self.assertEqual(args.stream, 'ap5')
        self.assertEqual(args.log_name, self.default_log_name)
        self.assertEqual(args.mip_approved_variables_path, '')

    def test_parse_args_store_with_mip_approved_variables_path_short(self):
        """Test parse_args_store with -m short option."""
        mip_path = '/path/to/approved_vars.txt'
        arguments = [self.request_path, '-m', mip_path]
        args = parse_args_store(arguments, self.default_log_name)

        self.assertEqual(args.request, self.request_path)
        self.assertEqual(args.mip_approved_variables_path, mip_path)
        self.assertEqual(args.log_name, self.default_log_name)
        self.assertIsNone(args.stream)

    def test_parse_args_store_with_mip_approved_variables_path_long(self):
        """Test parse_args_store with --mip_approved_variables_path long option."""
        mip_path = '/path/to/approved_vars.txt'
        arguments = [self.request_path, '--mip_approved_variables_path', mip_path]
        args = parse_args_store(arguments, self.default_log_name)

        self.assertEqual(args.request, self.request_path)
        self.assertEqual(args.mip_approved_variables_path, mip_path)
        self.assertEqual(args.log_name, self.default_log_name)
        self.assertIsNone(args.stream)

    def test_parse_args_store_with_log_name_short(self):
        """Test parse_args_store with -l short option."""
        custom_log_name = 'custom_log'
        arguments = [self.request_path, '-l', custom_log_name]
        args = parse_args_store(arguments, self.default_log_name)

        self.assertEqual(args.request, self.request_path)
        self.assertEqual(args.log_name, custom_log_name)
        self.assertEqual(args.mip_approved_variables_path, '')
        self.assertIsNone(args.stream)

    def test_parse_args_store_with_log_name_long(self):
        """Test parse_args_store with --log_name long option."""
        custom_log_name = 'custom_log'
        arguments = [self.request_path, '--log_name', custom_log_name]
        args = parse_args_store(arguments, self.default_log_name)

        self.assertEqual(args.request, self.request_path)
        self.assertEqual(args.log_name, custom_log_name)
        self.assertEqual(args.mip_approved_variables_path, '')
        self.assertIsNone(args.stream)

    def test_parse_args_store_with_all_arguments(self):
        """Test parse_args_store with all optional arguments."""
        mip_path = '/path/to/approved_vars.txt'
        custom_log_name = 'custom_log'
        arguments = [
            self.request_path,
            '--stream', 'ap5',
            '-m', mip_path,
            '-l', custom_log_name
        ]
        args = parse_args_store(arguments, self.default_log_name)

        self.assertEqual(args.request, self.request_path)
        self.assertEqual(args.stream, 'ap5')
        self.assertEqual(args.mip_approved_variables_path, mip_path)
        self.assertEqual(args.log_name, custom_log_name)

    def test_parse_args_store_with_different_default_log_name(self):
        """Test parse_args_store uses the provided default_log_name."""
        different_default = 'cdds_store_spice'
        arguments = [self.request_path]
        args = parse_args_store(arguments, different_default)

        self.assertEqual(args.request, self.request_path)
        self.assertEqual(args.log_name, different_default)

    def test_parse_args_store_with_empty_mip_approved_variables_path(self):
        """Test parse_args_store with empty string for mip_approved_variables_path."""
        arguments = [self.request_path, '-m', '']
        args = parse_args_store(arguments, self.default_log_name)

        self.assertEqual(args.request, self.request_path)
        self.assertEqual(args.mip_approved_variables_path, '')

    def test_parse_args_store_missing_required_argument(self):
        """Test parse_args_store raises SystemExit when required argument is missing."""
        arguments = []
        with self.assertRaises(SystemExit):
            parse_args_store(arguments, self.default_log_name)

    def test_parse_args_store_argument_order_independence(self):
        """Test parse_args_store works regardless of argument order."""
        mip_path = '/path/to/approved_vars.txt'
        custom_log_name = 'custom_log'

        # Order 1: stream, mip, log
        arguments1 = [
            self.request_path,
            '--stream', 'ap5',
            '-m', mip_path,
            '-l', custom_log_name
        ]
        args1 = parse_args_store(arguments1, self.default_log_name)

        # Order 2: log, stream, mip
        arguments2 = [
            self.request_path,
            '-l', custom_log_name,
            '--stream', 'ap5',
            '-m', mip_path
        ]
        args2 = parse_args_store(arguments2, self.default_log_name)

        # Both should produce the same results
        self.assertEqual(args1.request, args2.request)
        self.assertEqual(args1.stream, args2.stream)
        self.assertEqual(args1.mip_approved_variables_path, args2.mip_approved_variables_path)
        self.assertEqual(args1.log_name, args2.log_name)

    def test_parse_args_store_with_paths_containing_spaces(self):
        """Test parse_args_store handles paths with spaces correctly."""
        request_with_spaces = '/path/to/my request.cfg'
        mip_path_with_spaces = '/path/to/approved vars.txt'

        arguments = [
            request_with_spaces,
            '-m', mip_path_with_spaces
        ]
        args = parse_args_store(arguments, self.default_log_name)

        self.assertEqual(args.request, request_with_spaces)
        self.assertEqual(args.mip_approved_variables_path, mip_path_with_spaces)


if __name__ == '__main__':
    unittest.main()
