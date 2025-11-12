# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the mass_max_path method in cdds.deprecated.transfer.drs module.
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


class TestMassMaxPath:
    """Tests for mass_max_path method."""

    def test_mass_max_path_with_all_facets_defined(self, minimal_config_file):
        """Test mass_max_path when all facets in mass template are defined."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.mass_max_path()

        # All facets defined: project|variable|table_id|experiment_id
        assert result == 'TestProject/tas/Amon/historical'

    def test_mass_max_path_with_partial_facets(self, minimal_config_file):
        """Test mass_max_path when only some facets are defined."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Only define first two facets in mass template
        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.mass_max_path()

        # Should stop after variable (table_id not defined)
        assert result == 'TestProject/tas'

    def test_mass_max_path_with_only_predefined_facets(self, minimal_config_file):
        """Test mass_max_path when only predefined facets are defined."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Don't fill any facets except predefined 'project'
        drs_obj.fill_facets_from_dict({})

        result = drs_obj.mass_max_path()

        # Should include only project (stops at variable which isn't defined)
        assert result == 'TestProject'

    def test_mass_max_path_stops_at_first_missing_facet(self, minimal_config_file):
        """Test that mass_max_path stops at first missing facet."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Define first and third facets, but not second
        # mass template: project|variable|table_id|experiment_id
        drs_obj.fill_facets_from_dict({'experiment_id': 'historical'})

        result = drs_obj.mass_max_path()

        # Should stop at variable (second facet) even though experiment_id is defined
        assert result == 'TestProject'

    def test_mass_max_path_with_middle_facet_missing(self, minimal_config_file):
        """Test mass_max_path when a middle facet is missing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Define variable and experiment_id, but not table_id
        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'experiment_id': 'historical'
        })

        result = drs_obj.mass_max_path()

        # Should stop at table_id (not defined)
        assert result == 'TestProject/tas'

    def test_mass_max_path_with_cmip6_all_defined(self, cmip6_config_file):
        """Test mass_max_path with CMIP6 config and all facets defined."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'grid': 'gn'
        })

        result = drs_obj.mass_max_path()

        # All facets defined
        assert result == 'CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn'

    def test_mass_max_path_with_cmip6_partial(self, cmip6_config_file):
        """Test mass_max_path with CMIP6 config and partial facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Define only some facets
        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical'
        })

        result = drs_obj.mass_max_path()

        # Should stop at variant_label (not defined)
        assert result == 'CMIP6/MOHC/HadGEM3-GC31-LL/historical'

    def test_mass_max_path_returns_string(self, minimal_config_file):
        """Test that mass_max_path returns a string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.mass_max_path()

        assert isinstance(result, str)

    def test_mass_max_path_uses_forward_slashes(self, minimal_config_file):
        """Test that mass_max_path uses forward slashes."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon'
        })

        result = drs_obj.mass_max_path()

        assert '/' in result
        assert '\\' not in result

    def test_mass_max_path_no_leading_slash(self, minimal_config_file):
        """Test that mass_max_path doesn't include leading slash."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.mass_max_path()

        assert not result.startswith('/')

    def test_mass_max_path_no_trailing_slash(self, minimal_config_file):
        """Test that mass_max_path doesn't include trailing slash."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.mass_max_path()

        assert not result.endswith('/')

    def test_mass_max_path_consistent_for_same_input(self, minimal_config_file):
        """Test that mass_max_path returns consistent results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result1 = drs_obj.mass_max_path()
        result2 = drs_obj.mass_max_path()

        assert result1 == result2

    def test_mass_max_path_after_facet_update(self, minimal_config_file):
        """Test mass_max_path after updating facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        result1 = drs_obj.mass_max_path()

        # Add more facets
        drs_obj.fill_facets_from_dict({'table_id': 'Amon'}, update=True)
        result2 = drs_obj.mass_max_path()

        # Path should be longer with more facets
        assert result1 == 'TestProject/tas'
        assert result2 == 'TestProject/tas/Amon'
        assert len(result2) > len(result1)

    def test_mass_max_path_equals_mass_dir_when_all_defined(self, minimal_config_file):
        """Test that mass_max_path equals mass_dir when all facets defined."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        max_path = drs_obj.mass_max_path()
        mass_dir_path = drs_obj.mass_dir()

        # When all facets defined, they should be equal
        assert max_path == mass_dir_path

    def test_mass_max_path_shorter_than_mass_dir_when_partial(self, minimal_config_file):
        """Test that mass_max_path is shorter than mass_dir when facets missing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        max_path_full = drs_obj.mass_max_path()

        # Remove a facet
        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        max_path_partial = drs_obj.mass_max_path()

        assert len(max_path_partial) < len(max_path_full)
        assert max_path_full.startswith(max_path_partial)

    def test_mass_max_path_with_special_characters(self, minimal_config_file):
        """Test mass_max_path with special characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas-mean'})

        result = drs_obj.mass_max_path()

        assert result == 'TestProject/tas-mean'

    def test_mass_max_path_with_numbers(self, minimal_config_file):
        """Test mass_max_path with numbers in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas201501'})

        result = drs_obj.mass_max_path()

        assert result == 'TestProject/tas201501'

    def test_mass_max_path_with_unicode(self, minimal_config_file):
        """Test mass_max_path with unicode characters."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tås'})

        result = drs_obj.mass_max_path()

        assert result == 'TestProject/tås'

    def test_mass_max_path_does_not_modify_object(self, minimal_config_file):
        """Test that calling mass_max_path doesn't modify the object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        original_facets = dict(drs_obj.facets)

        result = drs_obj.mass_max_path()

        assert drs_obj.facets == original_facets

    def test_mass_max_path_empty_when_no_facets(self, tmp_path):
        """Test mass_max_path when no facets are defined (not even predefined)."""
        # This is a tricky case - need a config with no predefined facets in mass template
        config_file = tmp_path / "test_no_predefined.cfg"
        config_content = """[TestProject]
