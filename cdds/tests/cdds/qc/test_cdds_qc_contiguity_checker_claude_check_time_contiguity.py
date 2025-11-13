# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.contiguity_checker.CollectionsCheck.check_time_contiguity method.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from collections import defaultdict

from cdds.qc.contiguity_checker import CollectionsCheck
from cdds.qc.plugins.cmip6.dataset import Cmip6Dataset
from cdds.qc.plugins.cordex.dataset import CordexDataset


class TestCheckTimeContiguity:
    """Tests for CollectionsCheck.check_time_contiguity method."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock request object."""
        request = Mock()
        request.metadata.calendar = 'gregorian'
        request.metadata.base_date = '1850-01-01T00:00:00Z'
        request.data.start_date = '2000-01-01T00:00:00Z'
        request.data.end_date = '2000-12-31T23:59:59Z'
        request.misc.atmos_timestep = None
        return request

    @pytest.fixture
    def checker(self, mock_request):
        """Create a CollectionsCheck instance."""
        return CollectionsCheck(mock_request)

    def test_returns_tuple_with_check_name_and_results(self, checker):
        """Test that check_time_contiguity returns proper tuple structure."""
        # Create a mock dataset
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)
            mock_ds.get_aggregated_files = Mock(return_value={})

            result = checker.check_time_contiguity(mock_ds)

            # Verify return value structure
            assert isinstance(result, tuple)
            assert len(result) == 2
            assert result[0] == "Time contiguity check"
            assert isinstance(result[1], dict)

    def test_empty_dataset_returns_empty_results(self, checker):
        """Test check_time_contiguity with empty dataset (no variables)."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)
            mock_ds.get_aggregated_files = Mock(return_value={})

            result = checker.check_time_contiguity(mock_ds)

            # With no variables, results should be empty
            assert result[0] == "Time contiguity check"
            assert len(result[1]) == 0

    def test_calls_get_aggregated_files_with_false(self, checker):
        """Test that get_aggregated_files is called with False parameter."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)
            mock_ds.get_aggregated_files = Mock(return_value={})

            checker.check_time_contiguity(mock_ds)

            # Verify get_aggregated_files was called with False
            mock_ds.get_aggregated_files.assert_called_once_with(False)

    def test_iterates_through_all_variables(self, checker):
        """Test that check_time_contiguity processes all variables."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

            # Mock aggregated files with multiple variables
            aggregated_files = {
                'var1': ['file1.nc'],
                'var2': ['file2.nc'],
                'var3': ['file3.nc']
            }
            mock_ds.get_aggregated_files = Mock(return_value=aggregated_files)
            mock_ds.variable_time_axis = Mock(return_value=(
                {},  # time_axis
                {},  # time_bounds
                'P1D'  # frequency
            ))

            # Mock check_contiguity to avoid complex processing
            with patch.object(checker, 'check_contiguity') as mock_check:
                checker.check_time_contiguity(mock_ds)

                # Should call variable_time_axis for each variable
                assert mock_ds.variable_time_axis.call_count == 3

                # Should call check_contiguity for each variable
                assert mock_check.call_count == 3

    def test_calls_variable_time_axis_with_correct_parameters(self, checker):
        """Test that variable_time_axis is called with var_key and atmos_timestep."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

            aggregated_files = {'test_var': ['test_file.nc']}
            mock_ds.get_aggregated_files = Mock(return_value=aggregated_files)
            mock_ds.variable_time_axis = Mock(return_value=(
                {},  # time_axis
                {},  # time_bounds
                'P1M'  # frequency
            ))

            with patch.object(checker, 'check_contiguity'):
                checker.check_time_contiguity(mock_ds)

                # Verify variable_time_axis was called with correct args
                mock_ds.variable_time_axis.assert_called_once_with(
                    'test_var',
                    checker.request.misc.atmos_timestep
                )

    def test_calls_check_contiguity_with_correct_parameters(self, checker):
        """Test that check_contiguity is called with all required parameters."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

            aggregated_files = {'var_key_test': ['file.nc']}
            mock_ds.get_aggregated_files = Mock(return_value=aggregated_files)

            test_time_axis = {'file.nc': [1.0, 2.0]}
            test_time_bounds = {'file.nc': [[0.5, 1.5], [1.5, 2.5]]}
            test_frequency = 'P1D'

            mock_ds.variable_time_axis = Mock(return_value=(
                test_time_axis,
                test_time_bounds,
                test_frequency
            ))

            with patch.object(checker, 'check_contiguity') as mock_check:
                checker.check_time_contiguity(mock_ds)

                # Verify check_contiguity was called with correct parameters
                mock_check.assert_called_once()
                call_args = mock_check.call_args[0]

                assert call_args[0] == 'var_key_test'  # var_key
                assert call_args[1] == test_time_axis  # time_axis
                assert call_args[2] == test_time_bounds  # time_bounds
                assert call_args[3] == test_frequency  # frequency
                assert call_args[4] == checker.request.data.start_date  # run_start
                assert call_args[5] == checker.request.data.end_date  # run_end

    def test_uses_request_start_and_end_dates(self, checker):
        """Test that check_time_contiguity uses dates from the request."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

            aggregated_files = {'var1': ['file1.nc']}
            mock_ds.get_aggregated_files = Mock(return_value=aggregated_files)
            mock_ds.variable_time_axis = Mock(return_value=({}, {}, 'P1D'))

            # Set specific dates in the request
            checker.request.data.start_date = '2010-05-15T00:00:00Z'
            checker.request.data.end_date = '2015-08-20T23:59:59Z'

            with patch.object(checker, 'check_contiguity') as mock_check:
                checker.check_time_contiguity(mock_ds)

                # Verify the dates were passed to check_contiguity
                call_args = mock_check.call_args[0]
                assert call_args[4] == '2010-05-15T00:00:00Z'
                assert call_args[5] == '2015-08-20T23:59:59Z'

    def test_returns_checker_results_attribute(self, checker):
        """Test that the method returns the checker's results attribute."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)
            mock_ds.get_aggregated_files = Mock(return_value={})

            # Pre-populate results
            checker.results['file1.nc'].append({'index': 'var1', 'message': 'Error 1'})
            checker.results['file2.nc'].append({'index': 'var2', 'message': 'Error 2'})

            result = checker.check_time_contiguity(mock_ds)

            # Verify the returned results contain the pre-populated data
            assert result[1] == checker.results
            assert 'file1.nc' in result[1]
            assert 'file2.nc' in result[1]
            assert result[1]['file1.nc'][0]['message'] == 'Error 1'
            assert result[1]['file2.nc'][0]['message'] == 'Error 2'

    def test_results_accumulate_across_multiple_calls(self, checker):
        """Test that results accumulate when check_time_contiguity is called multiple times."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)
            mock_ds.get_aggregated_files = Mock(return_value={})

            # First call
            checker.results['file1.nc'].append({'index': 'var1', 'message': 'Error 1'})
            result1 = checker.check_time_contiguity(mock_ds)

            # Second call - results should still contain data from first call
            checker.results['file2.nc'].append({'index': 'var2', 'message': 'Error 2'})
            result2 = checker.check_time_contiguity(mock_ds)

            # Both results should be present
            assert 'file1.nc' in result2[1]
            assert 'file2.nc' in result2[1]
            assert len(result2[1]['file1.nc']) == 1
            assert len(result2[1]['file2.nc']) == 1

    def test_processes_variables_in_order(self, checker):
        """Test that variables are processed (though dict order is preserved in Python 3.7+)."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

            # Use ordered dict to test processing order
            aggregated_files = {
                'var_alpha': ['file_a.nc'],
                'var_beta': ['file_b.nc'],
                'var_gamma': ['file_c.nc']
            }
            mock_ds.get_aggregated_files = Mock(return_value=aggregated_files)
            mock_ds.variable_time_axis = Mock(return_value=({}, {}, 'P1D'))

            var_keys_processed = []

            def capture_var_key(var_key, *args):
                var_keys_processed.append(var_key)

            with patch.object(checker, 'check_contiguity', side_effect=capture_var_key):
                checker.check_time_contiguity(mock_ds)

                # Verify all variables were processed
                assert len(var_keys_processed) == 3
                assert 'var_alpha' in var_keys_processed
                assert 'var_beta' in var_keys_processed
                assert 'var_gamma' in var_keys_processed

    def test_with_cordex_dataset(self, checker):
        """Test check_time_contiguity works with CordexDataset."""
        with patch('cdds.qc.plugins.cordex.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = CordexDataset.__new__(CordexDataset)

            aggregated_files = {'cordex_var': ['cordex_file.nc']}
            mock_ds.get_aggregated_files = Mock(return_value=aggregated_files)
            mock_ds.variable_time_axis = Mock(return_value=({}, {}, 'P1M'))

            with patch.object(checker, 'check_contiguity') as mock_check:
                result = checker.check_time_contiguity(mock_ds)

                # Should work the same way as with Cmip6Dataset
                assert result[0] == "Time contiguity check"
                mock_ds.get_aggregated_files.assert_called_once_with(False)
                mock_check.assert_called_once()

    def test_handles_single_variable_with_multiple_files(self, checker):
        """Test check_time_contiguity with one variable spanning multiple files."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

            # One variable with multiple files
            aggregated_files = {
                'temperature': ['temp_2000.nc', 'temp_2001.nc', 'temp_2002.nc']
            }
            mock_ds.get_aggregated_files = Mock(return_value=aggregated_files)
            mock_ds.variable_time_axis = Mock(return_value=({}, {}, 'P1D'))

            with patch.object(checker, 'check_contiguity') as mock_check:
                checker.check_time_contiguity(mock_ds)

                # Should still process only once (aggregated by variable)
                assert mock_check.call_count == 1
                call_args = mock_check.call_args[0]
                assert call_args[0] == 'temperature'

    def test_different_frequencies_for_different_variables(self, checker):
        """Test that each variable can have a different frequency."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

            aggregated_files = {
                'daily_var': ['file1.nc'],
                'monthly_var': ['file2.nc'],
                'hourly_var': ['file3.nc']
            }
            mock_ds.get_aggregated_files = Mock(return_value=aggregated_files)

            # Return different frequencies for different variables
            frequencies = {
                'daily_var': 'P1D',
                'monthly_var': 'P1M',
                'hourly_var': 'PT1H'
            }

            def variable_time_axis_side_effect(var_key, atmos_timestep):
                return ({}, {}, frequencies[var_key])

            mock_ds.variable_time_axis = Mock(side_effect=variable_time_axis_side_effect)

            check_calls = []

            def capture_check_call(var_key, time_axis, time_bounds, frequency, run_start, run_end):
                check_calls.append((var_key, frequency))

            with patch.object(checker, 'check_contiguity', side_effect=capture_check_call):
                checker.check_time_contiguity(mock_ds)

                # Verify each variable was called with correct frequency
                assert len(check_calls) == 3
                check_dict = dict(check_calls)
                assert check_dict['daily_var'] == 'P1D'
                assert check_dict['monthly_var'] == 'P1M'
                assert check_dict['hourly_var'] == 'PT1H'

    def test_preserves_existing_results_from_other_checks(self, checker):
        """Test that check_time_contiguity doesn't clear results from previous checks."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)
            mock_ds.get_aggregated_files = Mock(return_value={})

            # Simulate results from a previous check
            checker.results['previous_file.nc'].append({
                'index': 'previous_var',
                'message': 'Previous error'
            })

            result = checker.check_time_contiguity(mock_ds)

            # Previous results should still be there
            assert 'previous_file.nc' in result[1]
            assert result[1]['previous_file.nc'][0]['message'] == 'Previous error'

    def test_works_with_atmos_timestep_parameter(self, checker):
        """Test that atmos_timestep from request is passed to variable_time_axis."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

            aggregated_files = {'var1': ['file1.nc']}
            mock_ds.get_aggregated_files = Mock(return_value=aggregated_files)
            mock_ds.variable_time_axis = Mock(return_value=({}, {}, 'PT6H'))

            # Set a specific atmos_timestep
            checker.request.misc.atmos_timestep = 0.25  # 6 hours as fraction of day

            with patch.object(checker, 'check_contiguity'):
                checker.check_time_contiguity(mock_ds)

                # Verify atmos_timestep was passed
                mock_ds.variable_time_axis.assert_called_once_with('var1', 0.25)
