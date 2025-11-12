# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.validate.get_stash_fields
"""
import os
import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch, Mock

from cdds.extract.validate import get_stash_fields
from cdds.extract.common import StreamValidationResult, FileContentError


class TestGetStashFields:
    """Test get_stash_fields function."""

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_single_pp_file(self, mock_get_stash_from_pp):
        """Test get_stash_fields with a single PP file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.pp').touch()

            validation_result = StreamValidationResult('ap4')
            stash_data = {'1234': 10, '5678': 5}
            mock_get_stash_from_pp.return_value = stash_data

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify
            assert result == {'file1.pp': stash_data}
            assert len(validation_result.file_errors) == 0
            mock_get_stash_from_pp.assert_called_once_with(os.path.join(tmpdir, 'file1.pp'))

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_multiple_pp_files(self, mock_get_stash_from_pp):
        """Test get_stash_fields with multiple PP files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()
            Path(tmpdir, 'file3.pp').touch()

            validation_result = StreamValidationResult('ap4')
            stash_data1 = {'1234': 10}
            stash_data2 = {'5678': 20}
            stash_data3 = {'9012': 30}
            mock_get_stash_from_pp.side_effect = [stash_data1, stash_data2, stash_data3]

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify
            assert result == {
                'file1.pp': stash_data1,
                'file2.pp': stash_data2,
                'file3.pp': stash_data3
            }
            assert len(validation_result.file_errors) == 0
            assert mock_get_stash_from_pp.call_count == 3

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_no_pp_files(self, mock_get_stash_from_pp):
        """Test get_stash_fields when directory has no PP files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create non-PP files
            Path(tmpdir, 'file1.nc').touch()
            Path(tmpdir, 'file2.txt').touch()

            validation_result = StreamValidationResult('ap4')

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify
            assert result == {}
            assert len(validation_result.file_errors) == 0
            mock_get_stash_from_pp.assert_not_called()

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_empty_directory(self, mock_get_stash_from_pp):
        """Test get_stash_fields with empty directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            validation_result = StreamValidationResult('ap4')

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify
            assert result == {}
            assert len(validation_result.file_errors) == 0
            mock_get_stash_from_pp.assert_not_called()

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_unreadable_file(self, mock_get_stash_from_pp):
        """Test get_stash_fields when one file is unreadable (returns None)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'readable.pp').touch()
            Path(tmpdir, 'unreadable.pp').touch()

            validation_result = StreamValidationResult('ap4')
            stash_data = {'1234': 10}
            mock_get_stash_from_pp.side_effect = [stash_data, None]

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify
            assert result == {
                'readable.pp': stash_data,
                'unreadable.pp': None
            }
            assert len(validation_result.file_errors) == 1
            assert os.path.join(tmpdir, 'unreadable.pp') in validation_result.file_errors
            assert validation_result.file_errors[os.path.join(tmpdir, 'unreadable.pp')].error_message == "unreadable file"

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_all_unreadable_files(self, mock_get_stash_from_pp):
        """Test get_stash_fields when all files are unreadable."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()

            validation_result = StreamValidationResult('ap4')
            mock_get_stash_from_pp.return_value = None

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify
            assert result == {
                'file1.pp': None,
                'file2.pp': None
            }
            assert len(validation_result.file_errors) == 2

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_processes_files_in_sorted_order(self, mock_get_stash_from_pp):
        """Test get_stash_fields processes files in sorted order."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files in non-alphabetical order
            Path(tmpdir, 'file3.pp').touch()
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()

            validation_result = StreamValidationResult('ap4')
            mock_get_stash_from_pp.return_value = {'1234': 10}

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify files are processed in sorted order
            calls = [call[0][0] for call in mock_get_stash_from_pp.call_args_list]
            filenames = [os.path.basename(path) for path in calls]
            assert filenames == ['file1.pp', 'file2.pp', 'file3.pp']

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_filters_only_pp_files(self, mock_get_stash_from_pp):
        """Test get_stash_fields only processes files ending with .pp."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create mixed file types
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.nc').touch()
            Path(tmpdir, 'file3.pp').touch()
            Path(tmpdir, 'file4.txt').touch()
            Path(tmpdir, 'file5.pp2').touch()  # Similar but not .pp

            validation_result = StreamValidationResult('ap4')
            mock_get_stash_from_pp.return_value = {'1234': 10}

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify only .pp files are processed
            assert len(result) == 2
            assert 'file1.pp' in result
            assert 'file3.pp' in result
            assert mock_get_stash_from_pp.call_count == 2

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_passes_full_path_to_get_stash_from_pp(self, mock_get_stash_from_pp):
        """Test get_stash_fields passes full file paths to get_stash_from_pp."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.pp').touch()

            validation_result = StreamValidationResult('ap4')
            mock_get_stash_from_pp.return_value = {'1234': 10}

            # Execute
            get_stash_fields(tmpdir, validation_result)

            # Verify full path is passed
            mock_get_stash_from_pp.assert_called_once_with(os.path.join(tmpdir, 'file1.pp'))

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_returns_dict_with_filename_keys(self, mock_get_stash_from_pp):
        """Test get_stash_fields returns dict with filename (not full path) as keys."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.pp').touch()

            validation_result = StreamValidationResult('ap4')
            stash_data = {'1234': 10}
            mock_get_stash_from_pp.return_value = stash_data

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify keys are filenames, not full paths
            assert 'file1.pp' in result
            assert os.path.join(tmpdir, 'file1.pp') not in result

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_empty_stash_dict(self, mock_get_stash_from_pp):
        """Test get_stash_fields when get_stash_from_pp returns empty dict."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.pp').touch()

            validation_result = StreamValidationResult('ap4')
            mock_get_stash_from_pp.return_value = {}  # Empty dict

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify
            assert result == {'file1.pp': {}}
            assert len(validation_result.file_errors) == 0

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_multiple_stash_codes(self, mock_get_stash_from_pp):
        """Test get_stash_fields with files containing multiple stash codes."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.pp').touch()

            validation_result = StreamValidationResult('ap4')
            stash_data = {'1234': 10, '5678': 20, '9012': 5, '3456': 15}
            mock_get_stash_from_pp.return_value = stash_data

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify
            assert result == {'file1.pp': stash_data}
            assert len(validation_result.file_errors) == 0

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_adds_file_content_error_with_correct_path(self, mock_get_stash_from_pp):
        """Test get_stash_fields adds FileContentError with full path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'unreadable.pp').touch()

            validation_result = StreamValidationResult('ap4')
            mock_get_stash_from_pp.return_value = None

            # Execute
            get_stash_fields(tmpdir, validation_result)

            # Verify error has full path
            expected_path = os.path.join(tmpdir, 'unreadable.pp')
            assert expected_path in validation_result.file_errors
            error = validation_result.file_errors[expected_path]
            assert error.filepath == expected_path
            assert error.error_message == "unreadable file"

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_special_characters_in_filenames(self, mock_get_stash_from_pp):
        """Test get_stash_fields with special characters in filenames."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files with special characters
            Path(tmpdir, 'file-1.pp').touch()
            Path(tmpdir, 'file_2.pp').touch()
            Path(tmpdir, 'file.3.pp').touch()

            validation_result = StreamValidationResult('ap4')
            mock_get_stash_from_pp.return_value = {'1234': 10}

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify all files are processed
            assert len(result) == 3
            assert 'file-1.pp' in result
            assert 'file_2.pp' in result
            assert 'file.3.pp' in result

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_many_pp_files(self, mock_get_stash_from_pp):
        """Test get_stash_fields with many PP files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create many files
            num_files = 50
            for i in range(num_files):
                Path(tmpdir, f'file{i:03d}.pp').touch()

            validation_result = StreamValidationResult('ap4')
            mock_get_stash_from_pp.return_value = {'1234': 10}

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify all files are processed
            assert len(result) == num_files
            assert mock_get_stash_from_pp.call_count == num_files

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_mix_of_readable_and_unreadable(self, mock_get_stash_from_pp):
        """Test get_stash_fields with mix of readable and unreadable files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()
            Path(tmpdir, 'file3.pp').touch()
            Path(tmpdir, 'file4.pp').touch()

            validation_result = StreamValidationResult('ap4')
            stash1 = {'1234': 10}
            stash3 = {'5678': 20}
            # file2 and file4 are unreadable
            mock_get_stash_from_pp.side_effect = [stash1, None, stash3, None]

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify
            assert result == {
                'file1.pp': stash1,
                'file2.pp': None,
                'file3.pp': stash3,
                'file4.pp': None
            }
            assert len(validation_result.file_errors) == 2
            assert os.path.join(tmpdir, 'file2.pp') in validation_result.file_errors
            assert os.path.join(tmpdir, 'file4.pp') in validation_result.file_errors

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_does_not_check_subdirectories(self, mock_get_stash_from_pp):
        """Test get_stash_fields only processes files in the given directory, not subdirectories."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create file in main directory
            Path(tmpdir, 'file1.pp').touch()

            # Create subdirectory with PP file
            subdir = Path(tmpdir, 'subdir')
            subdir.mkdir()
            Path(subdir, 'file2.pp').touch()

            validation_result = StreamValidationResult('ap4')
            mock_get_stash_from_pp.return_value = {'1234': 10}

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify only main directory file is processed
            assert len(result) == 1
            assert 'file1.pp' in result
            mock_get_stash_from_pp.assert_called_once()

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_includes_none_values_in_return_dict(self, mock_get_stash_from_pp):
        """Test get_stash_fields includes None values in return dict for unreadable files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'unreadable.pp').touch()

            validation_result = StreamValidationResult('ap4')
            mock_get_stash_from_pp.return_value = None

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify None is included in the return dict
            assert 'unreadable.pp' in result
            assert result['unreadable.pp'] is None

    @patch('cdds.extract.validate.get_stash_from_pp')
    def test_get_stash_fields_with_stash_counts(self, mock_get_stash_from_pp):
        """Test get_stash_fields preserves stash code counts from get_stash_from_pp."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.pp').touch()

            validation_result = StreamValidationResult('ap4')
            # Stash codes with different counts
            stash_data = {'1234': 100, '5678': 1, '9012': 50}
            mock_get_stash_from_pp.return_value = stash_data

            # Execute
            result = get_stash_fields(tmpdir, validation_result)

            # Verify counts are preserved
            assert result['file1.pp'] == stash_data
            assert result['file1.pp']['1234'] == 100
            assert result['file1.pp']['5678'] == 1
            assert result['file1.pp']['9012'] == 50
