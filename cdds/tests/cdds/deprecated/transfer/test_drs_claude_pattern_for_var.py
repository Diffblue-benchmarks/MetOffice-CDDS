# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the pattern_for_var method in cdds.deprecated.transfer.drs module.
"""
import pytest
import re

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
def config_with_single_pattern_facet(tmp_path):
    """Create a configuration file with single facet in pattern template."""
    config_file = tmp_path / "test_single_pattern.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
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
def config_with_multiple_pattern_facets(tmp_path):
    """Create a configuration file with multiple facets in pattern template."""
    config_file = tmp_path / "test_multi_pattern.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|variant_label
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id|experiment_id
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


class TestPatternForVar:
    """Tests for pattern_for_var method."""

    def test_pattern_for_var_basic(self, minimal_config_file):
        """Test basic pattern_for_var with two facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        result = drs_obj.pattern_for_var()

        # pattern template is "variable|table_id"
        assert result == 'tas_Amon_*'

    def test_pattern_for_var_with_single_facet(self, config_with_single_pattern_facet):
        """Test pattern_for_var with single facet in pattern template."""
        cfg = config.Config(config_with_single_pattern_facet)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.pattern_for_var()

        assert result == 'tas_*'

    def test_pattern_for_var_with_multiple_facets(self, config_with_multiple_pattern_facets):
        """Test pattern_for_var with multiple facets in pattern template."""
        cfg = config.Config(config_with_multiple_pattern_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.pattern_for_var()

        assert result == 'tas_Amon_historical_*'

    def test_pattern_for_var_with_missing_facet_raises_exception(self, minimal_config_file):
        """Test that missing required facet raises DrsException."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill only some facets
        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.pattern_for_var()

        assert "Missing facet table_id needed to build path" in str(exc_info.value)

    def test_pattern_for_var_with_cmip6_config(self, cmip6_config_file):
        """Test pattern_for_var with CMIP6-style configuration."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon'
        })

        result = drs_obj.pattern_for_var()

        # CMIP6 pattern template: variable|table_id
        assert result == 'tas_Amon_*'

    def test_pattern_for_var_returns_string(self, minimal_config_file):
        """Test that pattern_for_var returns a string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        result = drs_obj.pattern_for_var()

        assert isinstance(result, str)

    def test_pattern_for_var_uses_underscores(self, config_with_multiple_pattern_facets):
        """Test that pattern_for_var uses underscores as separators."""
        cfg = config.Config(config_with_multiple_pattern_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.pattern_for_var()

        # Should use underscores
        assert '_' in result
        assert '/' not in result
        assert '.' not in result.replace('_*', '')  # Ignore the wildcard part

    def test_pattern_for_var_ends_with_wildcard(self, minimal_config_file):
        """Test that pattern_for_var ends with '_*'."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        result = drs_obj.pattern_for_var()

        assert result.endswith('_*')

    def test_pattern_for_var_consistent_for_same_input(self, minimal_config_file):
        """Test that pattern_for_var returns consistent results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        result1 = drs_obj.pattern_for_var()
        result2 = drs_obj.pattern_for_var()

        assert result1 == result2

    def test_pattern_for_var_after_facet_update(self, minimal_config_file):
        """Test pattern_for_var after updating facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})
        result1 = drs_obj.pattern_for_var()

        # Update facets
        drs_obj.fill_facets_from_dict({'variable': 'pr'}, update=True)
        result2 = drs_obj.pattern_for_var()

        assert result1 == 'tas_Amon_*'
        assert result2 == 'pr_Amon_*'

    def test_pattern_for_var_with_special_characters(self, minimal_config_file):
        """Test pattern_for_var with special characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas-mean', 'table_id': 'E3hr'})

        result = drs_obj.pattern_for_var()

        assert result == 'tas-mean_E3hr_*'

    def test_pattern_for_var_with_numbers(self, minimal_config_file):
        """Test pattern_for_var with numbers in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas201501', 'table_id': 'Amon'})

        result = drs_obj.pattern_for_var()

        assert result == 'tas201501_Amon_*'

    def test_pattern_for_var_with_unicode(self, minimal_config_file):
        """Test pattern_for_var with unicode characters."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tås', 'table_id': 'Amon'})

        result = drs_obj.pattern_for_var()

        assert result == 'tås_Amon_*'

    def test_pattern_for_var_does_not_modify_object(self, minimal_config_file):
        """Test that calling pattern_for_var doesn't modify the object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        original_facets = dict(drs_obj.facets)

        result = drs_obj.pattern_for_var()

        assert drs_obj.facets == original_facets

    def test_pattern_for_var_facet_order_matches_template(self, config_with_multiple_pattern_facets):
        """Test that facets are ordered according to pattern template."""
        cfg = config.Config(config_with_multiple_pattern_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill facets in different order than template
        drs_obj.fill_facets_from_dict({
            'experiment_id': 'historical',
            'variable': 'tas',
            'table_id': 'Amon'
        })

        result = drs_obj.pattern_for_var()

        # Order should match template: variable|table_id|experiment_id
        assert result == 'tas_Amon_historical_*'

    def test_pattern_for_var_matches_drs_filenames(self, minimal_config_file):
        """Test that pattern can match DRS filenames."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        pattern = drs_obj.pattern_for_var()

        # Convert wildcard pattern to regex for testing
        regex_pattern = pattern.replace('*', '.*')

        # Test against sample DRS filenames
        assert re.match(regex_pattern, 'tas_Amon_201501-201512.nc')
        assert re.match(regex_pattern, 'tas_Amon_HadGEM3_historical_r1i1p1f1.nc')
        assert not re.match(regex_pattern, 'pr_Amon_201501-201512.nc')

    def test_pattern_for_var_purpose_for_globbing(self, minimal_config_file):
        """Test pattern_for_var's intended purpose for file globbing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        pattern = drs_obj.pattern_for_var()

        # Pattern should be usable with glob
        # In real use: glob.glob(directory + "/" + pattern)
        assert pattern == 'tas_Amon_*'
        # Would match: tas_Amon_201501-201512.nc, tas_Amon_anything.nc

    def test_pattern_for_var_with_underscores_in_facets(self, minimal_config_file):
        """Test pattern_for_var with underscores in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas_mean', 'table_id': 'Amon'})

        result = drs_obj.pattern_for_var()

        # Underscores in facet values are preserved
        assert result == 'tas_mean_Amon_*'

    def test_pattern_for_var_distinguishes_from_similar_vars(self, minimal_config_file):
        """Test that pattern distinguishes between similar variable names."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})
        drs_obj2.fill_facets_from_dict({'variable': 'tasmax', 'table_id': 'Amon'})

        pattern1 = drs_obj1.pattern_for_var()
        pattern2 = drs_obj2.pattern_for_var()

        assert pattern1 == 'tas_Amon_*'
        assert pattern2 == 'tasmax_Amon_*'
        assert pattern1 != pattern2

    def test_pattern_for_var_includes_all_pattern_facets(self, config_with_multiple_pattern_facets):
        """Test that pattern includes all facets from pattern template."""
        cfg = config.Config(config_with_multiple_pattern_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1'  # Not in pattern template
        })

        result = drs_obj.pattern_for_var()

        # Should include only pattern template facets: variable|table_id|experiment_id
        assert result == 'tas_Amon_historical_*'
        # variant_label should not be included

    def test_pattern_for_var_wildcard_count(self, minimal_config_file):
        """Test that pattern has exactly one wildcard at the end."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        result = drs_obj.pattern_for_var()

        # Should have exactly one '*' at the end
        assert result.count('*') == 1
        assert result.endswith('*')

    def test_pattern_for_var_no_leading_underscore(self, config_with_single_pattern_facet):
        """Test that pattern doesn't have leading underscore."""
        cfg = config.Config(config_with_single_pattern_facet)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.pattern_for_var()

        assert not result.startswith('_')

    def test_pattern_for_var_matches_basename_only(self, minimal_config_file):
        """Test that pattern is for basenames, not full paths."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        result = drs_obj.pattern_for_var()

        # Should not contain path separators
        assert '/' not in result
        assert '\\' not in result

    def test_pattern_for_var_for_file_filtering(self, minimal_config_file):
        """Test pattern_for_var for filtering files in a directory."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        pattern = drs_obj.pattern_for_var()

        # Simulate filtering files
        files = [
            'tas_Amon_201501-201512.nc',
            'tas_Amon_201601-201612.nc',
            'pr_Amon_201501-201512.nc',
            'tas_day_201501-201512.nc'
        ]

        # Convert wildcard to regex
        regex_pattern = '^' + pattern.replace('*', '.*') + '$'

        matching_files = [f for f in files if re.match(regex_pattern, f)]

        # Should match only tas_Amon files
        assert len(matching_files) == 2
        assert 'tas_Amon_201501-201512.nc' in matching_files
        assert 'tas_Amon_201601-201612.nc' in matching_files

    def test_pattern_for_var_with_dots_in_facets(self, minimal_config_file):
        """Test pattern_for_var with dots in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas.v1.0', 'table_id': 'Amon'})

        result = drs_obj.pattern_for_var()

        # Dots in facet values should be preserved
        assert result == 'tas.v1.0_Amon_*'

    def test_pattern_for_var_empty_impossible(self, config_with_single_pattern_facet):
        """Test that pattern_for_var cannot return empty string."""
        cfg = config.Config(config_with_single_pattern_facet)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.pattern_for_var()

        # Should always have at least one facet + wildcard
        assert result != ''
        assert len(result) > 2  # At minimum: "x_*"
