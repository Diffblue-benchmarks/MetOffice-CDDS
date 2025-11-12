# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the not_in_max_path method in cdds.deprecated.transfer.drs module.
"""
import pytest

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal configuration file for testing."""
    config_file = tmp_path / "test_minimal.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable|table_id|experiment_id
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
def config_with_extra_facets(tmp_path):
    """Create a configuration file with facets not in mass template."""
    config_file = tmp_path / "test_extra.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|frequency|realm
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


class TestNotInMaxPath:
    """Tests for not_in_max_path method."""

    def test_not_in_max_path_all_facets_in_max_path(self, minimal_config_file):
        """Test not_in_max_path when all facets are in max path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Define all facets in mass template
        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.not_in_max_path()

        # All facets included in max path, nothing left
        assert result == {}

    def test_not_in_max_path_with_partial_facets(self, minimal_config_file):
        """Test not_in_max_path when only some facets are defined."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Define only first two facets in mass template
        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.not_in_max_path()

        # table_id and experiment_id are not in max path (not defined yet)
        # But they're not in result because they're not defined
        assert result == {}

    def test_not_in_max_path_with_middle_facet_missing(self, minimal_config_file):
        """Test not_in_max_path when a middle facet is missing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Define variable and experiment_id, but not table_id
        # mass template: project|variable|table_id|experiment_id
        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'experiment_id': 'historical'
        })

        result = drs_obj.not_in_max_path()

        # Max path stops at table_id, so experiment_id can't be in max path
        assert result == {'experiment_id': 'historical'}

    def test_not_in_max_path_with_facets_not_in_mass_template(self, config_with_extra_facets):
        """Test not_in_max_path with facets not in mass template."""
        cfg = config.Config(config_with_extra_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # mass template is: project|variable
        # Define those plus extra facets
        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'frequency': 'mon',
            'realm': 'atmos'
        })

        result = drs_obj.not_in_max_path()

        # frequency and realm are not in mass template at all, so excluded from result
        # All mass template facets are in max path
        assert result == {}

    def test_not_in_max_path_returns_dict(self, minimal_config_file):
        """Test that not_in_max_path returns a dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.not_in_max_path()

        assert isinstance(result, dict)

    def test_not_in_max_path_with_first_facet_missing(self, tmp_path):
        """Test not_in_max_path when first facet in mass template is missing."""
        config_file = tmp_path / "test_first_missing.cfg"
        config_content = """[TestProject]
valid = variable|table_id|experiment_id
name = variable|table_id
dataset_id = variable
mass = variable|table_id|experiment_id
pattern = variable|table_id
local = variable

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Define later facets but not first
        drs_obj.fill_facets_from_dict({
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.not_in_max_path()

        # Max path stops at variable (first facet), so table_id and experiment_id not in max path
        assert result == {
            'table_id': 'Amon',
            'experiment_id': 'historical'
        }

    def test_not_in_max_path_with_cmip6_all_defined(self, cmip6_config_file):
        """Test not_in_max_path with CMIP6 config and all facets defined."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'grid': 'gn'
        })

        result = drs_obj.not_in_max_path()

        # All mass template facets defined, nothing left
        assert result == {}

    def test_not_in_max_path_with_cmip6_partial(self, cmip6_config_file):
        """Test not_in_max_path with CMIP6 config and partial facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # mass template: project|institute|source_id|experiment_id|variant_label|table_id|grid
        # Define up to experiment_id, skip variant_label, but define table_id and grid
        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'table_id': 'Amon',
            'grid': 'gn'
        })

        result = drs_obj.not_in_max_path()

        # Max path stops at variant_label, so table_id and grid not in max path
        assert result == {
            'table_id': 'Amon',
            'grid': 'gn'
        }

    def test_not_in_max_path_consistent_for_same_input(self, minimal_config_file):
        """Test that not_in_max_path returns consistent results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'experiment_id': 'historical'
        })

        result1 = drs_obj.not_in_max_path()
        result2 = drs_obj.not_in_max_path()

        assert result1 == result2

    def test_not_in_max_path_after_facet_update(self, minimal_config_file):
        """Test not_in_max_path after updating facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Start with gap
        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'experiment_id': 'historical'
        })
        result1 = drs_obj.not_in_max_path()

        # Fill the gap
        drs_obj.fill_facets_from_dict({'table_id': 'Amon'}, update=True)
        result2 = drs_obj.not_in_max_path()

        # First: experiment_id not in max path
        assert result1 == {'experiment_id': 'historical'}
        # After filling gap: all in max path
        assert result2 == {}

    def test_not_in_max_path_does_not_modify_object(self, minimal_config_file):
        """Test that calling not_in_max_path doesn't modify the object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'experiment_id': 'historical'
        })

        original_facets = dict(drs_obj.facets)

        result = drs_obj.not_in_max_path()

        assert drs_obj.facets == original_facets

    def test_not_in_max_path_excludes_non_mass_facets(self, config_with_extra_facets):
        """Test that facets not in mass template are excluded from result."""
        cfg = config.Config(config_with_extra_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # mass template: project|variable
        # Define extra facets plus gap in mass template
        drs_obj.fill_facets_from_dict({
            'table_id': 'Amon',
            'frequency': 'mon',
            'realm': 'atmos'
        })

        result = drs_obj.not_in_max_path()

        # variable not defined, so nothing after it is in max path
        # But table_id is in mass template, so it should be in result
        # Actually, table_id is NOT in mass template (only project|variable)
        # So result should be empty
        assert result == {}

    def test_not_in_max_path_empty_when_no_facets_defined(self, minimal_config_file):
        """Test not_in_max_path when no facets are defined."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({})

        result = drs_obj.not_in_max_path()

        # No facets defined, so nothing can be "not in max path"
        assert result == {}

    def test_not_in_max_path_with_only_predefined_facets(self, minimal_config_file):
        """Test not_in_max_path when only predefined facets are defined."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Only predefined 'project' is defined
        drs_obj.fill_facets_from_dict({})

        result = drs_obj.not_in_max_path()

        # Project is first in mass template and defined, so it's in max path
        # No other facets defined, so result is empty
        assert result == {}

    def test_not_in_max_path_with_all_after_gap(self, minimal_config_file):
        """Test not_in_max_path with all facets after gap defined."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # mass template: project|variable|table_id|experiment_id
        # Skip variable, define rest
        drs_obj.fill_facets_from_dict({
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.not_in_max_path()

        # Max path stops at variable, so table_id and experiment_id not in max path
        assert result == {
            'table_id': 'Amon',
            'experiment_id': 'historical'
        }

    def test_not_in_max_path_purpose_for_filtering(self, minimal_config_file):
        """Test not_in_max_path's intended purpose for filtering."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Define some facets with gap
        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'experiment_id': 'historical'
        })

        max_path = drs_obj.mass_max_path()
        not_in_max = drs_obj.not_in_max_path()

        # max_path gives path to query: 'TestProject/tas'
        # not_in_max gives facets to filter on: {'experiment_id': 'historical'}
        assert max_path == 'TestProject/tas'
        assert not_in_max == {'experiment_id': 'historical'}
        # In real use: query "TestProject/tas/*" and filter results by experiment_id

    def test_not_in_max_path_returns_copy_not_reference(self, minimal_config_file):
        """Test that not_in_max_path returns a copy, not reference."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'experiment_id': 'historical'
        })

        result = drs_obj.not_in_max_path()

        # Modify the result
        result['new_key'] = 'new_value'

        # Original facets should be unchanged
        assert 'new_key' not in drs_obj.facets

    def test_not_in_max_path_with_single_facet_missing(self, minimal_config_file):
        """Test not_in_max_path with single facet missing in sequence."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # mass template: project|variable|table_id|experiment_id
        # Define all except table_id
        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'experiment_id': 'historical'
        })

        result = drs_obj.not_in_max_path()

        # Only experiment_id is after the gap
        assert result == {'experiment_id': 'historical'}
        assert len(result) == 1

    def test_not_in_max_path_with_multiple_facets_after_gap(self, tmp_path):
        """Test not_in_max_path with multiple facets after gap."""
        config_file = tmp_path / "test_multi_after.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|variant_label|grid
name = variable|table_id
dataset_id = project|variable
mass = project|variable|table_id|experiment_id|variant_label|grid
pattern = variable|table_id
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

        # Skip table_id, define rest
        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'grid': 'gn'
        })

        result = drs_obj.not_in_max_path()

        # All facets after table_id are not in max path
        assert result == {
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'grid': 'gn'
        }

    def test_not_in_max_path_with_only_last_facet_missing(self, minimal_config_file):
        """Test not_in_max_path when only last facet is missing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Define all except last
        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon'
        })

        result = drs_obj.not_in_max_path()

        # All defined facets are in max path
        assert result == {}

    def test_not_in_max_path_preserves_facet_values(self, minimal_config_file):
        """Test that not_in_max_path preserves original facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'experiment_id': 'historical-special'
        })

        result = drs_obj.not_in_max_path()

        # Value should be preserved exactly
        assert result['experiment_id'] == 'historical-special'

    def test_not_in_max_path_empty_dict_vs_none(self, minimal_config_file):
        """Test that not_in_max_path returns empty dict, not None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.not_in_max_path()

        # Should be empty dict, not None
        assert result == {}
        assert result is not None
        assert isinstance(result, dict)
