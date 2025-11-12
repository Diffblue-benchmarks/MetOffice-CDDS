# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax._mandatory_attribute method in cdds.deprecated.transfer.drs module.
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


class TestMandatoryAttribute:
    """Tests for DataRefSyntax._mandatory_attribute method."""

    def test_mandatory_attribute_returns_string(self, minimal_config_file):
        """Test that _mandatory_attribute returns a string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_attribute("name")

        assert isinstance(result, str)

    def test_mandatory_attribute_returns_attribute_value(self, minimal_config_file):
        """Test that _mandatory_attribute returns the value of the specified attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_attribute("name")

        # name = variable|table_id
        assert result == "variable|table_id"

    def test_mandatory_attribute_for_mass(self, minimal_config_file):
        """Test _mandatory_attribute for mass attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_attribute("mass")

        # mass = project|variable
        assert result == "project|variable"

    def test_mandatory_attribute_for_dataset_id(self, minimal_config_file):
        """Test _mandatory_attribute for dataset_id attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_attribute("dataset_id")

        # dataset_id = project|variable
        assert result == "project|variable"

    def test_mandatory_attribute_for_pattern(self, minimal_config_file):
        """Test _mandatory_attribute for pattern attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_attribute("pattern")

        # pattern = variable|table_id
        assert result == "variable|table_id"

    def test_mandatory_attribute_for_local(self, minimal_config_file):
        """Test _mandatory_attribute for local attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_attribute("local")

        # local = variable
        assert result == "variable"

    def test_mandatory_attribute_for_valid(self, minimal_config_file):
        """Test _mandatory_attribute for valid attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_attribute("valid")

        # valid = project|variable|table_id
        assert result == "project|variable|table_id"

    def test_mandatory_attribute_for_project(self, minimal_config_file):
        """Test _mandatory_attribute for project attribute (predefined facet)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._mandatory_attribute("project")

        # project = TestProject
        assert result == "TestProject"

    def test_mandatory_attribute_missing_raises_exception(self, minimal_config_file):
        """Test that _mandatory_attribute raises DrsException when attribute doesn't exist."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._mandatory_attribute("nonexistent_attribute")

        assert "Missing required attribute nonexistent_attribute from config" in str(exc_info.value)

    def test_mandatory_attribute_error_message_includes_attribute_name(self, minimal_config_file):
        """Test that error message includes the attribute name that was not found."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._mandatory_attribute("my_missing_attribute")

        error_message = str(exc_info.value)
        assert "my_missing_attribute" in error_message
        assert "Missing required attribute" in error_message

    def test_mandatory_attribute_consistent_across_calls(self, minimal_config_file):
        """Test that _mandatory_attribute returns consistent results across multiple calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._mandatory_attribute("name")
        result2 = drs_obj._mandatory_attribute("name")
        result3 = drs_obj._mandatory_attribute("name")

        assert result1 == result2
        assert result2 == result3

    def test_mandatory_attribute_different_attributes_different_results(self, minimal_config_file):
        """Test that different attribute names return different results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        name = drs_obj._mandatory_attribute("name")
        mass = drs_obj._mandatory_attribute("mass")

        # Should be different
        assert name != mass

    def test_mandatory_attribute_cmip6_complex_attributes(self, cmip6_config_file):
        """Test _mandatory_attribute with CMIP6-style complex attributes."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass = drs_obj._mandatory_attribute("mass")
        name = drs_obj._mandatory_attribute("name")
        atomic = drs_obj._mandatory_attribute("atomic")

        # mass = project|institute|source_id|experiment_id|variant_label|table_id|grid
        assert "|" in mass
        assert mass.count("|") == 6

        # name = variable|table_id|source_id|experiment_id|variant_label|grid
        assert "|" in name
        assert name.count("|") == 5

        # atomic = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label
        assert "|" in atomic
        assert atomic.count("|") == 8

    def test_mandatory_attribute_predefined_facets(self, cmip6_config_file):
        """Test _mandatory_attribute retrieves predefined facet values."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        project = drs_obj._mandatory_attribute("project")
        institute = drs_obj._mandatory_attribute("institute")
        activity_id = drs_obj._mandatory_attribute("activity_id")

        assert project == "CMIP6"
        assert institute == "MOHC"
        assert activity_id == "CMIP"

    def test_mandatory_attribute_uses_project_config(self, minimal_config_file):
        """Test that _mandatory_attribute uses self._project_config internally."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Get attribute using _mandatory_attribute
        mandatory_result = drs_obj._mandatory_attribute("name")

        # Get attribute directly from _project_config
        direct_result = drs_obj._project_config["name"]

        # Should be the same
        assert mandatory_result == direct_result

    def test_mandatory_attribute_case_sensitive(self, minimal_config_file):
        """Test that _mandatory_attribute is case-sensitive for attribute names."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Attribute is 'name' (lowercase), try with different case
        with pytest.raises(drs.DrsException):
            drs_obj._mandatory_attribute("Name")

        with pytest.raises(drs.DrsException):
            drs_obj._mandatory_attribute("NAME")

    def test_mandatory_attribute_integration_with_split_template(self, minimal_config_file):
        """Test _mandatory_attribute integration with _split_template method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _split_template uses _mandatory_attribute
        template = drs_obj._mandatory_attribute("mass")
        split_result = template.split("|")

        # Should split into facets
        assert split_result == ["project", "variable"]

    def test_mandatory_attribute_integration_with_drs_file_template(self, minimal_config_file):
        """Test _mandatory_attribute integration with _drs_file_template method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _drs_file_template uses _mandatory_attribute("name")
        name_attr = drs_obj._mandatory_attribute("name")

        # Should be the name template
        assert name_attr == "variable|table_id"

    def test_mandatory_attribute_with_special_characters_in_template(self, cmip6_config_file):
        """Test _mandatory_attribute returns values with special characters (underscores in facet names)."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # CMIP6 has facets with underscores like source_id, experiment_id, etc.
        mass = drs_obj._mandatory_attribute("mass")

        # Should contain facet names with underscores
        assert "source_id" in mass
        assert "experiment_id" in mass
        assert "variant_label" in mass

    def test_mandatory_attribute_raises_keyerror_as_drs_exception(self, minimal_config_file):
        """Test that _mandatory_attribute wraps KeyError as DrsException."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Should raise DrsException, not KeyError
        with pytest.raises(drs.DrsException):
            drs_obj._mandatory_attribute("missing_attribute")

        # Verify it's not raising KeyError
        try:
            drs_obj._mandatory_attribute("missing_attribute")
        except KeyError:
            pytest.fail("Should raise DrsException, not KeyError")
        except drs.DrsException:
            pass  # Expected

    def test_mandatory_attribute_all_standard_attributes(self, cmip6_config_file):
        """Test _mandatory_attribute with all standard template attributes."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Test all standard attributes that should exist
        valid = drs_obj._mandatory_attribute("valid")
        name = drs_obj._mandatory_attribute("name")
        dataset_id = drs_obj._mandatory_attribute("dataset_id")
        mass = drs_obj._mandatory_attribute("mass")
        pattern = drs_obj._mandatory_attribute("pattern")
        local = drs_obj._mandatory_attribute("local")
        atomic = drs_obj._mandatory_attribute("atomic")
        sublocal = drs_obj._mandatory_attribute("sublocal")

        # All should return strings
        assert isinstance(valid, str)
        assert isinstance(name, str)
        assert isinstance(dataset_id, str)
        assert isinstance(mass, str)
        assert isinstance(pattern, str)
        assert isinstance(local, str)
        assert isinstance(atomic, str)
        assert isinstance(sublocal, str)

        # All should contain pipe separators (except potentially sublocal)
        assert "|" in valid
        assert "|" in name
        assert "|" in dataset_id
        assert "|" in mass
        assert "|" in pattern
        assert "|" in local
        assert "|" in atomic

    def test_mandatory_attribute_with_long_template_value(self, cmip6_config_file):
        """Test _mandatory_attribute with a long attribute value (many facets)."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # atomic has 9 facets - a long template
        atomic = drs_obj._mandatory_attribute("atomic")

        # Should have many pipe separators
        assert atomic.count("|") == 8
        assert len(atomic) > 50  # Long string

    def test_mandatory_attribute_from_project_config(self, minimal_config_file):
        """Test that _mandatory_attribute retrieves from _project_config dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # All attributes should come from _project_config
        assert "name" in drs_obj._project_config
        assert "mass" in drs_obj._project_config
        assert "valid" in drs_obj._project_config

        name = drs_obj._mandatory_attribute("name")
        assert name == drs_obj._project_config["name"]
