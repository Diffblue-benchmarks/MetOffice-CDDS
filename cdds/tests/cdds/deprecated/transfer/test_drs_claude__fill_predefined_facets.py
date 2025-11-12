# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the _fill_predefined_facets method in cdds.deprecated.transfer.drs module.
"""
import pytest

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def config_no_predefined_in_valid(tmp_path):
    """Create a config where no predefined facets are in valid set."""
    config_file = tmp_path / "test_no_predefined.cfg"
    config_content = """[TestProject]
valid = variable|table_id|experiment_id
name = variable|table_id
dataset_id = variable
mass = variable
pattern = variable|table_id
local = variable

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_predefined_in_valid(tmp_path):
    """Create a config where predefined facets are in valid set."""
    config_file = tmp_path / "test_predefined_valid.cfg"
    config_content = """[TestProject]
valid = project|institute|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = variable

project = TestProject
institute = MOHC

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
valid = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label|sub_experiment_id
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
source_id = HadGEM3-GC31-LL

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/cmip6
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_partial_predefined(tmp_path):
    """Create a config where only some predefined facets are in valid set."""
    config_file = tmp_path / "test_partial_predefined.cfg"
    config_content = """[TestProject]
valid = project|institute|model|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = variable

project = TestProject
institute = MOHC
model = HadGEM3

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestFillPredefinedFacets:
    """Test the _fill_predefined_facets method."""

    def test_fill_predefined_facets_with_no_matches(self, config_no_predefined_in_valid):
        """Test _fill_predefined_facets when no predefined facets are in valid set."""
        cfg = config.Config(config_no_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Clear facets and call _fill_predefined_facets
        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()

        # Should not add any facets since project and institute aren't in valid set
        assert len(drs_obj.facets) == 0

    def test_fill_predefined_facets_with_matches(self, config_with_predefined_in_valid):
        """Test _fill_predefined_facets when predefined facets are in valid set."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Clear facets and call _fill_predefined_facets
        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()

        # Should add project and institute
        assert "project" in drs_obj.facets
        assert drs_obj.facets["project"] == "TestProject"
        assert "institute" in drs_obj.facets
        assert drs_obj.facets["institute"] == "MOHC"

    def test_fill_predefined_facets_with_cmip6(self, cmip6_config_file):
        """Test _fill_predefined_facets with CMIP6 config."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Clear facets and call _fill_predefined_facets
        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()

        # Should add all predefined facets that are in valid set
        assert "project" in drs_obj.facets
        assert drs_obj.facets["project"] == "CMIP6"
        assert "institute" in drs_obj.facets
        assert drs_obj.facets["institute"] == "MOHC"
        assert "activity_id" in drs_obj.facets
        assert drs_obj.facets["activity_id"] == "CMIP"
        assert "source_id" in drs_obj.facets
        assert drs_obj.facets["source_id"] == "HadGEM3-GC31-LL"

    def test_fill_predefined_facets_partial_matches(self, config_partial_predefined):
        """Test _fill_predefined_facets when all predefined facets are in valid set."""
        cfg = config.Config(config_partial_predefined)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Clear facets and call _fill_predefined_facets
        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()

        # All predefined facets are in valid set, so all should be added
        assert "project" in drs_obj.facets
        assert drs_obj.facets["project"] == "TestProject"
        assert "institute" in drs_obj.facets
        assert drs_obj.facets["institute"] == "MOHC"
        assert "model" in drs_obj.facets
        assert drs_obj.facets["model"] == "HadGEM3"

    def test_fill_predefined_facets_returns_none(self, config_with_predefined_in_valid):
        """Test that _fill_predefined_facets returns None."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj._facets = {}
        result = drs_obj._fill_predefined_facets()

        assert result is None

    def test_fill_predefined_facets_called_by_init_facets(self, config_with_predefined_in_valid):
        """Test that _fill_predefined_facets is called by _init_facets."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Call _init_facets which should call _fill_predefined_facets
        drs_obj._init_facets()

        # Should have predefined facets
        assert "project" in drs_obj.facets
        assert "institute" in drs_obj.facets

    def test_fill_predefined_facets_overwrites_existing(self, config_with_predefined_in_valid):
        """Test that _fill_predefined_facets overwrites existing facet values."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Set a different value for project
        drs_obj._facets = {"project": "OtherProject"}
        drs_obj._fill_predefined_facets()

        # Should overwrite with config value
        assert drs_obj.facets["project"] == "TestProject"

    def test_fill_predefined_facets_adds_to_existing(self, config_with_predefined_in_valid):
        """Test that _fill_predefined_facets adds to existing facets."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Set some user facets
        drs_obj._facets = {"variable": "tas", "table_id": "Amon"}
        drs_obj._fill_predefined_facets()

        # Should have both user and predefined facets
        assert "variable" in drs_obj.facets
        assert "table_id" in drs_obj.facets
        assert "project" in drs_obj.facets
        assert "institute" in drs_obj.facets

    def test_fill_predefined_facets_is_private_method(self, config_with_predefined_in_valid):
        """Test that _fill_predefined_facets is a private method."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Should be accessible but private (starts with underscore)
        assert hasattr(drs_obj, "_fill_predefined_facets")
        assert callable(drs_obj._fill_predefined_facets)

    def test_fill_predefined_facets_can_be_called_multiple_times(self, config_with_predefined_in_valid):
        """Test that _fill_predefined_facets can be called multiple times."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()
        facets_after_first = dict(drs_obj.facets)

        drs_obj._fill_predefined_facets()
        facets_after_second = dict(drs_obj.facets)

        # Should be idempotent
        assert facets_after_first == facets_after_second

    def test_fill_predefined_facets_uses_valid_facets_set(self, config_partial_predefined):
        """Test that _fill_predefined_facets uses the valid facets set."""
        cfg = config.Config(config_partial_predefined)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()

        # All predefined facets are in valid set, so all should be added
        assert "project" in drs_obj.facets
        assert "institute" in drs_obj.facets
        assert "model" in drs_obj.facets

    def test_fill_predefined_facets_does_not_add_non_facet_attributes(self, config_with_predefined_in_valid):
        """Test that _fill_predefined_facets doesn't add config attributes that aren't facets."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()

        # Should not add attributes like "name", "dataset_id", "mass", etc.
        assert "name" not in drs_obj.facets
        assert "dataset_id" not in drs_obj.facets
        assert "mass" not in drs_obj.facets
        assert "pattern" not in drs_obj.facets
        assert "local" not in drs_obj.facets

    def test_fill_predefined_facets_independence_across_objects(self, config_with_predefined_in_valid):
        """Test that _fill_predefined_facets on one object doesn't affect another."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        # Modify first object
        drs_obj1._facets = {"project": "Modified"}
        drs_obj1._fill_predefined_facets()

        # Second object should be independent
        drs_obj2._facets = {}
        drs_obj2._fill_predefined_facets()

        assert drs_obj1.facets["project"] == "TestProject"
        assert drs_obj2.facets["project"] == "TestProject"

    def test_fill_predefined_facets_preserves_config_values(self, cmip6_config_file):
        """Test that _fill_predefined_facets preserves exact values from config."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()

        # Values should exactly match config
        assert drs_obj.facets["project"] == "CMIP6"
        assert drs_obj.facets["institute"] == "MOHC"
        assert drs_obj.facets["activity_id"] == "CMIP"
        assert drs_obj.facets["source_id"] == "HadGEM3-GC31-LL"

    def test_fill_predefined_facets_handles_empty_facets_dict(self, config_with_predefined_in_valid):
        """Test _fill_predefined_facets with empty facets dict."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Start with empty facets
        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()

        # Should add predefined facets
        assert len(drs_obj.facets) > 0
        assert "project" in drs_obj.facets

    def test_fill_predefined_facets_idempotent(self, config_with_predefined_in_valid):
        """Test that calling _fill_predefined_facets multiple times is idempotent."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()
        drs_obj._fill_predefined_facets()
        drs_obj._fill_predefined_facets()

        # Should have consistent result
        assert drs_obj.facets["project"] == "TestProject"
        assert drs_obj.facets["institute"] == "MOHC"

    def test_fill_predefined_facets_only_checks_valid_set(self):
        """Test that _fill_predefined_facets only adds attributes in valid set."""
        tmp_path = pytest.importorskip("pathlib").Path("/tmp")
        config_file = tmp_path / "test_valid_check.cfg"
        config_content = """[TestProject]
valid = project|variable|institute
name = variable
dataset_id = project|variable
mass = project|variable

project = TestProject
institute = MOHC
variable = tas

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()

        # Should add project, variable, and institute (all in valid set)
        assert "project" in drs_obj.facets
        assert "variable" in drs_obj.facets
        assert "institute" in drs_obj.facets
        # Check values
        assert drs_obj.facets["project"] == "TestProject"
        assert drs_obj.facets["institute"] == "MOHC"
        assert drs_obj.facets["variable"] == "tas"

    def test_fill_predefined_facets_case_sensitive(self):
        """Test that _fill_predefined_facets is case-sensitive."""
        tmp_path = pytest.importorskip("pathlib").Path("/tmp")
        config_file = tmp_path / "test_case.cfg"
        config_content = """[TestProject]
valid = Project|variable
name = variable
dataset_id = Project|variable
mass = Project|variable

Project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()

        # "Project" (capital P) is in valid set and config
        assert "Project" in drs_obj.facets
        assert drs_obj.facets["Project"] == "TestProject"

    def test_fill_predefined_facets_with_all_cmip6_predefined(self, cmip6_config_file):
        """Test _fill_predefined_facets fills all CMIP6 predefined facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_obj._facets = {}
        drs_obj._fill_predefined_facets()

        # Should have all four predefined facets
        predefined = ["project", "institute", "activity_id", "source_id"]
        for facet in predefined:
            assert facet in drs_obj.facets

        # Check exact values
        assert drs_obj.facets["project"] == "CMIP6"
        assert drs_obj.facets["institute"] == "MOHC"
        assert drs_obj.facets["activity_id"] == "CMIP"
        assert drs_obj.facets["source_id"] == "HadGEM3-GC31-LL"

    def test_fill_predefined_facets_does_not_raise_exception(self, config_with_predefined_in_valid):
        """Test that _fill_predefined_facets does not raise an exception."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj._facets = {}

        # Should not raise
        try:
            drs_obj._fill_predefined_facets()
        except Exception as e:
            pytest.fail(f"_fill_predefined_facets raised an exception: {e}")

    def test_fill_predefined_facets_with_user_facets_preserves_user_data(self, config_with_predefined_in_valid):
        """Test that _fill_predefined_facets preserves non-predefined user facets."""
        cfg = config.Config(config_with_predefined_in_valid)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Set user facets
        drs_obj._facets = {"variable": "tas", "table_id": "Amon", "experiment_id": "historical"}
        drs_obj._fill_predefined_facets()

        # User facets should be preserved
        assert drs_obj.facets["variable"] == "tas"
        assert drs_obj.facets["table_id"] == "Amon"
        assert drs_obj.facets["experiment_id"] == "historical"
        # Predefined facets should be added
        assert drs_obj.facets["project"] == "TestProject"
        assert drs_obj.facets["institute"] == "MOHC"
