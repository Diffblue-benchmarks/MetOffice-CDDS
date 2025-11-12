# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the mass_dir method in cdds.deprecated.transfer.drs module.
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
def config_with_multiple_mass_facets(tmp_path):
    """Create a configuration file with multiple facets in mass template."""
    config_file = tmp_path / "test_multi_mass.cfg"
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


class TestMassDir:
    """Tests for mass_dir method."""

    def test_mass_dir_basic(self, minimal_config_file):
        """Test basic mass_dir with two facets in mass template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.mass_dir()

        # mass template is "project|variable", project is predefined as 'TestProject'
        assert result == 'TestProject/tas'

    def test_mass_dir_with_multiple_facets(self, config_with_multiple_mass_facets):
        """Test mass_dir with multiple facets in mass template."""
        cfg = config.Config(config_with_multiple_mass_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.mass_dir()

        assert result == 'TestProject/tas/Amon/historical'

    def test_mass_dir_with_missing_facet_raises_exception(self, config_with_multiple_mass_facets):
        """Test that missing required facet raises DrsException."""
        cfg = config.Config(config_with_multiple_mass_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill only some facets, missing 'experiment_id'
        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.mass_dir()

        assert "Missing facet experiment_id needed to build path" in str(exc_info.value)

    def test_mass_dir_with_cmip6_config(self, cmip6_config_file):
        """Test mass_dir with CMIP6-style configuration."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'grid': 'gn'
        })

        result = drs_obj.mass_dir()

        # mass template: project|institute|source_id|experiment_id|variant_label|table_id|grid
        # project='CMIP6', institute='MOHC' (predefined)
        assert result == 'CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn'

    def test_mass_dir_returns_string(self, minimal_config_file):
        """Test that mass_dir returns a string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.mass_dir()

        assert isinstance(result, str)

    def test_mass_dir_uses_forward_slashes(self, config_with_multiple_mass_facets):
        """Test that mass_dir uses forward slashes (MASS convention)."""
        cfg = config.Config(config_with_multiple_mass_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.mass_dir()

        # MASS paths always use forward slashes
        assert '/' in result
        assert '\\' not in result

    def test_mass_dir_with_special_characters_in_facets(self, minimal_config_file):
        """Test mass_dir with special characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas-mean'})

        result = drs_obj.mass_dir()

        assert result == 'TestProject/tas-mean'

    def test_mass_dir_with_numbers_in_facets(self, minimal_config_file):
        """Test mass_dir with numbers in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas201501'})

        result = drs_obj.mass_dir()

        assert result == 'TestProject/tas201501'

    def test_mass_dir_consistent_for_same_input(self, minimal_config_file):
        """Test that mass_dir returns consistent results for same input."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result1 = drs_obj.mass_dir()
        result2 = drs_obj.mass_dir()

        assert result1 == result2

    def test_mass_dir_after_facet_update(self, config_with_multiple_mass_facets):
        """Test mass_dir after updating facets."""
        cfg = config.Config(config_with_multiple_mass_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result1 = drs_obj.mass_dir()

        # Update facets
        drs_obj.fill_facets_from_dict({'experiment_id': 'piControl'}, update=True)

        result2 = drs_obj.mass_dir()

        assert result1 == 'TestProject/tas/Amon/historical'
        assert result2 == 'TestProject/tas/Amon/piControl'

    def test_mass_dir_facet_order_matches_template(self, config_with_multiple_mass_facets):
        """Test that facets are ordered according to mass template."""
        cfg = config.Config(config_with_multiple_mass_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill facets in different order than template
        drs_obj.fill_facets_from_dict({
            'experiment_id': 'historical',
            'variable': 'tas',
            'table_id': 'Amon'
        })

        result = drs_obj.mass_dir()

        # Order should match template: project|variable|table_id|experiment_id
        assert result == 'TestProject/tas/Amon/historical'

    def test_mass_dir_with_predefined_facets_in_mass_template(self, cmip6_config_file):
        """Test mass_dir when mass template includes predefined facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Don't need to fill project, institute, or activity_id - they're predefined
        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'grid': 'gn'
        })

        result = drs_obj.mass_dir()

        # project='CMIP6', institute='MOHC' should be first in path
        assert result.startswith('CMIP6/MOHC/')

    def test_mass_dir_with_only_predefined_facets(self, tmp_path):
        """Test mass_dir when only predefined facets are in mass template."""
        config_file = tmp_path / "test_predefined_only.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project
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

        drs_obj.fill_facets_from_dict({})

        result = drs_obj.mass_dir()

        assert result == 'TestProject'

    def test_mass_dir_with_unicode_characters(self, minimal_config_file):
        """Test mass_dir with unicode characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tås'})

        result = drs_obj.mass_dir()

        assert result == 'TestProject/tås'

    def test_mass_dir_does_not_modify_object(self, minimal_config_file):
        """Test that calling mass_dir doesn't modify the object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        original_facets = dict(drs_obj.facets)

        result = drs_obj.mass_dir()

        assert drs_obj.facets == original_facets

    def test_mass_dir_no_leading_slash(self, minimal_config_file):
        """Test that mass_dir doesn't include leading slash."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.mass_dir()

        # MASS paths returned by this method don't include leading slash
        assert not result.startswith('/')

    def test_mass_dir_no_trailing_slash(self, minimal_config_file):
        """Test that mass_dir doesn't include trailing slash."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.mass_dir()

        # MASS paths don't include trailing slash
        assert not result.endswith('/')

    def test_mass_dir_with_deep_nesting(self, tmp_path):
        """Test mass_dir with many facets (deep directory structure)."""
        config_file = tmp_path / "test_deep.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|variant_label|grid|frequency
name = variable|table_id
dataset_id = project|variable
mass = project|variable|table_id|experiment_id|variant_label|grid|frequency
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

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'grid': 'gn',
            'frequency': 'mon'
        })

        result = drs_obj.mass_dir()

        assert result == 'TestProject/tas/Amon/historical/r1i1p1f1/gn/mon'

    def test_mass_dir_single_facet_in_template(self, tmp_path):
        """Test mass_dir with single facet in mass template."""
        config_file = tmp_path / "test_single.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = variable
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

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.mass_dir()

        # Single facet, no slashes
        assert result == 'tas'
        assert '/' not in result

    def test_mass_dir_with_underscores_in_facets(self, minimal_config_file):
        """Test mass_dir with underscores in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas_mean_annual'})

        result = drs_obj.mass_dir()

        assert result == 'TestProject/tas_mean_annual'

    def test_mass_dir_with_dots_in_facets(self, minimal_config_file):
        """Test mass_dir with dots in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas.v1.0'})

        result = drs_obj.mass_dir()

        assert result == 'TestProject/tas.v1.0'

    def test_mass_dir_different_from_local_dir_structure(self, tmp_path):
        """Test that mass_dir can have different structure from local_dir."""
        config_file = tmp_path / "test_different.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id|experiment_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = variable|table_id|experiment_id

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        mass_result = drs_obj.mass_dir()
        local_result = drs_obj.local_dir('/data')

        # MASS has fewer levels than local
        assert mass_result == 'TestProject/tas'
        assert local_result == '/data/tas/Amon/historical'
        assert mass_result.count('/') < local_result.count('/')

    def test_mass_dir_empty_result_impossible(self, tmp_path):
        """Test that mass_dir always returns non-empty string if no exception."""
        # If there are facets in the template, they must be filled
        # If template is empty (no facets), we'd need a config with empty mass template
        # which is unlikely to be valid, so we test with at least one facet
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

        result = drs_obj.mass_dir()

        assert result != ''
        assert len(result) > 0
