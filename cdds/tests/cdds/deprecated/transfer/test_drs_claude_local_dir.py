# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the local_dir method in cdds.deprecated.transfer.drs module.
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
def config_with_base_dir(tmp_path):
    """Create a configuration file with base_dir in local section."""
    config_file = tmp_path / "test_base_dir.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = variable|table_id

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
base_dir = data
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_multiple_local_facets(tmp_path):
    """Create a configuration file with multiple facets in local template."""
    config_file = tmp_path / "test_multi_local.cfg"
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
base_dir = cmip6
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestLocalDir:
    """Tests for local_dir method."""

    def test_local_dir_basic(self, minimal_config_file):
        """Test basic local_dir with single facet in local template."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.local_dir('/data/climate')

        assert result == '/data/climate/tas'

    def test_local_dir_with_multiple_facets(self, config_with_multiple_local_facets):
        """Test local_dir with multiple facets in local template."""
        cfg = config.Config(config_with_multiple_local_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.local_dir('/data/climate')

        assert result == '/data/climate/tas/Amon/historical'

    def test_local_dir_with_base_dir(self, config_with_base_dir):
        """Test local_dir with base_dir defined in config."""
        cfg = config.Config(config_with_base_dir)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        result = drs_obj.local_dir('/data/climate')

        # base_dir 'data' should be appended after local template facets
        assert result == '/data/climate/tas/Amon/data'

    def test_local_dir_without_base_dir(self, minimal_config_file):
        """Test local_dir without base_dir in config."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.local_dir('/data/climate')

        # No base_dir, so just local template facets
        assert result == '/data/climate/tas'

    def test_local_dir_with_missing_facet_raises_exception(self, config_with_multiple_local_facets):
        """Test that missing required facet raises DrsException."""
        cfg = config.Config(config_with_multiple_local_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill only some facets, missing 'experiment_id'
        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.local_dir('/data/climate')

        assert "Missing facet experiment_id needed to build path" in str(exc_info.value)

    def test_local_dir_with_cmip6_config(self, cmip6_config_file):
        """Test local_dir with CMIP6-style configuration."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'variable': 'tas'
        })

        result = drs_obj.local_dir('/data/climate')

        # local template: activity_id|source_id|experiment_id|variant_label
        # activity_id is predefined as 'CMIP'
        # base_dir is 'cmip6'
        assert result == '/data/climate/CMIP/HadGEM3-GC31-LL/historical/r1i1p1f1/cmip6'

    def test_local_dir_with_trailing_slash_in_local_top(self, minimal_config_file):
        """Test local_dir with trailing slash in local_top."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.local_dir('/data/climate/')

        # os.path.join handles trailing slashes
        assert result == '/data/climate/tas'

    def test_local_dir_with_relative_local_top(self, minimal_config_file):
        """Test local_dir with relative path as local_top."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.local_dir('data/climate')

        assert result == 'data/climate/tas'

    def test_local_dir_with_current_directory_local_top(self, minimal_config_file):
        """Test local_dir with current directory as local_top."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.local_dir('.')

        assert result == './tas'

    def test_local_dir_returns_string(self, minimal_config_file):
        """Test that local_dir returns a string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.local_dir('/data/climate')

        assert isinstance(result, str)

    def test_local_dir_with_special_characters_in_facets(self, minimal_config_file):
        """Test local_dir with special characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas-mean'})

        result = drs_obj.local_dir('/data/climate')

        assert result == '/data/climate/tas-mean'

    def test_local_dir_with_special_characters_in_local_top(self, minimal_config_file):
        """Test local_dir with special characters in local_top."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.local_dir('/data/climate-data_v2')

        assert result == '/data/climate-data_v2/tas'

    def test_local_dir_with_empty_local_top(self, minimal_config_file):
        """Test local_dir with empty string as local_top."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.local_dir('')

        assert result == 'tas'

    def test_local_dir_uses_os_path_join(self, config_with_multiple_local_facets):
        """Test that local_dir uses os.path.join (platform-independent)."""
        cfg = config.Config(config_with_multiple_local_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.local_dir('/data')

        # Result should use forward slashes on Unix
        assert '/' in result
        assert result == '/data/tas/Amon/historical'

    def test_local_dir_with_predefined_facets_in_local_template(self, cmip6_config_file):
        """Test local_dir when local template includes predefined facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Don't need to fill activity_id, it's predefined as 'CMIP'
        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1'
        })

        result = drs_obj.local_dir('/data')

        # activity_id='CMIP' should be first in path
        assert result.startswith('/data/CMIP/')

    def test_local_dir_consistent_for_same_input(self, minimal_config_file):
        """Test that local_dir returns consistent results for same input."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result1 = drs_obj.local_dir('/data/climate')
        result2 = drs_obj.local_dir('/data/climate')

        assert result1 == result2

    def test_local_dir_different_local_tops(self, minimal_config_file):
        """Test local_dir with different local_top arguments."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result1 = drs_obj.local_dir('/data/climate1')
        result2 = drs_obj.local_dir('/data/climate2')

        assert result1 == '/data/climate1/tas'
        assert result2 == '/data/climate2/tas'
        assert result1 != result2

    def test_local_dir_after_facet_update(self, config_with_multiple_local_facets):
        """Test local_dir after updating facets."""
        cfg = config.Config(config_with_multiple_local_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result1 = drs_obj.local_dir('/data')

        # Update facets
        drs_obj.fill_facets_from_dict({'experiment_id': 'piControl'}, update=True)

        result2 = drs_obj.local_dir('/data')

        assert result1 == '/data/tas/Amon/historical'
        assert result2 == '/data/tas/Amon/piControl'

    def test_local_dir_with_numbers_in_facets(self, minimal_config_file):
        """Test local_dir with numbers in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas201501'})

        result = drs_obj.local_dir('/data')

        assert result == '/data/tas201501'

    def test_local_dir_facet_order_matches_template(self, config_with_multiple_local_facets):
        """Test that facets are ordered according to local template."""
        cfg = config.Config(config_with_multiple_local_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill facets in different order than template
        drs_obj.fill_facets_from_dict({
            'experiment_id': 'historical',
            'variable': 'tas',
            'table_id': 'Amon'
        })

        result = drs_obj.local_dir('/data')

        # Order should match template: variable|table_id|experiment_id
        assert result == '/data/tas/Amon/historical'

    def test_local_dir_with_deep_nesting(self, config_with_multiple_local_facets):
        """Test local_dir with deeply nested local_top."""
        cfg = config.Config(config_with_multiple_local_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        result = drs_obj.local_dir('/a/b/c/d/e/f/g')

        assert result == '/a/b/c/d/e/f/g/tas/Amon/historical'

    def test_local_dir_base_dir_is_last(self, config_with_base_dir):
        """Test that base_dir is appended after local template facets."""
        cfg = config.Config(config_with_base_dir)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        result = drs_obj.local_dir('/data')

        # base_dir 'data' should be last
        assert result.endswith('/data')
        assert result == '/data/tas/Amon/data'

    def test_local_dir_with_only_predefined_facets(self, tmp_path):
        """Test local_dir when only predefined facets are in local template."""
        config_file = tmp_path / "test_predefined_only.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = project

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

        result = drs_obj.local_dir('/data')

        assert result == '/data/TestProject'

    def test_local_dir_with_unicode_characters(self, minimal_config_file):
        """Test local_dir with unicode characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tås'})

        result = drs_obj.local_dir('/data')

        assert result == '/data/tås'

    def test_local_dir_does_not_modify_object(self, minimal_config_file):
        """Test that calling local_dir doesn't modify the object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        original_facets = dict(drs_obj.facets)

        result = drs_obj.local_dir('/data')

        assert drs_obj.facets == original_facets
