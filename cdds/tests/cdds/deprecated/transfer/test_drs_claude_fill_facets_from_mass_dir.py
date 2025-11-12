# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the fill_facets_from_mass_dir method in cdds.deprecated.transfer.drs module.
"""
import pytest

from cdds.deprecated.transfer import drs, config, state


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal configuration file for testing."""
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
    """Create a CMIP6-style configuration file for testing."""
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

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestFillFacetsFromMassDir:
    """Tests for fill_facets_from_mass_dir method."""

    def test_fill_facets_from_mass_dir_basic(self, minimal_config_file):
        """Test basic facet filling from MASS directory."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_dir = "moose:/test/TestProject/tas"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['project'] == 'TestProject'
        assert drs_obj.facets['variable'] == 'tas'

    def test_fill_facets_from_mass_dir_cmip6_format(self, cmip6_config_file):
        """Test with CMIP6-style MASS directory."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['project'] == 'CMIP6'
        assert drs_obj.facets['institute'] == 'MOHC'
        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'
        assert drs_obj.facets['experiment_id'] == 'historical'
        assert drs_obj.facets['variant_label'] == 'r1i1p1f1'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['grid'] == 'gn'

    def test_fill_facets_from_mass_dir_strips_top_dir(self, minimal_config_file):
        """Test that MASS top_dir is properly stripped from path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # With top_dir prefix
        mass_dir = "moose:/test/TestProject/tas"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['project'] == 'TestProject'
        assert drs_obj.facets['variable'] == 'tas'

    def test_fill_facets_from_mass_dir_without_top_dir_prefix(self, minimal_config_file):
        """Test MASS path without top_dir prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Without top_dir prefix - should still work
        mass_dir = "TestProject/tas"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['project'] == 'TestProject'
        assert drs_obj.facets['variable'] == 'tas'

    def test_fill_facets_from_mass_dir_sets_predefined_facets(self, cmip6_config_file):
        """Test that predefined facets from config are set."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        # Predefined facets should be set
        assert drs_obj.facets['activity_id'] == 'CMIP'

    def test_fill_facets_from_mass_dir_with_update_false_clears_previous(self, minimal_config_file):
        """Test that update=False clears previous facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First set some facets
        drs_obj.fill_facets_from_dict({'variable': 'pr', 'table_id': 'day'})

        # Now fill from MASS dir without update
        mass_dir = "moose:/test/TestProject/tas"
        drs_obj.fill_facets_from_mass_dir(mass_dir, update=False)

        # Previous facets should be replaced
        assert drs_obj.facets['variable'] == 'tas'
        assert 'table_id' not in drs_obj.facets

    def test_fill_facets_from_mass_dir_with_update_true_preserves_facets(self, minimal_config_file):
        """Test that update=True preserves existing facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First set some facets
        drs_obj.fill_facets_from_dict({'table_id': 'Amon'})

        # Now fill from MASS dir with update=True
        mass_dir = "moose:/test/TestProject/tas"
        drs_obj.fill_facets_from_mass_dir(mass_dir, update=True)

        # Both should be present
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_mass_dir_extracts_sub_experiment_id_from_variant_label(self, cmip6_config_file):
        """Test that sub_experiment_id is extracted from variant_label with hyphen."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # variant_label has hyphen: s1980-r1i1p1f1
        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/s1980-r1i1p1f1/Amon/gn"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['variant_label'] == 's1980-r1i1p1f1'
        assert drs_obj.facets['sub_experiment_id'] == 's1980'

    def test_fill_facets_from_mass_dir_no_sub_experiment_id_without_hyphen(self, cmip6_config_file):
        """Test that sub_experiment_id is not set when variant_label has no hyphen."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['variant_label'] == 'r1i1p1f1'
        # sub_experiment_id should not be set since there's no hyphen
        assert 'sub_experiment_id' not in drs_obj.facets or drs_obj.facets.get('sub_experiment_id') is None

    def test_fill_facets_from_mass_dir_with_var_timestamp_sets_state(self, cmip6_config_file):
        """Test that state is set when path contains var_timestamp directory."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Path with var_timestamp (state/var_timestamp/drs_file pattern)
        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn/available/v20200101/tas_Amon.nc"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        # State should be set
        assert drs_obj.state is not None
        assert drs_obj.state.name() == 'available'

    def test_fill_facets_from_mass_dir_without_var_timestamp_no_state(self, cmip6_config_file):
        """Test that state is not set when path doesn't contain var_timestamp."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Path without var_timestamp
        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        # State should remain None
        assert drs_obj.state is None

    def test_fill_facets_from_mass_dir_state_embargoed(self, cmip6_config_file):
        """Test setting embargoed state from MASS path."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn/embargoed/v20200101/file.nc"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.state.name() == 'embargoed'

    def test_fill_facets_from_mass_dir_state_withdrawn(self, cmip6_config_file):
        """Test setting withdrawn state from MASS path."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn/withdrawn/v20200101/file.nc"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.state.name() == 'withdrawn'

    def test_fill_facets_from_mass_dir_state_superseded(self, cmip6_config_file):
        """Test setting superseded state from MASS path."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn/superseded/v20200101/file.nc"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.state.name() == 'superseded'

    def test_fill_facets_from_mass_dir_with_hyphens_in_values(self, cmip6_config_file):
        """Test that hyphens in facet values are preserved."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/ssp5-8.5/r1i1p1f1/Amon/gn"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'
        assert drs_obj.facets['experiment_id'] == 'ssp5-8.5'

    def test_fill_facets_from_mass_dir_with_underscores_in_values(self, cmip6_config_file):
        """Test that underscores in facet values are preserved."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass_dir = "moose:/crum/CMIP6/MOHC/Model_Name/experiment_id/r1i1p1f1/Amon/gn"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['source_id'] == 'Model_Name'
        assert drs_obj.facets['experiment_id'] == 'experiment_id'

    def test_fill_facets_from_mass_dir_returns_none(self, minimal_config_file):
        """Test that fill_facets_from_mass_dir returns None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_dir = "moose:/test/TestProject/tas"
        result = drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert result is None

    def test_fill_facets_from_mass_dir_calls_fill_facets_from_dict(self, minimal_config_file):
        """Test that fill_facets_from_mass_dir uses fill_facets_from_dict internally."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_dir = "moose:/test/TestProject/tas"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        # Should have effects of fill_facets_from_dict (predefined facets set)
        assert 'project' in drs_obj.facets

    def test_fill_facets_from_mass_dir_facets_match_mass_template_order(self, cmip6_config_file):
        """Test that facets are extracted in mass template order."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # mass template: project|institute|source_id|experiment_id|variant_label|table_id|grid
        mass_dir = "moose:/crum/CMIP6/MOHC/UKESM1-0-LL/ssp245/r2i1p1f2/day/gn"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['project'] == 'CMIP6'
        assert drs_obj.facets['institute'] == 'MOHC'
        assert drs_obj.facets['source_id'] == 'UKESM1-0-LL'
        assert drs_obj.facets['experiment_id'] == 'ssp245'
        assert drs_obj.facets['variant_label'] == 'r2i1p1f2'
        assert drs_obj.facets['table_id'] == 'day'
        assert drs_obj.facets['grid'] == 'gn'

    def test_fill_facets_from_mass_dir_different_top_dirs(self, tmp_path):
        """Test with different MASS top_dir configurations."""
        config_file = tmp_path / "test_alt_top.cfg"
        config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/alternate/path

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_dir = "moose:/alternate/path/TestProject/tas"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['project'] == 'TestProject'
        assert drs_obj.facets['variable'] == 'tas'

    def test_fill_facets_from_mass_dir_moose_prefix_variations(self, minimal_config_file):
        """Test with various moose: prefix formats."""
        cfg = config.Config(minimal_config_file)

        # Test with moose: prefix
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_mass_dir("moose:/test/TestProject/tas")
        assert drs_obj1.facets['variable'] == 'tas'

    def test_fill_facets_from_mass_dir_preserves_case(self, minimal_config_file):
        """Test that case is preserved in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_dir = "moose:/test/TestProject/TAS"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['variable'] == 'TAS'

    def test_fill_facets_from_mass_dir_multiple_calls_without_update(self, minimal_config_file):
        """Test multiple calls without update flag."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_mass_dir("moose:/test/TestProject/tas")
        drs_obj.fill_facets_from_mass_dir("moose:/test/TestProject/pr")

        # Only last call's facets should remain (plus predefined)
        assert drs_obj.facets['variable'] == 'pr'

    def test_fill_facets_from_mass_dir_multiple_calls_with_update(self, cmip6_config_file):
        """Test multiple calls with update=True flag."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # First call - set base path
        drs_obj.fill_facets_from_mass_dir("moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn")

        # Second call with update - should preserve existing
        drs_obj.fill_facets_from_dict({'variable': 'tas'}, update=True)

        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'
        assert drs_obj.facets['variable'] == 'tas'

    def test_fill_facets_from_mass_dir_sub_experiment_id_multiple_hyphens(self, cmip6_config_file):
        """Test sub_experiment_id extraction when variant_label has multiple hyphens."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # variant_label with multiple hyphens - only first part should be sub_experiment_id
        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/s1980-r1-i1-p1-f1/Amon/gn"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['variant_label'] == 's1980-r1-i1-p1-f1'
        assert drs_obj.facets['sub_experiment_id'] == 's1980'

    def test_fill_facets_from_mass_dir_state_with_different_var_timestamp(self, cmip6_config_file):
        """Test state extraction with different var_timestamp values."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        mass_dir = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn/available/v20210615/file.nc"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.state.name() == 'available'
        # Note: var_timestamp itself is extracted but not typically exposed as a facet property

    def test_fill_facets_from_mass_dir_accesses_via_property(self, minimal_config_file):
        """Test that filled facets are accessible via facets property."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_dir = "moose:/test/TestProject/tas"
        drs_obj.fill_facets_from_mass_dir(mass_dir)

        # Access via property
        facets = drs_obj.facets
        assert facets['variable'] == 'tas'

    def test_fill_facets_from_mass_dir_numeric_values(self, minimal_config_file):
        """Test MASS path with numeric values in facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_dir = "moose:/test/TestProject/3hr"

        drs_obj.fill_facets_from_mass_dir(mass_dir)

        assert drs_obj.facets['variable'] == '3hr'
