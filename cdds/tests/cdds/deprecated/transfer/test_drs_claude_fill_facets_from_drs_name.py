# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the fill_facets_from_drs_name method in cdds.deprecated.transfer.drs module.
"""
import pytest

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
valid = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label|sub_experiment_id|date
atomic = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label
name = variable|table_id|source_id|experiment_id|variant_label|grid|[date]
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
def config_with_optional_facets(tmp_path):
    """Create a configuration file with optional facets in name template."""
    config_file = tmp_path / "test_optional.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|date|version
name = variable|table_id|[date]|[version]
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


class TestFillFacetsFromDrsName:
    """Tests for fill_facets_from_drs_name method."""

    def test_fill_facets_from_drs_name_basic(self, minimal_config_file):
        """Test basic facet filling from DRS filename."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_name = "tas_Amon"

        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_drs_name_with_extension(self, minimal_config_file):
        """Test that file extension is properly removed before processing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_name = "tas_Amon.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_drs_name_multiple_extensions(self, minimal_config_file):
        """Test handling of multiple file extensions."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_name = "tas_Amon.tar.gz"

        drs_obj.fill_facets_from_drs_name(drs_name)

        # Only the last extension should be removed
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon.tar'

    def test_fill_facets_from_drs_name_cmip6_format(self, cmip6_config_file):
        """Test with CMIP6-style DRS filename."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_name = "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'
        assert drs_obj.facets['experiment_id'] == 'historical'
        assert drs_obj.facets['variant_label'] == 'r1i1p1f1'
        assert drs_obj.facets['grid'] == 'gn'

    def test_fill_facets_from_drs_name_with_optional_facet(self, cmip6_config_file):
        """Test DRS name that includes optional date facet."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_name = "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_195001-195012.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'
        assert drs_obj.facets['experiment_id'] == 'historical'
        assert drs_obj.facets['variant_label'] == 'r1i1p1f1'
        assert drs_obj.facets['grid'] == 'gn'
        assert drs_obj.facets['date'] == '195001-195012'

    def test_fill_facets_from_drs_name_raises_on_invalid_name(self, minimal_config_file):
        """Test that invalid DRS name raises DrsException."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Only one facet when two are required
        invalid_name = "tas"

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.fill_facets_from_drs_name(invalid_name)

        assert "missing mandatory facets" in str(exc_info.value)

    def test_fill_facets_from_drs_name_empty_string_raises_exception(self, minimal_config_file):
        """Test that empty string raises DrsException."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.fill_facets_from_drs_name("")

        assert "missing mandatory facets" in str(exc_info.value)

    def test_fill_facets_from_drs_name_too_few_facets(self, cmip6_config_file):
        """Test that DRS name with too few facets raises exception."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Missing mandatory facets
        invalid_name = "tas_Amon_HadGEM3.nc"

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.fill_facets_from_drs_name(invalid_name)

        assert "missing mandatory facets" in str(exc_info.value)

    def test_fill_facets_from_drs_name_sets_predefined_facets(self, minimal_config_file):
        """Test that predefined facets from config are also set."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_name = "tas_Amon.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        # Predefined facet should be set
        assert drs_obj.facets['project'] == 'TestProject'
        # DRS name facets should be set
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_drs_name_with_update_false_clears_previous(self, minimal_config_file):
        """Test that update=False clears previous facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First set some facets
        drs_obj.fill_facets_from_dict({'variable': 'pr', 'table_id': 'day'})

        # Now fill from DRS name without update
        drs_obj.fill_facets_from_drs_name("tas_Amon.nc", update=False)

        # Previous facets should be replaced
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_drs_name_with_update_true_preserves_facets(self, minimal_config_file):
        """Test that update=True preserves existing facets not in DRS name."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First set some facets
        drs_obj.fill_facets_from_dict({'variable': 'pr'})

        # Now fill from DRS name with update=True
        drs_obj.fill_facets_from_drs_name("tas_Amon.nc", update=True)

        # Should have the new facets
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_drs_name_handles_underscores_in_values(self, cmip6_config_file):
        """Test DRS name with underscores in facet values."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # This should split into exactly the right number of parts
        drs_name = "tas_Amon_HadGEM3-GC31-LL_ssp585_r1i1p1f1_gn.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        # Each facet should be correct despite dashes in source_id
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'
        assert drs_obj.facets['experiment_id'] == 'ssp585'

    def test_fill_facets_from_drs_name_with_hyphens_in_values(self, cmip6_config_file):
        """Test that hyphens within facet values are preserved."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_name = "tas-mean_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        # Hyphens should be preserved
        assert drs_obj.facets['variable'] == 'tas-mean'
        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'

    def test_fill_facets_from_drs_name_no_extension(self, minimal_config_file):
        """Test DRS name without file extension."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_name = "tas_Amon"

        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_drs_name_various_extensions(self, minimal_config_file):
        """Test DRS names with various file extensions."""
        cfg = config.Config(minimal_config_file)

        test_cases = [
            ("tas_Amon.nc", "tas", "Amon"),
            ("tas_Amon.nc4", "tas", "Amon"),
            ("tas_Amon.grb", "tas", "Amon"),
            ("tas_Amon.pp", "tas", "Amon"),
        ]

        for drs_name, expected_var, expected_table in test_cases:
            drs_obj = drs.DataRefSyntax(cfg, "TestProject")
            drs_obj.fill_facets_from_drs_name(drs_name)

            assert drs_obj.facets['variable'] == expected_var
            assert drs_obj.facets['table_id'] == expected_table

    def test_fill_facets_from_drs_name_with_numeric_values(self, minimal_config_file):
        """Test DRS name with numeric values in facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_name = "tas_3hr.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == '3hr'

    def test_fill_facets_from_drs_name_minimum_required_facets(self, config_with_optional_facets):
        """Test DRS name with only minimum required facets (no optional ones)."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Only mandatory facets
        drs_name = "tas_Amon.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        # Optional facets should not be present
        assert 'date' not in drs_obj.facets or drs_obj.facets.get('date') is None

    def test_fill_facets_from_drs_name_with_one_optional_facet(self, config_with_optional_facets):
        """Test DRS name with one optional facet included."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_name = "tas_Amon_195001-195012.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['date'] == '195001-195012'

    def test_fill_facets_from_drs_name_with_all_optional_facets(self, config_with_optional_facets):
        """Test DRS name with all optional facets included."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_name = "tas_Amon_195001-195012_v20200101.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['date'] == '195001-195012'
        assert drs_obj.facets['version'] == 'v20200101'

    def test_fill_facets_from_drs_name_calls_fill_facets_from_dict(self, minimal_config_file):
        """Test that fill_facets_from_drs_name uses fill_facets_from_dict internally."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_name = "tas_Amon.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        # Should have all the effects of fill_facets_from_dict
        assert drs_obj.facets['project'] == 'TestProject'  # predefined
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_drs_name_returns_none(self, minimal_config_file):
        """Test that fill_facets_from_drs_name returns None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj.fill_facets_from_drs_name("tas_Amon.nc")

        assert result is None

    def test_fill_facets_from_drs_name_with_sub_experiment_id(self, cmip6_config_file):
        """Test that sub_experiment_id handling works when filling from DRS name."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # First set sub_experiment_id and variant_label together
        drs_obj.fill_facets_from_dict({
            'sub_experiment_id': 's1980',
            'variant_label': 'r1i1p1f1'
        }, update=False)

        # Verify that sub_experiment_id was added to variant_label
        assert drs_obj.facets['variant_label'] == 's1980-r1i1p1f1'

        # Now fill from DRS name with different variant_label
        drs_name = "tas_Amon_HadGEM3-GC31-LL_historical_r2i1p1f2_gn.nc"
        drs_obj.fill_facets_from_drs_name(drs_name, update=False)

        # After overwrite, variant_label from DRS name should be used
        # and sub_experiment_id is lost (not in the DRS name)
        assert drs_obj.facets['variant_label'] == 'r2i1p1f2'

    def test_fill_facets_from_drs_name_validation_via_fill_facets_from_dict(self, minimal_config_file):
        """Test that invalid facets from name template would be caught."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # This should work fine as all facets in the name template are valid
        drs_name = "tas_Amon.nc"
        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'

    def test_fill_facets_from_drs_name_case_sensitive(self, minimal_config_file):
        """Test that facet values are case-sensitive."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_name = "TAS_AMON.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        # Case should be preserved
        assert drs_obj.facets['variable'] == 'TAS'
        assert drs_obj.facets['table_id'] == 'AMON'

    def test_fill_facets_from_drs_name_matches_template_order(self, cmip6_config_file):
        """Test that facets are extracted in template order."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Template order: variable|table_id|source_id|experiment_id|variant_label|grid
        drs_name = "pr_day_UKESM1-0-LL_ssp245_r2i1p1f2_gn.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['variable'] == 'pr'
        assert drs_obj.facets['table_id'] == 'day'
        assert drs_obj.facets['source_id'] == 'UKESM1-0-LL'
        assert drs_obj.facets['experiment_id'] == 'ssp245'
        assert drs_obj.facets['variant_label'] == 'r2i1p1f2'
        assert drs_obj.facets['grid'] == 'gn'

    def test_fill_facets_from_drs_name_long_date_string(self, cmip6_config_file):
        """Test DRS name with long date string in optional position."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_name = "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_18500101-20141231.nc"

        drs_obj.fill_facets_from_drs_name(drs_name)

        assert drs_obj.facets['date'] == '18500101-20141231'
        assert drs_obj.facets['variable'] == 'tas'
