# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax._split_template method in cdds.deprecated.transfer.drs module.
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


@pytest.fixture
def config_single_facet_templates(tmp_path):
    """Create a configuration file with single facet in various templates."""
    config_file = tmp_path / "test_single.cfg"
    config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project
mass = project
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestSplitTemplate:
    """Tests for DataRefSyntax._split_template method."""

    def test_split_template_returns_list(self, minimal_config_file):
        """Test that _split_template returns a list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("mass")

        assert isinstance(result, list)

    def test_split_template_mass_attribute(self, minimal_config_file):
        """Test _split_template with mass template attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("mass")

        # mass = project|variable
        assert result == ["project", "variable"]

    def test_split_template_name_attribute(self, minimal_config_file):
        """Test _split_template with name template attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("name")

        # name = variable|table_id
        assert result == ["variable", "table_id"]

    def test_split_template_dataset_id_attribute(self, minimal_config_file):
        """Test _split_template with dataset_id template attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("dataset_id")

        # dataset_id = project|variable
        assert result == ["project", "variable"]

    def test_split_template_pattern_attribute(self, minimal_config_file):
        """Test _split_template with pattern template attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("pattern")

        # pattern = variable|table_id
        assert result == ["variable", "table_id"]

    def test_split_template_local_attribute(self, minimal_config_file):
        """Test _split_template with local template attribute."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("local")

        # local = variable
        assert result == ["variable"]

    def test_split_template_cmip6_mass(self, cmip6_config_file):
        """Test _split_template with CMIP6-style mass template."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        result = drs_obj._split_template("mass")

        # mass = project|institute|source_id|experiment_id|variant_label|table_id|grid
        assert result == ["project", "institute", "source_id", "experiment_id",
                         "variant_label", "table_id", "grid"]
        assert len(result) == 7

    def test_split_template_cmip6_atomic(self, cmip6_config_file):
        """Test _split_template with CMIP6-style atomic template."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        result = drs_obj._split_template("atomic")

        # atomic = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label
        assert len(result) == 9
        assert "activity_id" in result
        assert "variant_label" in result

    def test_split_template_cmip6_sublocal(self, cmip6_config_file):
        """Test _split_template with CMIP6-style sublocal template."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        result = drs_obj._split_template("sublocal")

        # sublocal = table_id
        assert result == ["table_id"]

    def test_split_template_single_facet(self, config_single_facet_templates):
        """Test _split_template with single facet in template."""
        cfg = config.Config(config_single_facet_templates)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("name")

        # name = variable
        assert result == ["variable"]
        assert len(result) == 1

    def test_split_template_preserves_order(self, minimal_config_file):
        """Test that _split_template preserves the order of facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("name")

        # name = variable|table_id (order should be preserved)
        assert result[0] == "variable"
        assert result[1] == "table_id"

    def test_split_template_no_empty_strings(self, minimal_config_file):
        """Test that _split_template does not produce empty strings in the list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("mass")

        # No empty strings should be present
        assert "" not in result
        for facet in result:
            assert len(facet) > 0

    def test_split_template_consistent_across_calls(self, minimal_config_file):
        """Test that _split_template returns consistent results across multiple calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._split_template("mass")
        result2 = drs_obj._split_template("mass")
        result3 = drs_obj._split_template("mass")

        assert result1 == result2
        assert result2 == result3

    def test_split_template_different_attributes_return_different_results(self, cmip6_config_file):
        """Test that different template attributes return different results."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass_result = drs_obj._split_template("mass")
        local_result = drs_obj._split_template("local")
        pattern_result = drs_obj._split_template("pattern")

        # These should all be different
        assert mass_result != local_result
        assert local_result != pattern_result
        assert mass_result != pattern_result

    def test_split_template_missing_attribute_raises_exception(self, minimal_config_file):
        """Test that _split_template raises DrsException when attribute is missing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._split_template("nonexistent_attribute")

        assert "Missing required attribute nonexistent_attribute" in str(exc_info.value)

    def test_split_template_facets_with_underscores(self, tmp_path):
        """Test _split_template with facet names containing underscores."""
        config_file = tmp_path / "test_underscores.cfg"
        config_content = """[TestProject]
valid = project|variable_name|table_id|sub_experiment_id
name = variable_name|table_id|sub_experiment_id
dataset_id = project|variable_name
mass = project|variable_name|sub_experiment_id
pattern = variable_name
local = variable_name

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("name")

        # name = variable_name|table_id|sub_experiment_id
        assert result == ["variable_name", "table_id", "sub_experiment_id"]
        assert "variable_name" in result
        assert "sub_experiment_id" in result

    def test_split_template_many_facets(self, tmp_path):
        """Test _split_template with many facets in template."""
        config_file = tmp_path / "test_many.cfg"
        config_content = """[TestProject]
valid = project|f1|f2|f3|f4|f5|f6|f7|f8|f9|f10
name = f1|f2|f3|f4|f5|f6|f7|f8|f9|f10
dataset_id = project|f1
mass = f1|f2|f3|f4|f5|f6|f7|f8
pattern = f1
local = f1

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("name")

        assert len(result) == 10
        assert result == ["f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10"]

    def test_split_template_splits_on_pipe_character(self, minimal_config_file):
        """Test that _split_template uses pipe character as delimiter."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._split_template("name")

        # name = variable|table_id should split into 2 elements
        assert len(result) == 2
        # If we hadn't split on pipe, we'd get 1 element
        assert result != ["variable|table_id"]

    def test_split_template_returns_new_list_each_call(self, minimal_config_file):
        """Test that _split_template returns a new list object on each call."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._split_template("mass")
        result2 = drs_obj._split_template("mass")

        # Lists should be equal but not the same object
        assert result1 == result2
        assert result1 is not result2

    def test_split_template_list_is_mutable(self, minimal_config_file):
        """Test that the returned list can be modified without affecting subsequent calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._split_template("mass")
        original_result = list(result1)

        # Modify the result
        result1.append("extra_facet")

        # Get the template again
        result2 = drs_obj._split_template("mass")

        # Second call should return the original, unmodified template
        assert result2 == original_result
        assert "extra_facet" not in result2

    def test_split_template_uses_mandatory_attribute_method(self, tmp_path):
        """Test that _split_template uses _mandatory_attribute internally."""
        config_file = tmp_path / "test_no_dataset_id.cfg"
        config_content = """[TestProject]
valid = project|variable
name = variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Should raise exception because dataset_id is missing
        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._split_template("dataset_id")

        assert "Missing required attribute dataset_id" in str(exc_info.value)

    def test_split_template_all_standard_attributes(self, cmip6_config_file):
        """Test _split_template with all standard template attributes."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Test all standard attributes that should exist
        mass = drs_obj._split_template("mass")
        name = drs_obj._split_template("name")
        dataset_id = drs_obj._split_template("dataset_id")
        pattern = drs_obj._split_template("pattern")
        local = drs_obj._split_template("local")
        atomic = drs_obj._split_template("atomic")
        sublocal = drs_obj._split_template("sublocal")

        # All should return lists
        assert isinstance(mass, list)
        assert isinstance(name, list)
        assert isinstance(dataset_id, list)
        assert isinstance(pattern, list)
        assert isinstance(local, list)
        assert isinstance(atomic, list)
        assert isinstance(sublocal, list)

        # All should contain at least one facet
        assert len(mass) > 0
        assert len(name) > 0
        assert len(dataset_id) > 0
        assert len(pattern) > 0
        assert len(local) > 0
        assert len(atomic) > 0
        assert len(sublocal) > 0
