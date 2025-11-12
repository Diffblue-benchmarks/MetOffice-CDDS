# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax._mandatory_section method in cdds.deprecated.transfer.drs module.
"""
import pytest

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal valid configuration file for testing."""
    config_file = tmp_path / "test_minimal.cfg"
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
def config_with_multiple_sections(tmp_path):
    """Create a configuration file with multiple sections."""
    config_file = tmp_path / "test_multiple.cfg"
    config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[AnotherProject]
valid = project|variable|experiment
name = variable|experiment
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = AnotherProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test

[options]
check_vocab = True

[handlers]
handler_lib = config_mohc
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def cmip6_config_file(tmp_path):
    """Create a CMIP6-style configuration file."""
    config_file = tmp_path / "test_cmip6.cfg"
    config_content = """[CMIP6]
valid = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label
atomic = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label
name = variable|table_id|source_id|experiment_id|variant_label|grid
dataset_id = project|institute|source_id|experiment_id|table_id|variant_label
mass = project|institute|source_id|experiment_id|variant_label|table_id|grid
pattern = variable|table_id
local = activity_id|source_id|experiment_id|variant_label
sublocal = table_id

activity_id = CMIP
institute = MOHC
project = CMIP6

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestMandatorySection:
    """Tests for DataRefSyntax._mandatory_section method."""

    def test_mandatory_section_returns_dict(self, minimal_config_file):
        """Test that _mandatory_section returns a dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_section("mass")

        assert isinstance(result, dict)

    def test_mandatory_section_returns_section_contents(self, minimal_config_file):
        """Test that _mandatory_section returns the contents of the specified section."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_section("mass")

        # mass section has top_dir = moose:/test
        assert "top_dir" in result
        assert result["top_dir"] == "moose:/test"

    def test_mandatory_section_for_project_section(self, minimal_config_file):
        """Test _mandatory_section for project section."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_section("TestProject")

        # Should return the TestProject section
        assert isinstance(result, dict)
        assert "valid" in result
        assert "name" in result
        assert "project" in result
        assert result["project"] == "TestProject"

    def test_mandatory_section_for_local_section(self, minimal_config_file):
        """Test _mandatory_section for local section."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_section("local")

        # local section has top_dir = /tmp/test
        assert "top_dir" in result
        assert result["top_dir"] == "/tmp/test"

    def test_mandatory_section_missing_section_raises_exception(self, minimal_config_file):
        """Test that _mandatory_section raises DrsException when section doesn't exist."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._mandatory_section("nonexistent_section")

        assert "No configuration found for mandatory section nonexistent_section" in str(exc_info.value)

    def test_mandatory_section_missing_project_raises_exception(self, minimal_config_file):
        """Test that _mandatory_section raises exception for missing project section."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._mandatory_section("NonExistentProject")

        assert "No configuration found for mandatory section NonExistentProject" in str(exc_info.value)

    def test_mandatory_section_called_during_init(self, minimal_config_file):
        """Test that _mandatory_section is called during __init__ for project section."""
        cfg = config.Config(minimal_config_file)

        # This should succeed because TestProject section exists
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _project_config should be populated by _mandatory_section
        assert drs_obj._project_config is not None
        assert isinstance(drs_obj._project_config, dict)

    def test_mandatory_section_init_fails_for_missing_project(self, minimal_config_file):
        """Test that __init__ fails when project section is missing."""
        cfg = config.Config(minimal_config_file)

        with pytest.raises(drs.DrsException) as exc_info:
            drs.DataRefSyntax(cfg, "NonExistentProject")

        assert "No configuration found for mandatory section NonExistentProject" in str(exc_info.value)

    def test_mandatory_section_with_multiple_keys(self, cmip6_config_file):
        """Test _mandatory_section with section containing many keys."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        result = drs_obj._mandatory_section("CMIP6")

        # Should have many keys
        assert len(result) > 5
        assert "valid" in result
        assert "name" in result
        assert "dataset_id" in result
        assert "mass" in result
        assert "pattern" in result
        assert "local" in result
        assert "atomic" in result
        assert "sublocal" in result

    def test_mandatory_section_preserves_values(self, cmip6_config_file):
        """Test that _mandatory_section preserves all key-value pairs from config."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        result = drs_obj._mandatory_section("CMIP6")

        # Check specific values are preserved
        assert result["project"] == "CMIP6"
        assert result["institute"] == "MOHC"
        assert result["activity_id"] == "CMIP"
        assert "activity_id|experiment_id" in result["valid"]

    def test_mandatory_section_multiple_sections_independent(self, config_with_multiple_sections):
        """Test that _mandatory_section can retrieve different sections independently."""
        cfg = config.Config(config_with_multiple_sections)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        test_project = drs_obj._mandatory_section("TestProject")
        another_project = drs_obj._mandatory_section("AnotherProject")

        # Should be different dicts
        assert test_project != another_project
        assert test_project["project"] == "TestProject"
        assert another_project["project"] == "AnotherProject"

    def test_mandatory_section_returns_new_dict_each_call(self, minimal_config_file):
        """Test that _mandatory_section returns a new dict object on each call."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._mandatory_section("mass")
        result2 = drs_obj._mandatory_section("mass")

        # Dicts should be equal but not the same object
        assert result1 == result2
        assert result1 is not result2

    def test_mandatory_section_dict_is_mutable(self, minimal_config_file):
        """Test that modifying returned dict doesn't affect subsequent calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._mandatory_section("mass")
        original_value = result1["top_dir"]

        # Modify the result
        result1["top_dir"] = "modified_value"

        # Get the section again
        result2 = drs_obj._mandatory_section("mass")

        # Second call should return the original, unmodified value
        assert result2["top_dir"] == original_value
        assert result2["top_dir"] != "modified_value"

    def test_mandatory_section_consistent_across_calls(self, minimal_config_file):
        """Test that _mandatory_section returns consistent results across multiple calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._mandatory_section("mass")
        result2 = drs_obj._mandatory_section("mass")
        result3 = drs_obj._mandatory_section("mass")

        assert result1 == result2
        assert result2 == result3

    def test_mandatory_section_different_sections_different_results(self, minimal_config_file):
        """Test that different section names return different results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_section = drs_obj._mandatory_section("mass")
        local_section = drs_obj._mandatory_section("local")

        # Should be different
        assert mass_section != local_section
        assert mass_section["top_dir"] != local_section["top_dir"]

    def test_mandatory_section_wraps_config_error(self, minimal_config_file):
        """Test that _mandatory_section wraps ConfigError as DrsException."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # This should raise DrsException, not ConfigError
        with pytest.raises(drs.DrsException):
            drs_obj._mandatory_section("missing_section")

        # Verify it's not raising ConfigError
        with pytest.raises(drs.DrsException):
            drs_obj._mandatory_section("missing_section")

    def test_mandatory_section_error_message_includes_section_name(self, minimal_config_file):
        """Test that error message includes the section name that was not found."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._mandatory_section("my_missing_section")

        error_message = str(exc_info.value)
        assert "my_missing_section" in error_message
        assert "mandatory section" in error_message

    def test_mandatory_section_case_sensitive(self, minimal_config_file):
        """Test that _mandatory_section is case-sensitive for section names."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Section is [TestProject], try with different case
        with pytest.raises(drs.DrsException):
            drs_obj._mandatory_section("testproject")

        with pytest.raises(drs.DrsException):
            drs_obj._mandatory_section("TESTPROJECT")

    def test_mandatory_section_with_empty_section(self, tmp_path):
        """Test _mandatory_section with an empty section."""
        config_file = tmp_path / "test_empty_section.cfg"
        config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test

