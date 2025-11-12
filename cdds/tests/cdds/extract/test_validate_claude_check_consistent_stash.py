# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.validate.check_consistent_stash
"""
import pytest
from unittest.mock import patch, Mock

from cdds.extract.validate import check_consistent_stash
from cdds.extract.common import StreamValidationResult, StashError


class TestCheckConsistentStash:
    """Test check_consistent_stash function."""

    def test_check_consistent_stash_with_all_files_consistent(self):
        """Test check_consistent_stash when all files have identical stash codes and counts."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},
            'file2.pp': {'1234': 10, '5678': 20},
            'file3.pp': {'1234': 10, '5678': 20}
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - no errors
        assert len(validation_result.file_errors) == 0

    def test_check_consistent_stash_with_different_counts(self):
        """Test check_consistent_stash when files have same codes but different counts."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},  # Reference
            'file2.pp': {'1234': 15, '5678': 20}   # Different count for 1234
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - error added for file2
        assert len(validation_result.file_errors) == 1
        assert '/data/path/file2.pp' in validation_result.file_errors
        error = validation_result.file_errors['/data/path/file2.pp']
        assert isinstance(error, StashError)
        assert '1234' in error.stash_errors

    def test_check_consistent_stash_with_missing_stash_code(self):
        """Test check_consistent_stash when one file is missing a stash code."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},  # Reference
            'file2.pp': {'1234': 10}               # Missing 5678
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - error added for file2
        assert len(validation_result.file_errors) == 1
        error = validation_result.file_errors['/data/path/file2.pp']
        assert '5678' in error.stash_errors

    def test_check_consistent_stash_with_extra_stash_code(self):
        """Test check_consistent_stash when one file has an extra stash code."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},       # Reference
            'file2.pp': {'1234': 10, '5678': 20, '9012': 5}  # Extra 9012
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - error added for file2
        assert len(validation_result.file_errors) == 1
        error = validation_result.file_errors['/data/path/file2.pp']
        assert '9012' in error.stash_errors

    def test_check_consistent_stash_with_multiple_inconsistent_files(self):
        """Test check_consistent_stash when multiple files are inconsistent."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},  # Reference
            'file2.pp': {'1234': 15, '5678': 20},  # Different count
            'file3.pp': {'1234': 10}               # Missing code
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - errors added for file2 and file3
        assert len(validation_result.file_errors) == 2
        assert '/data/path/file2.pp' in validation_result.file_errors
        assert '/data/path/file3.pp' in validation_result.file_errors

    def test_check_consistent_stash_reference_file_not_flagged(self):
        """Test check_consistent_stash doesn't flag the reference file even if others differ."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},  # Reference (first)
            'file2.pp': {'1234': 15, '5678': 20}   # Different
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - only file2 has error, not file1
        assert len(validation_result.file_errors) == 1
        assert '/data/path/file1.pp' not in validation_result.file_errors
        assert '/data/path/file2.pp' in validation_result.file_errors

    def test_check_consistent_stash_with_single_file(self):
        """Test check_consistent_stash with only one file (consistent by definition)."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20}
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - no errors (only one file, consistent with itself)
        assert len(validation_result.file_errors) == 0

    def test_check_consistent_stash_with_empty_stash_in_file(self):
        """Test check_consistent_stash with empty stash_in_file dict."""
        stash_in_file = {}
        validation_result = StreamValidationResult('ap4')

        # Execute - will raise StopIteration when trying to get first item
        with pytest.raises(StopIteration):
            check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

    @patch('cdds.extract.validate.Calendar')
    @patch('cdds.extract.validate.logging.getLogger')
    def test_check_consistent_stash_skips_monthly_with_gregorian(self, mock_get_logger, mock_calendar):
        """Test check_consistent_stash skips validation for monthly frequency with gregorian calendar."""
        # Setup gregorian calendar
        mock_calendar_instance = Mock()
        mock_calendar_instance.mode = "gregorian"
        mock_calendar.default.return_value = mock_calendar_instance

        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},
            'file2.pp': {'1234': 15, '5678': 20}  # Different, but should be skipped
        }
        validation_result = StreamValidationResult('ap4')
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = check_consistent_stash(stash_in_file, validation_result, '/data/path', 'monthly')

        # Verify - no errors added, function returns None
        assert result is None
        assert len(validation_result.file_errors) == 0
        mock_logger.info.assert_called_once()

    @patch('cdds.extract.validate.Calendar')
    @patch('cdds.extract.validate.logging.getLogger')
    def test_check_consistent_stash_skips_seasonal_with_gregorian(self, mock_get_logger, mock_calendar):
        """Test check_consistent_stash skips validation for seasonal frequency with gregorian calendar."""
        # Setup gregorian calendar
        mock_calendar_instance = Mock()
        mock_calendar_instance.mode = "gregorian"
        mock_calendar.default.return_value = mock_calendar_instance

        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},
            'file2.pp': {'1234': 15, '5678': 20}
        }
        validation_result = StreamValidationResult('ap4')
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = check_consistent_stash(stash_in_file, validation_result, '/data/path', 'seasonal')

        # Verify - no errors added
        assert result is None
        assert len(validation_result.file_errors) == 0

    @patch('cdds.extract.validate.Calendar')
    def test_check_consistent_stash_validates_daily_with_gregorian(self, mock_calendar):
        """Test check_consistent_stash validates daily frequency even with gregorian calendar."""
        # Setup gregorian calendar
        mock_calendar_instance = Mock()
        mock_calendar_instance.mode = "gregorian"
        mock_calendar.default.return_value = mock_calendar_instance

        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},
            'file2.pp': {'1234': 15, '5678': 20}  # Different
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - error added (not skipped)
        assert len(validation_result.file_errors) == 1

    @patch('cdds.extract.validate.Calendar')
    def test_check_consistent_stash_validates_monthly_with_non_gregorian(self, mock_calendar):
        """Test check_consistent_stash validates monthly frequency with non-gregorian calendar."""
        # Setup non-gregorian calendar
        mock_calendar_instance = Mock()
        mock_calendar_instance.mode = "360day"
        mock_calendar.default.return_value = mock_calendar_instance

        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},
            'file2.pp': {'1234': 15, '5678': 20}  # Different
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'monthly')

        # Verify - error added (not skipped)
        assert len(validation_result.file_errors) == 1

    def test_check_consistent_stash_error_message_includes_reference_file(self):
        """Test check_consistent_stash error message includes reference file name."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},
            'file2.pp': {'1234': 15, '5678': 20}
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - error message mentions reference file
        error = validation_result.file_errors['/data/path/file2.pp']
        assert 'file1.pp' in error.error_message
        assert 'reference file' in error.error_message

    def test_check_consistent_stash_adds_all_inconsistent_codes(self):
        """Test check_consistent_stash adds all inconsistent stash codes to error."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20, '9012': 5},  # Reference
            'file2.pp': {'1234': 15, '5678': 20, '3456': 3}   # 1234 different, 9012 missing, 3456 extra
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - all inconsistent codes are listed
        error = validation_result.file_errors['/data/path/file2.pp']
        assert '1234' in error.stash_errors  # Different count
        assert '9012' in error.stash_errors  # Missing from file2
        assert '3456' in error.stash_errors  # Extra in file2

    def test_check_consistent_stash_with_completely_different_files(self):
        """Test check_consistent_stash when files have completely different stash codes."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},
            'file2.pp': {'9012': 15, '3456': 25}  # Completely different
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - all codes from both files are in error
        error = validation_result.file_errors['/data/path/file2.pp']
        # Missing from file2: 1234, 5678
        # Extra in file2: 9012, 3456
        assert '1234' in error.stash_errors
        assert '5678' in error.stash_errors
        assert '9012' in error.stash_errors
        assert '3456' in error.stash_errors

    def test_check_consistent_stash_with_empty_reference_stash(self):
        """Test check_consistent_stash when reference file has no stash codes."""
        stash_in_file = {
            'file1.pp': {},                        # Reference with no codes
            'file2.pp': {'1234': 10, '5678': 20}  # Has codes
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - error for file2 having extra codes
        assert len(validation_result.file_errors) == 1
        error = validation_result.file_errors['/data/path/file2.pp']
        assert '1234' in error.stash_errors
        assert '5678' in error.stash_errors

    def test_check_consistent_stash_with_all_empty_stash(self):
        """Test check_consistent_stash when all files have empty stash dicts."""
        stash_in_file = {
            'file1.pp': {},
            'file2.pp': {},
            'file3.pp': {}
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - no errors (all consistently empty)
        assert len(validation_result.file_errors) == 0

    def test_check_consistent_stash_uses_first_file_as_reference(self):
        """Test check_consistent_stash uses the first file in iteration order as reference."""
        stash_in_file = {
            'file1.pp': {'1234': 10},
            'file2.pp': {'5678': 20},
            'file3.pp': {'9012': 30}
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - file1 is not in errors (it's the reference)
        # file2 and file3 have errors
        assert '/data/path/file1.pp' not in validation_result.file_errors
        assert len(validation_result.file_errors) == 2

    def test_check_consistent_stash_with_many_files(self):
        """Test check_consistent_stash with many files."""
        stash_in_file = {}
        reference_stash = {'1234': 10, '5678': 20}

        for i in range(20):
            if i == 0:
                stash_in_file[f'file{i}.pp'] = reference_stash.copy()
            elif i % 3 == 0:
                stash_in_file[f'file{i}.pp'] = reference_stash.copy()  # Consistent
            else:
                stash_in_file[f'file{i}.pp'] = {'1234': 15, '5678': 20}  # Inconsistent

        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - inconsistent files have errors
        # Files 1, 2, 4, 5, 7, 8, 10, 11, 13, 14, 16, 17, 19 are inconsistent (13 files)
        assert len(validation_result.file_errors) == 13

    def test_check_consistent_stash_constructs_correct_filepath(self):
        """Test check_consistent_stash constructs file paths correctly."""
        stash_in_file = {
            'file1.pp': {'1234': 10},
            'file2.pp': {'1234': 15}
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        check_consistent_stash(stash_in_file, validation_result, '/custom/path', 'daily')

        # Verify - filepath uses provided path
        assert '/custom/path/file2.pp' in validation_result.file_errors
        error = validation_result.file_errors['/custom/path/file2.pp']
        assert error.filepath == '/custom/path/file2.pp'

    def test_check_consistent_stash_returns_none(self):
        """Test check_consistent_stash returns None."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20}
        }
        validation_result = StreamValidationResult('ap4')

        # Execute
        result = check_consistent_stash(stash_in_file, validation_result, '/data/path', 'daily')

        # Verify - returns None
        assert result is None
