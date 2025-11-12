# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax._drs_file_template method in cdds.deprecated.transfer.drs module.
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
def config_with_optional_facets(tmp_path):
    """Create a configuration file with optional facets in name template."""
    config_file = tmp_path / "test_optional.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|date|version
name = variable|table_id|[date]|[version]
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
def config_single_facet(tmp_path):
    """Create a configuration file with single facet in name template."""
    config_file = tmp_path / "test_single.cfg"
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
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def cmip6_config_file(tmp_path):
    """Create a CMIP6-style configuration file with complex name template."""
    config_file = tmp_path / "test_cmip6.cfg"
    config_content = """[CMIP6]
valid = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label|date
name = variable|table_id|source_id|experiment_id|variant_label|grid|[date]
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
def config_all_optional(tmp_path):
    """Create a configuration file where all facets in name are optional."""
    config_file = tmp_path / "test_all_optional.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|date
name = [variable]|[table_id]|[date]
dataset_id = project|variable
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
    return str(config_file)


@pytest.fixture
def config_no_optional(tmp_path):
    """Create a configuration file where no facets in name are optional."""
    config_file = tmp_path / "test_no_optional.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment
name = variable|table_id|experiment
dataset_id = project|variable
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
    return str(config_file)


class TestDrsFileTemplate:
    """Tests for DataRefSyntax._drs_file_template method."""

    def test_drs_file_template_returns_tuple(self, minimal_config_file):
        """Test that _drs_file_template returns a tuple of two elements."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._drs_file_template()

        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_drs_file_template_returns_list_and_set(self, minimal_config_file):
        """Test that _drs_file_template returns a list and a set."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        assert isinstance(allowed, list)
        assert isinstance(optional, set)

    def test_drs_file_template_simple_template_no_optional(self, minimal_config_file):
        """Test _drs_file_template with simple template without optional facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        # name = variable|table_id
        assert allowed == ["variable", "table_id"]
        assert optional == set()
        assert len(optional) == 0

    def test_drs_file_template_with_optional_facets(self, config_with_optional_facets):
        """Test _drs_file_template with optional facets in square brackets."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        # name = variable|table_id|[date]|[version]
        assert allowed == ["variable", "table_id", "date", "version"]
        assert optional == {"date", "version"}
        assert len(optional) == 2

    def test_drs_file_template_single_facet(self, config_single_facet):
        """Test _drs_file_template with single facet in name template."""
        cfg = config.Config(config_single_facet)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        # name = variable
        assert allowed == ["variable"]
        assert optional == set()

    def test_drs_file_template_cmip6_style(self, cmip6_config_file):
        """Test _drs_file_template with CMIP6-style complex template."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        allowed, optional = drs_obj._drs_file_template()

        # name = variable|table_id|source_id|experiment_id|variant_label|grid|[date]
        assert allowed == ["variable", "table_id", "source_id", "experiment_id",
                          "variant_label", "grid", "date"]
        assert optional == {"date"}
        assert len(optional) == 1

    def test_drs_file_template_all_optional_facets(self, config_all_optional):
        """Test _drs_file_template when all facets in name are optional."""
        cfg = config.Config(config_all_optional)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        # name = [variable]|[table_id]|[date]
        assert allowed == ["variable", "table_id", "date"]
        assert optional == {"variable", "table_id", "date"}
        assert len(allowed) == len(optional)

    def test_drs_file_template_no_optional_facets(self, config_no_optional):
        """Test _drs_file_template when no facets in name are optional."""
        cfg = config.Config(config_no_optional)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        # name = variable|table_id|experiment
        assert allowed == ["variable", "table_id", "experiment"]
        assert optional == set()
        assert len(optional) == 0

    def test_drs_file_template_allowed_list_order(self, config_with_optional_facets):
        """Test that _drs_file_template preserves order of facets in allowed list."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        # name = variable|table_id|[date]|[version]
        # Order should be preserved
        assert allowed[0] == "variable"
        assert allowed[1] == "table_id"
        assert allowed[2] == "date"
        assert allowed[3] == "version"

    def test_drs_file_template_optional_stripped_of_brackets(self, config_with_optional_facets):
        """Test that optional facets in the set have brackets stripped."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        # Optional set should contain facet names without brackets
        assert "date" in optional
        assert "version" in optional
        assert "[date]" not in optional
        assert "[version]" not in optional

    def test_drs_file_template_allowed_list_no_brackets(self, config_with_optional_facets):
        """Test that allowed list contains facet names without brackets."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        # Allowed list should contain facet names without brackets
        for facet in allowed:
            assert not facet.startswith("[")
            assert not facet.endswith("]")

    def test_drs_file_template_optional_subset_of_allowed(self, config_with_optional_facets):
        """Test that optional facets are a subset of allowed facets."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        # All optional facets should be in allowed list
        assert optional.issubset(set(allowed))

    def test_drs_file_template_mandatory_facets_calculation(self, config_with_optional_facets):
        """Test that mandatory facets can be calculated from result."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        # Mandatory facets are those in allowed but not in optional
        mandatory = set(allowed) - optional
        assert mandatory == {"variable", "table_id"}

    def test_drs_file_template_single_optional_facet(self, tmp_path):
        """Test _drs_file_template with single optional facet."""
        config_file = tmp_path / "test_single_optional.cfg"
        config_content = """[TestProject]
