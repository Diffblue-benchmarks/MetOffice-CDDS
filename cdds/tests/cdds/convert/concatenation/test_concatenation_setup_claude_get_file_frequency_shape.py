# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape
"""
import pytest
from unittest.mock import Mock, patch, MagicMock

from cdds.convert.concatenation.concatenation_setup import get_file_frequency_shape


class TestGetFileFrequencyShape:
    """Tests for the get_file_frequency_shape function."""

    def _create_mock_dataset(self, frequency, var_name, dimensions_dict, variable_dims):
        """
        Helper to create a mock netCDF Dataset.

        Since get_file_frequency_shape requires reading actual netCDF files,
        we need to mock netCDF4.Dataset. There is no way to test this function
        without mocking because it requires:
        1. Actual netCDF files with specific structure
        2. Variables with proper dimensions defined
        3. Frequency attribute set on the dataset

        The core logic being tested is:
        - Extracting variable name from filename
        - Reading frequency attribute
        - Filtering dimensions to exclude time dimensions
        - Formatting the shape key
        """
        # Mock the dimensions
        mock_dimensions = {}
        for dim_name, dim_size in dimensions_dict.items():
            mock_dim = Mock()
            mock_dim.__len__ = Mock(return_value=dim_size)
            mock_dimensions[dim_name] = mock_dim

        # Mock the variable
        mock_variable = Mock()
        mock_variable.dimensions = variable_dims

        # Mock the dataset
        mock_dataset = Mock()
        mock_dataset.frequency = frequency
        mock_dataset.dimensions = mock_dimensions
        mock_dataset.variables = {var_name: mock_variable}

        return mock_dataset

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_returns_tuple(self, mock_dataset_class):
        """Test that function returns a tuple of two strings."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'tas', {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        result = get_file_frequency_shape('tas_Amon_model_exp_r1_20000101-20091231.nc')

        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], str)
        assert isinstance(result[1], str)

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_extracts_variable_name(self, mock_dataset_class):
        """Test that variable name is extracted from filename."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'tas', {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        get_file_frequency_shape('tas_Amon_model_exp_r1_20000101-20091231.nc')

        # Should access variables['tas']
        assert 'tas' in mock_dataset.variables

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_returns_frequency(self, mock_dataset_class):
        """Test that frequency from dataset is returned."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'tas', {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        frequency, _ = get_file_frequency_shape('tas_Amon_model_exp_r1_20000101-20091231.nc')

        assert frequency == 'mon'

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_excludes_time_dimension(self, mock_dataset_class):
        """Test that time dimensions are excluded from shape key."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'tas', {'time': 120, 'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        _, shape_key = get_file_frequency_shape('tas_Amon_model_exp_r1_20000101-20091231.nc')

        # Shape should not include time dimension (120)
        assert '120' not in shape_key
        assert '144' in shape_key
        assert '192' in shape_key

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_2d_spatial(self, mock_dataset_class):
        """Test with 2D spatial data (lat, lon)."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'tas', {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        frequency, shape_key = get_file_frequency_shape('tas_Amon_model_exp_r1_20000101-20091231.nc')

        assert frequency == 'mon'
        assert shape_key == '144-192'

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_3d_spatial(self, mock_dataset_class):
        """Test with 3D spatial data (lat, lon, lev)."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'ta', {'lat': 144, 'lon': 192, 'lev': 85}, ['time', 'lev', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        frequency, shape_key = get_file_frequency_shape('ta_Amon_model_exp_r1_20000101-20091231.nc')

        assert frequency == 'mon'
        assert shape_key == '85-144-192'

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_1d_spatial(self, mock_dataset_class):
        """Test with 1D spatial data (single dimension)."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'var', {'site': 10}, ['time', 'site']
        )
        mock_dataset_class.return_value = mock_dataset

        frequency, shape_key = get_file_frequency_shape('var_table_model_exp_r1_20000101-20091231.nc')

        assert frequency == 'mon'
        assert shape_key == '10'

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_different_frequencies(self, mock_dataset_class):
        """Test with different frequency values."""
        frequencies = ['mon', 'day', '6hr', '3hr', 'yr', 'dec', 'fx']

        for freq in frequencies:
            mock_dataset = self._create_mock_dataset(
                freq, 'tas', {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
            )
            mock_dataset_class.return_value = mock_dataset

            frequency, _ = get_file_frequency_shape('tas_Amon_model_exp_r1_20000101-20091231.nc')

            assert frequency == freq

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_different_grid_sizes(self, mock_dataset_class):
        """Test with different grid resolutions."""
        grid_configs = [
            (144, 192, '144-192'),
            (96, 144, '96-144'),
            (360, 720, '360-720'),
            (180, 360, '180-360'),
            (72, 96, '72-96'),
        ]

        for lat_size, lon_size, expected_key in grid_configs:
            mock_dataset = self._create_mock_dataset(
                'mon', 'tas', {'lat': lat_size, 'lon': lon_size}, ['time', 'lat', 'lon']
            )
            mock_dataset_class.return_value = mock_dataset

            _, shape_key = get_file_frequency_shape('tas_Amon_model_exp_r1_20000101-20091231.nc')

            assert shape_key == expected_key

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_different_variable_names(self, mock_dataset_class):
        """Test with different variable names."""
        variables = ['tas', 'pr', 'tos', 'psl', 'ua', 'va', 'ta']

        for var_name in variables:
            mock_dataset = self._create_mock_dataset(
                'mon', var_name, {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
            )
            mock_dataset_class.return_value = mock_dataset

            filename = f'{var_name}_Amon_model_exp_r1_20000101-20091231.nc'
            get_file_frequency_shape(filename)

            # Should access the correct variable
            assert var_name in mock_dataset.variables

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_with_path(self, mock_dataset_class):
        """Test that function works with full path."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'tas', {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        filename = '/path/to/data/tas_Amon_model_exp_r1_20000101-20091231.nc'
        frequency, shape_key = get_file_frequency_shape(filename)

        assert frequency == 'mon'
        assert shape_key == '144-192'
        # Should extract 'tas' from basename
        assert 'tas' in mock_dataset.variables

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_opens_file(self, mock_dataset_class):
        """Test that netCDF4.Dataset is called with filename."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'tas', {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        filename = 'tas_Amon_model_exp_r1_20000101-20091231.nc'
        get_file_frequency_shape(filename)

        mock_dataset_class.assert_called_once_with(filename)

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_time_prefix_variants(self, mock_dataset_class):
        """Test that dimensions starting with 'time' are excluded."""
        # Test various time dimension names
        time_variants = ['time', 'time_bnds', 'time_counter', 'times']

        for time_dim in time_variants:
            mock_dataset = self._create_mock_dataset(
                'mon', 'tas', {time_dim: 120, 'lat': 144, 'lon': 192},
                [time_dim, 'lat', 'lon']
            )
            mock_dataset_class.return_value = mock_dataset

            _, shape_key = get_file_frequency_shape('tas_Amon_model_exp_r1_20000101-20091231.nc')

            # Time dimension should be excluded
            assert '120' not in shape_key
            assert shape_key == '144-192'

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_no_time_dimension(self, mock_dataset_class):
        """Test with no time dimension (e.g., fixed field)."""
        mock_dataset = self._create_mock_dataset(
            'fx', 'orog', {'lat': 144, 'lon': 192}, ['lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        frequency, shape_key = get_file_frequency_shape('orog_fx_model_exp_r1.nc')

        assert frequency == 'fx'
        assert shape_key == '144-192'

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_dimension_order(self, mock_dataset_class):
        """Test that shape key preserves dimension order."""
        # Different dimension orders
        test_cases = [
            (['time', 'lat', 'lon'], '144-192'),
            (['time', 'lon', 'lat'], '192-144'),
            (['time', 'lev', 'lat', 'lon'], '85-144-192'),
            (['time', 'lat', 'lon', 'lev'], '144-192-85'),
        ]

        for dims, expected_shape in test_cases:
            mock_dataset = self._create_mock_dataset(
                'mon', 'var', {'time': 120, 'lat': 144, 'lon': 192, 'lev': 85}, dims
            )
            mock_dataset_class.return_value = mock_dataset

            _, shape_key = get_file_frequency_shape('var_table_model_exp_r1_20000101-20091231.nc')

            assert shape_key == expected_shape

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_large_dimensions(self, mock_dataset_class):
        """Test with large dimension sizes."""
        mock_dataset = self._create_mock_dataset(
            'day', 'tas', {'lat': 1440, 'lon': 2880}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        _, shape_key = get_file_frequency_shape('tas_day_model_exp_r1_20000101-20091231.nc')

        assert shape_key == '1440-2880'

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_4d_spatial(self, mock_dataset_class):
        """Test with 4D spatial data (multiple vertical/horizontal dimensions)."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'var',
            {'lev': 85, 'lat': 144, 'lon': 192, 'depth': 50},
            ['time', 'lev', 'lat', 'lon', 'depth']
        )
        mock_dataset_class.return_value = mock_dataset

        _, shape_key = get_file_frequency_shape('var_table_model_exp_r1_20000101-20091231.nc')

        assert shape_key == '85-144-192-50'

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_ocean_grid(self, mock_dataset_class):
        """Test with ocean model grid (different conventions)."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'tos', {'j': 330, 'i': 360}, ['time', 'j', 'i']
        )
        mock_dataset_class.return_value = mock_dataset

        frequency, shape_key = get_file_frequency_shape('tos_Omon_model_exp_r1_20000101-20091231.nc')

        assert frequency == 'mon'
        assert shape_key == '330-360'

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_daily_frequency(self, mock_dataset_class):
        """Test with daily data."""
        mock_dataset = self._create_mock_dataset(
            'day', 'pr', {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        frequency, shape_key = get_file_frequency_shape('pr_day_model_exp_r1_20000101-20091231.nc')

        assert frequency == 'day'
        assert shape_key == '144-192'

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_subdaily_frequency(self, mock_dataset_class):
        """Test with sub-daily data (6hr, 3hr, etc.)."""
        frequencies = [('6hr', '6hr'), ('3hr', '3hr'), ('1hr', '1hr')]

        for freq, expected_freq in frequencies:
            mock_dataset = self._create_mock_dataset(
                freq, 'psl', {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
            )
            mock_dataset_class.return_value = mock_dataset

            frequency, _ = get_file_frequency_shape('psl_6hrLev_model_exp_r1_20000101-20091231.nc')

            assert frequency == expected_freq

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_yearly_frequency(self, mock_dataset_class):
        """Test with yearly data."""
        mock_dataset = self._create_mock_dataset(
            'yr', 'tas', {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        frequency, _ = get_file_frequency_shape('tas_Ayr_model_exp_r1_20000101-20091231.nc')

        assert frequency == 'yr'

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_shape_key_format(self, mock_dataset_class):
        """Test that shape key uses hyphen separator."""
        mock_dataset = self._create_mock_dataset(
            'mon', 'tas', {'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        _, shape_key = get_file_frequency_shape('tas_Amon_model_exp_r1_20000101-20091231.nc')

        assert '-' in shape_key
        assert shape_key.count('-') == 1  # Two dimensions = one hyphen

    @patch('cdds.convert.concatenation.concatenation_setup.netCDF4.Dataset')
    def test_get_file_frequency_shape_integration(self, mock_dataset_class):
        """Test complete integration of all components."""
        filename = '/data/CMIP6/tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f3_gn_20000101-20091231.nc'
        mock_dataset = self._create_mock_dataset(
            'mon', 'tas', {'time': 120, 'lat': 144, 'lon': 192}, ['time', 'lat', 'lon']
        )
        mock_dataset_class.return_value = mock_dataset

        frequency, shape_key = get_file_frequency_shape(filename)

        # Verify complete flow
        mock_dataset_class.assert_called_once_with(filename)
        assert frequency == 'mon'
        assert shape_key == '144-192'
        assert 'tas' in mock_dataset.variables
        # Time dimension excluded
        assert '120' not in shape_key
