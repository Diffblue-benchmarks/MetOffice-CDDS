"""
Tests for cdds.common.request.rose_suite.suite_info.expand_path function.

This module tests the expand_path function which:
- Expands user home directory (~) if present
- Expands environment variables ($VAR) if present
- Returns the absolute path
"""

import pytest
import os
import tempfile

from cdds.common.request.rose_suite.suite_info import expand_path


class TestExpandPath:
    """Tests for the expand_path function."""

    def test_expand_path_absolute_path(self):
        """Test that absolute paths are returned unchanged."""
        path = '/absolute/path/to/file'
        result = expand_path(path)

        assert result == path
        assert os.path.isabs(result)

    def test_expand_path_relative_path(self):
        """Test that relative paths are converted to absolute paths."""
        path = 'relative/path/to/file'
        result = expand_path(path)

        assert os.path.isabs(result)
        assert result.endswith('relative/path/to/file')
        # Should be based on current working directory
        expected = os.path.abspath(path)
        assert result == expected

    def test_expand_path_current_directory(self):
        """Test expanding current directory path."""
        path = '.'
        result = expand_path(path)

        assert os.path.isabs(result)
        assert result == os.path.abspath('.')

    def test_expand_path_parent_directory(self):
        """Test expanding parent directory path."""
        path = '..'
        result = expand_path(path)

        assert os.path.isabs(result)
        assert result == os.path.abspath('..')

    def test_expand_path_with_tilde_home(self):
        """Test expanding tilde (~) to home directory."""
        path = '~/documents/file.txt'
        result = expand_path(path)

        assert os.path.isabs(result)
        assert not result.startswith('~')
        # Should expand to actual home directory
        expected = os.path.expanduser('~/documents/file.txt')
        expected = os.path.abspath(expected)
        assert result == expected

    def test_expand_path_tilde_alone(self):
        """Test expanding tilde alone (~) to home directory."""
        path = '~'
        result = expand_path(path)

        assert os.path.isabs(result)
        assert not result.startswith('~')
        expected = os.path.expanduser('~')
        assert result == expected

    def test_expand_path_with_environment_variable(self):
        """Test expanding environment variables."""
        # Set a test environment variable
        os.environ['TEST_EXPAND_PATH_VAR'] = '/test/path'

        try:
            path = '$TEST_EXPAND_PATH_VAR/subdir/file.txt'
            result = expand_path(path)

            assert os.path.isabs(result)
            assert '$' not in result
            assert '/test/path/subdir/file.txt' == result
        finally:
            # Clean up
            del os.environ['TEST_EXPAND_PATH_VAR']

    def test_expand_path_with_curly_brace_env_var(self):
        """Test expanding environment variables with curly braces ${VAR}."""
        os.environ['TEST_EXPAND_VAR_2'] = '/another/test/path'

        try:
            path = '${TEST_EXPAND_VAR_2}/file.txt'
            result = expand_path(path)

            assert os.path.isabs(result)
            assert '$' not in result
            assert result == '/another/test/path/file.txt'
        finally:
            del os.environ['TEST_EXPAND_VAR_2']

    def test_expand_path_tilde_and_env_var(self):
        """Test expanding both tilde and environment variable."""
        os.environ['TEST_EXPAND_VAR_3'] = 'documents'

        try:
            path = '~/${TEST_EXPAND_VAR_3}/file.txt'
            result = expand_path(path)

            assert os.path.isabs(result)
            assert '~' not in result
            assert '$' not in result
            # Should expand both ~ and the env var
            home = os.path.expanduser('~')
            expected = os.path.abspath(f'{home}/documents/file.txt')
            assert result == expected
        finally:
            del os.environ['TEST_EXPAND_VAR_3']

    def test_expand_path_multiple_env_vars(self):
        """Test expanding multiple environment variables."""
        os.environ['TEST_DIR1'] = '/dir1'
        os.environ['TEST_DIR2'] = 'dir2'

        try:
            path = '$TEST_DIR1/$TEST_DIR2/file.txt'
            result = expand_path(path)

            assert os.path.isabs(result)
            assert '$' not in result
            assert result == '/dir1/dir2/file.txt'
        finally:
            del os.environ['TEST_DIR1']
            del os.environ['TEST_DIR2']

    def test_expand_path_nonexistent_env_var(self):
        """Test that nonexistent environment variables are left as-is."""
        # Make sure the variable doesn't exist
        var_name = 'NONEXISTENT_TEST_VAR_12345'
        if var_name in os.environ:
            del os.environ[var_name]

        path = f'${var_name}/file.txt'
        result = expand_path(path)

        # The $VAR is left as-is when the variable doesn't exist
        # but the path is still made absolute
        assert os.path.isabs(result)

    def test_expand_path_relative_with_dots(self):
        """Test expanding relative paths with . and .. components."""
        path = './subdir/../other/./file.txt'
        result = expand_path(path)

        assert os.path.isabs(result)
        # The normalization should resolve . and ..
        expected = os.path.abspath(path)
        assert result == expected

    def test_expand_path_empty_string(self):
        """Test expanding empty string."""
        path = ''
        result = expand_path(path)

        # Empty string becomes current directory
        assert os.path.isabs(result)
        assert result == os.path.abspath('')

    def test_expand_path_with_spaces(self):
        """Test expanding paths with spaces."""
        path = 'path with spaces/to file.txt'
        result = expand_path(path)

        assert os.path.isabs(result)
        assert 'path with spaces' in result
        assert 'to file.txt' in result

    def test_expand_path_with_special_characters(self):
        """Test expanding paths with special characters."""
        path = 'path/with-special_chars.123/file.txt'
        result = expand_path(path)

        assert os.path.isabs(result)
        assert 'with-special_chars.123' in result

    def test_expand_path_preserves_trailing_slash(self):
        """Test that trailing slashes are preserved (via abspath behavior)."""
        path = 'path/to/dir/'
        result = expand_path(path)

        assert os.path.isabs(result)
        # abspath behavior may normalize trailing slashes
        expected = os.path.abspath(path)
        assert result == expected

    def test_expand_path_does_not_check_existence(self):
        """Test that expand_path works on non-existent paths."""
        path = '/nonexistent/path/that/does/not/exist/file.txt'
        result = expand_path(path)

        # Should still work even if path doesn't exist
        assert result == path
        assert os.path.isabs(result)

    def test_expand_path_with_real_temp_dir(self):
        """Test expanding a path within a real temporary directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a subdirectory
            subdir = os.path.join(tmpdir, 'subdir')
            os.makedirs(subdir)

            # Change to the temp directory
            original_cwd = os.getcwd()
            try:
                os.chdir(tmpdir)

                # Expand a relative path
                path = 'subdir/file.txt'
                result = expand_path(path)

                assert os.path.isabs(result)
                assert result == os.path.join(tmpdir, 'subdir', 'file.txt')
            finally:
                os.chdir(original_cwd)

    def test_expand_path_returns_string(self):
        """Test that expand_path always returns a string."""
        test_paths = [
            '/absolute/path',
            'relative/path',
            '~',
            '.',
            '..',
        ]

        for path in test_paths:
            result = expand_path(path)
            assert isinstance(result, str)

    def test_expand_path_idempotent(self):
        """Test that expanding an already expanded path is idempotent."""
        path = 'relative/path'
        result1 = expand_path(path)
        result2 = expand_path(result1)

        assert result1 == result2

    def test_expand_path_dollar_not_env_var(self):
        """Test path with $ that's not an environment variable (e.g., in filename)."""
        # When $ is present, expandvars is called but non-matching $ chars remain
        path = '/path/to/file$name.txt'
        result = expand_path(path)

        assert os.path.isabs(result)
        # The $ is kept if it's not a valid env var reference
        assert result == path

    def test_expand_path_no_expansion_needed(self):
        """Test path that needs no expansion (absolute, no ~ or $)."""
        path = '/usr/local/bin/python'
        result = expand_path(path)

        # Should return the same path
        assert result == path
        assert os.path.isabs(result)

    def test_expand_path_with_home_env_var(self):
        """Test expanding $HOME environment variable."""
        path = '$HOME/documents/file.txt'
        result = expand_path(path)

        assert os.path.isabs(result)
        assert '$HOME' not in result
        # Should expand to actual home directory
        home = os.environ.get('HOME', os.path.expanduser('~'))
        expected = os.path.abspath(f'{home}/documents/file.txt')
        assert result == expected
