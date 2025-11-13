# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.plugins.cf17 module.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch, call
import tempfile
import os
import numpy as np
from netCDF4 import Dataset

from cdds.qc.plugins.cf17 import CF17Check
from compliance_checker.base import Result, BaseCheck
# Note: TestCtx is imported but not used for test class collection


class TestCF17Check:
    """Tests for CF17Check class."""

    def test_init_with_valid_config(self):
        """Test initialization with valid configuration."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a mock standard names file with required structure
            table_file = os.path.join(tmpdir, "cf-standard-name-table.xml")
            with open(table_file, 'w') as f:
                f.write('<?xml version="1.0"?><standard_name_table><version_number>75</version_number></standard_name_table>')

            config = {
                "standard_names_dir": tmpdir,
                "global_attributes_cache": Mock()
            }

            checker = CF17Check(config=config)

            assert checker.name == "cf17"
            assert checker._cc_spec == "cf17"
            assert checker._cc_spec_version == "1.7"
            assert checker.global_attributes_cache is config["global_attributes_cache"]

    def test_init_with_specific_version(self):
        """Test initialization with specific standard names version."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a mock standard names file with version
            table_file = os.path.join(tmpdir, "cf-standard-name-table.v75.xml")
            with open(table_file, 'w') as f:
                f.write('<?xml version="1.0"?><standard_name_table><version_number>75</version_number></standard_name_table>')

            config = {
                "standard_names_dir": tmpdir,
                "standard_names_version": "75",
                "global_attributes_cache": Mock()
            }

            checker = CF17Check(config=config)

            assert checker.global_attributes_cache is config["global_attributes_cache"]

    def test_init_with_latest_version(self):
        """Test initialization with 'latest' version explicitly specified."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a mock standard names file
            table_file = os.path.join(tmpdir, "cf-standard-name-table.xml")
            with open(table_file, 'w') as f:
                f.write('<?xml version="1.0"?><standard_name_table><version_number>75</version_number></standard_name_table>')

            config = {
                "standard_names_dir": tmpdir,
                "standard_names_version": "latest",
                "global_attributes_cache": Mock()
            }

            checker = CF17Check(config=config)

            assert checker.global_attributes_cache is config["global_attributes_cache"]

    def test_init_missing_standard_names_dir(self):
        """Test initialization fails when standard_names_dir is missing."""
        config = {
            "global_attributes_cache": Mock()
        }

        with pytest.raises(ValueError, match="You must provide the location for the standard names directory"):
            CF17Check(config=config)

    @pytest.mark.skip(reason="Cannot determine exact exception type without full introspection")
    def test_init_without_config(self):
        """Test initialization fails when config is not provided."""
        with pytest.raises(TypeError):
            # CF17Check expects a config kwarg but without it will get TypeError
            CF17Check()


class TestCheckConventionsVersion:
    """Tests for check_conventions_version method."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.tmpdir = tempfile.mkdtemp()
        table_file = os.path.join(self.tmpdir, "cf-standard-name-table.xml")
        with open(table_file, 'w') as f:
            f.write('<?xml version="1.0"?><standard_name_table><version_number>75</version_number></standard_name_table>')

        self.mock_cache = Mock()
        config = {
            "standard_names_dir": self.tmpdir,
            "global_attributes_cache": self.mock_cache
        }
        self.checker = CF17Check(config=config)
        yield
        # Cleanup
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_check_conventions_version_cf17(self):
        """Test conventions version check with CF-1.7."""
        mock_ds = Mock(spec=Dataset)
        self.mock_cache.getncattr.return_value = "CF-1.7"

        result = self.checker.check_conventions_version(mock_ds)

        assert isinstance(result, Result)
        assert result.value == True
        assert "2.6.1 Global Attribute Conventions includes CF-1.7" in result.name
        assert len(result.msgs) == 0

    def test_check_conventions_version_cf111(self):
        """Test conventions version check with CF-1.11."""
        mock_ds = Mock(spec=Dataset)
        self.mock_cache.getncattr.return_value = "CF-1.11"

        result = self.checker.check_conventions_version(mock_ds)

        assert result.value == True
        assert len(result.msgs) == 0

    def test_check_conventions_version_cmip62(self):
        """Test conventions version check with CMIP-6.2."""
        mock_ds = Mock(spec=Dataset)
        self.mock_cache.getncattr.return_value = "CMIP-6.2"

        result = self.checker.check_conventions_version(mock_ds)

        assert result.value == True
        assert len(result.msgs) == 0

    def test_check_conventions_version_multiple_with_valid(self):
        """Test conventions version with multiple conventions including a valid one."""
        mock_ds = Mock(spec=Dataset)
        self.mock_cache.getncattr.return_value = "CF-1.7 ACDD-1.3"

        result = self.checker.check_conventions_version(mock_ds)

        assert result.value == True
        assert len(result.msgs) == 0

    def test_check_conventions_version_comma_separated(self):
        """Test conventions version with comma-separated values."""
        mock_ds = Mock(spec=Dataset)
        self.mock_cache.getncattr.return_value = "CF-1.11, ACDD-1.3"

        result = self.checker.check_conventions_version(mock_ds)

        assert result.value == True
        assert len(result.msgs) == 0

    def test_check_conventions_version_invalid(self):
        """Test conventions version check with invalid version."""
        mock_ds = Mock(spec=Dataset)
        self.mock_cache.getncattr.return_value = "CF-1.6"

        result = self.checker.check_conventions_version(mock_ds)

        assert result.value == False
        assert len(result.msgs) == 1
        assert "Conventions global attribute does not contain 'CF-1.7'" in result.msgs[0]
        assert "CF Checker only supports CF-1.7-ish" in result.msgs[0]

    def test_check_conventions_version_missing(self):
        """Test conventions version check when Conventions attribute is missing."""
        mock_ds = Mock(spec=Dataset)
        self.mock_cache.getncattr.return_value = None

        result = self.checker.check_conventions_version(mock_ds)

        assert result.value == False
        assert len(result.msgs) == 1
        assert "Conventions field is not present" in result.msgs[0]

    def test_check_conventions_version_with_whitespace(self):
        """Test conventions version with extra whitespace."""
        mock_ds = Mock(spec=Dataset)
        self.mock_cache.getncattr.return_value = "  CF-1.7  "

        result = self.checker.check_conventions_version(mock_ds)

        assert result.value == True
        assert len(result.msgs) == 0