[empty_section]
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_section("empty_section")

        # Should return an empty dict for empty section
        assert isinstance(result, dict)
        assert len(result) == 0

    def test_mandatory_section_with_special_characters_in_values(self, tmp_path):
        """Test _mandatory_section with special characters in section values."""
        config_file = tmp_path / "test_special.cfg"
        config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test/path-with-dashes/dir_with_underscores

[local]
top_dir = /tmp/test

[special_section]
key1 = value-with-dashes
key2 = value_with_underscores
key3 = value.with.dots
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_section("special_section")

        assert result["key1"] == "value-with-dashes"
        assert result["key2"] == "value_with_underscores"
        assert result["key3"] == "value.with.dots"

    def test_mandatory_section_with_numeric_values(self, tmp_path):
        """Test _mandatory_section with numeric values in section."""
        config_file = tmp_path / "test_numeric.cfg"
        config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test

[numeric_section]
port = 8080
timeout = 30
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_section("numeric_section")

        # Values are stored as strings in ConfigParser
        assert result["port"] == "8080"
        assert result["timeout"] == "30"

    def test_mandatory_section_integration_with_init(self, minimal_config_file):
        """Test _mandatory_section integration with __init__ method."""
        cfg = config.Config(minimal_config_file)

        # During init, _mandatory_section is called with project name
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # The result is stored in _project_config
        project_config = drs_obj._project_config

        # Should be the same as calling _mandatory_section directly
        direct_call = drs_obj._mandatory_section("TestProject")

        assert project_config == direct_call

    def test_mandatory_section_uses_config_section_method(self, minimal_config_file):
        """Test that _mandatory_section uses self._cfg.section() internally."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Get section using _mandatory_section
        mandatory_result = drs_obj._mandatory_section("mass")

        # Get section directly from config
        config_result = cfg.section("mass")

        # Should be the same
        assert mandatory_result == config_result

    def test_mandatory_section_with_pipe_separated_values(self, cmip6_config_file):
        """Test _mandatory_section correctly returns pipe-separated values."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        result = drs_obj._mandatory_section("CMIP6")

        # Check pipe-separated values are preserved
        assert "|" in result["valid"]
        assert "|" in result["mass"]
        assert "|" in result["name"]