valid = project|variable|date
name = variable|[date]
dataset_id = project|variable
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

        allowed, optional = drs_obj._drs_file_template()

        # name = variable|[date]
        assert allowed == ["variable", "date"]
        assert optional == {"date"}

    def test_drs_file_template_mixed_mandatory_and_optional(self, tmp_path):
        """Test _drs_file_template with mixture of mandatory and optional facets."""
        config_file = tmp_path / "test_mixed.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id|date|version|grid
name = variable|[date]|table_id|[version]|grid
dataset_id = project|variable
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

        allowed, optional = drs_obj._drs_file_template()

        # name = variable|[date]|table_id|[version]|grid
        assert allowed == ["variable", "date", "table_id", "version", "grid"]
        assert optional == {"date", "version"}
        assert len(allowed) == 5
        assert len(optional) == 2

    def test_drs_file_template_consistency_across_calls(self, minimal_config_file):
        """Test that _drs_file_template returns consistent results across multiple calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._drs_file_template()
        result2 = drs_obj._drs_file_template()

        assert result1[0] == result2[0]  # allowed lists equal
        assert result1[1] == result2[1]  # optional sets equal

    def test_drs_file_template_empty_optional_is_empty_set(self, minimal_config_file):
        """Test that optional is an empty set (not None) when no optional facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        allowed, optional = drs_obj._drs_file_template()

        assert optional is not None
        assert isinstance(optional, set)
        assert len(optional) == 0

    def test_drs_file_template_handles_complex_facet_names(self, tmp_path):
        """Test _drs_file_template with complex facet names containing underscores."""
        config_file = tmp_path / "test_complex_names.cfg"
        config_content = """[TestProject]
valid = project|variable_name|table_id|sub_experiment_id
name = variable_name|table_id|[sub_experiment_id]
dataset_id = project|variable_name
mass = project|variable_name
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

        allowed, optional = drs_obj._drs_file_template()

        # name = variable_name|table_id|[sub_experiment_id]
        assert allowed == ["variable_name", "table_id", "sub_experiment_id"]
        assert optional == {"sub_experiment_id"}

    def test_drs_file_template_many_facets(self, tmp_path):
        """Test _drs_file_template with many facets in name template."""
        config_file = tmp_path / "test_many_facets.cfg"
        config_content = """[TestProject]
valid = project|f1|f2|f3|f4|f5|f6|f7|f8|f9|f10
name = f1|f2|f3|f4|f5|f6|f7|[f8]|[f9]|[f10]
dataset_id = project|f1
mass = project|f1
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

        allowed, optional = drs_obj._drs_file_template()

        assert len(allowed) == 10
        assert len(optional) == 3
        assert optional == {"f8", "f9", "f10"}

    def test_drs_file_template_uses_mandatory_attribute_method(self, tmp_path):
        """Test that _drs_file_template uses _mandatory_attribute to get name template."""
        config_file = tmp_path / "test_no_name.cfg"
        config_content = """[TestProject]
valid = project|variable
dataset_id = project|variable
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

        # Should raise exception when _drs_file_template is called because 'name' attribute is missing
        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj._drs_file_template()

        assert "Missing required attribute name" in str(exc_info.value)
