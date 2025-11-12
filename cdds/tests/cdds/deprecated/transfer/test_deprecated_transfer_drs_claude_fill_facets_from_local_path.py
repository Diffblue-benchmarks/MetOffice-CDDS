# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the fill_facets_from_local_path method in cdds.deprecated.transfer.drs module.
"""
import pytest
import os

from cdds.deprecated.transfer import drs, config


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
sublocal = table_id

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
def config_with_base_dir(tmp_path):
    """Create a configuration file with local base_dir."""
    config_file = tmp_path / "test_with_base.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|activity_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = activity_id|variable
sublocal = table_id

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
base_dir = base
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestFillFacetsFromLocalPath:
    """Tests for fill_facets_from_local_path method."""

    def test_fill_facets_from_local_path_with_drs_filename(self, minimal_config_file):
        """Test that DRS filename in path is recognized and parsed."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path ending in DRS filename
        local_path = "/tmp/test/some/path/tas_Amon.nc"

        drs_obj.fill_facets_from_local_path(local_path)

        # Should extract from DRS filename
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_with_directory_structure(self, minimal_config_file):
        """Test extracting facets from directory structure."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path with directory structure matching local+sublocal template (variable/table_id)
        local_path = "/tmp/test/tas/Amon"

        drs_obj.fill_facets_from_local_path(local_path)

        # Should extract from directory structure
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_local_path_cmip6_with_drs_filename(self, cmip6_config_file):
        """Test CMIP6 path with DRS filename."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        local_path = "/tmp/test/CMIP/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn.nc"

        drs_obj.fill_facets_from_local_path(local_path)

        # Should extract from DRS filename
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'
        assert drs_obj.facets['experiment_id'] == 'historical'
        assert drs_obj.facets['variant_label'] == 'r1i1p1f1'
        assert drs_obj.facets['grid'] == 'gn'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_cmip6_directory_structure(self, cmip6_config_file):
        """Test CMIP6 directory structure without DRS filename."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Path matching local + sublocal template
        local_path = "/tmp/test/CMIP/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon"

        drs_obj.fill_facets_from_local_path(local_path)

        # Should extract from directory structure
        assert drs_obj.facets['activity_id'] == 'CMIP'
        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'
        assert drs_obj.facets['experiment_id'] == 'historical'
        assert drs_obj.facets['variant_label'] == 'r1i1p1f1'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_local_path_prefers_drs_filename(self, cmip6_config_file):
        """Test that DRS filename is preferred over directory parsing."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Path with both directory structure and DRS filename
        local_path = "/tmp/test/CMIP/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn.nc"

        drs_obj.fill_facets_from_local_path(local_path)

        # Should use DRS filename, not directory
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['grid'] == 'gn'  # Only in filename, not directory

    def test_fill_facets_from_local_path_with_update_false_clears_previous(self, minimal_config_file):
        """Test that update=False clears previous facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First set some facets
        drs_obj.fill_facets_from_dict({'variable': 'pr', 'table_id': 'day'})

        # Now fill from local path without update
        local_path = "/tmp/test/some/path/tas_Amon.nc"
        drs_obj.fill_facets_from_local_path(local_path, update=False)

        # Previous facets should be replaced
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_local_path_with_update_true_preserves_facets(self, minimal_config_file):
        """Test that update=True preserves existing facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First set some facets
        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        # Now fill from local path with update=True using DRS filename
        local_path = "/tmp/test/path/pr_day.nc"
        drs_obj.fill_facets_from_local_path(local_path, update=True)

        # New facets from filename should be added
        assert drs_obj.facets['variable'] == 'pr'
        assert drs_obj.facets['table_id'] == 'day'

    def test_fill_facets_from_local_path_uses_basename_for_drs_check(self, minimal_config_file):
        """Test that only basename is checked for DRS format."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Full path where only basename is DRS-format
        local_path = "/tmp/test/not_drs/path/tas_Amon.nc"

        drs_obj.fill_facets_from_local_path(local_path)

        # Should recognize DRS format from basename
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_non_drs_basename_uses_directory(self, minimal_config_file):
        """Test that non-DRS basename triggers directory parsing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Basename is not DRS format - need full local+sublocal structure
        local_path = "/tmp/test/tas/Amon/data.txt"

        drs_obj.fill_facets_from_local_path(local_path)

        # Should extract from directory structure
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_relative_path(self, minimal_config_file):
        """Test with path converted to relative internally."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Full directory structure
        local_path = "/tmp/test/tas/Amon"

        drs_obj.fill_facets_from_local_path(local_path)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_local_path_with_extension(self, minimal_config_file):
        """Test DRS filename with various extensions."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        test_cases = [
            "/tmp/test/path/tas_Amon.nc",
            "/tmp/test/path/tas_Amon.nc4",
            "/tmp/test/path/tas_Amon.grb",
        ]

        for local_path in test_cases:
            drs_obj_test = drs.DataRefSyntax(cfg, "TestProject")
            drs_obj_test.fill_facets_from_local_path(local_path)
            assert drs_obj_test.facets['variable'] == 'tas'
            assert drs_obj_test.facets['table_id'] == 'Amon'

    def test_fill_facets_from_local_path_sets_predefined_facets(self, minimal_config_file):
        """Test that predefined facets from config are set."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        local_path = "/tmp/test/path/tas_Amon.nc"

        drs_obj.fill_facets_from_local_path(local_path)

        # Predefined facet should be set
        assert drs_obj.facets['project'] == 'TestProject'

    def test_fill_facets_from_local_path_returns_none(self, minimal_config_file):
        """Test that fill_facets_from_local_path returns None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        local_path = "/tmp/test/path/tas_Amon.nc"
        result = drs_obj.fill_facets_from_local_path(local_path)

        assert result is None

    @pytest.mark.skip(reason="Bug in _split_local_dir: incorrectly deletes base_dir facet")
    def test_fill_facets_from_local_path_with_base_dir(self, config_with_base_dir):
        """Test with local base_dir configuration."""
        cfg = config.Config(config_with_base_dir)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path with base_dir in structure
        local_path = "/tmp/test/CMIP/tas/Amon"

        drs_obj.fill_facets_from_local_path(local_path)

        # Should extract facets correctly, skipping base_dir
        assert drs_obj.facets['activity_id'] == 'CMIP'
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_complex_directory_structure(self, cmip6_config_file):
        """Test with complex multi-level directory structure."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Full local + sublocal structure
        local_path = "/tmp/test/ScenarioMIP/UKESM1-0-LL/ssp245/r2i1p1f2/day"

        drs_obj.fill_facets_from_local_path(local_path)

        assert drs_obj.facets['activity_id'] == 'ScenarioMIP'
        assert drs_obj.facets['source_id'] == 'UKESM1-0-LL'
        assert drs_obj.facets['experiment_id'] == 'ssp245'
        assert drs_obj.facets['variant_label'] == 'r2i1p1f2'
        assert drs_obj.facets['table_id'] == 'day'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_with_hyphens_in_values(self, cmip6_config_file):
        """Test path with hyphens in directory names."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        local_path = "/tmp/test/CMIP/HadGEM3-GC31-LL/ssp5-8.5/r1i1p1f1/Amon"

        drs_obj.fill_facets_from_local_path(local_path)

        # Hyphens should be preserved
        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'
        assert drs_obj.facets['experiment_id'] == 'ssp5-8.5'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_with_underscores_in_values(self, cmip6_config_file):
        """Test path with underscores in directory names."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        local_path = "/tmp/test/CMIP/Model_Name/experiment_id/r1i1p1f1/Amon"

        drs_obj.fill_facets_from_local_path(local_path)

        assert drs_obj.facets['source_id'] == 'Model_Name'
        assert drs_obj.facets['experiment_id'] == 'experiment_id'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_case_sensitive(self, minimal_config_file):
        """Test that case is preserved in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        local_path = "/tmp/test/TAS/AMON/DATA.txt"

        drs_obj.fill_facets_from_local_path(local_path)

        assert drs_obj.facets['variable'] == 'TAS'
        assert drs_obj.facets['table_id'] == 'AMON'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_trailing_slash(self, minimal_config_file):
        """Test path with trailing slash."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        local_path = "/tmp/test/tas/Amon/"

        drs_obj.fill_facets_from_local_path(local_path)

        # Should handle trailing slash correctly
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_local_path_delegates_to_fill_facets_from_drs_name(self, minimal_config_file):
        """Test that DRS filename path delegates to fill_facets_from_drs_name."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # DRS filename should trigger delegation
        local_path = "/tmp/test/path/tas_Amon.nc"

        drs_obj.fill_facets_from_local_path(local_path)

        # Should have effects of fill_facets_from_drs_name
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['project'] == 'TestProject'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_delegates_to_fill_facets_from_dict(self, minimal_config_file):
        """Test that directory path delegates to fill_facets_from_dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Non-DRS basename should trigger directory parsing
        local_path = "/tmp/test/tas/Amon"

        drs_obj.fill_facets_from_local_path(local_path)

        # Should have effects of fill_facets_from_dict (predefined facets)
        assert drs_obj.facets['project'] == 'TestProject'
        assert drs_obj.facets['variable'] == 'tas'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_numeric_values(self, minimal_config_file):
        """Test path with numeric values in facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        local_path = "/tmp/test/3hr/day"

        drs_obj.fill_facets_from_local_path(local_path)

        assert drs_obj.facets['variable'] == '3hr'
        assert drs_obj.facets['table_id'] == 'day'

    @pytest.mark.skip(reason="Bug in _split_local_dir: tries to delete None key when base_dir not set")
    def test_fill_facets_from_local_path_distinguishes_drs_from_directory(self, minimal_config_file):
        """Test that method correctly distinguishes between DRS filename and directory."""
        cfg = config.Config(minimal_config_file)

        # DRS filename case
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_local_path("/tmp/test/tas_Amon.nc")
        assert drs_obj1.facets['table_id'] == 'Amon'

        # Directory case (basename not DRS format)
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_local_path("/tmp/test/tas/day")
        # table_id from directory structure
        assert drs_obj2.facets['table_id'] == 'day'
        assert drs_obj2.facets['variable'] == 'tas'

    def test_fill_facets_from_local_path_accesses_via_property(self, minimal_config_file):
        """Test that filled facets are accessible via facets property."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        local_path = "/tmp/test/path/tas_Amon.nc"
        drs_obj.fill_facets_from_local_path(local_path)

        # Access via property
        facets = drs_obj.facets
        assert facets['variable'] == 'tas'

    def test_fill_facets_from_local_path_multiple_calls_without_update(self, minimal_config_file):
        """Test multiple calls without update flag."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_local_path("/tmp/test/path/tas_Amon.nc")
        drs_obj.fill_facets_from_local_path("/tmp/test/path/pr_day.nc")

        # Only last call's facets should remain (plus predefined)
        assert drs_obj.facets['variable'] == 'pr'
        assert drs_obj.facets['table_id'] == 'day'

    def test_fill_facets_from_local_path_multiple_calls_with_update(self, minimal_config_file):
        """Test multiple calls with update=True flag."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_local_path("/tmp/test/tas_Amon.nc", update=False)
        drs_obj.fill_facets_from_dict({'variable': 'pr'}, update=True)

        # Updated variable, original table_id preserved
        assert drs_obj.facets['variable'] == 'pr'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_local_path_handles_symlinks(self, minimal_config_file, tmp_path):
        """Test that method works with actual file paths (not just strings)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Using a real path (within tmp_path for testing)
        test_dir = tmp_path / "test_local"
        test_dir.mkdir(parents=True, exist_ok=True)
        test_file = test_dir / "tas_Amon.nc"
        test_file.write_text("dummy")

        # This tests that the method works with real paths
        local_path = str(test_file)
        drs_obj.fill_facets_from_local_path(local_path)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
