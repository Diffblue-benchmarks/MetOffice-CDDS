# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.common module.
"""
import os
import pytest
import tempfile

from cdds.convert.common import validate_archive_data_version, expand_path
from cdds.convert.exceptions import ArgumentError


class TestValidateArchiveDataVersion:
    """Tests for validate_archive_data_version function."""

    def test_validate_archive_data_version_valid_format(self):
        """Test validate_archive_data_version with valid date format v%Y%m%d."""
        valid_version = "v20240115"
        result = validate_archive_data_version(valid_version)
        assert result == valid_version

    def test_validate_archive_data_version_valid_format_different_dates(self):
        """Test validate_archive_data_version with various valid dates."""
        valid_versions = [
            "v20190101",  # Jan 1, 2019
            "v20201231",  # Dec 31, 2020
            "v20250630",  # Jun 30, 2025
            "v19990515",  # May 15, 1999
            "v20000229",  # Feb 29, 2000 (leap year)
        ]
        for version in valid_versions:
            result = validate_archive_data_version(version)
            assert result == version

    def test_validate_archive_data_version_invalid_format_missing_v(self):
        """Test validate_archive_data_version raises error when 'v' prefix is missing."""
        invalid_version = "20240115"
        with pytest.raises(ArgumentError) as excinfo:
            validate_archive_data_version(invalid_version)
        assert 'Archive data version must have format "v%Y%m%d"' in str(excinfo.value)

    def test_validate_archive_data_version_invalid_format_wrong_separator(self):
        """Test validate_archive_data_version raises error with wrong date separator."""
        invalid_version = "v2024-01-15"
        with pytest.raises(ArgumentError) as excinfo:
            validate_archive_data_version(invalid_version)
        assert 'Archive data version must have format "v%Y%m%d"' in str(excinfo.value)

    def test_validate_archive_data_version_invalid_format_incomplete_date(self):
        """Test validate_archive_data_version raises error with incomplete date."""
        invalid_versions = [
            "v202401",    # Missing day
            "v2024",      # Only year
            "v20240",     # Incomplete day
        ]
        for invalid_version in invalid_versions:
            with pytest.raises(ArgumentError) as excinfo:
                validate_archive_data_version(invalid_version)
            assert 'Archive data version must have format "v%Y%m%d"' in str(excinfo.value)

    def test_validate_archive_data_version_invalid_date_values(self):
        """Test validate_archive_data_version raises error with invalid date values."""
        invalid_versions = [
            "v20241301",  # Invalid month (13)
            "v20240132",  # Invalid day (32)
            "v20240230",  # Feb 30 doesn't exist
            "v20240000",  # Invalid day (00)
            "v20241300",  # Invalid month (13) and day (00)
        ]
        for invalid_version in invalid_versions:
            with pytest.raises(ArgumentError) as excinfo:
                validate_archive_data_version(invalid_version)
            assert 'Archive data version must have format "v%Y%m%d"' in str(excinfo.value)

    def test_validate_archive_data_version_empty_string(self):
        """Test validate_archive_data_version raises error with empty string."""
        with pytest.raises(ArgumentError) as excinfo:
            validate_archive_data_version("")
        assert 'Archive data version must have format "v%Y%m%d"' in str(excinfo.value)

    def test_validate_archive_data_version_extra_characters(self):
        """Test validate_archive_data_version raises error with extra characters."""
        invalid_versions = [
            "v20240115extra",
            "prefixv20240115",
            "v20240115 ",
            " v20240115",
        ]
        for invalid_version in invalid_versions:
            with pytest.raises(ArgumentError) as excinfo:
                validate_archive_data_version(invalid_version)
            assert 'Archive data version must have format "v%Y%m%d"' in str(excinfo.value)

    def test_validate_archive_data_version_non_numeric(self):
        """Test validate_archive_data_version raises error with non-numeric characters."""
        invalid_version = "vABCD1234"
        with pytest.raises(ArgumentError) as excinfo:
            validate_archive_data_version(invalid_version)
        assert 'Archive data version must have format "v%Y%m%d"' in str(excinfo.value)


class TestExpandPath:
    """Tests for expand_path function."""

    def test_expand_path_absolute_path_no_expansion(self):
        """Test expand_path with absolute path that needs no expansion."""
        abs_path = "/home/user/data/file.txt"
        result = expand_path(abs_path)
        assert result == abs_path

    def test_expand_path_relative_path_to_absolute(self):
        """Test expand_path converts relative path to absolute."""
        relative_path = "data/file.txt"
        result = expand_path(relative_path)
        # Result should be absolute
        assert os.path.isabs(result)
        # Should contain the relative path components
        assert result.endswith("data/file.txt")

    def test_expand_path_tilde_expansion(self):
        """Test expand_path expands tilde to home directory."""
        tilde_path = "~/documents/file.txt"
        result = expand_path(tilde_path)
        # Result should not contain tilde
        assert "~" not in result
        # Result should be absolute
        assert os.path.isabs(result)
        # Should expand to actual home directory
        expected = os.path.abspath(os.path.expanduser(tilde_path))
        assert result == expected

    def test_expand_path_environment_variable_expansion(self):
        """Test expand_path expands environment variables."""
        # Set a test environment variable
        test_var_name = "CDDS_TEST_PATH_VAR"
        test_var_value = "/tmp/test_dir"
        os.environ[test_var_name] = test_var_value

        try:
            env_path = f"${test_var_name}/subdir/file.txt"
            result = expand_path(env_path)
            # Result should not contain dollar sign
            assert "$" not in result
            # Result should contain the expanded variable
            assert test_var_value in result
            assert result == os.path.abspath(f"{test_var_value}/subdir/file.txt")
        finally:
            # Clean up
            del os.environ[test_var_name]

    def test_expand_path_both_tilde_and_env_var(self):
        """Test expand_path handles both tilde and environment variables."""
        # Set a test environment variable
        test_var_name = "CDDS_TEST_VAR"
        test_var_value = "mydir"
        os.environ[test_var_name] = test_var_value

        try:
            combined_path = f"~/${test_var_name}/file.txt"
            result = expand_path(combined_path)
            # Result should not contain tilde or dollar sign
            assert "~" not in result
            assert "$" not in result
            # Result should be absolute
            assert os.path.isabs(result)
        finally:
            # Clean up
            del os.environ[test_var_name]

    def test_expand_path_current_directory(self):
        """Test expand_path with current directory reference."""
        current_dir_path = "./file.txt"
        result = expand_path(current_dir_path)
        # Result should be absolute
        assert os.path.isabs(result)
        # Should resolve to current working directory
        expected = os.path.abspath(current_dir_path)
        assert result == expected

    def test_expand_path_parent_directory(self):
        """Test expand_path with parent directory reference."""
        parent_dir_path = "../file.txt"
        result = expand_path(parent_dir_path)
        # Result should be absolute
        assert os.path.isabs(result)
        # Should resolve parent directory
        expected = os.path.abspath(parent_dir_path)
        assert result == expected

    def test_expand_path_multiple_parent_directories(self):
        """Test expand_path with multiple parent directory references."""
        multi_parent_path = "../../data/file.txt"
        result = expand_path(multi_parent_path)
        # Result should be absolute
        assert os.path.isabs(result)
        # Should resolve correctly
        expected = os.path.abspath(multi_parent_path)
        assert result == expected

    def test_expand_path_env_var_not_set(self):
        """Test expand_path with undefined environment variable."""
        # Use an environment variable that doesn't exist
        undefined_var_path = "$CDDS_UNDEFINED_VARIABLE_XYZ/file.txt"
        result = expand_path(undefined_var_path)
        # Result should still be absolute
        assert os.path.isabs(result)
        # The variable name should remain in path (not expanded)
        # This is the behavior of os.path.expandvars for undefined vars

    def test_expand_path_empty_string(self):
        """Test expand_path with empty string."""
        result = expand_path("")
        # Should return current working directory as absolute path
        assert result == os.getcwd()

    def test_expand_path_dot_only(self):
        """Test expand_path with just a dot (current directory)."""
        result = expand_path(".")
        # Should return current working directory
        assert result == os.getcwd()

    def test_expand_path_dotdot_only(self):
        """Test expand_path with just .. (parent directory)."""
        result = expand_path("..")
        # Should return parent of current working directory
        expected = os.path.abspath("..")
        assert result == expected

    def test_expand_path_complex_path(self):
        """Test expand_path with a complex path combining multiple features."""
        test_var_name = "CDDS_COMPLEX_TEST"
        test_var_value = "testdir"
        os.environ[test_var_name] = test_var_value

        try:
            # Path with relative, env var, and multiple subdirectories
            complex_path = f"./${{CDDS_COMPLEX_TEST}}/../final/file.txt"
            result = expand_path(complex_path)
            # Result should be absolute and properly resolved
            assert os.path.isabs(result)
            assert "$" not in result
        finally:
            # Clean up
            del os.environ[test_var_name]

    def test_expand_path_already_absolute_with_tilde_in_name(self):
        """Test expand_path when tilde is not at the beginning."""
        # Tilde not at start should not be expanded
        path_with_tilde = "/home/user/some~file.txt"
        result = expand_path(path_with_tilde)
        # Tilde should remain (only leading tilde is expanded)
        assert result == path_with_tilde

    def test_expand_path_path_with_spaces(self):
        """Test expand_path handles paths with spaces correctly."""
        path_with_spaces = "./my documents/my file.txt"
        result = expand_path(path_with_spaces)
        # Should be absolute
        assert os.path.isabs(result)
        # Should contain the spaces
        assert " " in result
        expected = os.path.abspath(path_with_spaces)
        assert result == expected
