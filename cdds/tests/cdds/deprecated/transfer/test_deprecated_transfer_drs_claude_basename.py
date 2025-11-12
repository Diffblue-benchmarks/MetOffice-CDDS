# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the basename method in cdds.deprecated.transfer.drs module.
"""
import pytest

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal configuration file for testing."""
    config_file = tmp_path / "test_minimal.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestBasename:
    """Tests for basename method."""

    def test_basename_with_local_unix_path(self, minimal_config_file):
        """Test basename with Unix-style local path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "/path/to/file.nc"
        result = drs_obj.basename(path)

        assert result == "file.nc"

    def test_basename_with_local_path_no_directory(self, minimal_config_file):
        """Test basename with just a filename (no directory)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "file.nc"
        result = drs_obj.basename(path)

        assert result == "file.nc"

    def test_basename_with_moose_path(self, minimal_config_file):
        """Test basename with MOOSE path (moose: prefix)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/project/variable/file.nc"
        result = drs_obj.basename(path)

        assert result == "file.nc"

    def test_basename_with_moo_path(self, minimal_config_file):
        """Test basename with MOO path (moo: prefix)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moo:/crum/project/variable/file.nc"
        result = drs_obj.basename(path)

        assert result == "file.nc"

    def test_basename_with_moose_path_single_directory(self, minimal_config_file):
        """Test basename with MOOSE path with single directory."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/directory/file.nc"
        result = drs_obj.basename(path)

        assert result == "file.nc"

    def test_basename_with_moose_path_no_file(self, minimal_config_file):
        """Test basename with MOOSE path ending in directory."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/crum/project/variable/"
        result = drs_obj.basename(path)

        # Last element after split on "/" is empty string
        assert result == ""

    def test_basename_with_moose_path_no_slashes(self, minimal_config_file):
        """Test basename with MOOSE path without slashes."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:file.nc"
        result = drs_obj.basename(path)

        # Split on "/" gives ['moose:file.nc'], last element is full string
        assert result == "moose:file.nc"

    def test_basename_with_moo_path_no_slashes(self, minimal_config_file):
        """Test basename with MOO path without slashes."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moo:file.nc"
        result = drs_obj.basename(path)

        assert result == "moo:file.nc"

    def test_basename_with_local_path_multiple_extensions(self, minimal_config_file):
        """Test basename with local path and multiple extensions."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "/path/to/file.tar.gz"
        result = drs_obj.basename(path)

        assert result == "file.tar.gz"

    def test_basename_with_moose_path_multiple_extensions(self, minimal_config_file):
        """Test basename with MOOSE path and multiple extensions."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/path/to/file.tar.gz"
        result = drs_obj.basename(path)

        assert result == "file.tar.gz"

    def test_basename_with_local_path_no_extension(self, minimal_config_file):
        """Test basename with local path and no extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "/path/to/filename"
        result = drs_obj.basename(path)

        assert result == "filename"

    def test_basename_with_moose_path_no_extension(self, minimal_config_file):
        """Test basename with MOOSE path and no extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/path/to/filename"
        result = drs_obj.basename(path)

        assert result == "filename"

    def test_basename_with_local_path_trailing_slash(self, minimal_config_file):
        """Test basename with local path ending in slash."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "/path/to/directory/"
        result = drs_obj.basename(path)

        # os.path.basename returns empty string for trailing slash
        assert result == ""

    def test_basename_with_local_root_path(self, minimal_config_file):
        """Test basename with root path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "/"
        result = drs_obj.basename(path)

        assert result == ""

    def test_basename_with_local_path_special_characters(self, minimal_config_file):
        """Test basename with special characters in filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "/path/to/file-with-dashes_and_underscores.nc"
        result = drs_obj.basename(path)

        assert result == "file-with-dashes_and_underscores.nc"

    def test_basename_with_moose_path_special_characters(self, minimal_config_file):
        """Test basename with special characters in MOOSE path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/path/to/file-with-dashes_and_underscores.nc"
        result = drs_obj.basename(path)

        assert result == "file-with-dashes_and_underscores.nc"

    def test_basename_with_local_path_spaces(self, minimal_config_file):
        """Test basename with spaces in filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "/path/to/file with spaces.nc"
        result = drs_obj.basename(path)

        assert result == "file with spaces.nc"

    def test_basename_with_moose_path_deep_nesting(self, minimal_config_file):
        """Test basename with deeply nested MOOSE path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/a/b/c/d/e/f/g/h/i/j/file.nc"
        result = drs_obj.basename(path)

        assert result == "file.nc"

    def test_basename_with_local_path_deep_nesting(self, minimal_config_file):
        """Test basename with deeply nested local path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "/a/b/c/d/e/f/g/h/i/j/file.nc"
        result = drs_obj.basename(path)

        assert result == "file.nc"

    def test_basename_returns_string(self, minimal_config_file):
        """Test that basename returns a string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj.basename("/path/to/file.nc")

        assert isinstance(result, str)

    def test_basename_with_moose_uppercase(self, minimal_config_file):
        """Test that MOOSE prefix is case-sensitive."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Uppercase MOOSE should not match the pattern
        path = "MOOSE:/path/to/file.nc"
        result = drs_obj.basename(path)

        # Should use os.path.basename instead
        assert result == "file.nc"

    def test_basename_with_moo_uppercase(self, minimal_config_file):
        """Test that MOO prefix is case-sensitive."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Uppercase MOO should not match the pattern
        path = "MOO:/path/to/file.nc"
        result = drs_obj.basename(path)

        # Should use os.path.basename instead
        assert result == "file.nc"

    def test_basename_with_moose_in_middle_of_path(self, minimal_config_file):
        """Test with 'moose' appearing in middle of path (not prefix)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # 'moose' is not at the start, so should use os.path.basename
        path = "/path/moose/to/file.nc"
        result = drs_obj.basename(path)

        assert result == "file.nc"

    def test_basename_with_moose_in_filename(self, minimal_config_file):
        """Test with 'moose' in the filename itself."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "/path/to/moose_file.nc"
        result = drs_obj.basename(path)

        assert result == "moose_file.nc"

    def test_basename_with_local_relative_path(self, minimal_config_file):
        """Test basename with relative local path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "relative/path/to/file.nc"
        result = drs_obj.basename(path)

        assert result == "file.nc"

    def test_basename_with_local_current_directory(self, minimal_config_file):
        """Test basename with current directory notation."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "./file.nc"
        result = drs_obj.basename(path)

        assert result == "file.nc"

    def test_basename_with_local_parent_directory(self, minimal_config_file):
        """Test basename with parent directory notation."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "../file.nc"
        result = drs_obj.basename(path)

        assert result == "file.nc"

    def test_basename_with_moose_path_numbers(self, minimal_config_file):
        """Test basename with numbers in MOOSE path and filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/project/201501/tas_201501-201512.nc"
        result = drs_obj.basename(path)

        assert result == "tas_201501-201512.nc"

    def test_basename_with_empty_string(self, minimal_config_file):
        """Test basename with empty string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = ""
        result = drs_obj.basename(path)

        # os.path.basename("") returns ""
        assert result == ""

    def test_basename_with_dot_file(self, minimal_config_file):
        """Test basename with hidden file (dot file)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "/path/to/.hidden"
        result = drs_obj.basename(path)

        assert result == ".hidden"

    def test_basename_with_moose_dot_file(self, minimal_config_file):
        """Test basename with hidden file in MOOSE path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/path/to/.hidden"
        result = drs_obj.basename(path)

        assert result == ".hidden"

    def test_basename_with_moose_only_prefix(self, minimal_config_file):
        """Test basename with just 'moose:' prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:"
        result = drs_obj.basename(path)

        # Split on "/" gives ['moose:'], last element is 'moose:'
        assert result == "moose:"

    def test_basename_with_moo_only_prefix(self, minimal_config_file):
        """Test basename with just 'moo:' prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moo:"
        result = drs_obj.basename(path)

        # Split on "/" gives ['moo:'], last element is 'moo:'
        assert result == "moo:"

    def test_basename_with_backslashes_local(self, minimal_config_file):
        """Test basename with backslashes (Windows-style path)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # On Unix, os.path.basename handles forward slashes
        # Backslashes are treated as regular characters
        path = "C:\\path\\to\\file.nc"
        result = drs_obj.basename(path)

        # Result depends on OS - on Unix, backslashes aren't separators
        # On Windows, it would be "file.nc"
        # We're testing on Linux, so the whole thing is the basename
        assert isinstance(result, str)

    def test_basename_with_moose_mixed_case_prefix(self, minimal_config_file):
        """Test basename with mixed case moose prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Mixed case should not match (regex is case-sensitive)
        path = "Moose:/path/to/file.nc"
        result = drs_obj.basename(path)

        # Should use os.path.basename
        assert result == "file.nc"

    def test_basename_with_mooses_plural(self, minimal_config_file):
        """Test basename with 'mooses:' (should not match pattern)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Pattern is "moo(se)?" which matches "moo" or "moose", not "mooses"
        path = "mooses:/path/to/file.nc"
        result = drs_obj.basename(path)

        # Should use os.path.basename
        assert result == "file.nc"

    def test_basename_with_moos_typo(self, minimal_config_file):
        """Test basename with 'moos:' (missing 'e', should not match pattern)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Pattern is "moo(se)?" which matches "moo" or "moose", not "moos"
        path = "moos:/path/to/file.nc"
        result = drs_obj.basename(path)

        # Should use os.path.basename
        assert result == "file.nc"

    def test_basename_consistent_for_same_input(self, minimal_config_file):
        """Test that basename returns consistent results for same input."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        path = "moose:/path/to/file.nc"
        result1 = drs_obj.basename(path)
        result2 = drs_obj.basename(path)

        assert result1 == result2
