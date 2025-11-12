# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period
"""
import pytest
from unittest.mock import Mock, patch, MagicMock

from cdds.convert.concatenation.concatenation_setup import get_reinitialisation_period


class TestGetReinitialisationPeriod:
    """Tests for the get_reinitialisation_period function."""

    def _create_mock_plugin_store(self, sizing_period):
        """
        Helper to create a mock plugin store that returns a specific sizing period.

        Since get_reinitialisation_period depends heavily on external systems
        (netCDF files, plugin system, model configurations), we need to mock
        these dependencies. There is no way to test this function without mocking
        because it requires:
        1. Actual netCDF files with specific structure
        2. A configured PluginStore singleton
        3. Model parameter configurations

        The core logic being tested is the orchestration of these components
        and the return of the sizing period.
        """
        # Mock the model parameters
        mock_model_params = Mock()
        mock_model_params.sizing_info.return_value = sizing_period

        # Mock the plugin
        mock_plugin = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params

        # Mock the plugin store
        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        return mock_plugin_store

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_returns_float(self, mock_get_freq_shape, mock_plugin_store_class):
        """Test that get_reinitialisation_period returns a float."""
        mock_get_freq_shape.return_value = ('mon', '192-144')
        mock_plugin_store_class.instance.return_value = self._create_mock_plugin_store(10.0)

        result = get_reinitialisation_period('/path/to/file.nc', 'model_id')

        assert isinstance(result, float)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_returns_sizing_period(self, mock_get_freq_shape, mock_plugin_store_class):
        """Test that function returns the sizing period from model parameters."""
        mock_get_freq_shape.return_value = ('mon', '192-144')
        mock_plugin_store_class.instance.return_value = self._create_mock_plugin_store(10.0)

        result = get_reinitialisation_period('/path/to/file.nc', 'model_id')

        assert result == 10.0

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_calls_get_file_frequency_shape(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test that get_file_frequency_shape is called with the filename."""
        filename = '/path/to/tas_Amon_model_exp_r1_20000101-20091231.nc'
        mock_get_freq_shape.return_value = ('mon', '192-144')
        mock_plugin_store_class.instance.return_value = self._create_mock_plugin_store(10.0)

        get_reinitialisation_period(filename, 'model_id')

        mock_get_freq_shape.assert_called_once_with(filename)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_gets_plugin_instance(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test that PluginStore instance is retrieved."""
        mock_get_freq_shape.return_value = ('mon', '192-144')
        mock_plugin_store = self._create_mock_plugin_store(10.0)
        mock_plugin_store_class.instance.return_value = mock_plugin_store

        get_reinitialisation_period('/path/to/file.nc', 'model_id')

        mock_plugin_store_class.instance.assert_called_once()

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_calls_models_parameters(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test that models_parameters is called with model_id."""
        model_id = 'HadGEM3-GC31-LL'
        mock_get_freq_shape.return_value = ('mon', '192-144')
        mock_plugin_store = self._create_mock_plugin_store(10.0)
        mock_plugin_store_class.instance.return_value = mock_plugin_store

        get_reinitialisation_period('/path/to/file.nc', model_id)

        mock_plugin = mock_plugin_store.get_plugin.return_value
        mock_plugin.models_parameters.assert_called_once_with(model_id)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_calls_sizing_info(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test that sizing_info is called with frequency and shape_key."""
        frequency = 'mon'
        shape_key = '192-144'
        mock_get_freq_shape.return_value = (frequency, shape_key)
        mock_plugin_store = self._create_mock_plugin_store(10.0)
        mock_plugin_store_class.instance.return_value = mock_plugin_store

        get_reinitialisation_period('/path/to/file.nc', 'model_id')

        mock_model_params = mock_plugin_store.get_plugin.return_value.models_parameters.return_value
        mock_model_params.sizing_info.assert_called_once_with(frequency, shape_key)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_different_sizing_periods(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test with different sizing period values."""
        test_cases = [1.0, 5.0, 10.0, 20.0, 50.0, 100.0]

        for sizing_period in test_cases:
            mock_get_freq_shape.return_value = ('mon', '192-144')
            mock_plugin_store_class.instance.return_value = self._create_mock_plugin_store(sizing_period)

            result = get_reinitialisation_period('/path/to/file.nc', 'model_id')

            assert result == sizing_period, f"Failed for sizing_period={sizing_period}"

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_different_frequencies(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test with different frequency values."""
        frequencies = ['mon', 'day', '6hr', '3hr', 'yr', 'dec']

        for freq in frequencies:
            mock_get_freq_shape.return_value = (freq, '192-144')
            mock_plugin_store_class.instance.return_value = self._create_mock_plugin_store(10.0)

            result = get_reinitialisation_period('/path/to/file.nc', 'model_id')

            # Verify frequency was passed to sizing_info
            mock_model_params = mock_plugin_store_class.instance.return_value.get_plugin.return_value.models_parameters.return_value
            mock_model_params.sizing_info.assert_called_with(freq, '192-144')

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_different_shape_keys(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test with different shape key values."""
        shape_keys = ['192-144', '360-180', '96-72', '1440-720', '1']

        for shape_key in shape_keys:
            mock_get_freq_shape.return_value = ('mon', shape_key)
            mock_plugin_store_class.instance.return_value = self._create_mock_plugin_store(10.0)

            result = get_reinitialisation_period('/path/to/file.nc', 'model_id')

            # Verify shape_key was passed to sizing_info
            mock_model_params = mock_plugin_store_class.instance.return_value.get_plugin.return_value.models_parameters.return_value
            mock_model_params.sizing_info.assert_called_with('mon', shape_key)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_different_model_ids(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test with different model IDs."""
        model_ids = ['HadGEM3-GC31-LL', 'HadGEM3-GC31-MM', 'HadGEM3-GC31-HM']

        for model_id in model_ids:
            mock_get_freq_shape.return_value = ('mon', '192-144')
            mock_plugin_store = self._create_mock_plugin_store(10.0)
            mock_plugin_store_class.instance.return_value = mock_plugin_store

            get_reinitialisation_period('/path/to/file.nc', model_id)

            # Verify model_id was passed to models_parameters
            mock_plugin = mock_plugin_store.get_plugin.return_value
            mock_plugin.models_parameters.assert_called_with(model_id)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_different_filenames(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test with different filename paths."""
        filenames = [
            '/path/to/tas_Amon_model_exp_r1_20000101-20091231.nc',
            '/another/path/pr_day_model_exp_r1_20000101-20091231.nc',
            'relative/path/tos_Omon_model_exp_r1_20000101-20091231.nc',
            'file.nc'
        ]

        for filename in filenames:
            mock_get_freq_shape.return_value = ('mon', '192-144')
            mock_plugin_store_class.instance.return_value = self._create_mock_plugin_store(10.0)

            result = get_reinitialisation_period(filename, 'model_id')

            # Verify filename was passed to get_file_frequency_shape
            mock_get_freq_shape.assert_called_with(filename)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_non_integer_sizing_period(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test with non-integer sizing period values."""
        sizing_periods = [1.5, 2.5, 5.5, 10.5, 0.5]

        for sizing_period in sizing_periods:
            mock_get_freq_shape.return_value = ('mon', '192-144')
            mock_plugin_store_class.instance.return_value = self._create_mock_plugin_store(sizing_period)

            result = get_reinitialisation_period('/path/to/file.nc', 'model_id')

            assert result == sizing_period
            assert isinstance(result, float)

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_positive_value(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test that returned value is positive."""
        mock_get_freq_shape.return_value = ('mon', '192-144')
        mock_plugin_store_class.instance.return_value = self._create_mock_plugin_store(10.0)

        result = get_reinitialisation_period('/path/to/file.nc', 'model_id')

        assert result > 0

    @patch('cdds.convert.concatenation.concatenation_setup.PluginStore')
    @patch('cdds.convert.concatenation.concatenation_setup.get_file_frequency_shape')
    def test_get_reinitialisation_period_integration_flow(
        self, mock_get_freq_shape, mock_plugin_store_class
    ):
        """Test the complete flow of the function."""
        # Setup
        filename = '/path/to/tas_Amon_HadGEM3_historical_r1i1p1f3_gn_20000101-20091231.nc'
        model_id = 'HadGEM3-GC31-LL'
        frequency = 'mon'
        shape_key = '192-144'
        expected_sizing = 10.0

        mock_get_freq_shape.return_value = (frequency, shape_key)
        mock_plugin_store = self._create_mock_plugin_store(expected_sizing)
        mock_plugin_store_class.instance.return_value = mock_plugin_store

        # Execute
        result = get_reinitialisation_period(filename, model_id)

        # Verify complete flow
        mock_get_freq_shape.assert_called_once_with(filename)
        mock_plugin_store_class.instance.assert_called_once()
        mock_plugin = mock_plugin_store.get_plugin.return_value
        mock_plugin.models_parameters.assert_called_once_with(model_id)
        mock_model_params = mock_plugin.models_parameters.return_value
        mock_model_params.sizing_info.assert_called_once_with(frequency, shape_key)
        assert result == expected_sizing