valid = variable|table_id
name = variable|table_id
dataset_id = variable
mass = variable|table_id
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

        # Don't fill any facets
        drs_obj.fill_facets_from_dict({})

        result = drs_obj.mass_max_path()

        # No facets defined, should return empty string
        assert result == ''

    def test_mass_max_path_single_facet_defined(self, tmp_path):
        """Test mass_max_path with only single facet defined."""
        config_file = tmp_path / "test_single.cfg"
        config_content = """[TestProject]
valid = variable
name = variable
dataset_id = variable
mass = variable
pattern = variable
local = variable

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.mass_max_path()

        # Single facet, no slashes
        assert result == 'tas'
        assert '/' not in result

    def test_mass_max_path_follows_mass_template_order(self, minimal_config_file):
        """Test that mass_max_path follows mass template order."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill facets in different order than template
        drs_obj.fill_facets_from_dict({
            'experiment_id': 'historical',
            'variable': 'tas',
            'table_id': 'Amon'
        })

        result = drs_obj.mass_max_path()

        # Order should match template: project|variable|table_id|experiment_id
        assert result == 'TestProject/tas/Amon/historical'

    def test_mass_max_path_purpose_for_wildcards(self, minimal_config_file):
        """Test mass_max_path's intended purpose for MASS wildcard queries."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Define first few facets
        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        max_path = drs_obj.mass_max_path()

        # max_path gives longest path without wildcard
        # Can then append wildcard: max_path + "/*"
        assert max_path == 'TestProject/tas/Amon'
        # In real use: would query "TestProject/tas/Amon/*" on MASS

    def test_mass_max_path_with_gap_in_facets(self, minimal_config_file):
        """Test mass_max_path with gap in defined facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Define first, skip second, define third
        # mass template: project|variable|table_id|experiment_id
        drs_obj.fill_facets_from_dict({
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.mass_max_path()

        # Should stop at variable (not defined)
        assert result == 'TestProject'

    def test_mass_max_path_can_be_empty(self, tmp_path):
        """Test that mass_max_path can return empty string."""
        config_file = tmp_path / "test_empty.cfg"
        config_content = """[TestProject]
valid = variable
name = variable
dataset_id = variable
mass = variable
pattern = variable
local = variable

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Don't fill variable
        drs_obj.fill_facets_from_dict({})

        result = drs_obj.mass_max_path()

        # First facet (variable) not defined, return empty
        assert result == ''

    def test_mass_max_path_incremental_building(self, minimal_config_file):
        """Test mass_max_path grows as more facets are added."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Start with no facets
        drs_obj.fill_facets_from_dict({})
        result0 = drs_obj.mass_max_path()

        # Add first facet
        drs_obj.fill_facets_from_dict({'variable': 'tas'}, update=True)
        result1 = drs_obj.mass_max_path()

        # Add second facet
        drs_obj.fill_facets_from_dict({'table_id': 'Amon'}, update=True)
        result2 = drs_obj.mass_max_path()

        # Add third facet
        drs_obj.fill_facets_from_dict({'experiment_id': 'historical'}, update=True)
        result3 = drs_obj.mass_max_path()

        # Each should be longer than the previous
        assert result0 == 'TestProject'
        assert result1 == 'TestProject/tas'
        assert result2 == 'TestProject/tas/Amon'
        assert result3 == 'TestProject/tas/Amon/historical'
        assert len(result0) < len(result1) < len(result2) < len(result3)
