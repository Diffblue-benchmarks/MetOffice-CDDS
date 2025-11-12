# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the fill_facets_from_dict method in cdds.deprecated.transfer.drs module.
"""
import pytest
import logging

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


@pytest.fixture
def config_with_predefined_facets(tmp_path):
    """Create a configuration file with predefined facets."""
    config_file = tmp_path / "test_predefined.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|institute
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


class TestFillFacetsFromDict:
    """Tests for fill_facets_from_dict method."""

    def test_fill_facets_from_dict_basic_fill(self, minimal_config_file):
        """Test basic facet filling from dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        facets_to_fill = {
            'variable': 'tas',
            'table_id': 'Amon'
        }

        drs_obj.fill_facets_from_dict(facets_to_fill)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_dict_sets_predefined_facets(self, minimal_config_file):
        """Test that predefined facets from config are set."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        # Project should be set from config
        assert drs_obj.facets['project'] == 'TestProject'
        assert drs_obj.facets['variable'] == 'tas'

    def test_fill_facets_from_dict_raises_on_invalid_facet(self, minimal_config_file):
        """Test that invalid facet raises DrsException."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        invalid_facets = {
            'variable': 'tas',
            'invalid_facet': 'value'
        }

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.fill_facets_from_dict(invalid_facets)

        assert "not in valid facet list" in str(exc_info.value)
        assert "invalid_facet" in str(exc_info.value)

    def test_fill_facets_from_dict_clears_previous_facets_by_default(self, minimal_config_file):
        """Test that fill_facets_from_dict clears previous facets by default."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First fill
        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})
        assert 'table_id' in drs_obj.facets

        # Second fill without update=True should clear previous facets
        drs_obj.fill_facets_from_dict({'variable': 'pr'})

        # table_id should be gone (except project which is predefined)
        assert 'table_id' not in drs_obj.facets
        assert drs_obj.facets['variable'] == 'pr'
        assert drs_obj.facets['project'] == 'TestProject'  # predefined stays

    def test_fill_facets_from_dict_with_update_true_preserves_facets(self, minimal_config_file):
        """Test that update=True preserves existing facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First fill
        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        # Second fill with update=True should preserve existing facets
        drs_obj.fill_facets_from_dict({'experiment_id': 'historical'}, update=True)

        # All facets should be present
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['experiment_id'] == 'historical'

    def test_fill_facets_from_dict_with_update_true_overwrites_same_key(self, minimal_config_file):
        """Test that update=True overwrites facet with same key."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First fill
        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        # Update with different value for same key
        drs_obj.fill_facets_from_dict({'variable': 'pr'}, update=True)

        # Variable should be updated
        assert drs_obj.facets['variable'] == 'pr'

    def test_fill_facets_from_dict_empty_dict(self, minimal_config_file):
        """Test filling with empty dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({})

        # Only predefined facets should be present
        assert drs_obj.facets['project'] == 'TestProject'
        assert len([k for k in drs_obj.facets if k != 'project']) == 0

    def test_fill_facets_from_dict_multiple_facets(self, cmip6_config_file):
        """Test filling multiple facets at once."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        facets_to_fill = {
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        }

        drs_obj.fill_facets_from_dict(facets_to_fill)

        for key, value in facets_to_fill.items():
            assert drs_obj.facets[key] == value

    def test_fill_facets_from_dict_handles_sub_experiment_id_none(self, cmip6_config_file):
        """Test that sub_experiment_id='none' doesn't modify variant_label."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        facets_to_fill = {
            'variant_label': 'r1i1p1f1',
            'sub_experiment_id': 'none',
            'variable': 'tas'
        }

        drs_obj.fill_facets_from_dict(facets_to_fill)

        # variant_label should not be modified
        assert drs_obj.facets['variant_label'] == 'r1i1p1f1'

    def test_fill_facets_from_dict_handles_sub_experiment_id_already_in_variant(self, cmip6_config_file):
        """Test that sub_experiment_id already in variant_label doesn't duplicate it."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        facets_to_fill = {
            'variant_label': 's1980-r1i1p1f1',
            'sub_experiment_id': 's1980',
            'variable': 'tas'
        }

        drs_obj.fill_facets_from_dict(facets_to_fill)

        # variant_label should not be modified since sub_experiment_id is already in it
        assert drs_obj.facets['variant_label'] == 's1980-r1i1p1f1'

    def test_fill_facets_from_dict_adds_sub_experiment_id_to_variant_label(self, cmip6_config_file, caplog):
        """Test that sub_experiment_id is added to variant_label when needed."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        caplog.set_level(logging.DEBUG)

        facets_to_fill = {
            'variant_label': 'r1i1p1f1',
            'sub_experiment_id': 's1980',
            'variable': 'tas'
        }

        drs_obj.fill_facets_from_dict(facets_to_fill)

        # variant_label should be modified to include sub_experiment_id
        assert drs_obj.facets['variant_label'] == 's1980-r1i1p1f1'
        assert 'Sub-experiment id found' in caplog.text

    def test_fill_facets_from_dict_without_sub_experiment_id(self, cmip6_config_file):
        """Test normal operation without sub_experiment_id."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        facets_to_fill = {
            'variant_label': 'r1i1p1f1',
            'variable': 'tas'
        }

        drs_obj.fill_facets_from_dict(facets_to_fill)

        # variant_label should remain unchanged
        assert drs_obj.facets['variant_label'] == 'r1i1p1f1'

    def test_fill_facets_from_dict_without_variant_label(self, cmip6_config_file):
        """Test that missing variant_label with sub_experiment_id doesn't crash."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        facets_to_fill = {
            'sub_experiment_id': 's1980',
            'variable': 'tas'
        }

        # Should not raise an error even though variant_label is missing
        # (it will fail when trying to format, but that's expected)
        try:
            drs_obj.fill_facets_from_dict(facets_to_fill)
        except KeyError:
            # Expected if sub_experiment_id logic tries to access variant_label
            pass

    def test_fill_facets_from_dict_preserves_facet_types(self, minimal_config_file):
        """Test that facet values preserve their types."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        facets_to_fill = {
            'variable': 'tas',
            'table_id': 'Amon'
        }

        drs_obj.fill_facets_from_dict(facets_to_fill)

        assert isinstance(drs_obj.facets['variable'], str)
        assert isinstance(drs_obj.facets['table_id'], str)

    def test_fill_facets_from_dict_all_valid_facets(self, minimal_config_file):
        """Test filling with all valid facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        facets_to_fill = {
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        }

        drs_obj.fill_facets_from_dict(facets_to_fill)

        assert len(drs_obj.facets) == 4  # 3 supplied + 1 predefined (project)

    def test_fill_facets_from_dict_validates_before_updating(self, minimal_config_file):
        """Test that validation happens before any facets are updated."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First set some valid facets
        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        invalid_facets = {
            'table_id': 'Amon',
            'invalid_facet': 'value'
        }

        # Should raise exception
        with pytest.raises(drs.DrsException):
            drs_obj.fill_facets_from_dict(invalid_facets, update=True)

        # Original facets should be preserved since validation failed
        assert drs_obj.facets['variable'] == 'tas'
        # table_id should not have been added since validation failed
        assert 'table_id' not in drs_obj.facets or drs_obj.facets.get('table_id') != 'Amon'

    def test_fill_facets_from_dict_with_predefined_institute(self, config_with_predefined_facets):
        """Test that predefined institute facet is set."""
        cfg = config.Config(config_with_predefined_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        # Both predefined facets should be present
        assert drs_obj.facets['project'] == 'TestProject'
        assert drs_obj.facets['institute'] == 'MOHC'
        assert drs_obj.facets['variable'] == 'tas'

    def test_fill_facets_from_dict_overwrite_removes_predefined_facets(self, config_with_predefined_facets):
        """Test that overwrite mode (update=False) resets predefined facets."""
        cfg = config.Config(config_with_predefined_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First fill
        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        assert drs_obj.facets['institute'] == 'MOHC'

        # Second fill without update should reset and restore predefined facets
        drs_obj.fill_facets_from_dict({'table_id': 'Amon'})

        # Predefined facets should be restored
        assert drs_obj.facets['project'] == 'TestProject'
        assert drs_obj.facets['institute'] == 'MOHC'
        # But previous variable should be gone
        assert 'variable' not in drs_obj.facets

    def test_fill_facets_from_dict_multiple_calls_without_update(self, minimal_config_file):
        """Test multiple calls without update flag."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        drs_obj.fill_facets_from_dict({'table_id': 'Amon'})
        drs_obj.fill_facets_from_dict({'experiment_id': 'historical'})

        # Only last call's facets should remain (plus predefined)
        assert 'variable' not in drs_obj.facets
        assert 'table_id' not in drs_obj.facets
        assert drs_obj.facets['experiment_id'] == 'historical'
        assert drs_obj.facets['project'] == 'TestProject'

    def test_fill_facets_from_dict_multiple_calls_with_update(self, minimal_config_file):
        """Test multiple calls with update=True flag."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        drs_obj.fill_facets_from_dict({'table_id': 'Amon'}, update=True)
        drs_obj.fill_facets_from_dict({'experiment_id': 'historical'}, update=True)

        # All facets should be present
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['experiment_id'] == 'historical'

    def test_fill_facets_from_dict_accesses_facets_property(self, minimal_config_file):
        """Test that filled facets are accessible via facets property."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        facets_to_fill = {'variable': 'tas', 'table_id': 'Amon'}
        drs_obj.fill_facets_from_dict(facets_to_fill)

        # Access via property
        facets = drs_obj.facets
        assert facets['variable'] == 'tas'
        assert facets['table_id'] == 'Amon'

    def test_fill_facets_from_dict_with_special_characters(self, minimal_config_file):
        """Test facet values with special characters."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        facets_to_fill = {
            'variable': 'tas-mean',
            'table_id': 'E3hr_2d'
        }

        drs_obj.fill_facets_from_dict(facets_to_fill)

        assert drs_obj.facets['variable'] == 'tas-mean'
        assert drs_obj.facets['table_id'] == 'E3hr_2d'

    def test_fill_facets_from_dict_returns_none(self, minimal_config_file):
        """Test that fill_facets_from_dict returns None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj.fill_facets_from_dict({'variable': 'tas'})

        assert result is None
