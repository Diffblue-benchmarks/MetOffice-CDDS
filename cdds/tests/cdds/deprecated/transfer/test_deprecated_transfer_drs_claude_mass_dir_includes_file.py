# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the mass_dir_includes_file method in cdds.deprecated.transfer.drs module.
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
source_id = HadGEM3-GC31-LL

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/cmip6
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestMassDirIncludesFile:
    """Test the mass_dir_includes_file method."""

    def test_mass_dir_includes_file_with_filename(self, minimal_config_file):
        """Test that mass_dir_includes_file returns True when path includes a filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # MASS path with filename: project/variable/state/var_timestamp/filename.nc
        mass_path = "moose:/test/TestProject/tas/available/v20200101/tas_table_data.nc"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_without_filename(self, minimal_config_file):
        """Test that mass_dir_includes_file returns False when path is directory only."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # MASS path without filename: project/variable/state/var_timestamp
        mass_path = "moose:/test/TestProject/tas/available/v20200101"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is False

    def test_mass_dir_includes_file_with_empty_filename(self, minimal_config_file):
        """Test that mass_dir_includes_file returns False when filename slot is empty."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # MASS path with empty filename slot: project/variable/state/var_timestamp/
        mass_path = "moose:/test/TestProject/tas/available/v20200101/"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is False

    def test_mass_dir_includes_file_returns_boolean(self, minimal_config_file):
        """Test that mass_dir_includes_file always returns a boolean."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result_with_file = drs_obj.mass_dir_includes_file("moose:/test/TestProject/tas/available/v20200101/file.nc")
        result_without_file = drs_obj.mass_dir_includes_file("moose:/test/TestProject/tas/available/v20200101")

        assert isinstance(result_with_file, bool)
        assert isinstance(result_without_file, bool)

    def test_mass_dir_includes_file_with_cmip6_full_path(self, cmip6_config_file):
        """Test mass_dir_includes_file with CMIP6 configuration and full path."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # CMIP6 MASS path: project/institute/source_id/experiment_id/variant_label/table_id/grid/state/var_timestamp/filename
        mass_path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn/available/v20200101/tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_with_cmip6_directory_only(self, cmip6_config_file):
        """Test mass_dir_includes_file with CMIP6 configuration and directory only."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # CMIP6 MASS path without filename
        mass_path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn/available/v20200101"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is False

    def test_mass_dir_includes_file_with_nc_extension(self, minimal_config_file):
        """Test mass_dir_includes_file with .nc file extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/v20200101/data.nc"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_with_pp_extension(self, minimal_config_file):
        """Test mass_dir_includes_file with .pp file extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/v20200101/data.pp"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_without_extension(self, minimal_config_file):
        """Test mass_dir_includes_file with filename without extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/v20200101/datafile"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_with_moose_prefix(self, minimal_config_file):
        """Test mass_dir_includes_file with moose: prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/v20200101/file.nc"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_with_moo_prefix(self, minimal_config_file):
        """Test mass_dir_includes_file with moo: prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moo:/test/TestProject/tas/available/v20200101/file.nc"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_without_top_dir(self, minimal_config_file):
        """Test mass_dir_includes_file with relative path (no moose: prefix)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Relative path with filename
        mass_path = "TestProject/tas/available/v20200101/file.nc"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_partial_path_with_file(self, minimal_config_file):
        """Test mass_dir_includes_file with partial path that includes filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Partial path: project/variable (2 facets) + state + var_timestamp + file = 5 elements
        mass_path = "TestProject/tas/available/v20200101/file.nc"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_partial_path_without_file(self, minimal_config_file):
        """Test mass_dir_includes_file with partial path without filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Partial path without filename
        mass_path = "TestProject/tas/available/v20200101"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is False

    def test_mass_dir_includes_file_does_not_modify_object(self, minimal_config_file):
        """Test that mass_dir_includes_file does not modify the DRS object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        original_facets = drs_obj.facets.copy()
        original_files = list(drs_obj.files)
        original_state = drs_obj.state

        drs_obj.mass_dir_includes_file("moose:/test/TestProject/tas/available/v20200101/file.nc")

        assert drs_obj.facets == original_facets
        assert drs_obj.files == original_files
        assert drs_obj.state == original_state

    def test_mass_dir_includes_file_consistent_for_same_input(self, minimal_config_file):
        """Test that mass_dir_includes_file returns consistent results for same input."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/v20200101/file.nc"

        result1 = drs_obj.mass_dir_includes_file(mass_path)
        result2 = drs_obj.mass_dir_includes_file(mass_path)
        result3 = drs_obj.mass_dir_includes_file(mass_path)

        assert result1 == result2 == result3 == True

    def test_mass_dir_includes_file_with_different_states(self, minimal_config_file):
        """Test mass_dir_includes_file with different state values in path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Test with different states
        path_available = "moose:/test/TestProject/tas/available/v20200101/file.nc"
        path_withdrawn = "moose:/test/TestProject/tas/withdrawn/v20200101/file.nc"
        path_embargoed = "moose:/test/TestProject/tas/embargoed/v20200101/file.nc"

        assert drs_obj.mass_dir_includes_file(path_available) is True
        assert drs_obj.mass_dir_includes_file(path_withdrawn) is True
        assert drs_obj.mass_dir_includes_file(path_embargoed) is True

    def test_mass_dir_includes_file_with_long_filename(self, minimal_config_file):
        """Test mass_dir_includes_file with long CMIP6-style filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        long_filename = "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc"
        mass_path = f"moose:/test/TestProject/tas/available/v20200101/{long_filename}"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_with_special_characters(self, minimal_config_file):
        """Test mass_dir_includes_file with special characters in filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/v20200101/data-file_v2.1.nc"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_independent_of_filled_facets(self, minimal_config_file):
        """Test that mass_dir_includes_file works independently of pre-filled facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Without facets filled
        result1 = drs_obj.mass_dir_includes_file("moose:/test/TestProject/tas/available/v20200101/file.nc")

        # With facets filled
        drs_obj.fill_facets_from_dict({"variable": "pr", "table_id": "Amon"})
        result2 = drs_obj.mass_dir_includes_file("moose:/test/TestProject/tas/available/v20200101/file.nc")

        assert result1 == result2 == True

    def test_mass_dir_includes_file_checks_drs_file_key(self, minimal_config_file):
        """Test that mass_dir_includes_file specifically checks for 'drs_file' key."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path with filename should have drs_file key
        path_with_file = "moose:/test/TestProject/tas/available/v20200101/file.nc"
        assert drs_obj.mass_dir_includes_file(path_with_file) is True

        # Path without filename should not have drs_file key (or it's empty)
        path_without_file = "moose:/test/TestProject/tas/available/v20200101"
        assert drs_obj.mass_dir_includes_file(path_without_file) is False

    def test_mass_dir_includes_file_with_very_short_path(self, minimal_config_file):
        """Test mass_dir_includes_file with very short path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Very short path - just a few components
        mass_path = "TestProject/tas"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is False

    def test_mass_dir_includes_file_position_matters(self, minimal_config_file):
        """Test that the position of filename in path matters (must be last)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Filename in the last position of the parsed path
        correct_path = "moose:/test/TestProject/tas/available/v20200101/file.nc"
        assert drs_obj.mass_dir_includes_file(correct_path) is True

        # No filename in last position
        no_file_path = "moose:/test/TestProject/tas/available/v20200101"
        assert drs_obj.mass_dir_includes_file(no_file_path) is False

    def test_mass_dir_includes_file_with_multiple_extensions(self, minimal_config_file):
        """Test mass_dir_includes_file with filename having multiple extensions."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/v20200101/data.tar.gz"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_with_numeric_filename(self, minimal_config_file):
        """Test mass_dir_includes_file with numeric filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/v20200101/12345.nc"

        result = drs_obj.mass_dir_includes_file(mass_path)
        assert result is True

    def test_mass_dir_includes_file_directory_vs_file_distinction(self, minimal_config_file):
        """Test that mass_dir_includes_file distinguishes between directory and file paths."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Directory path (ends at var_timestamp)
        dir_path = "moose:/test/TestProject/tas/available/v20200101"

        # File path (includes filename after var_timestamp)
        file_path = "moose:/test/TestProject/tas/available/v20200101/data.nc"

        assert drs_obj.mass_dir_includes_file(dir_path) is False
        assert drs_obj.mass_dir_includes_file(file_path) is True
        assert drs_obj.mass_dir_includes_file(dir_path) != drs_obj.mass_dir_includes_file(file_path)
