# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the is_drs_name method in cdds.deprecated.transfer.drs module.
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
def config_with_optional_facets(tmp_path):
    """Create a configuration file with optional facets in name template."""
    config_file = tmp_path / "test_optional.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|date
name = variable|table_id|[experiment_id]|[date]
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


class TestIsDrsName:
    """Tests for is_drs_name method."""

    def test_is_drs_name_with_exact_mandatory_facets(self, minimal_config_file):
        """Test that name with exact number of mandatory facets is valid."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Template is "variable|table_id", both mandatory
        name = "tas_Amon"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_more_than_mandatory_facets(self, minimal_config_file):
        """Test that name with more than mandatory facets is valid."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Template is "variable|table_id", both mandatory
        # This name has 3 underscore-separated parts
        name = "tas_Amon_extra"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_fewer_than_mandatory_facets(self, minimal_config_file):
        """Test that name with fewer than mandatory facets is invalid."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Template is "variable|table_id", both mandatory (need 2 parts)
        # This name has only 1 part
        name = "tas"

        assert not drs_obj.is_drs_name(name)

    def test_is_drs_name_with_file_extension(self, minimal_config_file):
        """Test that file extension doesn't affect the count."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Extension should not affect the underscore count
        name = "tas_Amon.nc"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_multiple_extensions(self, minimal_config_file):
        """Test name with multiple extensions."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        name = "tas_Amon.tar.gz"

        # The split is on underscore, so .tar.gz doesn't affect the count
        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_optional_facets_minimum(self, config_with_optional_facets):
        """Test name with only mandatory facets when optional facets exist."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Template is "variable|table_id|[experiment_id]|[date]"
        # Mandatory: variable, table_id (2 parts needed)
        name = "tas_Amon"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_optional_facets_included(self, config_with_optional_facets):
        """Test name with optional facets included."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Template is "variable|table_id|[experiment_id]|[date]"
        # This has all 4 parts
        name = "tas_Amon_historical_201501-201512"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_optional_facets_insufficient(self, config_with_optional_facets):
        """Test name with fewer than mandatory facets when optional facets exist."""
        cfg = config.Config(config_with_optional_facets)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Template is "variable|table_id|[experiment_id]|[date]"
        # Mandatory: variable, table_id (need 2 parts)
        # This has only 1 part
        name = "tas"

        assert not drs_obj.is_drs_name(name)

    def test_is_drs_name_with_cmip6_format(self, cmip6_config_file):
        """Test with CMIP6-style DRS name format."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Template is "variable|table_id|source_id|experiment_id|variant_label|grid"
        # All are mandatory (6 parts needed)
        name = "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_cmip6_format_with_extension(self, cmip6_config_file):
        """Test CMIP6-style name with file extension."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        name = "tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn.nc"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_cmip6_format_insufficient_parts(self, cmip6_config_file):
        """Test CMIP6-style name with insufficient parts."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Template needs 6 parts, this has only 3
        name = "tas_Amon_HadGEM3-GC31-LL"

        assert not drs_obj.is_drs_name(name)

    def test_is_drs_name_with_empty_string(self, minimal_config_file):
        """Test with empty string."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        name = ""

        # Empty string split on underscore gives [''], which has length 1
        # Since we need 2 mandatory facets, this should be False
        assert not drs_obj.is_drs_name(name)

    def test_is_drs_name_with_special_characters(self, minimal_config_file):
        """Test name with special characters."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Special characters in facet values should be fine
        name = "tas-mean_E3hr-2d"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_numbers(self, minimal_config_file):
        """Test name with numbers."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        name = "tas_Amon_201501_201512"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_returns_boolean(self, minimal_config_file):
        """Test that is_drs_name returns a boolean."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj.is_drs_name("tas_Amon")

        assert isinstance(result, bool)
        assert result is True

    def test_is_drs_name_with_trailing_underscore(self, minimal_config_file):
        """Test name with trailing underscore."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Trailing underscore creates an empty string in the split
        name = "tas_Amon_"

        # Split gives ['tas', 'Amon', ''], which has length 3 >= 2
        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_leading_underscore(self, minimal_config_file):
        """Test name with leading underscore."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Leading underscore creates an empty string in the split
        name = "_tas_Amon"

        # Split gives ['', 'tas', 'Amon'], which has length 3 >= 2
        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_multiple_consecutive_underscores(self, minimal_config_file):
        """Test name with multiple consecutive underscores."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Multiple underscores create empty strings in the split
        name = "tas__Amon"

        # Split gives ['tas', '', 'Amon'], which has length 3 >= 2
        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_no_underscores(self, minimal_config_file):
        """Test name with no underscores."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        name = "tasAmon"

        # No underscores means split gives ['tasAmon'], length 1 < 2
        assert not drs_obj.is_drs_name(name)

    def test_is_drs_name_with_path_separator(self, minimal_config_file):
        """Test that method works with basename (no path separators expected)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # This has a path separator, but method doesn't extract basename
        # It will split on underscore: ['/path/to/tas', 'Amon']
        name = "/path/to/tas_Amon"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_boundary_case_exact_count(self, minimal_config_file):
        """Test boundary case where count exactly matches mandatory."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Exactly 2 parts for 2 mandatory facets
        name = "tas_Amon"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_boundary_case_one_less(self, minimal_config_file):
        """Test boundary case where count is one less than mandatory."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Only 1 part for 2 mandatory facets
        name = "tas"

        assert not drs_obj.is_drs_name(name)

    def test_is_drs_name_boundary_case_one_more(self, minimal_config_file):
        """Test boundary case where count is one more than mandatory."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # 3 parts for 2 mandatory facets
        name = "tas_Amon_extra"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_very_long_name(self, minimal_config_file):
        """Test with a very long DRS name."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Many parts, but >= 2 mandatory
        name = "tas_Amon_part3_part4_part5_part6_part7_201501-201512"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_unicode_characters(self, minimal_config_file):
        """Test name with unicode characters."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Unicode characters in facet values
        name = "tås_Ámön"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_does_not_validate_content(self, minimal_config_file):
        """Test that method only checks count, not actual facet validity."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Even with nonsensical values, if count is right, it returns True
        name = "invalid_nonsense"

        assert drs_obj.is_drs_name(name)

    def test_is_drs_name_with_all_optional_facets(self, tmp_path):
        """Test with configuration where all facets are optional."""
        config_file = tmp_path / "test_all_optional.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = [variable]|[table_id]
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
        cfg = config.Config(str(config_file))
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # All facets are optional, so mandatory count is 0
        # Even empty string should be valid
        assert drs_obj.is_drs_name("")
        assert drs_obj.is_drs_name("tas")
        assert drs_obj.is_drs_name("tas_Amon")
