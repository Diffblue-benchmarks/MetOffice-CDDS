# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax._template_to_path method in cdds.deprecated.transfer.drs module.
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
    """Create a CMIP6-style configuration file with complex templates."""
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


class TestTemplateToPath:
    """Tests for DataRefSyntax._template_to_path method."""

    def test_template_to_path_returns_list(self, minimal_config_file):
        """Test that _template_to_path returns a list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        result = drs_obj._template_to_path("pattern")

        assert isinstance(result, list)

    def test_template_to_path_with_pattern_template(self, minimal_config_file):
        """Test _template_to_path with pattern template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        result = drs_obj._template_to_path("pattern")

        # pattern = variable|table_id
        assert result == ["tas", "Amon"]

    def test_template_to_path_with_dataset_id_template(self, minimal_config_file):
        """Test _template_to_path with dataset_id template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas"})

        result = drs_obj._template_to_path("dataset_id")

        # dataset_id = project|variable
        # project = TestProject (predefined in config)
        assert result == ["TestProject", "tas"]

    def test_template_to_path_with_mass_template(self, minimal_config_file):
        """Test _template_to_path with mass template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "pr"})

        result = drs_obj._template_to_path("mass")

        # mass = project|variable
        assert result == ["TestProject", "pr"]

    def test_template_to_path_with_local_template(self, minimal_config_file):
        """Test _template_to_path with local template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "huss"})

        result = drs_obj._template_to_path("local")

        # local = variable
        assert result == ["huss"]

    def test_template_to_path_preserves_facet_order(self, minimal_config_file):
        """Test that _template_to_path preserves the order of facets from template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        result = drs_obj._template_to_path("pattern")

        # pattern = variable|table_id (order matters)
        assert result[0] == "tas"
        assert result[1] == "Amon"

    def test_template_to_path_with_missing_facet_raises_exception(self, minimal_config_file):
        """Test that _template_to_path raises DrsException when required facet is missing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        # Not filling facets, so variable is missing

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._template_to_path("pattern")

        assert "Missing facet variable needed to build path" in str(exc_info.value)

    def test_template_to_path_with_partially_missing_facets(self, minimal_config_file):
        """Test that _template_to_path raises exception when some facets are missing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas"})
        # table_id is missing

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._template_to_path("pattern")

        assert "Missing facet table_id needed to build path" in str(exc_info.value)

    def test_template_to_path_with_all_facets_present(self, minimal_config_file):
        """Test _template_to_path succeeds when all required facets are present."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        result = drs_obj._template_to_path("pattern")

        # Should not raise exception
        assert len(result) == 2
        assert result == ["tas", "Amon"]

    def test_template_to_path_cmip6_complex_template(self, cmip6_config_file):
        """Test _template_to_path with CMIP6-style complex template."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj.fill_facets_from_dict({
            "source_id": "HadGEM3-GC31-LL",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f3",
            "table_id": "Amon",
            "grid": "gn"
        })

        result = drs_obj._template_to_path("mass")

        # mass = project|institute|source_id|experiment_id|variant_label|table_id|grid
        assert len(result) == 7
        assert result == ["CMIP6", "MOHC", "HadGEM3-GC31-LL", "historical",
                         "r1i1p1f3", "Amon", "gn"]

    def test_template_to_path_cmip6_dataset_id(self, cmip6_config_file):
        """Test _template_to_path with CMIP6 dataset_id template."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj.fill_facets_from_dict({
            "source_id": "HadGEM3-GC31-LL",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f3",
            "table_id": "Amon"
        })

        result = drs_obj._template_to_path("dataset_id")

        # dataset_id = project|institute|source_id|experiment_id|table_id|variant_label
        assert result == ["CMIP6", "MOHC", "HadGEM3-GC31-LL", "historical",
                         "Amon", "r1i1p1f3"]

    def test_template_to_path_single_facet_template(self, minimal_config_file):
        """Test _template_to_path with single facet in template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "pr"})

        result = drs_obj._template_to_path("local")

        # local = variable (single facet)
        assert result == ["pr"]
        assert len(result) == 1

    def test_template_to_path_uses_actual_facet_values(self, minimal_config_file):
        """Test that _template_to_path uses the actual values stored in facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "specific_value_123",
                                        "table_id": "test_table"})

        result = drs_obj._template_to_path("pattern")

        assert "specific_value_123" in result
        assert "test_table" in result

    def test_template_to_path_facet_values_with_special_characters(self, minimal_config_file):
        """Test _template_to_path with facet values containing special characters."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "var-with-dashes",
                                        "table_id": "table_with_underscores"})

        result = drs_obj._template_to_path("pattern")

        assert result == ["var-with-dashes", "table_with_underscores"]

    def test_template_to_path_multiple_calls_consistent(self, minimal_config_file):
        """Test that _template_to_path returns consistent results across multiple calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        result1 = drs_obj._template_to_path("pattern")
        result2 = drs_obj._template_to_path("pattern")
        result3 = drs_obj._template_to_path("pattern")

        assert result1 == result2
        assert result2 == result3

    def test_template_to_path_different_templates_different_results(self, minimal_config_file):
        """Test that different templates return different path lists."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        pattern_result = drs_obj._template_to_path("pattern")
        dataset_id_result = drs_obj._template_to_path("dataset_id")

        # pattern = variable|table_id
        # dataset_id = project|variable
        assert pattern_result != dataset_id_result

    def test_template_to_path_empty_facet_value(self, minimal_config_file):
        """Test _template_to_path with empty string as facet value."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "", "table_id": "Amon"})

        result = drs_obj._template_to_path("pattern")

        # Should include empty string in the path
        assert result == ["", "Amon"]

    def test_template_to_path_after_facet_update(self, minimal_config_file):
        """Test that _template_to_path reflects updated facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        result1 = drs_obj._template_to_path("pattern")

        # Update facets
        drs_obj.fill_facets_from_dict({"variable": "pr", "table_id": "day"})

        result2 = drs_obj._template_to_path("pattern")

        # Results should be different after update
        assert result1 != result2
        assert result1 == ["tas", "Amon"]
        assert result2 == ["pr", "day"]

    def test_template_to_path_with_predefined_facets(self, cmip6_config_file):
        """Test _template_to_path uses predefined facets from config."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")
        # project and institute are predefined, no need to fill them
        drs_obj.fill_facets_from_dict({
            "source_id": "HadGEM3-GC31-LL",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f3",
            "table_id": "Amon"
        })

        result = drs_obj._template_to_path("dataset_id")

        # Should include predefined project and institute
        assert "CMIP6" in result
        assert "MOHC" in result

    def test_template_to_path_missing_template_attribute_raises_exception(self, minimal_config_file):
        """Test that _template_to_path raises exception for missing template attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._template_to_path("nonexistent_template")

        assert "Missing required attribute nonexistent_template" in str(exc_info.value)

    def test_template_to_path_identifies_first_missing_facet(self, minimal_config_file):
        """Test that _template_to_path identifies the first missing facet in template order."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        # Not setting any facets - both variable and table_id are missing

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._template_to_path("pattern")

        # pattern = variable|table_id, so variable should be the first missing
        assert "Missing facet variable needed to build path" in str(exc_info.value)

    def test_template_to_path_with_numeric_facet_values(self, minimal_config_file):
        """Test _template_to_path with numeric strings as facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "123", "table_id": "456"})

        result = drs_obj._template_to_path("pattern")

        assert result == ["123", "456"]

    def test_template_to_path_returns_new_list_each_call(self, minimal_config_file):
        """Test that _template_to_path returns a new list object on each call."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        result1 = drs_obj._template_to_path("pattern")
        result2 = drs_obj._template_to_path("pattern")

        # Lists should be equal but not the same object
        assert result1 == result2
        assert result1 is not result2

    def test_template_to_path_list_is_mutable(self, minimal_config_file):
        """Test that modifying returned list doesn't affect subsequent calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        result1 = drs_obj._template_to_path("pattern")
        original_result = list(result1)

        # Modify the result
        result1.append("extra_value")

        # Get the template again
        result2 = drs_obj._template_to_path("pattern")

        # Second call should return the original, unmodified path
        assert result2 == original_result
        assert "extra_value" not in result2

    def test_template_to_path_integration_with_mass_dir(self, minimal_config_file):
        """Test _template_to_path integration with mass_dir method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas"})

        path = drs_obj._template_to_path("mass")
        mass_dir = drs_obj.mass_dir()

        # mass_dir uses "/".join(path)
        assert mass_dir == "/".join(path)
        assert mass_dir == "TestProject/tas"

    def test_template_to_path_integration_with_dataset_id(self, minimal_config_file):
        """Test _template_to_path integration with dataset_id method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "pr"})

        path = drs_obj._template_to_path("dataset_id")
        dataset_id = drs_obj.dataset_id()

        # dataset_id uses ".".join(path)
        assert dataset_id == ".".join(path)
        assert dataset_id == "TestProject.pr"

    def test_template_to_path_with_long_facet_values(self, minimal_config_file):
        """Test _template_to_path with long strings as facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        long_variable = "a" * 100
        long_table = "b" * 100
        drs_obj.fill_facets_from_dict({"variable": long_variable, "table_id": long_table})

        result = drs_obj._template_to_path("pattern")

        assert result[0] == long_variable
        assert result[1] == long_table
        assert len(result) == 2
