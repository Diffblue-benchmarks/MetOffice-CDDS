# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.contiguity_checker.CollectionsCheck.perform_checks method.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from collections import defaultdict

from cdds.qc.contiguity_checker import CollectionsCheck
from cdds.qc.plugins.cmip6.dataset import Cmip6Dataset
from cdds.qc.plugins.cordex.dataset import CordexDataset


class TestPerformChecks:
    """Tests for CollectionsCheck.perform_checks method."""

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

    def test_unsupported_dataset_type_raises_exception(self, checker):
        """Test that unsupported dataset types raise an exception."""
        # Create a mock dataset that is not Cmip6Dataset or CordexDataset
        unsupported_ds = Mock()
        unsupported_ds.__class__ = Mock

        with pytest.raises(Exception) as exc_info:
            checker.perform_checks(unsupported_ds)

        assert "is not of supported type" in str(exc_info.value)

    def test_unsupported_dataset_none_raises_exception(self, checker):
        """Test that None as dataset raises an exception."""
        with pytest.raises(Exception) as exc_info:
            checker.perform_checks(None)

        assert "is not of supported type" in str(exc_info.value)

    def test_unsupported_dataset_string_raises_exception(self, checker):
        """Test that string as dataset raises an exception."""
        with pytest.raises(Exception) as exc_info:
            checker.perform_checks("not a dataset")

        assert "is not of supported type" in str(exc_info.value)

    def test_cmip6_dataset_is_supported(self, checker, mock_request):
        """Test that Cmip6Dataset is accepted as a supported dataset type."""
        # Patch the type check in perform_checks to allow mocked dataset
        # The actual implementation uses type(ds) not in self.supported_ds
        # which checks exact type, so we need to patch check_time_contiguity
        with patch.object(checker, 'check_time_contiguity',
                         return_value=("Time contiguity check", defaultdict(list))) as mock_check:
            # Create a real Cmip6Dataset instance (empty, just for type checking)
            # We use patch to avoid needing actual filesystem setup
            with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
                mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

                # Should not raise an exception
                result = checker.perform_checks(mock_ds)

                # Verify the result structure
                assert isinstance(result, tuple)
                assert len(result) == 2
                assert result[0] == "Time contiguity check"
                assert isinstance(result[1], dict)

    def test_cordex_dataset_is_supported(self, checker, mock_request):
        """Test that CordexDataset is accepted as a supported dataset type."""
        # Patch the type check in perform_checks to allow mocked dataset
        with patch.object(checker, 'check_time_contiguity',
                         return_value=("Time contiguity check", defaultdict(list))) as mock_check:
            # Create a real CordexDataset instance (empty, just for type checking)
            with patch('cdds.qc.plugins.cordex.dataset.StructuredDataset.__init__', return_value=None):
                mock_ds = CordexDataset.__new__(CordexDataset)

                # Should not raise an exception
                result = checker.perform_checks(mock_ds)

                # Verify the result structure
                assert isinstance(result, tuple)
                assert len(result) == 2
                assert result[0] == "Time contiguity check"
                assert isinstance(result[1], dict)

    def test_perform_checks_calls_check_time_contiguity(self, checker):
        """Test that perform_checks delegates to check_time_contiguity."""
        # Mock the check_time_contiguity method
        with patch.object(checker, 'check_time_contiguity', return_value=("Test", {})) as mock_check:
            # Create a real Cmip6Dataset instance for type checking
            with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
                mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

                result = checker.perform_checks(mock_ds)

                # Verify check_time_contiguity was called with the dataset
                mock_check.assert_called_once_with(mock_ds)

                # Verify the result is what check_time_contiguity returned
                assert result == ("Test", {})

    def test_perform_checks_returns_check_time_contiguity_result(self, checker):
        """Test that perform_checks returns the exact result from check_time_contiguity."""
        expected_results = defaultdict(list)
        expected_results['file1.nc'] = [{'index': 'var1', 'message': 'Test error'}]

        # Mock the check_time_contiguity method to return specific results
        with patch.object(checker, 'check_time_contiguity',
                         return_value=("Time contiguity check", expected_results)):
            # Create a real CordexDataset instance for type checking
            with patch('cdds.qc.plugins.cordex.dataset.StructuredDataset.__init__', return_value=None):
                mock_ds = CordexDataset.__new__(CordexDataset)

                result = checker.perform_checks(mock_ds)

                assert result[0] == "Time contiguity check"
                assert result[1] == expected_results
                assert result[1]['file1.nc'][0]['message'] == 'Test error'

    def test_perform_checks_with_empty_dataset(self, checker):
        """Test perform_checks with an empty dataset (no files)."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)
            mock_ds.get_aggregated_files = Mock(return_value={})

            result = checker.perform_checks(mock_ds)

            # Should return clean results with no errors
            assert result[0] == "Time contiguity check"
            assert len(result[1]) == 0

    def test_perform_checks_with_single_variable(self, checker):
        """Test perform_checks with a dataset containing one variable.

        This test verifies that perform_checks correctly delegates to check_time_contiguity
        and processes variables from the aggregated dataset. We mock check_contiguity to
        avoid complex date/time processing logic which is tested separately.
        """
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

            # Mock aggregated files
            aggregated_files = {
                'var_key_1': ['file1.nc']
            }
            mock_ds.get_aggregated_files = Mock(return_value=aggregated_files)

            # Mock variable_time_axis to return data
            mock_ds.variable_time_axis = Mock(return_value=(
                {'file1.nc': [1.0, 2.0]},  # time_axis with some data
                {'file1.nc': [[0.5, 1.5], [1.5, 2.5]]},  # time_bounds
                'P1D'  # frequency - ISO duration format
            ))

            # Mock check_contiguity to avoid complex date processing
            with patch.object(checker, 'check_contiguity') as mock_check_contiguity:
                result = checker.perform_checks(mock_ds)

                # Verify get_aggregated_files was called
                mock_ds.get_aggregated_files.assert_called_once_with(False)

                # Verify variable_time_axis was called for the variable
                mock_ds.variable_time_axis.assert_called_once_with(
                    'var_key_1',
                    checker.request.misc.atmos_timestep
                )

                # Verify check_contiguity was called
                mock_check_contiguity.assert_called_once()
                call_args = mock_check_contiguity.call_args[0]
                assert call_args[0] == 'var_key_1'
                assert call_args[3] == 'P1D'  # frequency

                # Should complete without errors
                assert result[0] == "Time contiguity check"
                assert isinstance(result[1], dict)

    def test_perform_checks_with_multiple_variables(self, checker):
        """Test perform_checks with a dataset containing multiple variables.

        This test verifies that perform_checks iterates through all variables in the
        aggregated dataset. We mock check_contiguity to avoid complex processing.
        """
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)

            # Mock aggregated files with multiple variables
            aggregated_files = {
                'var_key_1': ['file1.nc', 'file2.nc'],
                'var_key_2': ['file3.nc'],
                'var_key_3': ['file4.nc', 'file5.nc', 'file6.nc']
            }
            mock_ds.get_aggregated_files = Mock(return_value=aggregated_files)

            # Mock variable_time_axis to return data
            mock_ds.variable_time_axis = Mock(return_value=(
                {'file1.nc': [1.0]},  # time_axis with some data
                {'file1.nc': [[0.5, 1.5]]},  # time_bounds
                'P1M'  # frequency - ISO duration format for monthly
            ))

            # Mock check_contiguity to avoid complex date processing
            with patch.object(checker, 'check_contiguity') as mock_check_contiguity:
                result = checker.perform_checks(mock_ds)

                # Verify variable_time_axis was called for each variable
                assert mock_ds.variable_time_axis.call_count == 3

                # Verify check_contiguity was called for each variable
                assert mock_check_contiguity.call_count == 3

                # Should complete without errors
                assert result[0] == "Time contiguity check"
                assert isinstance(result[1], dict)

    def test_perform_checks_preserves_checker_results(self, checker):
        """Test that perform_checks uses the checker's results attribute."""
        with patch('cdds.qc.plugins.cmip6.dataset.StructuredDataset.__init__', return_value=None):
            mock_ds = Cmip6Dataset.__new__(Cmip6Dataset)
            mock_ds.get_aggregated_files = Mock(return_value={})

            # Pre-populate results
            checker.results['existing_file.nc'].append({
                'index': 'existing_var',
                'message': 'Existing message'
            })

            result = checker.perform_checks(mock_ds)

            # Should include the pre-existing results
            assert result[0] == "Time contiguity check"
            assert 'existing_file.nc' in result[1]
            assert result[1]['existing_file.nc'][0]['message'] == 'Existing message'

    def test_perform_checks_type_checking_is_strict(self, checker):
        """Test that type checking rejects subclasses due to exact type() check."""
        # The perform_checks method uses type(ds) not in self.supported_ds
        # which means it checks exact type, not isinstance
        # This means even subclasses will be rejected

        # Create objects that inherit from supported types
        class CustomCmip6Dataset(Cmip6Dataset):
            def __init__(self):
                pass  # Skip parent init for testing

        class CustomCordexDataset(CordexDataset):
            def __init__(self):
                pass  # Skip parent init for testing

        custom_cmip6 = CustomCmip6Dataset()
        custom_cordex = CustomCordexDataset()

        # These should FAIL because type() checks exact type, not inheritance
        with pytest.raises(Exception, match="is not of supported type"):
            checker.perform_checks(custom_cmip6)

        with pytest.raises(Exception, match="is not of supported type"):
            checker.perform_checks(custom_cordex)
