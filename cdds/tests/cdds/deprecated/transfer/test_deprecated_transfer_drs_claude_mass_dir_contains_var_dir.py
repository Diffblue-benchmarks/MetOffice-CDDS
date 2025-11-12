# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the mass_dir_contains_var_dir method in cdds.deprecated.transfer.drs module.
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

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestMassDirContainsVarDir:
    """Tests for mass_dir_contains_var_dir method."""

    def test_mass_dir_contains_var_dir_with_var_timestamp(self, minimal_config_file):
        """Test mass_dir_contains_var_dir returns True when var_timestamp present."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Full template: mass facets + state + var_timestamp + drs_file
        # mass template: project|variable (2 facets)
        # Complete: project|variable|state|var_timestamp|drs_file
        mass_path = "moose:/test/TestProject/tas/available/20150101T120000Z/file.nc"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is True

    def test_mass_dir_contains_var_dir_without_var_timestamp(self, minimal_config_file):
        """Test mass_dir_contains_var_dir returns False when var_timestamp absent."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path without enough depth to have var_timestamp
        mass_path = "moose:/test/TestProject/tas"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is False

    def test_mass_dir_contains_var_dir_with_partial_path(self, minimal_config_file):
        """Test mass_dir_contains_var_dir with partial path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path up to state, but no var_timestamp
        mass_path = "moose:/test/TestProject/tas/available"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is False

    def test_mass_dir_contains_var_dir_returns_boolean(self, minimal_config_file):
        """Test that mass_dir_contains_var_dir returns a boolean."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/20150101T120000Z"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert isinstance(result, bool)

    def test_mass_dir_contains_var_dir_with_cmip6_full_path(self, cmip6_config_file):
        """Test mass_dir_contains_var_dir with CMIP6-style path."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # CMIP6 mass template: project|institute|source_id|experiment_id|variant_label|table_id|grid
        # Complete: above + state|var_timestamp|drs_file (10 parts total)
        mass_path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/gn/available/20150101T120000Z/file.nc"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is True

    def test_mass_dir_contains_var_dir_with_cmip6_partial_path(self, cmip6_config_file):
        """Test mass_dir_contains_var_dir with CMIP6 partial path."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Path without var_timestamp
        mass_path = "moose:/crum/CMIP6/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is False

    def test_mass_dir_contains_var_dir_empty_var_timestamp(self, minimal_config_file):
        """Test mass_dir_contains_var_dir when var_timestamp slot is empty."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path with empty var_timestamp (consecutive slashes)
        mass_path = "moose:/test/TestProject/tas/available//file.nc"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        # Empty string in var_timestamp position is still "in" the dict
        assert result is True

    def test_mass_dir_contains_var_dir_with_moose_prefix(self, minimal_config_file):
        """Test mass_dir_contains_var_dir with moose: prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/20150101T120000Z"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is True

    def test_mass_dir_contains_var_dir_with_moo_prefix(self, minimal_config_file):
        """Test mass_dir_contains_var_dir with moo: prefix."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moo:/test/TestProject/tas/available/20150101T120000Z"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is True

    def test_mass_dir_contains_var_dir_without_top_dir(self, minimal_config_file):
        """Test mass_dir_contains_var_dir with relative path (no moose: prefix)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path without moose: prefix (relative to top_dir)
        mass_path = "TestProject/tas/available/20150101T120000Z"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is True

    def test_mass_dir_contains_var_dir_with_trailing_slash(self, minimal_config_file):
        """Test mass_dir_contains_var_dir with trailing slash."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/20150101T120000Z/"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        # Trailing slash creates extra empty element
        assert result is True

    def test_mass_dir_contains_var_dir_exact_depth_with_var_timestamp(self, minimal_config_file):
        """Test mass_dir_contains_var_dir with exact depth to include var_timestamp."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Exactly up to var_timestamp (no file)
        # Complete template: project|variable|state|var_timestamp|drs_file
        mass_path = "moose:/test/TestProject/tas/available/20150101T120000Z"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is True

    def test_mass_dir_contains_var_dir_exact_depth_without_var_timestamp(self, minimal_config_file):
        """Test mass_dir_contains_var_dir with depth stopping before var_timestamp."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Up to state, one short of var_timestamp
        mass_path = "moose:/test/TestProject/tas/available"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is False

    def test_mass_dir_contains_var_dir_does_not_modify_object(self, minimal_config_file):
        """Test that calling mass_dir_contains_var_dir doesn't modify the object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        original_facets = dict(drs_obj.facets)

        mass_path = "moose:/test/TestProject/tas/available/20150101T120000Z"
        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert drs_obj.facets == original_facets

    def test_mass_dir_contains_var_dir_consistent_for_same_input(self, minimal_config_file):
        """Test that mass_dir_contains_var_dir returns consistent results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas/available/20150101T120000Z"

        result1 = drs_obj.mass_dir_contains_var_dir(mass_path)
        result2 = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result1 == result2

    def test_mass_dir_contains_var_dir_deprecated_functionality(self, minimal_config_file):
        """Test mass_dir_contains_var_dir which is marked for removal."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Method has TODO: obliterate this as "var_timestamp" is no more
        # Testing current behavior even though it's deprecated
        mass_path = "moose:/test/TestProject/tas/available/20150101T120000Z"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        # Currently returns True if var_timestamp in parsed dict
        assert result is True

    def test_mass_dir_contains_var_dir_with_very_short_path(self, minimal_config_file):
        """Test mass_dir_contains_var_dir with very short path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Just the project
        mass_path = "moose:/test/TestProject"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is False

    def test_mass_dir_contains_var_dir_with_very_long_path(self, minimal_config_file):
        """Test mass_dir_contains_var_dir with very long path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Extra components beyond template
        mass_path = "moose:/test/TestProject/tas/available/20150101T120000Z/file.nc/extra/parts"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        # var_timestamp is at position 4 (0-indexed from after top_dir strip)
        assert result is True

    def test_mass_dir_contains_var_dir_independent_of_facets(self, minimal_config_file):
        """Test that mass_dir_contains_var_dir doesn't depend on filled facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Don't fill any facets
        mass_path = "moose:/test/TestProject/tas/available/20150101T120000Z"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        # Should work based on path parsing alone
        assert result is True

    def test_mass_dir_contains_var_dir_with_special_characters(self, minimal_config_file):
        """Test mass_dir_contains_var_dir with special characters in path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        mass_path = "moose:/test/TestProject/tas-mean/available/20150101T120000Z"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is True

    def test_mass_dir_contains_var_dir_position_matters(self, minimal_config_file):
        """Test that var_timestamp must be at correct position in path."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Path structure matters - it's based on template position
        # Complete template: project|variable|state|var_timestamp|drs_file
        # Position 3 (0-indexed) should be var_timestamp
        mass_path = "moose:/test/TestProject/tas/available/20150101T120000Z"

        result = drs_obj.mass_dir_contains_var_dir(mass_path)

        assert result is True

    def test_mass_dir_contains_var_dir_with_different_states(self, minimal_config_file):
        """Test mass_dir_contains_var_dir with different state values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        for state_value in ['available', 'withdrawn', 'embargoed', 'superseded']:
            mass_path = f"moose:/test/TestProject/tas/{state_value}/20150101T120000Z"

            result = drs_obj.mass_dir_contains_var_dir(mass_path)

            # State value doesn't matter, only structure
            assert result is True

    def test_mass_dir_contains_var_dir_checks_key_presence(self, minimal_config_file):
        """Test that method checks for key presence in parsed dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # With var_timestamp
        path_with = "moose:/test/TestProject/tas/available/20150101T120000Z"
        # Without var_timestamp
        path_without = "moose:/test/TestProject/tas/available"

        result_with = drs_obj.mass_dir_contains_var_dir(path_with)
        result_without = drs_obj.mass_dir_contains_var_dir(path_without)

        # One has the key, one doesn't
        assert result_with is True
        assert result_without is False