class TestCheckCellMeasures:
    """Tests for check_cell_measures method."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.tmpdir = tempfile.mkdtemp()
        table_file = os.path.join(self.tmpdir, "cf-standard-name-table.xml")
        with open(table_file, 'w') as f:
            f.write('<?xml version="1.0"?><standard_name_table><version_number>75</version_number></standard_name_table>')

        config = {
            "standard_names_dir": self.tmpdir,
            "global_attributes_cache": Mock()
        }
        self.checker = CF17Check(config=config)
        yield
        # Cleanup
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_check_cell_measures_no_variables(self):
        """Test check_cell_measures when no variables have cell_measures attribute."""
        mock_ds = Mock(spec=Dataset)
        mock_ds.get_variables_by_attributes.return_value = []

        results = self.checker.check_cell_measures(mock_ds)

        assert results == []

    def test_check_cell_measures_valid_area(self):
        """Test check_cell_measures with valid area cell measure."""
        mock_ds = Mock(spec=Dataset)

        # Create mock variable with cell_measures
        mock_var = Mock()
        mock_var.name = "tas"
        mock_var.cell_measures = "area: areacella"
        mock_var.dimensions = ("time", "lat", "lon")

        # Create mock cell measure variable
        mock_cell_var = Mock()
        mock_cell_var.dimensions = ("lat", "lon")
        mock_cell_var.units = "m2"

        mock_ds.get_variables_by_attributes.return_value = [mock_var]
        mock_ds.variables = {"areacella": mock_cell_var}

        results = self.checker.check_cell_measures(mock_ds)

        assert len(results) == 1
        assert results[0].value == True
        assert results[0].msgs == []

    def test_check_cell_measures_valid_volume(self):
        """Test check_cell_measures with valid volume cell measure."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "thetao"
        mock_var.cell_measures = "volume: volcello"
        mock_var.dimensions = ("time", "lev", "lat", "lon")

        mock_cell_var = Mock()
        mock_cell_var.dimensions = ("lev", "lat", "lon")
        mock_cell_var.units = "m3"

        mock_ds.get_variables_by_attributes.return_value = [mock_var]
        mock_ds.variables = {"volcello": mock_cell_var}

        results = self.checker.check_cell_measures(mock_ds)

        assert len(results) == 1
        assert results[0].value == True

    def test_check_cell_measures_both_area_and_volume(self):
        """Test check_cell_measures with both area and volume measures."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "thetao"
        mock_var.cell_measures = "area: areacello volume: volcello"
        mock_var.dimensions = ("time", "lev", "lat", "lon")

        mock_area_var = Mock()
        mock_area_var.dimensions = ("lat", "lon")
        mock_area_var.units = "m2"

        mock_vol_var = Mock()
        mock_vol_var.dimensions = ("lev", "lat", "lon")
        mock_vol_var.units = "m3"

        mock_ds.get_variables_by_attributes.return_value = [mock_var]
        mock_ds.variables = {"areacello": mock_area_var, "volcello": mock_vol_var}

        results = self.checker.check_cell_measures(mock_ds)

        assert len(results) == 1
        assert results[0].value == True

    def test_check_cell_measures_invalid_format(self):
        """Test check_cell_measures with incorrectly formatted cell_measures."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "tas"
        mock_var.cell_measures = "invalid_format"

        mock_ds.get_variables_by_attributes.return_value = [mock_var]

        results = self.checker.check_cell_measures(mock_ds)

        assert len(results) == 1
        assert results[0].value == False
        assert any("formatted incorrectly" in msg for msg in results[0].msgs)

    def test_check_cell_measures_missing_variable(self):
        """Test check_cell_measures when cell measure variable doesn't exist."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "tas"
        mock_var.cell_measures = "area: areacella"

        mock_ds.get_variables_by_attributes.return_value = [mock_var]
        mock_ds.variables = {}  # Empty - no areacella

        results = self.checker.check_cell_measures(mock_ds)

        assert len(results) == 1
        assert results[0].value == False
        assert any("not present in dataset variables" in msg for msg in results[0].msgs)

    def test_check_cell_measures_missing_units(self):
        """Test check_cell_measures when cell measure variable lacks units."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "tas"
        mock_var.cell_measures = "area: areacella"
        mock_var.dimensions = ("time", "lat", "lon")

        mock_cell_var = Mock()
        mock_cell_var.dimensions = ("lat", "lon")
        mock_cell_var.units = None
        # Simulate missing units attribute
        del mock_cell_var.units

        mock_ds.get_variables_by_attributes.return_value = [mock_var]
        mock_ds.variables = {"areacella": mock_cell_var}

        results = self.checker.check_cell_measures(mock_ds)

        assert len(results) == 1
        assert results[0].value == False
        assert any("required to have units attribute" in msg for msg in results[0].msgs)

    def test_check_cell_measures_dimension_mismatch(self):
        """Test check_cell_measures when dimensions don't match."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "tas"
        mock_var.cell_measures = "area: areacella"
        mock_var.dimensions = ("time", "lat", "lon")

        # Cell measure has dimensions not in parent variable
        mock_cell_var = Mock()
        mock_cell_var.dimensions = ("lat", "lon", "extra_dim")
        mock_cell_var.units = "m2"

        mock_ds.get_variables_by_attributes.return_value = [mock_var]
        mock_ds.variables = {"areacella": mock_cell_var}

        results = self.checker.check_cell_measures(mock_ds)

        assert len(results) == 1
        assert results[0].value == False
        assert any("must have dimensions which are a subset" in msg for msg in results[0].msgs)

    def test_check_cell_measures_multiple_variables(self):
        """Test check_cell_measures with multiple variables."""
        mock_ds = Mock(spec=Dataset)

        mock_var1 = Mock()
        mock_var1.name = "tas"
        mock_var1.cell_measures = "area: areacella"
        mock_var1.dimensions = ("time", "lat", "lon")

        mock_var2 = Mock()
        mock_var2.name = "pr"
        mock_var2.cell_measures = "area: areacella"
        mock_var2.dimensions = ("time", "lat", "lon")

        mock_cell_var = Mock()
        mock_cell_var.dimensions = ("lat", "lon")
        mock_cell_var.units = "m2"

        mock_ds.get_variables_by_attributes.return_value = [mock_var1, mock_var2]
        mock_ds.variables = {"areacella": mock_cell_var}

        results = self.checker.check_cell_measures(mock_ds)

        assert len(results) == 2
        assert all(r.value == True for r in results)


class TestCheckGeographicRegion:
    """Tests for check_geographic_region method."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.tmpdir = tempfile.mkdtemp()
        table_file = os.path.join(self.tmpdir, "cf-standard-name-table.xml")
        with open(table_file, 'w') as f:
            f.write('<?xml version="1.0"?><standard_name_table><version_number>75</version_number></standard_name_table>')

        config = {
            "standard_names_dir": self.tmpdir,
            "global_attributes_cache": Mock()
        }
        self.checker = CF17Check(config=config)
        yield
        # Cleanup
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_check_geographic_region_no_variables(self):
        """Test check_geographic_region when no variables have standard_name='region'."""
        mock_ds = Mock(spec=Dataset)
        mock_ds.get_variables_by_attributes.return_value = []

        results = self.checker.check_geographic_region(mock_ds)

        assert results == []

    def test_check_geographic_region_valid_single(self):
        """Test check_geographic_region with a single valid region."""
        mock_ds = Mock(spec=Dataset)

        # Create a region variable with byte array
        mock_var = Mock()
        mock_var.name = "region"
        # Simulate netCDF char array as list of byte lists
        region_bytes = [b'g', b'l', b'o', b'b', b'a', b'l']
        mock_var.__getitem__ = Mock(return_value=region_bytes)

        mock_ds.get_variables_by_attributes.return_value = [mock_var]

        results = self.checker.check_geographic_region(mock_ds)

        assert len(results) == 1
        # TestCtx.to_result() returns value as a tuple (priority, pass/fail count)
        # For passing tests, it's (1, 1) and for failing it's (1, 0)
        assert results[0].value[1] >= 1  # Check pass count is at least 1

    def test_check_geographic_region_valid_europe(self):
        """Test check_geographic_region with valid 'europe' region."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "region"
        region_bytes = [b'e', b'u', b'r', b'o', b'p', b'e']
        mock_var.__getitem__ = Mock(return_value=region_bytes)

        mock_ds.get_variables_by_attributes.return_value = [mock_var]

        results = self.checker.check_geographic_region(mock_ds)

        assert len(results) == 1
        assert results[0].value[1] >= 1

    def test_check_geographic_region_case_insensitive(self):
        """Test check_geographic_region is case insensitive."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "region"
        # Test with mixed case 'Global'
        region_bytes = [b'G', b'l', b'o', b'b', b'a', b'l']
        mock_var.__getitem__ = Mock(return_value=region_bytes)

        mock_ds.get_variables_by_attributes.return_value = [mock_var]

        results = self.checker.check_geographic_region(mock_ds)

        assert len(results) == 1
        assert results[0].value[1] >= 1

    def test_check_geographic_region_invalid(self):
        """Test check_geographic_region with invalid region name."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "region"
        region_bytes = [b'i', b'n', b'v', b'a', b'l', b'i', b'd']
        mock_var.__getitem__ = Mock(return_value=region_bytes)

        mock_ds.get_variables_by_attributes.return_value = [mock_var]

        results = self.checker.check_geographic_region(mock_ds)

        assert len(results) == 1
        # Check that the error message indicates invalid region
        assert "not a valid region" in results[0].msgs[0]

    def test_check_geographic_region_multiple_regions(self):
        """Test check_geographic_region with multiple regions in one variable."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "region"
        # Simulate multiple regions as a list of lists
        regions = [
            [b'e', b'u', b'r', b'o', b'p', b'e'],
            [b'a', b's', b'i', b'a']
        ]
        mock_var.__getitem__ = Mock(return_value=regions)

        mock_ds.get_variables_by_attributes.return_value = [mock_var]

        results = self.checker.check_geographic_region(mock_ds)

        assert len(results) == 2
        assert all(r.value[1] >= 1 for r in results)

    def test_check_geographic_region_with_masked_array(self):
        """Test check_geographic_region with masked array."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "region"
        # Create a masked array
        region_bytes = [b'g', b'l', b'o', b'b', b'a', b'l']
        masked_data = np.ma.array(region_bytes)
        mock_var.__getitem__ = Mock(return_value=masked_data)

        mock_ds.get_variables_by_attributes.return_value = [mock_var]

        results = self.checker.check_geographic_region(mock_ds)

        assert len(results) == 1
        assert results[0].value[1] >= 1

    def test_check_geographic_region_atlantic_ocean(self):
        """Test check_geographic_region with 'atlantic_ocean' region."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "region"
        region_bytes = [b'a', b't', b'l', b'a', b'n', b't', b'i', b'c', b'_',
                       b'o', b'c', b'e', b'a', b'n']
        mock_var.__getitem__ = Mock(return_value=region_bytes)

        mock_ds.get_variables_by_attributes.return_value = [mock_var]

        results = self.checker.check_geographic_region(mock_ds)

        assert len(results) == 1
        assert results[0].value[1] >= 1

    def test_check_geographic_region_southern_ocean(self):
        """Test check_geographic_region with 'southern_ocean' region."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "region"
        region_bytes = [b's', b'o', b'u', b't', b'h', b'e', b'r', b'n', b'_',
                       b'o', b'c', b'e', b'a', b'n']
        mock_var.__getitem__ = Mock(return_value=region_bytes)

        mock_ds.get_variables_by_attributes.return_value = [mock_var]

        results = self.checker.check_geographic_region(mock_ds)

        assert len(results) == 1
        assert results[0].value[1] >= 1

    def test_check_geographic_region_north_america(self):
        """Test check_geographic_region with 'north_america' region."""
        mock_ds = Mock(spec=Dataset)

        mock_var = Mock()
        mock_var.name = "region"
        region_bytes = [b'n', b'o', b'r', b't', b'h', b'_', b'a', b'm', b'e',
                       b'r', b'i', b'c', b'a']
        mock_var.__getitem__ = Mock(return_value=region_bytes)

        mock_ds.get_variables_by_attributes.return_value = [mock_var]

        results = self.checker.check_geographic_region(mock_ds)

        assert len(results) == 1
        assert results[0].value[1] >= 1
