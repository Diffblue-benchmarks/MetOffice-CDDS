# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax._optional_section method in cdds.deprecated.transfer.drs module.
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
def config_with_options(tmp_path):
    """Create a configuration file with options section."""
    config_file = tmp_path / "test_options.cfg"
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

[options]
check_vocab = True
other_option = value
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_handlers(tmp_path):
    """Create a configuration file with handlers section."""
    config_file = tmp_path / "test_handlers.cfg"
    config_content = """[TestProject]
valid = project|variable|frequency|realm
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

[handlers]
handler_lib = config_mohc
frequency = mip_frequency
realm = mip_realm
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_mip(tmp_path):
    """Create a configuration file with mip section."""
    config_file = tmp_path / "test_mip.cfg"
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

[mip]
top_dir = /path/to/mip/tables
sub_dir = dir1|dir2
table_file = table_%s.json
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestOptionalSection:
    """Tests for DataRefSyntax._optional_section method."""

    def test_optional_section_returns_dict(self, config_with_options):
        """Test that _optional_section returns a dict when section exists."""
        cfg = config.Config(config_with_options)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("options")

        assert isinstance(result, dict)

    def test_optional_section_returns_empty_dict_when_missing(self, minimal_config_file):
        """Test that _optional_section returns empty dict when section doesn't exist."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("nonexistent_section")

        assert result == {}
        assert isinstance(result, dict)

    def test_optional_section_with_options_section(self, config_with_options):
        """Test _optional_section with options section that exists."""
        cfg = config.Config(config_with_options)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("options")

        assert "check_vocab" in result
        assert result["check_vocab"] == "True"
        assert "other_option" in result
        assert result["other_option"] == "value"

    def test_optional_section_with_handlers_section(self, config_with_handlers):
        """Test _optional_section with handlers section."""
        cfg = config.Config(config_with_handlers)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("handlers")

        assert "handler_lib" in result
        assert result["handler_lib"] == "config_mohc"
        assert "frequency" in result
        assert result["frequency"] == "mip_frequency"

    def test_optional_section_with_mip_section(self, config_with_mip):
        """Test _optional_section with mip section."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("mip")

        assert "top_dir" in result
        assert result["top_dir"] == "/path/to/mip/tables"
        assert "sub_dir" in result
        assert result["sub_dir"] == "dir1|dir2"
        assert "table_file" in result

    def test_optional_section_missing_options_returns_empty(self, minimal_config_file):
        """Test that _optional_section returns empty dict for missing options section."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("options")

        assert result == {}

    def test_optional_section_missing_handlers_returns_empty(self, minimal_config_file):
        """Test that _optional_section returns empty dict for missing handlers section."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("handlers")

        assert result == {}

    def test_optional_section_missing_mip_returns_empty(self, minimal_config_file):
        """Test that _optional_section returns empty dict for missing mip section."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("mip")

        assert result == {}

    def test_optional_section_called_during_init_for_options(self, config_with_options):
        """Test that _optional_section is called during __init__ for options."""
        cfg = config.Config(config_with_options)

        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _option should be populated by _optional_section("options")
        assert drs_obj._option is not None
        assert isinstance(drs_obj._option, dict)
        assert "check_vocab" in drs_obj._option

    def test_optional_section_called_during_init_no_options(self, minimal_config_file):
        """Test that _optional_section is called during __init__ even when options missing."""
        cfg = config.Config(minimal_config_file)

        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _option should be empty dict when options section doesn't exist
        assert drs_obj._option == {}

    def test_optional_section_does_not_raise_exception(self, minimal_config_file):
        """Test that _optional_section does not raise exception for missing section."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Should not raise any exception
        result = drs_obj._optional_section("completely_nonexistent")

        assert result == {}

    def test_optional_section_vs_mandatory_section_behavior(self, minimal_config_file):
        """Test that _optional_section differs from _mandatory_section for missing sections."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _optional_section should return empty dict
        optional_result = drs_obj._optional_section("missing_section")
        assert optional_result == {}

        # _mandatory_section should raise exception
        with pytest.raises(drs.DrsException):
            drs_obj._mandatory_section("missing_section")

    def test_optional_section_returns_new_dict_each_call(self, config_with_options):
        """Test that _optional_section returns a new dict object on each call."""
        cfg = config.Config(config_with_options)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._optional_section("options")
        result2 = drs_obj._optional_section("options")

        # Dicts should be equal but not the same object
        assert result1 == result2
        assert result1 is not result2

    def test_optional_section_dict_is_mutable(self, config_with_options):
        """Test that modifying returned dict doesn't affect subsequent calls."""
        cfg = config.Config(config_with_options)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._optional_section("options")
        original_value = result1["check_vocab"]

        # Modify the result
        result1["check_vocab"] = "modified_value"

        # Get the section again
        result2 = drs_obj._optional_section("options")

        # Second call should return the original, unmodified value
        assert result2["check_vocab"] == original_value
        assert result2["check_vocab"] != "modified_value"

    def test_optional_section_empty_dict_is_mutable(self, minimal_config_file):
        """Test that returned empty dict can be modified without affecting subsequent calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._optional_section("missing_section")
        result1["added_key"] = "added_value"

        # Get the section again
        result2 = drs_obj._optional_section("missing_section")

        # Second call should return a fresh empty dict
        assert result2 == {}
        assert "added_key" not in result2

    def test_optional_section_consistent_across_calls(self, config_with_options):
        """Test that _optional_section returns consistent results across multiple calls."""
        cfg = config.Config(config_with_options)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._optional_section("options")
        result2 = drs_obj._optional_section("options")
        result3 = drs_obj._optional_section("options")

        assert result1 == result2
        assert result2 == result3

    def test_optional_section_different_sections_different_results(self, config_with_options):
        """Test that different section names return different results."""
        cfg = config.Config(config_with_options)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        options = drs_obj._optional_section("options")
        mass = drs_obj._optional_section("mass")

        # Should be different
        assert options != mass

    def test_optional_section_case_sensitive(self, config_with_options):
        """Test that _optional_section is case-sensitive for section names."""
        cfg = config.Config(config_with_options)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Section is [options], try with different case
        result_upper = drs_obj._optional_section("OPTIONS")
        result_mixed = drs_obj._optional_section("Options")

        # Should return empty dicts because case doesn't match
        assert result_upper == {}
        assert result_mixed == {}

    def test_optional_section_with_empty_section(self, tmp_path):
        """Test _optional_section with an empty section."""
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

[empty_optional]
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("empty_optional")

        # Should return an empty dict for empty section
        assert result == {}

    def test_optional_section_integration_with_mip_path_builder(self, config_with_mip):
        """Test _optional_section integration with mip_path_builder method."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # mip_path_builder uses _optional_section("mip")
        mip_config = drs_obj._optional_section("mip")

        # Should have mip configuration
        assert mip_config != {}
        assert "top_dir" in mip_config

    def test_optional_section_integration_with_mip_path_builder_no_mip(self, minimal_config_file):
        """Test _optional_section integration when mip section is missing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # mip_path_builder uses _optional_section("mip")
        mip_config = drs_obj._optional_section("mip")

        # Should return empty dict
        assert mip_config == {}

    def test_optional_section_integration_with_define_handlers(self, config_with_handlers):
        """Test _optional_section integration with _define_handlers method."""
        cfg = config.Config(config_with_handlers)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _define_handlers uses _optional_section("handlers")
        handler_cfg = drs_obj._optional_section("handlers")

        # Should have handlers configuration
        assert handler_cfg != {}
        assert "handler_lib" in handler_cfg

    def test_optional_section_integration_with_define_handlers_no_handlers(self, minimal_config_file):
        """Test _optional_section integration when handlers section is missing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _define_handlers uses _optional_section("handlers")
        handler_cfg = drs_obj._optional_section("handlers")

        # Should return empty dict
        assert handler_cfg == {}

    def test_optional_section_uses_config_section_method(self, config_with_options):
        """Test that _optional_section uses self._cfg.section() internally."""
        cfg = config.Config(config_with_options)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Get section using _optional_section
        optional_result = drs_obj._optional_section("options")

        # Get section directly from config
        config_result = cfg.section("options")

        # Should be the same when section exists
        assert optional_result == config_result

    def test_optional_section_catches_config_error(self, minimal_config_file):
        """Test that _optional_section catches ConfigError and returns empty dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # This should not raise ConfigError, should return empty dict
        result = drs_obj._optional_section("missing_section")

        assert result == {}
        assert isinstance(result, dict)

    def test_optional_section_with_special_characters_in_values(self, tmp_path):
        """Test _optional_section with special characters in section values."""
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
top_dir = moose:/test

[local]
top_dir = /tmp/test

[optional_special]
key1 = value-with-dashes
key2 = value_with_underscores
key3 = value.with.dots
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("optional_special")

        assert result["key1"] == "value-with-dashes"
        assert result["key2"] == "value_with_underscores"
        assert result["key3"] == "value.with.dots"

    def test_optional_section_with_pipe_separated_values(self, config_with_mip):
        """Test _optional_section correctly returns pipe-separated values."""
        cfg = config.Config(config_with_mip)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("mip")

        # Check pipe-separated value is preserved
        assert "|" in result["sub_dir"]
        assert result["sub_dir"] == "dir1|dir2"

    def test_optional_section_multiple_optional_sections(self, tmp_path):
        """Test _optional_section with multiple optional sections in config."""
        config_file = tmp_path / "test_multiple_optional.cfg"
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

[options]
option1 = value1

[mip]
mip_key = mip_value

[custom_optional]
custom_key = custom_value
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # All optional sections should be retrievable
        options = drs_obj._optional_section("options")
        mip = drs_obj._optional_section("mip")
        custom = drs_obj._optional_section("custom_optional")

        assert options["option1"] == "value1"
        assert mip["mip_key"] == "mip_value"
        assert custom["custom_key"] == "custom_value"

    def test_optional_section_empty_string_section_name(self, minimal_config_file):
        """Test _optional_section with empty string as section name."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._optional_section("")

        # Should return empty dict for empty section name
        assert result == {}
