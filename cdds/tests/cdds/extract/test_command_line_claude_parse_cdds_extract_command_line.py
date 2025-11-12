# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.command_line.parse_cdds_extract_command_line
"""
import pytest
import sys

from cdds.extract.command_line import parse_cdds_extract_command_line


class TestParseCommandLine:
    """Test parse_cdds_extract_command_line function."""

    def test_parse_with_request_only(self):
        """Test parsing with only the required request argument."""
        args = parse_cdds_extract_command_line(['/path/to/request.cfg'])
        assert args.request == '/path/to/request.cfg'
        assert args.streams is None

    def test_parse_with_single_stream(self):
        """Test parsing with a single stream specified."""
        args = parse_cdds_extract_command_line(['/path/to/request.cfg', '-s', 'stream1'])
        assert args.request == '/path/to/request.cfg'
        assert args.streams == ['stream1']

    def test_parse_with_multiple_streams(self):
        """Test parsing with multiple streams specified."""
        args = parse_cdds_extract_command_line(['/path/to/request.cfg', '-s', 'stream1', 'stream2', 'stream3'])
        assert args.request == '/path/to/request.cfg'
        assert args.streams == ['stream1', 'stream2', 'stream3']

    def test_parse_with_streams_long_option(self):
        """Test parsing with --streams long option."""
        args = parse_cdds_extract_command_line(['/path/to/request.cfg', '--streams', 'stream1', 'stream2'])
        assert args.request == '/path/to/request.cfg'
        assert args.streams == ['stream1', 'stream2']

    def test_parse_with_empty_streams_list(self):
        """Test parsing with -s/--streams but no stream values."""
        args = parse_cdds_extract_command_line(['/path/to/request.cfg', '-s'])
        assert args.request == '/path/to/request.cfg'
        assert args.streams == []

    def test_parse_with_streams_empty_list_long_option(self):
        """Test parsing with --streams but no stream values."""
        args = parse_cdds_extract_command_line(['/path/to/request.cfg', '--streams'])
        assert args.request == '/path/to/request.cfg'
        assert args.streams == []

    def test_parse_with_complex_path(self):
        """Test parsing with a complex file path."""
        complex_path = '/home/user/my projects/data/request_v2.cfg'
        args = parse_cdds_extract_command_line([complex_path, '-s', 'onm'])
        assert args.request == complex_path
        assert args.streams == ['onm']

    def test_parse_streams_before_request_fails(self):
        """Test that specifying streams before request fails."""
        with pytest.raises(SystemExit):
            parse_cdds_extract_command_line(['-s', 'stream1', '/path/to/request.cfg'])

    def test_parse_without_arguments_fails(self):
        """Test that calling without any arguments fails."""
        with pytest.raises(SystemExit):
            parse_cdds_extract_command_line([])

    def test_parse_with_unknown_option_fails(self):
        """Test that unknown options cause failure."""
        with pytest.raises(SystemExit):
            parse_cdds_extract_command_line(['/path/to/request.cfg', '--unknown-option'])

    def test_parse_with_numeric_stream_names(self):
        """Test parsing with numeric stream names."""
        args = parse_cdds_extract_command_line(['/path/to/request.cfg', '-s', '1', '2', '3'])
        assert args.request == '/path/to/request.cfg'
        assert args.streams == ['1', '2', '3']

    def test_parse_with_mixed_stream_names(self):
        """Test parsing with mixed alphanumeric stream names."""
        args = parse_cdds_extract_command_line(['/path/to/request.cfg', '-s', 'ap1', 'onm', 'ond'])
        assert args.request == '/path/to/request.cfg'
        assert args.streams == ['ap1', 'onm', 'ond']

    def test_parse_returns_namespace_object(self):
        """Test that the function returns an argparse.Namespace object."""
        args = parse_cdds_extract_command_line(['/path/to/request.cfg'])
        # Check it has the expected attributes
        assert hasattr(args, 'request')
        assert hasattr(args, 'streams')

    def test_parse_with_relative_path(self):
        """Test parsing with a relative file path."""
        args = parse_cdds_extract_command_line(['./request.cfg', '-s', 'stream1'])
        assert args.request == './request.cfg'
        assert args.streams == ['stream1']

    def test_parse_with_duplicate_streams(self):
        """Test parsing with duplicate stream names (should be allowed)."""
        args = parse_cdds_extract_command_line(['/path/to/request.cfg', '-s', 'stream1', 'stream1'])
        assert args.request == '/path/to/request.cfg'
        assert args.streams == ['stream1', 'stream1']
