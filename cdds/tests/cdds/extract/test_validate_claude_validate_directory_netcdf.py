# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.validate.validate_directory_netcdf
"""
import os
import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch, Mock

from cdds.extract.validate import validate_directory_netcdf
from cdds.extract.common import StreamValidationResult, FileContentError


class TestValidateDirectoryNetcdf:
    """Test validate_directory_netcdf function."""

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_with_no_errors(self, mock_validate_netcdf):
        """Test validate_directory_netcdf when all files are valid."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create some files
            Path(tmpdir, 'file1.nc').touch()
            Path(tmpdir, 'file2.nc').touch()

            validation_result = StreamValidationResult('onm')
            mock_validate_netcdf.return_value = None  # No errors

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify
            assert len(validation_result.file_errors) == 0
            assert mock_validate_netcdf.call_count == 2

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_with_one_invalid_file(self, mock_validate_netcdf):
        """Test validate_directory_netcdf when one file has an error."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files
            Path(tmpdir, 'file1.nc').touch()
            Path(tmpdir, 'file2.nc').touch()

            validation_result = StreamValidationResult('onm')

            # Mock one file as invalid
            error = FileContentError(os.path.join(tmpdir, 'file1.nc'), "File cannot be opened")
            mock_validate_netcdf.side_effect = [error, None]

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify
            assert len(validation_result.file_errors) == 1
            assert os.path.join(tmpdir, 'file1.nc') in validation_result.file_errors

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_with_all_invalid_files(self, mock_validate_netcdf):
        """Test validate_directory_netcdf when all files have errors."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files
            Path(tmpdir, 'file1.nc').touch()
            Path(tmpdir, 'file2.nc').touch()
            Path(tmpdir, 'file3.nc').touch()

            validation_result = StreamValidationResult('onm')

            # Mock all files as invalid
            error1 = FileContentError(os.path.join(tmpdir, 'file1.nc'), "Error 1")
            error2 = FileContentError(os.path.join(tmpdir, 'file2.nc'), "Error 2")
            error3 = FileContentError(os.path.join(tmpdir, 'file3.nc'), "Error 3")
            mock_validate_netcdf.side_effect = [error1, error2, error3]

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify
            assert len(validation_result.file_errors) == 3
            assert os.path.join(tmpdir, 'file1.nc') in validation_result.file_errors
            assert os.path.join(tmpdir, 'file2.nc') in validation_result.file_errors
            assert os.path.join(tmpdir, 'file3.nc') in validation_result.file_errors

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_with_empty_directory(self, mock_validate_netcdf):
        """Test validate_directory_netcdf with empty directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            validation_result = StreamValidationResult('onm')

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify
            assert len(validation_result.file_errors) == 0
            mock_validate_netcdf.assert_not_called()

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_validates_files_in_subdirectories(self, mock_validate_netcdf):
        """Test validate_directory_netcdf walks subdirectories."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files in main directory
            Path(tmpdir, 'file1.nc').touch()

            # Create subdirectory with files
            subdir = Path(tmpdir, 'subdir')
            subdir.mkdir()
            Path(subdir, 'file2.nc').touch()

            # Create nested subdirectory
            nested_subdir = Path(subdir, 'nested')
            nested_subdir.mkdir()
            Path(nested_subdir, 'file3.nc').touch()

            validation_result = StreamValidationResult('onm')
            mock_validate_netcdf.return_value = None

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify - should validate all 3 files
            assert mock_validate_netcdf.call_count == 3
            assert len(validation_result.file_errors) == 0

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_processes_files_in_sorted_order(self, mock_validate_netcdf):
        """Test validate_directory_netcdf processes files in sorted order."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files in non-alphabetical order
            Path(tmpdir, 'file3.nc').touch()
            Path(tmpdir, 'file1.nc').touch()
            Path(tmpdir, 'file2.nc').touch()

            validation_result = StreamValidationResult('onm')
            mock_validate_netcdf.return_value = None

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify files are processed in sorted order
            calls = [call[0][0] for call in mock_validate_netcdf.call_args_list]
            filenames = [os.path.basename(path) for path in calls]
            assert filenames == ['file1.nc', 'file2.nc', 'file3.nc']

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_validates_all_file_types(self, mock_validate_netcdf):
        """Test validate_directory_netcdf validates all files, not just .nc files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files with various extensions
            Path(tmpdir, 'file1.nc').touch()
            Path(tmpdir, 'file2.txt').touch()
            Path(tmpdir, 'file3.pp').touch()

            validation_result = StreamValidationResult('onm')
            mock_validate_netcdf.return_value = None

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify - all files are validated
            assert mock_validate_netcdf.call_count == 3

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_adds_correct_error_objects(self, mock_validate_netcdf):
        """Test validate_directory_netcdf adds the correct FileContentError objects."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'bad_file.nc').touch()

            validation_result = StreamValidationResult('onm')

            # Mock error
            error = FileContentError(os.path.join(tmpdir, 'bad_file.nc'), "Cannot read file")
            mock_validate_netcdf.return_value = error

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify error object is stored correctly
            assert len(validation_result.file_errors) == 1
            stored_error = validation_result.file_errors[os.path.join(tmpdir, 'bad_file.nc')]
            assert stored_error.filepath == os.path.join(tmpdir, 'bad_file.nc')
            assert stored_error.error_message == "Cannot read file"

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_with_mixed_valid_and_invalid_files(self, mock_validate_netcdf):
        """Test validate_directory_netcdf with a mix of valid and invalid files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files
            Path(tmpdir, 'valid1.nc').touch()
            Path(tmpdir, 'invalid.nc').touch()
            Path(tmpdir, 'valid2.nc').touch()

            validation_result = StreamValidationResult('onm')

            # Mock middle file as invalid
            error = FileContentError(os.path.join(tmpdir, 'invalid.nc'), "Bad file")
            mock_validate_netcdf.side_effect = [None, error, None]

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify
            assert len(validation_result.file_errors) == 1
            assert os.path.join(tmpdir, 'invalid.nc') in validation_result.file_errors

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_with_many_files(self, mock_validate_netcdf):
        """Test validate_directory_netcdf with many files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create many files
            num_files = 50
            for i in range(num_files):
                Path(tmpdir, f'file{i:03d}.nc').touch()

            validation_result = StreamValidationResult('onm')
            mock_validate_netcdf.return_value = None

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify all files are validated
            assert mock_validate_netcdf.call_count == num_files
            assert len(validation_result.file_errors) == 0

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_with_files_in_multiple_subdirectories(self, mock_validate_netcdf):
        """Test validate_directory_netcdf with files in multiple subdirectories at same level."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create multiple subdirectories
            subdir1 = Path(tmpdir, 'subdir1')
            subdir1.mkdir()
            Path(subdir1, 'file1.nc').touch()

            subdir2 = Path(tmpdir, 'subdir2')
            subdir2.mkdir()
            Path(subdir2, 'file2.nc').touch()

            subdir3 = Path(tmpdir, 'subdir3')
            subdir3.mkdir()
            Path(subdir3, 'file3.nc').touch()

            validation_result = StreamValidationResult('onm')
            mock_validate_netcdf.return_value = None

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify all files in all subdirectories are validated
            assert mock_validate_netcdf.call_count == 3

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_passes_full_path_to_validate_netcdf(self, mock_validate_netcdf):
        """Test validate_directory_netcdf passes full file paths to validate_netcdf."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.nc').touch()

            subdir = Path(tmpdir, 'subdir')
            subdir.mkdir()
            Path(subdir, 'file2.nc').touch()

            validation_result = StreamValidationResult('onm')
            mock_validate_netcdf.return_value = None

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify full paths are passed
            calls = [call[0][0] for call in mock_validate_netcdf.call_args_list]
            assert calls[0] == os.path.join(tmpdir, 'file1.nc')
            assert calls[1] == os.path.join(tmpdir, 'subdir', 'file2.nc')

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_only_adds_errors_when_not_none(self, mock_validate_netcdf):
        """Test validate_directory_netcdf only adds errors when validate_netcdf returns non-None."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.nc').touch()
            Path(tmpdir, 'file2.nc').touch()

            validation_result = StreamValidationResult('onm')

            # First returns None (valid), second returns error
            error = FileContentError(os.path.join(tmpdir, 'file2.nc'), "Error")
            mock_validate_netcdf.side_effect = [None, error]

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify only the error is added
            assert len(validation_result.file_errors) == 1

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_with_zero_time_length_error(self, mock_validate_netcdf):
        """Test validate_directory_netcdf with zero time length error."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file.nc').touch()

            validation_result = StreamValidationResult('onm')

            # Mock zero time length error
            error = FileContentError(os.path.join(tmpdir, 'file.nc'), "File has zero time length")
            mock_validate_netcdf.return_value = error

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify
            assert len(validation_result.file_errors) == 1
            assert validation_result.file_errors[os.path.join(tmpdir, 'file.nc')].error_message == "File has zero time length"

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_with_cannot_open_error(self, mock_validate_netcdf):
        """Test validate_directory_netcdf with file cannot be opened error."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file.nc').touch()

            validation_result = StreamValidationResult('onm')

            # Mock cannot open error
            error = FileContentError(os.path.join(tmpdir, 'file.nc'), "File cannot be opened")
            mock_validate_netcdf.return_value = error

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify
            assert len(validation_result.file_errors) == 1
            assert validation_result.file_errors[os.path.join(tmpdir, 'file.nc')].error_message == "File cannot be opened"

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_with_special_characters_in_filenames(self, mock_validate_netcdf):
        """Test validate_directory_netcdf with special characters in filenames."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files with special characters
            Path(tmpdir, 'file-1.nc').touch()
            Path(tmpdir, 'file_2.nc').touch()
            Path(tmpdir, 'file.3.nc').touch()

            validation_result = StreamValidationResult('onm')
            mock_validate_netcdf.return_value = None

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify all files are validated
            assert mock_validate_netcdf.call_count == 3

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_ignores_directories(self, mock_validate_netcdf):
        """Test validate_directory_netcdf processes only files, not directories."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create file
            Path(tmpdir, 'file1.nc').touch()

            # Create subdirectory (should be ignored in file list)
            subdir = Path(tmpdir, 'subdir')
            subdir.mkdir()

            validation_result = StreamValidationResult('onm')
            mock_validate_netcdf.return_value = None

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify only the file is validated, not the directory itself
            assert mock_validate_netcdf.call_count == 1
            assert mock_validate_netcdf.call_args[0][0] == os.path.join(tmpdir, 'file1.nc')

    @patch('cdds.extract.validate.validate_netcdf')
    def test_validate_directory_netcdf_with_hidden_files(self, mock_validate_netcdf):
        """Test validate_directory_netcdf validates hidden files (starting with dot)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create regular and hidden files
            Path(tmpdir, 'file1.nc').touch()
            Path(tmpdir, '.hidden.nc').touch()

            validation_result = StreamValidationResult('onm')
            mock_validate_netcdf.return_value = None

            # Execute
            validate_directory_netcdf(tmpdir, validation_result)

            # Verify both files are validated
            assert mock_validate_netcdf.call_count == 2
