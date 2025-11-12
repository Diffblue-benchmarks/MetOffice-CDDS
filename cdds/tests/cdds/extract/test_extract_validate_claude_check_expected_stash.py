# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.validate.check_expected_stash
"""
import os
import pytest

from cdds.extract.validate import check_expected_stash
from cdds.extract.common import StreamValidationResult, StashError


class TestCheckExpectedStash:
    """Test check_expected_stash function."""

    def test_check_expected_stash_with_all_expected_codes_present(self):
        """Test check_expected_stash when all expected stash codes are present."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},
            'file2.pp': {'1234': 15, '5678': 25}
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}  # Strings to match stash_in_file keys

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - no errors should be added
        assert len(validation_result.file_errors) == 0

    def test_check_expected_stash_with_missing_stash_code_in_one_file(self):
        """Test check_expected_stash when one file is missing an expected stash code."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20},  # Has all expected
            'file2.pp': {'1234': 15}  # Missing 5678
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - error added for file2.pp
        assert len(validation_result.file_errors) == 1
        assert '/data/path/file2.pp' in validation_result.file_errors
        error = validation_result.file_errors['/data/path/file2.pp']
        assert isinstance(error, StashError)
        assert error.error_message == "STASH errors"
        assert '5678' in error.stash_errors

    def test_check_expected_stash_with_all_files_missing_stash_codes(self):
        """Test check_expected_stash when all files are missing expected stash codes."""
        stash_in_file = {
            'file1.pp': {'1234': 10},  # Missing 5678
            'file2.pp': {'5678': 20}  # Missing 1234
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - errors added for both files
        assert len(validation_result.file_errors) == 2
        assert '/data/path/file1.pp' in validation_result.file_errors
        assert '/data/path/file2.pp' in validation_result.file_errors

    def test_check_expected_stash_with_empty_expected_stash(self):
        """Test check_expected_stash with empty expected stash set."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20}
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = set()  # No expected stash codes

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - no errors (empty set difference is empty)
        assert len(validation_result.file_errors) == 0

    def test_check_expected_stash_with_empty_stash_in_file(self):
        """Test check_expected_stash when file has no stash codes but some are expected."""
        stash_in_file = {
            'file1.pp': {}  # No stash codes in file
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - error added with all expected stash codes missing
        assert len(validation_result.file_errors) == 1
        error = validation_result.file_errors['/data/path/file1.pp']
        assert '1234' in error.stash_errors
        assert '5678' in error.stash_errors

    def test_check_expected_stash_with_extra_stash_codes(self):
        """Test check_expected_stash when files have more stash codes than expected."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20, '9012': 30}  # 9012 is extra
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - no errors (extra stash codes are allowed)
        assert len(validation_result.file_errors) == 0

    def test_check_expected_stash_with_multiple_missing_codes_in_one_file(self):
        """Test check_expected_stash when one file is missing multiple stash codes."""
        stash_in_file = {
            'file1.pp': {'1234': 10}  # Missing 5678, 9012, 3456
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678', '9012', '3456'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - error added with all missing codes
        assert len(validation_result.file_errors) == 1
        error = validation_result.file_errors['/data/path/file1.pp']
        assert '5678' in error.stash_errors
        assert '9012' in error.stash_errors
        assert '3456' in error.stash_errors
        assert len(error.stash_errors) == 3

    def test_check_expected_stash_does_not_modify_valid_files(self):
        """Test check_expected_stash doesn't add errors for files with all expected codes."""
        stash_in_file = {
            'file1.pp': {'1234': 10},  # Missing 5678
            'file2.pp': {'1234': 10, '5678': 20},  # Has all expected
            'file3.pp': {'5678': 20}  # Missing 1234
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - only file1 and file3 have errors, not file2
        assert len(validation_result.file_errors) == 2
        assert '/data/path/file1.pp' in validation_result.file_errors
        assert '/data/path/file2.pp' not in validation_result.file_errors
        assert '/data/path/file3.pp' in validation_result.file_errors

    def test_check_expected_stash_with_no_files(self):
        """Test check_expected_stash with empty stash_in_file dict."""
        stash_in_file = {}
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - no errors (no files to check)
        assert len(validation_result.file_errors) == 0

    def test_check_expected_stash_creates_stash_error_with_correct_filepath(self):
        """Test check_expected_stash creates StashError with correct file path."""
        stash_in_file = {
            'file1.pp': {'1234': 10}
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - filepath is constructed correctly
        error = validation_result.file_errors['/data/path/file1.pp']
        assert error.filepath == '/data/path/file1.pp'

    def test_check_expected_stash_creates_stash_error_with_correct_message(self):
        """Test check_expected_stash creates StashError with correct error message."""
        stash_in_file = {
            'file1.pp': {'1234': 10}
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - error message is correct
        error = validation_result.file_errors['/data/path/file1.pp']
        assert error.error_message == "STASH errors"

    def test_check_expected_stash_with_string_stash_codes(self):
        """Test check_expected_stash with stash codes as strings in stash_in_file."""
        stash_in_file = {
            'file1.pp': {'1234': 10, '5678': 20}  # String keys
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}  # String values to match

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - no errors (types match)
        assert len(validation_result.file_errors) == 0

    def test_check_expected_stash_with_many_files(self):
        """Test check_expected_stash with many files."""
        # Create many files with missing stash codes
        stash_in_file = {}
        for i in range(20):
            if i % 2 == 0:
                stash_in_file[f'file{i}.pp'] = {'1234': 10, '5678': 20}  # Has all
            else:
                stash_in_file[f'file{i}.pp'] = {'1234': 10}  # Missing 5678

        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - half the files have errors
        assert len(validation_result.file_errors) == 10

    def test_check_expected_stash_with_different_paths(self):
        """Test check_expected_stash constructs file paths correctly with different base paths."""
        stash_in_file = {
            'file1.pp': {'1234': 10}
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute with different path
        check_expected_stash(stash_in_file, validation_result, '/some/other/path', expected_stash)

        # Verify - filepath uses provided path
        assert '/some/other/path/file1.pp' in validation_result.file_errors

    def test_check_expected_stash_stash_error_is_instance_of_file_content_error(self):
        """Test check_expected_stash creates StashError which is also a FileContentError."""
        stash_in_file = {
            'file1.pp': {'1234': 10}
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - StashError is a FileContentError
        from cdds.extract.common import FileContentError
        error = validation_result.file_errors['/data/path/file1.pp']
        assert isinstance(error, FileContentError)

    def test_check_expected_stash_adds_all_missing_codes_to_stash_errors_list(self):
        """Test check_expected_stash adds each missing stash code to the error's stash_errors list."""
        stash_in_file = {
            'file1.pp': {}  # Missing all
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678', '9012'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - all missing codes are in stash_errors list
        error = validation_result.file_errors['/data/path/file1.pp']
        assert set(error.stash_errors) == {'1234', '5678', '9012'}

    def test_check_expected_stash_with_single_expected_code(self):
        """Test check_expected_stash with single expected stash code."""
        stash_in_file = {
            'file1.pp': {'5678': 20}
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234'}  # Single expected code

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - error for missing single code
        assert len(validation_result.file_errors) == 1
        error = validation_result.file_errors['/data/path/file1.pp']
        assert error.stash_errors == ['1234']

    def test_check_expected_stash_ignores_stash_code_counts(self):
        """Test check_expected_stash only checks presence, not counts."""
        stash_in_file = {
            'file1.pp': {'1234': 1, '5678': 1000}  # Different counts
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify - no errors (counts don't matter, only presence)
        assert len(validation_result.file_errors) == 0

    def test_check_expected_stash_with_none_stash_in_file(self):
        """Test check_expected_stash when stash value is None (unreadable file)."""
        stash_in_file = {
            'file1.pp': None  # Unreadable file
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute - should handle None gracefully (likely will error)
        # The function will try to call stash.keys() on None, which will raise AttributeError
        with pytest.raises(AttributeError):
            check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

    def test_check_expected_stash_with_special_characters_in_filename(self):
        """Test check_expected_stash with special characters in filenames."""
        stash_in_file = {
            'file-1.pp': {'1234': 10},
            'file_2.pp': {'1234': 10, '5678': 20}
        }
        validation_result = StreamValidationResult('ap4')
        expected_stash = {'1234', '5678'}

        # Execute
        check_expected_stash(stash_in_file, validation_result, '/data/path', expected_stash)

        # Verify
        assert len(validation_result.file_errors) == 1
        assert '/data/path/file-1.pp' in validation_result.file_errors
