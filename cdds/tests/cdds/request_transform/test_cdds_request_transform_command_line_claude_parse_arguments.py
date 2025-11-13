# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.request_transform.command_line.parse_arguments function.
"""
import pytest
from unittest.mock import patch
from argparse import Namespace
from cdds.request_transform import command_line


class TestParseArguments:
    """Tests for parse_arguments function."""

    def test_parse_arguments_with_both_required_arguments(self):
        """Test parse_arguments with both required arguments."""
        with patch('sys.argv', ['prog', '/path/to/input.json', '/path/to/output.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == '/path/to/input.json'
            assert args.output_cfg == '/path/to/output.cfg'

    def test_parse_arguments_returns_namespace(self):
        """Test that parse_arguments returns a Namespace object."""
        with patch('sys.argv', ['prog', '/path/to/input.json', '/path/to/output.cfg']):
            args = command_line.parse_arguments()
            assert isinstance(args, Namespace)

    def test_parse_arguments_with_different_paths(self):
        """Test parse_arguments with different file paths."""
        with patch('sys.argv', ['prog', '/another/request.json', '/another/config.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == '/another/request.json'
            assert args.output_cfg == '/another/config.cfg'

    def test_parse_arguments_with_relative_paths(self):
        """Test parse_arguments accepts relative paths."""
        with patch('sys.argv', ['prog', './input.json', './output.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == './input.json'
            assert args.output_cfg == './output.cfg'

    def test_parse_arguments_with_special_characters_in_paths(self):
        """Test parse_arguments with special characters in paths."""
        with patch('sys.argv', ['prog', '/path/to/request-file_v1.2.json', '/path/to/output_v1.2.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == '/path/to/request-file_v1.2.json'
            assert args.output_cfg == '/path/to/output_v1.2.cfg'

    def test_parse_arguments_missing_first_argument_raises_systemexit(self):
        """Test parse_arguments with missing first argument raises SystemExit."""
        with patch('sys.argv', ['prog']):
            with pytest.raises(SystemExit):
                command_line.parse_arguments()

    def test_parse_arguments_missing_second_argument_raises_systemexit(self):
        """Test parse_arguments with missing second argument raises SystemExit."""
        with patch('sys.argv', ['prog', '/path/to/input.json']):
            with pytest.raises(SystemExit):
                command_line.parse_arguments()

    def test_parse_arguments_with_too_many_arguments_raises_systemexit(self):
        """Test parse_arguments with too many arguments raises SystemExit."""
        with patch('sys.argv', ['prog', '/path/to/input.json', '/path/to/output.cfg', 'extra']):
            with pytest.raises(SystemExit):
                command_line.parse_arguments()

    def test_parse_arguments_input_json_attribute_exists(self):
        """Test that parsed arguments have input_json attribute."""
        with patch('sys.argv', ['prog', '/test/input.json', '/test/output.cfg']):
            args = command_line.parse_arguments()
            assert hasattr(args, 'input_json')

    def test_parse_arguments_output_cfg_attribute_exists(self):
        """Test that parsed arguments have output_cfg attribute."""
        with patch('sys.argv', ['prog', '/test/input.json', '/test/output.cfg']):
            args = command_line.parse_arguments()
            assert hasattr(args, 'output_cfg')

    def test_parse_arguments_with_absolute_paths(self):
        """Test parse_arguments with absolute paths."""
        with patch('sys.argv', ['prog', '/absolute/path/input.json', '/absolute/path/output.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == '/absolute/path/input.json'
            assert args.output_cfg == '/absolute/path/output.cfg'

    def test_parse_arguments_with_paths_containing_spaces(self):
        """Test parse_arguments with paths containing spaces."""
        with patch('sys.argv', ['prog', '/path with spaces/input.json', '/path with spaces/output.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == '/path with spaces/input.json'
            assert args.output_cfg == '/path with spaces/output.cfg'

    def test_parse_arguments_preserves_argument_order(self):
        """Test that parse_arguments correctly assigns first arg to input_json and second to output_cfg."""
        with patch('sys.argv', ['prog', 'first.json', 'second.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == 'first.json'
            assert args.output_cfg == 'second.cfg'

    def test_parse_arguments_with_nested_directory_paths(self):
        """Test parse_arguments with deeply nested directory paths."""
        with patch('sys.argv', ['prog', '/a/b/c/d/e/input.json', '/x/y/z/output.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == '/a/b/c/d/e/input.json'
            assert args.output_cfg == '/x/y/z/output.cfg'

    def test_parse_arguments_with_current_directory_paths(self):
        """Test parse_arguments with current directory notation."""
        with patch('sys.argv', ['prog', './input.json', './output.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == './input.json'
            assert args.output_cfg == './output.cfg'

    def test_parse_arguments_with_parent_directory_paths(self):
        """Test parse_arguments with parent directory notation."""
        with patch('sys.argv', ['prog', '../input.json', '../output.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == '../input.json'
            assert args.output_cfg == '../output.cfg'

    def test_parse_arguments_with_dots_in_filenames(self):
        """Test parse_arguments with multiple dots in filenames."""
        with patch('sys.argv', ['prog', '/path/to/input.v1.2.3.json', '/path/to/output.v1.2.3.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == '/path/to/input.v1.2.3.json'
            assert args.output_cfg == '/path/to/output.v1.2.3.cfg'

    def test_parse_arguments_with_hyphens_in_filenames(self):
        """Test parse_arguments with hyphens in filenames."""
        with patch('sys.argv', ['prog', '/path/to/input-file-name.json', '/path/to/output-file-name.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == '/path/to/input-file-name.json'
            assert args.output_cfg == '/path/to/output-file-name.cfg'

    def test_parse_arguments_with_underscores_in_filenames(self):
        """Test parse_arguments with underscores in filenames."""
        with patch('sys.argv', ['prog', '/path/to/input_file_name.json', '/path/to/output_file_name.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == '/path/to/input_file_name.json'
            assert args.output_cfg == '/path/to/output_file_name.cfg'

    def test_parse_arguments_with_numbers_in_filenames(self):
        """Test parse_arguments with numbers in filenames."""
        with patch('sys.argv', ['prog', '/path/to/input123.json', '/path/to/output456.cfg']):
            args = command_line.parse_arguments()
            assert args.input_json == '/path/to/input123.json'
            assert args.output_cfg == '/path/to/output456.cfg'
