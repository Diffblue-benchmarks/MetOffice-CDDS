# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the mip_path_builder method in cdds.deprecated.transfer.drs module.
"""
import pytest
import os

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal configuration file without MIP section."""
    config_file = tmp_path / "test_no_mip.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id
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


@pytest.fixture
def config_with_mip(tmp_path):
    """Create a configuration file with complete MIP section."""
    config_file = tmp_path / "test_with_mip.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id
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

[mip]
top_dir = /data/mip_tables
sub_dir = CMIP6|Tables
table_file = CMIP6_%s.json
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_incomplete_mip(tmp_path):
    """Create a configuration file with incomplete MIP section (missing keys)."""
    config_file = tmp_path / "test_incomplete_mip.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id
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

[mip]
top_dir = /data/mip_tables
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_complex_mip(tmp_path):
    """Create a configuration file with complex MIP paths."""
    config_file = tmp_path / "test_complex_mip.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id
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

[mip]
top_dir = /usr/local/share/mip
sub_dir = cmip6|data|tables|v6.2
table_file = Table_%s.xml
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestMipPathBuilder:
    """Tests for mip_path_builder method."""

    def test_mip_path_builder_returns_callable(self, minimal_config_file):
        """Test that mip_path_builder returns a callable."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        assert callable(builder)

    def test_mip_path_builder_returns_none_when_no_mip_section(self, minimal_config_file):
        """Test that builder returns None when no MIP section exists."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        # Call the builder with any table name
        result = builder("Amon")
        assert result is None

    def test_mip_path_builder_returns_none_for_any_table_when_no_mip(self, minimal_config_file):
        """Test that builder returns None for various table names when no MIP section."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        # Test with multiple different table names
        assert builder("Amon") is None
        assert builder("Omon") is None
        assert builder("day") is None
        assert builder("") is None

    def test_mip_path_builder_builds_correct_path_with_complete_config(self, config_with_mip):
        """Test that builder constructs correct path when MIP config is complete."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        result = builder("Amon")
        expected = os.path.join("/data/mip_tables", "CMIP6", "Tables", "CMIP6_Amon.json")
        assert result == expected

    def test_mip_path_builder_uses_table_name_in_file_template(self, config_with_mip):
        """Test that builder correctly substitutes table name in file template."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        # Test with different table names
        result1 = builder("Amon")
        assert "CMIP6_Amon.json" in result1

        result2 = builder("Omon")
        assert "CMIP6_Omon.json" in result2

        result3 = builder("day")
        assert "CMIP6_day.json" in result3

    def test_mip_path_builder_handles_multiple_subdirs(self, config_with_mip):
        """Test that builder correctly joins multiple subdirectories."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        result = builder("test_table")
        # Should include both CMIP6 and Tables in path
        assert "CMIP6" in result
        assert "Tables" in result
        assert result.startswith("/data/mip_tables")

    def test_mip_path_builder_returns_none_when_incomplete_config(self, config_with_incomplete_mip):
        """Test that builder returns None when MIP section is incomplete."""
        cfg = config.Config(config_with_incomplete_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        # Should return None because sub_dir and table_file are missing
        result = builder("Amon")
        assert result is None

    def test_mip_path_builder_with_complex_subdirs(self, config_with_complex_mip):
        """Test builder with complex multi-level subdirectory structure."""
        cfg = config.Config(config_with_complex_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        result = builder("Amon")
        expected = os.path.join(
            "/usr/local/share/mip", "cmip6", "data", "tables", "v6.2", "Table_Amon.xml"
        )
        assert result == expected

    def test_mip_path_builder_creates_independent_callable(self, config_with_mip):
        """Test that each call to mip_path_builder creates independent callable."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder1 = drs_obj.mip_path_builder()
        builder2 = drs_obj.mip_path_builder()

        # Both should work independently
        result1 = builder1("Amon")
        result2 = builder2("Omon")

        assert result1 == os.path.join("/data/mip_tables", "CMIP6", "Tables", "CMIP6_Amon.json")
        assert result2 == os.path.join("/data/mip_tables", "CMIP6", "Tables", "CMIP6_Omon.json")

    def test_mip_path_builder_callable_can_be_called_multiple_times(self, config_with_mip):
        """Test that the returned callable can be called multiple times."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        # Call multiple times with same and different arguments
        result1 = builder("Amon")
        result2 = builder("Amon")  # Same again
        result3 = builder("Omon")

        assert result1 == result2
        assert result1 != result3
        assert all(r is not None for r in [result1, result2, result3])

    def test_mip_path_builder_handles_empty_table_name(self, config_with_mip):
        """Test builder behavior with empty table name."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        result = builder("")
        expected = os.path.join("/data/mip_tables", "CMIP6", "Tables", "CMIP6_.json")
        assert result == expected

    def test_mip_path_builder_preserves_table_name_case(self, config_with_mip):
        """Test that builder preserves the case of table name."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        result_lower = builder("amon")
        result_upper = builder("AMON")
        result_mixed = builder("AmOn")

        assert "amon" in result_lower
        assert "AMON" in result_upper
        assert "AmOn" in result_mixed

    def test_mip_path_builder_with_special_characters_in_table_name(self, config_with_mip):
        """Test builder with special characters in table name."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        # Test with various special characters
        result1 = builder("table-name")
        assert "CMIP6_table-name.json" in result1

        result2 = builder("table_name")
        assert "CMIP6_table_name.json" in result2

    def test_mip_path_builder_multiple_instances_use_own_config(self, config_with_mip, minimal_config_file):
        """Test that different DRS instances use their own MIP configuration."""
        cfg_with_mip = config.Config(config_with_mip)
        cfg_without_mip = config.Config(minimal_config_file)

        drs_with_mip = drs.DataRefSyntax(cfg_with_mip, "TestProject")
        drs_without_mip = drs.DataRefSyntax(cfg_without_mip, "TestProject")

        builder_with = drs_with_mip.mip_path_builder()
        builder_without = drs_without_mip.mip_path_builder()

        # One should return a path, the other None
        assert builder_with("Amon") is not None
        assert builder_without("Amon") is None

    def test_mip_path_builder_path_uses_os_path_join(self, config_with_mip):
        """Test that builder uses os.path.join for proper path construction."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        result = builder("Amon")

        # The result should use the OS-appropriate path separator
        assert os.sep in result
        # Should be a valid path format for the OS
        assert os.path.normpath(result) == result or result.replace('/', os.sep) == os.path.normpath(result)

    def test_mip_path_builder_with_single_subdir(self, tmp_path):
        """Test builder with single subdirectory (no pipe separator)."""
        config_file = tmp_path / "test_single_subdir.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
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

[mip]
top_dir = /data/mip
sub_dir = Tables
table_file = %s.json
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        result = builder("Amon")
        expected = os.path.join("/data/mip", "Tables", "Amon.json")
        assert result == expected

    def test_mip_path_builder_with_absolute_path(self, config_with_mip):
        """Test that builder creates absolute paths when top_dir is absolute."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        result = builder("Amon")

        # Should start with absolute path
        assert os.path.isabs(result)

    def test_mip_path_builder_no_mip_callable_consistent(self, minimal_config_file):
        """Test that no_mip callable consistently returns None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        builder = drs_obj.mip_path_builder()

        # Call many times to ensure consistency
        results = [builder(f"table_{i}") for i in range(10)]
        assert all(r is None for r in results)
