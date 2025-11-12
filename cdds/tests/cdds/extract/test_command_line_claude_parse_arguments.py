# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.command_line.parse_arguments
"""
import pytest
from unittest.mock import patch

from cdds.extract.command_line import parse_arguments


class TestParseArguments:
    """Test parse_arguments function."""

    @patch('sys.argv', ['prog', '/path/to/request.cfg', '/path/to/search'])
    def test_parse_arguments_with_basic_inputs(self):
        """Test parsing with basic file paths."""
        args = parse_arguments()
        assert args.request == '/path/to/request.cfg'
        assert args.search_dir == '/path/to/search'

    @patch('sys.argv', ['prog', './request.cfg', './search'])
    def test_parse_arguments_with_relative_paths(self):
        """Test parsing with relative paths."""
        args = parse_arguments()
        assert args.request == './request.cfg'
        assert args.search_dir == './search'

    @patch('sys.argv', ['prog', '/home/user/my docs/request.cfg', '/data/search dir'])
    def test_parse_arguments_with_paths_containing_spaces(self):
        """Test parsing with paths containing spaces."""
        args = parse_arguments()
        assert args.request == '/home/user/my docs/request.cfg'
        assert args.search_dir == '/data/search dir'

    @patch('sys.argv', ['prog', 'request.json', '/search'])
    def test_parse_arguments_with_json_extension(self):
        """Test parsing with .json extension (function accepts any filename)."""
        args = parse_arguments()
        assert args.request == 'request.json'
        assert args.search_dir == '/search'

    @patch('sys.argv', ['prog', 'request', 'search'])
    def test_parse_arguments_with_no_extensions(self):
        """Test parsing with filenames without extensions."""
        args = parse_arguments()
        assert args.request == 'request'
        assert args.search_dir == 'search'

    @patch('sys.argv', ['prog', '/path/to/request.cfg'])
    def test_parse_arguments_missing_search_dir_fails(self):
        """Test that missing search_dir argument causes failure."""
        with pytest.raises(SystemExit):
            parse_arguments()

    @patch('sys.argv', ['prog'])
    def test_parse_arguments_missing_all_arguments_fails(self):
        """Test that missing all arguments causes failure."""
        with pytest.raises(SystemExit):
            parse_arguments()

    @patch('sys.argv', ['prog', '/path/to/request.cfg', '/search', 'extra'])
    def test_parse_arguments_with_extra_argument_fails(self):
        """Test that extra arguments cause failure."""
        with pytest.raises(SystemExit):
            parse_arguments()

    @patch('sys.argv', ['prog', '/path/to/request.cfg', '/search', '--unknown'])
    def test_parse_arguments_with_unknown_option_fails(self):
        """Test that unknown options cause failure."""
        with pytest.raises(SystemExit):
            parse_arguments()

    @patch('sys.argv', ['prog', '/very/long/path/to/some/nested/directory/request.cfg',
                        '/another/very/long/path/to/search/directory'])
    def test_parse_arguments_with_long_paths(self):
        """Test parsing with very long paths."""
        args = parse_arguments()
        assert args.request == '/very/long/path/to/some/nested/directory/request.cfg'
        assert args.search_dir == '/another/very/long/path/to/search/directory'

    @patch('sys.argv', ['prog', '/path/to/request.cfg', '/path/to/search'])
    def test_parse_arguments_returns_namespace_object(self):
        """Test that the function returns an argparse.Namespace object."""
        args = parse_arguments()
        # Check it has the expected attributes
        assert hasattr(args, 'request')
        assert hasattr(args, 'search_dir')

    @patch('sys.argv', ['prog', 'request.cfg', '.'])
    def test_parse_arguments_with_current_directory(self):
        """Test parsing with current directory as search_dir."""
        args = parse_arguments()
        assert args.request == 'request.cfg'
        assert args.search_dir == '.'

    @patch('sys.argv', ['prog', '../request.cfg', '../search'])
    def test_parse_arguments_with_parent_directory(self):
        """Test parsing with parent directory references."""
        args = parse_arguments()
        assert args.request == '../request.cfg'
        assert args.search_dir == '../search'

    @patch('sys.argv', ['prog', '/path/with-dashes/request.cfg', '/search-dir'])
    def test_parse_arguments_with_dashes_in_paths(self):
        """Test parsing with dashes in paths."""
        args = parse_arguments()
        assert args.request == '/path/with-dashes/request.cfg'
        assert args.search_dir == '/search-dir'

    @patch('sys.argv', ['prog', '/path_with_underscores/request.cfg', '/search_dir'])
    def test_parse_arguments_with_underscores_in_paths(self):
        """Test parsing with underscores in paths."""
        args = parse_arguments()
        assert args.request == '/path_with_underscores/request.cfg'
        assert args.search_dir == '/search_dir'

    @patch('sys.argv', ['prog', '/PATH/TO/REQUEST.CFG', '/PATH/TO/SEARCH'])
    def test_parse_arguments_with_uppercase_paths(self):
        """Test parsing with uppercase paths."""
        args = parse_arguments()
        assert args.request == '/PATH/TO/REQUEST.CFG'
        assert args.search_dir == '/PATH/TO/SEARCH'

    @patch('sys.argv', ['prog', '/1/2/3/request.cfg', '/4/5/6'])
    def test_parse_arguments_with_numeric_paths(self):
        """Test parsing with numeric path components."""
        args = parse_arguments()
        assert args.request == '/1/2/3/request.cfg'
        assert args.search_dir == '/4/5/6'
