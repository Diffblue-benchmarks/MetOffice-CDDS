# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.configure_template_variables.request_path property.
"""
import os
import pytest
from unittest.mock import Mock

from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.convert.arguments import ConvertArguments
from cdds.common.request.request import Request


class TestRequestPath:
    """Tests for ConfigureTemplateVariables.request_path property."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        return Mock(spec=Request)

    @pytest.fixture
    def stream_config(self):
        """Provide a basic stream configuration."""
        return {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z'
            }
        }

    def test_request_path_returns_absolute_path_when_given_absolute(self, mock_request, stream_config):
        """Test that request_path returns the absolute path unchanged when given an absolute path."""
        absolute_path = '/absolute/path/to/request.cfg'
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = absolute_path

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.request_path

        assert result == absolute_path
        assert os.path.isabs(result)

    def test_request_path_converts_relative_to_absolute(self, mock_request, stream_config):
        """Test that request_path converts relative paths to absolute paths."""
        relative_path = 'relative/path/to/request.cfg'
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = relative_path

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.request_path

        # Should be an absolute path
        assert os.path.isabs(result)
        # Should end with the relative path
        assert result.endswith(relative_path)

    def test_request_path_with_dot_relative_path(self, mock_request, stream_config):
        """Test request_path with a dot-prefixed relative path."""
        relative_path = './request.cfg'
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = relative_path

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.request_path

        assert os.path.isabs(result)
        assert result.endswith('request.cfg')

    def test_request_path_with_double_dot_relative_path(self, mock_request, stream_config):
        """Test request_path with a parent directory relative path."""
        relative_path = '../request.cfg'
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = relative_path

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.request_path

        assert os.path.isabs(result)
        # The result should be absolute, even though the input had ..
        assert not result.startswith('..')

    def test_request_path_returns_string(self, mock_request, stream_config):
        """Test that request_path returns a string."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = '/path/to/request.cfg'

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.request_path

        assert isinstance(result, str)

    def test_request_path_is_property(self, mock_request, stream_config):
        """Test that request_path is accessed as a property (no parentheses)."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = '/path/to/request.cfg'

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        # Should be accessed without parentheses
        result = instance.request_path

        assert isinstance(result, str)

    def test_request_path_with_filename_only(self, mock_request, stream_config):
        """Test request_path with just a filename (no directory)."""
        filename = 'request.cfg'
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = filename

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.request_path

        assert os.path.isabs(result)
        assert result.endswith(filename)

    def test_request_path_multiple_calls_return_same_value(self, mock_request, stream_config):
        """Test that multiple calls to request_path return the same value."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = 'relative/request.cfg'

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result1 = instance.request_path
        result2 = instance.request_path
        result3 = instance.request_path

        assert result1 == result2 == result3

    def test_request_path_with_spaces_in_path(self, mock_request, stream_config):
        """Test request_path with spaces in the path."""
        path_with_spaces = '/path with spaces/to/request.cfg'
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = path_with_spaces

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.request_path

        assert result == path_with_spaces
        assert os.path.isabs(result)

    def test_request_path_with_relative_path_with_spaces(self, mock_request, stream_config):
        """Test request_path with spaces in a relative path."""
        path_with_spaces = 'path with spaces/request.cfg'
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = path_with_spaces

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.request_path

        assert os.path.isabs(result)
        assert 'path with spaces' in result

    def test_request_path_with_windows_absolute_path(self, mock_request, stream_config):
        """Test request_path with a Windows-style absolute path."""
        # This test may behave differently on Windows vs Unix
        windows_path = 'C:\\path\\to\\request.cfg'
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = windows_path

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.request_path

        # On Unix, this would be treated as relative and converted
        # On Windows, it would be absolute
        # Either way, result should be a string
        assert isinstance(result, str)

    def test_request_path_preserves_trailing_extension(self, mock_request, stream_config):
        """Test that request_path preserves the file extension."""
        paths = [
            '/path/to/request.cfg',
            'relative/request.cfg',
            './request.cfg',
            'request.cfg'
        ]

        for path in paths:
            mock_args = Mock(spec=ConvertArguments)
            mock_args.request_path = path

            instance = ConfigureTemplateVariables(
                _arguments=mock_args,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.request_path

            assert result.endswith('.cfg'), f"Path {path} should end with .cfg, got {result}"

    def test_request_path_with_symlink_like_path(self, mock_request, stream_config):
        """Test request_path with a path that might contain symbolic link references."""
        # This tests path normalization behavior
        complex_path = 'some/path/../other/./request.cfg'
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = complex_path

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.request_path

        assert os.path.isabs(result)
        # os.path.abspath normalizes the path
        assert '..' not in result or not result.startswith('..')

    def test_request_path_with_empty_string_relative_path(self, mock_request, stream_config):
        """Test request_path with an empty string (edge case)."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = ''

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.request_path

        # Empty string is relative, so should be converted to absolute
        assert os.path.isabs(result)
        assert isinstance(result, str)

    def test_request_path_compares_absolute_correctly(self, mock_request, stream_config):
        """Test that request_path correctly identifies absolute vs relative paths."""
        # Test various paths to ensure correct absolute/relative detection
        test_cases = [
            ('/absolute/path', True),
            ('relative/path', False),
            ('./relative', False),
            ('../relative', False),
            ('file.cfg', False),
        ]

        for path, is_absolute in test_cases:
            mock_args = Mock(spec=ConvertArguments)
            mock_args.request_path = path

            instance = ConfigureTemplateVariables(
                _arguments=mock_args,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.request_path

            # Result should always be absolute
            assert os.path.isabs(result), f"Result for {path} should be absolute"

            # If input was absolute, result should match input
            if is_absolute:
                assert result == path, f"Absolute path {path} should be unchanged"

    def test_request_path_does_not_modify_arguments(self, mock_request, stream_config):
        """Test that accessing request_path doesn't modify the original arguments."""
        original_path = 'relative/request.cfg'
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = original_path

        instance = ConfigureTemplateVariables(
            _arguments=mock_args,
            _request=mock_request,
            stream_config=stream_config
        )

        _ = instance.request_path

        # Original argument should remain unchanged
        assert mock_args.request_path == original_path
