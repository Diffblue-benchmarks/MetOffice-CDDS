# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the dataset_id method in cdds.deprecated.transfer.drs module.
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
def config_with_multiple_dataset_id_facets(tmp_path):
    """Create a configuration file with multiple facets in dataset_id template."""
    config_file = tmp_path / "test_multi_dataset_id.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id
name = variable|table_id
dataset_id = project|variable|table_id|experiment_id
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


class TestDatasetId:
    """Tests for dataset_id method."""

    def test_dataset_id_basic(self, minimal_config_file):
        """Test basic dataset_id with two facets in dataset_id template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.dataset_id()

        # dataset_id template is "project|variable", project is predefined as 'TestProject'
        assert result == 'TestProject.tas'

    def test_dataset_id_with_multiple_facets(self, config_with_multiple_dataset_id_facets):
        """Test dataset_id with multiple facets in dataset_id template."""
        cfg = config.Config(config_with_multiple_dataset_id_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.dataset_id()

        assert result == 'TestProject.tas.Amon.historical'

    def test_dataset_id_with_missing_facet_raises_exception(self, config_with_multiple_dataset_id_facets):
        """Test that missing required facet raises DrsException."""
        cfg = config.Config(config_with_multiple_dataset_id_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill only some facets, missing 'experiment_id'
        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.dataset_id()

        assert "Missing facet experiment_id needed to build path" in str(exc_info.value)

    def test_dataset_id_with_cmip6_config(self, cmip6_config_file):
        """Test dataset_id with CMIP6-style configuration."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon'
        })

        result = drs_obj.dataset_id()

        # dataset_id template: project|institute|source_id|experiment_id|table_id|variant_label
        # project='CMIP6', institute='MOHC' (predefined)
        assert result == 'CMIP6.MOHC.HadGEM3-GC31-LL.historical.Amon.r1i1p1f1'

    def test_dataset_id_returns_string(self, minimal_config_file):
        """Test that dataset_id returns a string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.dataset_id()

        assert isinstance(result, str)

    def test_dataset_id_uses_dots(self, config_with_multiple_dataset_id_facets):
        """Test that dataset_id uses dots as separators."""
        cfg = config.Config(config_with_multiple_dataset_id_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.dataset_id()

        # Dataset IDs use dots
        assert '.' in result
        assert '/' not in result
        assert result.count('.') == 3  # 4 facets = 3 dots

    def test_dataset_id_with_special_characters_in_facets(self, minimal_config_file):
        """Test dataset_id with special characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas-mean'})

        result = drs_obj.dataset_id()

        assert result == 'TestProject.tas-mean'

    def test_dataset_id_with_numbers_in_facets(self, minimal_config_file):
        """Test dataset_id with numbers in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas201501'})

        result = drs_obj.dataset_id()

        assert result == 'TestProject.tas201501'

    def test_dataset_id_consistent_for_same_input(self, minimal_config_file):
        """Test that dataset_id returns consistent results for same input."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result1 = drs_obj.dataset_id()
        result2 = drs_obj.dataset_id()

        assert result1 == result2

    def test_dataset_id_after_facet_update(self, config_with_multiple_dataset_id_facets):
        """Test dataset_id after updating facets."""
        cfg = config.Config(config_with_multiple_dataset_id_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result1 = drs_obj.dataset_id()

        # Update facets
        drs_obj.fill_facets_from_dict({'experiment_id': 'piControl'}, update=True)

        result2 = drs_obj.dataset_id()

        assert result1 == 'TestProject.tas.Amon.historical'
        assert result2 == 'TestProject.tas.Amon.piControl'

    def test_dataset_id_facet_order_matches_template(self, config_with_multiple_dataset_id_facets):
        """Test that facets are ordered according to dataset_id template."""
        cfg = config.Config(config_with_multiple_dataset_id_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill facets in different order than template
        drs_obj.fill_facets_from_dict({
            'experiment_id': 'historical',
            'variable': 'tas',
            'table_id': 'Amon'
        })

        result = drs_obj.dataset_id()

        # Order should match template: project|variable|table_id|experiment_id
        assert result == 'TestProject.tas.Amon.historical'

    def test_dataset_id_with_predefined_facets_in_template(self, cmip6_config_file):
        """Test dataset_id when template includes predefined facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Don't need to fill project or institute - they're predefined
        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon'
        })

        result = drs_obj.dataset_id()

        # project='CMIP6', institute='MOHC' should be first
        assert result.startswith('CMIP6.MOHC.')

    def test_dataset_id_with_only_predefined_facets(self, tmp_path):
        """Test dataset_id when only predefined facets are in template."""
        config_file = tmp_path / "test_predefined_only.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
dataset_id = project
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
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({})

        result = drs_obj.dataset_id()

        assert result == 'TestProject'

    def test_dataset_id_with_unicode_characters(self, minimal_config_file):
        """Test dataset_id with unicode characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tås'})

        result = drs_obj.dataset_id()

        assert result == 'TestProject.tås'

    def test_dataset_id_does_not_modify_object(self, minimal_config_file):
        """Test that calling dataset_id doesn't modify the object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        original_facets = dict(drs_obj.facets)

        result = drs_obj.dataset_id()

        assert drs_obj.facets == original_facets

    def test_dataset_id_single_facet_in_template(self, tmp_path):
        """Test dataset_id with single facet in template."""
        config_file = tmp_path / "test_single.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
dataset_id = variable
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
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.dataset_id()

        # Single facet, no dots
        assert result == 'tas'
        assert '.' not in result

    def test_dataset_id_with_underscores_in_facets(self, minimal_config_file):
        """Test dataset_id with underscores in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas_mean_annual'})

        result = drs_obj.dataset_id()

        assert result == 'TestProject.tas_mean_annual'

    def test_dataset_id_with_dots_in_facets(self, minimal_config_file):
        """Test dataset_id with dots in facet values (should not be confused with separator)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas.v1.0'})

        result = drs_obj.dataset_id()

        # Dots within facet values are preserved
        assert result == 'TestProject.tas.v1.0'
        # Total dots: 1 separator + 2 within variable = 3
        assert result.count('.') == 3

    def test_dataset_id_different_from_mass_dir_structure(self, tmp_path):
        """Test that dataset_id can have different structure from mass_dir."""
        config_file = tmp_path / "test_different.cfg"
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
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        dataset_id_result = drs_obj.dataset_id()
        mass_dir_result = drs_obj.mass_dir()

        # dataset_id has fewer facets than mass_dir
        assert dataset_id_result == 'TestProject.tas'
        assert mass_dir_result == 'TestProject/tas/Amon/historical'

    def test_dataset_id_with_many_facets(self, tmp_path):
        """Test dataset_id with many facets (long ID)."""
        config_file = tmp_path / "test_long.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|variant_label|grid|frequency
name = variable|table_id
dataset_id = project|variable|table_id|experiment_id|variant_label|grid|frequency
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

        result = drs_obj.dataset_id()

        assert result == 'TestProject.tas.Amon.historical.r1i1p1f1.gn.mon'
        assert result.count('.') == 6  # 7 facets = 6 dots

    def test_dataset_id_empty_result_impossible(self, tmp_path):
        """Test that dataset_id always returns non-empty string if no exception."""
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

        result = drs_obj.dataset_id()

        assert result != ''
        assert len(result) > 0

    def test_dataset_id_matches_drs_convention(self, cmip6_config_file):
        """Test that dataset_id follows DRS convention (dot-separated)."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon'
        })

        result = drs_obj.dataset_id()

        # DRS dataset IDs use dot notation, not slash or underscore
        assert '.' in result
        assert '/' not in result
        # Underscores might be within facet values, but separators are dots
        parts = result.split('.')
        assert len(parts) == 6  # 6 facets in template

    def test_dataset_id_with_hyphens_in_facets(self, minimal_config_file):
        """Test dataset_id with hyphens in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas-daily-mean'})

        result = drs_obj.dataset_id()

        assert result == 'TestProject.tas-daily-mean'
