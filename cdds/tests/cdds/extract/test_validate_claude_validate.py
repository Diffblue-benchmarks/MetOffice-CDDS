# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.validate.validate
"""
import pytest
from unittest.mock import Mock, patch, call

from cdds.extract.validate import validate
from cdds.extract.common import StreamValidationResult
from cdds.extract.constants import STREAMTYPE_PP, STREAMTYPE_NC


class TestValidate:
    """Test validate function."""

    @patch('cdds.extract.validate.validate_file_names')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.check_consistent_stash')
    @patch('cdds.extract.validate.check_expected_stash')
    @patch('cdds.extract.validate.get_stash_fields')
    @patch('cdds.extract.validate.logging.getLogger')
    def test_validate_with_pp_stream(
        self, mock_get_logger, mock_get_stash_fields, mock_check_expected_stash,
        mock_check_consistent_stash, mock_get_streamtype, mock_validate_file_names
    ):
        """Test validate with PP stream performs all PP-specific validation."""
        # Setup
        mock_get_streamtype.return_value = STREAMTYPE_PP
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        validation_result = StreamValidationResult('ap4')
        stash_codes = {1234, 5678}
        filenames = ['file1.pp', 'file2.pp']
        stash_in_file = {'file1.pp': {'1234': 10, '5678': 5}}
        mock_get_stash_fields.return_value = stash_in_file

        # Execute
        validate('/data/path', 'ap4', stash_codes, validation_result, filenames, 'daily')

        # Verify
        mock_get_streamtype.assert_called_once_with('ap4')
        mock_validate_file_names.assert_called_once_with(
            '/data/path', validation_result, filenames, STREAMTYPE_PP
        )
        mock_logger.info.assert_called_once_with("Checking STASH fields")
        mock_get_stash_fields.assert_called_once_with('/data/path', validation_result)
        mock_check_expected_stash.assert_called_once_with(
            stash_in_file, validation_result, '/data/path', stash_codes
        )
        mock_check_consistent_stash.assert_called_once_with(
            stash_in_file, validation_result, '/data/path', 'daily'
        )

    @patch('cdds.extract.validate.validate_directory_netcdf')
    @patch('cdds.extract.validate.validate_file_names')
    @patch('cdds.extract.validate.get_streamtype')
    def test_validate_with_nc_stream(
        self, mock_get_streamtype, mock_validate_file_names, mock_validate_directory_netcdf
    ):
        """Test validate with NetCDF stream performs NetCDF-specific validation."""
        # Setup
        mock_get_streamtype.return_value = STREAMTYPE_NC

        validation_result = StreamValidationResult('onm')
        stash_codes = set()
        filenames = ['file1.nc', 'file2.nc']

        # Execute
        validate('/data/path', 'onm', stash_codes, validation_result, filenames, 'monthly')

        # Verify
        mock_get_streamtype.assert_called_once_with('onm')
        mock_validate_file_names.assert_called_once_with(
            '/data/path', validation_result, filenames, STREAMTYPE_NC
        )
        mock_validate_directory_netcdf.assert_called_once_with('/data/path', validation_result)

    @patch('cdds.extract.validate.validate_file_names')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.check_consistent_stash')
    @patch('cdds.extract.validate.check_expected_stash')
    @patch('cdds.extract.validate.get_stash_fields')
    @patch('cdds.extract.validate.logging.getLogger')
    def test_validate_calls_validate_file_names_before_stream_specific_validation(
        self, mock_get_logger, mock_get_stash_fields, mock_check_expected_stash,
        mock_check_consistent_stash, mock_get_streamtype, mock_validate_file_names
    ):
        """Test validate calls validate_file_names before stream-specific validation."""
        # Setup
        mock_get_streamtype.return_value = STREAMTYPE_PP
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        validation_result = StreamValidationResult('ap4')
        stash_codes = {1234}
        filenames = ['file1.pp']
        stash_in_file = {'file1.pp': {'1234': 10}}
        mock_get_stash_fields.return_value = stash_in_file

        call_order = []
        mock_validate_file_names.side_effect = lambda *args: call_order.append('validate_file_names')
        mock_get_stash_fields.side_effect = lambda *args: (call_order.append('get_stash_fields'), stash_in_file)[1]

        # Execute
        validate('/data/path', 'ap4', stash_codes, validation_result, filenames, 'daily')

        # Verify order
        assert call_order == ['validate_file_names', 'get_stash_fields']

    @patch('cdds.extract.validate.validate_file_names')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.check_consistent_stash')
    @patch('cdds.extract.validate.check_expected_stash')
    @patch('cdds.extract.validate.get_stash_fields')
    @patch('cdds.extract.validate.logging.getLogger')
    def test_validate_with_pp_stream_and_empty_stash_codes(
        self, mock_get_logger, mock_get_stash_fields, mock_check_expected_stash,
        mock_check_consistent_stash, mock_get_streamtype, mock_validate_file_names
    ):
        """Test validate with PP stream and empty stash codes set."""
        # Setup
        mock_get_streamtype.return_value = STREAMTYPE_PP
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        validation_result = StreamValidationResult('ap4')
        stash_codes = set()  # Empty set
        filenames = ['file1.pp']
        stash_in_file = {'file1.pp': {'1234': 10}}
        mock_get_stash_fields.return_value = stash_in_file

        # Execute
        validate('/data/path', 'ap4', stash_codes, validation_result, filenames, 'daily')

        # Verify
        mock_check_expected_stash.assert_called_once_with(
            stash_in_file, validation_result, '/data/path', set()
        )

    @patch('cdds.extract.validate.validate_file_names')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.check_consistent_stash')
    @patch('cdds.extract.validate.check_expected_stash')
    @patch('cdds.extract.validate.get_stash_fields')
    @patch('cdds.extract.validate.logging.getLogger')
    def test_validate_with_pp_stream_passes_file_frequency_to_consistency_check(
        self, mock_get_logger, mock_get_stash_fields, mock_check_expected_stash,
        mock_check_consistent_stash, mock_get_streamtype, mock_validate_file_names
    ):
        """Test validate passes file_frequency parameter to check_consistent_stash."""
        # Setup
        mock_get_streamtype.return_value = STREAMTYPE_PP
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        validation_result = StreamValidationResult('ap4')
        stash_codes = {1234}
        filenames = ['file1.pp']
        stash_in_file = {'file1.pp': {'1234': 10}}
        mock_get_stash_fields.return_value = stash_in_file

        # Execute with specific file frequency
        validate('/data/path', 'ap4', stash_codes, validation_result, filenames, 'monthly')

        # Verify
        mock_check_consistent_stash.assert_called_once_with(
            stash_in_file, validation_result, '/data/path', 'monthly'
        )

    @patch('cdds.extract.validate.validate_directory_netcdf')
    @patch('cdds.extract.validate.validate_file_names')
    @patch('cdds.extract.validate.get_streamtype')
    def test_validate_with_nc_stream_does_not_call_pp_validation_functions(
        self, mock_get_streamtype, mock_validate_file_names, mock_validate_directory_netcdf
    ):
        """Test validate with NetCDF stream does not call PP-specific validation."""
        # Setup
        mock_get_streamtype.return_value = STREAMTYPE_NC

        validation_result = StreamValidationResult('onm')
        stash_codes = {1234}
        filenames = ['file1.nc']

        # Execute
        validate('/data/path', 'onm', stash_codes, validation_result, filenames, 'monthly')

        # Verify only NetCDF validation is called
        mock_validate_directory_netcdf.assert_called_once()

    @patch('cdds.extract.validate.validate_directory_netcdf')
    @patch('cdds.extract.validate.validate_file_names')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.get_stash_fields')
    def test_validate_with_nc_stream_does_not_call_get_stash_fields(
        self, mock_get_stash_fields, mock_get_streamtype, mock_validate_file_names,
        mock_validate_directory_netcdf
    ):
        """Test validate with NetCDF stream does not call get_stash_fields."""
        # Setup
        mock_get_streamtype.return_value = STREAMTYPE_NC

        validation_result = StreamValidationResult('onm')
        stash_codes = set()
        filenames = ['file1.nc']

        # Execute
        validate('/data/path', 'onm', stash_codes, validation_result, filenames, 'monthly')

        # Verify get_stash_fields is not called for NetCDF streams
        mock_get_stash_fields.assert_not_called()

    @patch('cdds.extract.validate.validate_file_names')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.check_consistent_stash')
    @patch('cdds.extract.validate.check_expected_stash')
    @patch('cdds.extract.validate.get_stash_fields')
    @patch('cdds.extract.validate.logging.getLogger')
    def test_validate_with_pp_stream_and_seasonal_frequency(
        self, mock_get_logger, mock_get_stash_fields, mock_check_expected_stash,
        mock_check_consistent_stash, mock_get_streamtype, mock_validate_file_names
    ):
        """Test validate with PP stream and seasonal frequency."""
        # Setup
        mock_get_streamtype.return_value = STREAMTYPE_PP
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        validation_result = StreamValidationResult('ap4')
        stash_codes = {1234}
        filenames = ['file1.pp']
        stash_in_file = {'file1.pp': {'1234': 10}}
        mock_get_stash_fields.return_value = stash_in_file

        # Execute with seasonal frequency
        validate('/data/path', 'ap4', stash_codes, validation_result, filenames, 'seasonal')

        # Verify seasonal frequency is passed to consistency check
        mock_check_consistent_stash.assert_called_once_with(
            stash_in_file, validation_result, '/data/path', 'seasonal'
        )

    @patch('cdds.extract.validate.validate_file_names')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.check_consistent_stash')
    @patch('cdds.extract.validate.check_expected_stash')
    @patch('cdds.extract.validate.get_stash_fields')
    @patch('cdds.extract.validate.logging.getLogger')
    def test_validate_with_pp_stream_modifies_validation_result(
        self, mock_get_logger, mock_get_stash_fields, mock_check_expected_stash,
        mock_check_consistent_stash, mock_get_streamtype, mock_validate_file_names
    ):
        """Test validate with PP stream passes validation_result to all functions."""
        # Setup
        mock_get_streamtype.return_value = STREAMTYPE_PP
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        validation_result = StreamValidationResult('ap4')
        stash_codes = {1234}
        filenames = ['file1.pp']
        stash_in_file = {'file1.pp': {'1234': 10}}
        mock_get_stash_fields.return_value = stash_in_file

        # Execute
        validate('/data/path', 'ap4', stash_codes, validation_result, filenames, 'daily')

        # Verify validation_result is passed to all functions that need it
        mock_validate_file_names.assert_called_once()
        assert mock_validate_file_names.call_args[0][1] is validation_result

        mock_get_stash_fields.assert_called_once()
        assert mock_get_stash_fields.call_args[0][1] is validation_result

        mock_check_expected_stash.assert_called_once()
        assert mock_check_expected_stash.call_args[0][1] is validation_result

        mock_check_consistent_stash.assert_called_once()
        assert mock_check_consistent_stash.call_args[0][1] is validation_result

    @patch('cdds.extract.validate.validate_directory_netcdf')
    @patch('cdds.extract.validate.validate_file_names')
    @patch('cdds.extract.validate.get_streamtype')
    def test_validate_with_nc_stream_passes_validation_result(
        self, mock_get_streamtype, mock_validate_file_names, mock_validate_directory_netcdf
    ):
        """Test validate with NetCDF stream passes validation_result to functions."""
        # Setup
        mock_get_streamtype.return_value = STREAMTYPE_NC

        validation_result = StreamValidationResult('onm')
        stash_codes = set()
        filenames = ['file1.nc']

        # Execute
        validate('/data/path', 'onm', stash_codes, validation_result, filenames, 'monthly')

        # Verify validation_result is passed
        mock_validate_file_names.assert_called_once()
        assert mock_validate_file_names.call_args[0][1] is validation_result

        mock_validate_directory_netcdf.assert_called_once()
        assert mock_validate_directory_netcdf.call_args[0][1] is validation_result

    @patch('cdds.extract.validate.validate_file_names')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.check_consistent_stash')
    @patch('cdds.extract.validate.check_expected_stash')
    @patch('cdds.extract.validate.get_stash_fields')
    @patch('cdds.extract.validate.logging.getLogger')
    def test_validate_with_pp_stream_and_multiple_stash_codes(
        self, mock_get_logger, mock_get_stash_fields, mock_check_expected_stash,
        mock_check_consistent_stash, mock_get_streamtype, mock_validate_file_names
    ):
        """Test validate with PP stream and multiple stash codes."""
        # Setup
        mock_get_streamtype.return_value = STREAMTYPE_PP
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        validation_result = StreamValidationResult('ap4')
        stash_codes = {1234, 5678, 9012, 3456}  # Multiple codes
        filenames = ['file1.pp', 'file2.pp']
        stash_in_file = {'file1.pp': {'1234': 10, '5678': 5}, 'file2.pp': {'1234': 10, '5678': 5}}
        mock_get_stash_fields.return_value = stash_in_file

        # Execute
        validate('/data/path', 'ap4', stash_codes, validation_result, filenames, 'daily')

        # Verify all stash codes are passed
        mock_check_expected_stash.assert_called_once_with(
            stash_in_file, validation_result, '/data/path', {1234, 5678, 9012, 3456}
        )
