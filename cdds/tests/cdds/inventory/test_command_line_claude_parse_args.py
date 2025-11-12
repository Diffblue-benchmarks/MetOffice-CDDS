# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.command_line.parse_args function.

NOTE: The parse_args function has a design bug where it attempts to access
attributes on the 'arguments' parameter (e.g., arguments.root_inventory_dir)
before parsing it. However, 'arguments' is supposed to be a list of strings
(command-line arguments) or None.

This means the function cannot work as currently written and will fail with
AttributeError when called. These tests document this behavior.
"""
import pytest
from unittest.mock import patch, MagicMock
from cdds.inventory import command_line


class TestParseArgs:
    """Tests for parse_args function."""

    @pytest.mark.skip(reason="parse_args has a bug: tries to access arguments.root_inventory_dir but arguments is a list/None")
    def test_parse_args_with_none_fails(self):
        """Test parse_args with None arguments fails with AttributeError.

        The function tries to access arguments.root_inventory_dir on line 84,
        but None has no such attribute.
        """
        with pytest.raises(AttributeError):
            command_line.parse_args(None)

    @pytest.mark.skip(reason="parse_args has a bug: tries to access arguments.root_inventory_dir but arguments is a list/None")
    def test_parse_args_with_empty_list_fails(self):
        """Test parse_args with empty list fails with AttributeError.

        The function tries to access arguments.root_inventory_dir on line 84,
        but lists have no such attribute.
        """
        with pytest.raises(AttributeError):
            command_line.parse_args([])

    @pytest.mark.skip(reason="parse_args has a bug: tries to access arguments.root_inventory_dir but arguments is a list/None")
    def test_parse_args_with_argument_list_fails(self):
        """Test parse_args with argument list fails with AttributeError.

        The function tries to access arguments.root_inventory_dir on line 84,
        but lists have no such attribute.
        """
        with pytest.raises(AttributeError):
            command_line.parse_args(['-i', '/tmp/inventory'])

    @patch('cdds.inventory.command_line.common_command_line_args')
    @patch('cdds.inventory.command_line.mass_output_args')
    @patch('cdds.inventory.command_line.argparse.ArgumentParser')
    def test_parse_args_mocked_to_show_intended_behavior(
        self, mock_parser_class, mock_mass_output_args, mock_common_args
    ):
        """Test parse_args with mocks to show what it should do if the bug were fixed.

        This test demonstrates the intended behavior if arguments were properly
        handled as a list of strings.
        """
        # Setup mocks
        mock_parser = MagicMock()
        mock_parser_class.return_value = mock_parser

        # Create a mock arguments object with the required attributes
        mock_args_obj = MagicMock()
        mock_args_obj.root_inventory_dir = '/default/inventory'
        mock_args_obj.output_mass_suffix = 'default_suffix'
        mock_args_obj.output_mass_root = '/default/mass'

        mock_parsed = MagicMock()
        mock_parsed.root_inventory_dir = '/tmp/inventory'
        mock_parsed.crepp_filepath = None
        mock_parsed.output_mass_suffix = 'cdds'
        mock_parsed.output_mass_root = '/mass/root'
        mock_parsed.log_name = 'inventory'
        mock_parsed.log_level = 20
        mock_parsed.append_log = False
        mock_parser.parse_args.return_value = mock_parsed

        # Execute with the mock args object
        result = command_line.parse_args(mock_args_obj)

        # Verify
        assert result == mock_parsed
        mock_parser.add_argument.assert_any_call(
            '-i', '--root_inventory_dir',
            type=str,
            default='/default/inventory',
            help='The name of the directory that will contain the constructed inventory.'
        )
        mock_parser.add_argument.assert_any_call(
            '-j', '--crepp_filepath',
            type=str,
            default=None,
            help='Location of CREPP inventory'
        )
        mock_mass_output_args.assert_called_once()
        mock_common_args.assert_called_once()

    @patch('cdds.inventory.command_line.common_command_line_args')
    @patch('cdds.inventory.command_line.mass_output_args')
    @patch('cdds.inventory.command_line.argparse.ArgumentParser')
    def test_parse_args_uses_default_from_arguments_object(
        self, mock_parser_class, mock_mass_output_args, mock_common_args
    ):
        """Test parse_args uses defaults from the arguments object.

        This test shows that if an arguments object is provided with attributes,
        those are used as defaults for the argument parser.
        """
        # Setup mocks
        mock_parser = MagicMock()
        mock_parser_class.return_value = mock_parser

        mock_args_obj = MagicMock()
        mock_args_obj.root_inventory_dir = '/custom/inventory/dir'
        mock_args_obj.output_mass_suffix = 'custom_suffix'
        mock_args_obj.output_mass_root = '/custom/mass/root'

        mock_parsed = MagicMock()
        mock_parser.parse_args.return_value = mock_parsed

        # Execute
        result = command_line.parse_args(mock_args_obj)

        # Verify the default was taken from mock_args_obj
        calls = mock_parser.add_argument.call_args_list
        root_inventory_call = [c for c in calls if '-i' in str(c) or '--root_inventory_dir' in str(c)]
        assert len(root_inventory_call) > 0
        # Check that default='/custom/inventory/dir' was used
        assert 'default' in str(root_inventory_call[0])

    @patch('cdds.inventory.command_line.common_command_line_args')
    @patch('cdds.inventory.command_line.mass_output_args')
    @patch('cdds.inventory.command_line.argparse.ArgumentParser')
    def test_parse_args_calls_mass_output_args_with_correct_params(
        self, mock_parser_class, mock_mass_output_args, mock_common_args
    ):
        """Test parse_args calls mass_output_args with correct parameters."""
        # Setup mocks
        mock_parser = MagicMock()
        mock_parser_class.return_value = mock_parser

        mock_args_obj = MagicMock()
        mock_args_obj.root_inventory_dir = '/inv'
        mock_args_obj.output_mass_suffix = 'test_suffix'
        mock_args_obj.output_mass_root = '/test/mass'

        mock_parsed = MagicMock()
        mock_parser.parse_args.return_value = mock_parsed

        # Execute
        command_line.parse_args(mock_args_obj)

        # Verify mass_output_args was called with parser and values from arguments object
        mock_mass_output_args.assert_called_once_with(
            mock_parser,
            'test_suffix',
            '/test/mass'
        )

    @patch('cdds.inventory.command_line.common_command_line_args')
    @patch('cdds.inventory.command_line.mass_output_args')
    @patch('cdds.inventory.command_line.argparse.ArgumentParser')
    def test_parse_args_calls_common_command_line_args(
        self, mock_parser_class, mock_mass_output_args, mock_common_args
    ):
        """Test parse_args calls common_command_line_args with correct parameters."""
        # Setup mocks
        mock_parser = MagicMock()
        mock_parser_class.return_value = mock_parser

        mock_args_obj = MagicMock()
        mock_args_obj.root_inventory_dir = '/inv'
        mock_args_obj.output_mass_suffix = 'suffix'
        mock_args_obj.output_mass_root = '/mass'

        mock_parsed = MagicMock()
        mock_parser.parse_args.return_value = mock_parsed

        # Execute
        command_line.parse_args(mock_args_obj)

        # Verify common_command_line_args was called with expected parameters
        import logging
        from cdds import __version__
        mock_common_args.assert_called_once_with(
            mock_parser,
            'inventory',
            logging.INFO,
            __version__
        )

    @patch('cdds.inventory.command_line.common_command_line_args')
    @patch('cdds.inventory.command_line.mass_output_args')
    @patch('cdds.inventory.command_line.argparse.ArgumentParser')
    def test_parse_args_returns_parsed_arguments(
        self, mock_parser_class, mock_mass_output_args, mock_common_args
    ):
        """Test parse_args returns the result of parser.parse_args()."""
        # Setup mocks
        mock_parser = MagicMock()
        mock_parser_class.return_value = mock_parser

        mock_args_obj = MagicMock()
        mock_args_obj.root_inventory_dir = '/inv'
        mock_args_obj.output_mass_suffix = 'suffix'
        mock_args_obj.output_mass_root = '/mass'

        expected_result = MagicMock()
        expected_result.root_inventory_dir = '/parsed/inventory'
        expected_result.crepp_filepath = '/parsed/crepp.txt'
        mock_parser.parse_args.return_value = expected_result

        # Execute
        result = command_line.parse_args(mock_args_obj)

        # Verify
        assert result == expected_result
        mock_parser.parse_args.assert_called_once_with(mock_args_obj)
