# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.validate.validate_file_names
"""
import os
import pytest
import tempfile
from pathlib import Path

from cdds.extract.validate import validate_file_names
from cdds.extract.common import StreamValidationResult
from cdds.extract.constants import STREAMTYPE_PP, STREAMTYPE_NC


class TestValidateFileNames:
    """Test validate_file_names function."""

    def test_validate_file_names_with_matching_pp_files(self):
        """Test validate_file_names when actual files match expected files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create PP files
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()
            Path(tmpdir, 'file3.pp').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file1.pp', 'file2.pp', 'file3.pp']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify
            assert validation_result.file_names_expected == {'file1.pp', 'file2.pp', 'file3.pp'}
            assert validation_result.file_names_actual == {'file1.pp', 'file2.pp', 'file3.pp'}

    def test_validate_file_names_with_matching_nc_files(self):
        """Test validate_file_names when actual NetCDF files match expected files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create NetCDF files
            Path(tmpdir, 'data1.nc').touch()
            Path(tmpdir, 'data2.nc').touch()

            validation_result = StreamValidationResult('onm')
            expected_filenames = ['data1.nc', 'data2.nc']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_NC)

            # Verify
            assert validation_result.file_names_expected == {'data1.nc', 'data2.nc'}
            assert validation_result.file_names_actual == {'data1.nc', 'data2.nc'}

    def test_validate_file_names_with_missing_files(self):
        """Test validate_file_names when some expected files are missing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create only 2 out of 3 expected files
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file1.pp', 'file2.pp', 'file3.pp']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify
            assert validation_result.file_names_expected == {'file1.pp', 'file2.pp', 'file3.pp'}
            assert validation_result.file_names_actual == {'file1.pp', 'file2.pp'}

    def test_validate_file_names_with_unexpected_files(self):
        """Test validate_file_names when there are unexpected files present."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create expected files plus extra unexpected files
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()
            Path(tmpdir, 'unexpected.pp').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file1.pp', 'file2.pp']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify
            assert validation_result.file_names_expected == {'file1.pp', 'file2.pp'}
            assert validation_result.file_names_actual == {'file1.pp', 'file2.pp', 'unexpected.pp'}

    def test_validate_file_names_with_no_expected_files(self):
        """Test validate_file_names with empty expected files list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create some files
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = []

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify
            assert validation_result.file_names_expected == set()
            assert validation_result.file_names_actual == {'file1.pp', 'file2.pp'}

    def test_validate_file_names_with_no_actual_files(self):
        """Test validate_file_names when directory has no files of the expected type."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create no files

            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file1.pp', 'file2.pp']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify
            assert validation_result.file_names_expected == {'file1.pp', 'file2.pp'}
            assert validation_result.file_names_actual == set()

    def test_validate_file_names_filters_by_file_type(self):
        """Test validate_file_names only includes files matching the file_type."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create mixed file types
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()
            Path(tmpdir, 'file3.nc').touch()
            Path(tmpdir, 'file4.txt').touch()
            Path(tmpdir, 'readme.md').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file1.pp', 'file2.pp']

            # Execute - should only consider .pp files
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify - only .pp files are in actual
            assert validation_result.file_names_expected == {'file1.pp', 'file2.pp'}
            assert validation_result.file_names_actual == {'file1.pp', 'file2.pp'}

    def test_validate_file_names_with_nc_files_ignores_pp_files(self):
        """Test validate_file_names with NC type ignores PP files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create mixed file types
            Path(tmpdir, 'data1.nc').touch()
            Path(tmpdir, 'data2.nc').touch()
            Path(tmpdir, 'file1.pp').touch()

            validation_result = StreamValidationResult('onm')
            expected_filenames = ['data1.nc', 'data2.nc']

            # Execute - should only consider .nc files
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_NC)

            # Verify - only .nc files are in actual
            assert validation_result.file_names_expected == {'data1.nc', 'data2.nc'}
            assert validation_result.file_names_actual == {'data1.nc', 'data2.nc'}

    def test_validate_file_names_handles_duplicate_expected_filenames(self):
        """Test validate_file_names with duplicate names in expected list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()

            validation_result = StreamValidationResult('ap4')
            # Duplicate names in list - should be converted to set
            expected_filenames = ['file1.pp', 'file2.pp', 'file1.pp']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify - duplicates removed when converted to set
            assert validation_result.file_names_expected == {'file1.pp', 'file2.pp'}
            assert validation_result.file_names_actual == {'file1.pp', 'file2.pp'}

    def test_validate_file_names_with_empty_directory(self):
        """Test validate_file_names with empty directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file1.pp']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify
            assert validation_result.file_names_expected == {'file1.pp'}
            assert validation_result.file_names_actual == set()

    def test_validate_file_names_stores_sets_not_lists(self):
        """Test validate_file_names stores results as sets, not lists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, 'file1.pp').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file1.pp']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify both are sets
            assert isinstance(validation_result.file_names_expected, set)
            assert isinstance(validation_result.file_names_actual, set)

    def test_validate_file_names_with_special_characters_in_filenames(self):
        """Test validate_file_names with special characters in filenames."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files with various characters
            Path(tmpdir, 'file-1.pp').touch()
            Path(tmpdir, 'file_2.pp').touch()
            Path(tmpdir, 'file.3.pp').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file-1.pp', 'file_2.pp', 'file.3.pp']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify
            assert validation_result.file_names_expected == {'file-1.pp', 'file_2.pp', 'file.3.pp'}
            assert validation_result.file_names_actual == {'file-1.pp', 'file_2.pp', 'file.3.pp'}

    def test_validate_file_names_case_sensitive(self):
        """Test validate_file_names is case-sensitive for filenames."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files with different cases
            Path(tmpdir, 'File1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file1.pp', 'file2.pp']  # lowercase

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify - case matters
            assert validation_result.file_names_expected == {'file1.pp', 'file2.pp'}
            # On case-sensitive filesystems, 'File1.pp' != 'file1.pp'
            assert validation_result.file_names_actual == {'File1.pp', 'file2.pp'}

    def test_validate_file_names_with_many_files(self):
        """Test validate_file_names with a large number of files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create many files
            num_files = 100
            for i in range(num_files):
                Path(tmpdir, f'file{i:03d}.pp').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = [f'file{i:03d}.pp' for i in range(num_files)]

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify
            expected_set = {f'file{i:03d}.pp' for i in range(num_files)}
            assert validation_result.file_names_expected == expected_set
            assert validation_result.file_names_actual == expected_set

    def test_validate_file_names_with_partial_matches(self):
        """Test validate_file_names with some matching and some missing/extra files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create some matching files
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()
            # Skip file3.pp (missing)
            Path(tmpdir, 'file4.pp').touch()
            # Add unexpected file
            Path(tmpdir, 'extra.pp').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file1.pp', 'file2.pp', 'file3.pp', 'file4.pp']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify
            assert validation_result.file_names_expected == {'file1.pp', 'file2.pp', 'file3.pp', 'file4.pp'}
            assert validation_result.file_names_actual == {'file1.pp', 'file2.pp', 'file4.pp', 'extra.pp'}

    def test_validate_file_names_with_custom_file_extension(self):
        """Test validate_file_names with custom file type extension."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files with custom extension
            Path(tmpdir, 'file1.custom').touch()
            Path(tmpdir, 'file2.custom').touch()
            Path(tmpdir, 'file3.txt').touch()

            validation_result = StreamValidationResult('stream1')
            expected_filenames = ['file1.custom', 'file2.custom']

            # Execute with custom extension
            validate_file_names(tmpdir, validation_result, expected_filenames, '.custom')

            # Verify
            assert validation_result.file_names_expected == {'file1.custom', 'file2.custom'}
            assert validation_result.file_names_actual == {'file1.custom', 'file2.custom'}

    def test_validate_file_names_ignores_subdirectories(self):
        """Test validate_file_names only looks at files in the given directory, not subdirectories."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files in main directory
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp').touch()

            # Create subdirectory with files
            subdir = Path(tmpdir, 'subdir')
            subdir.mkdir()
            Path(subdir, 'file3.pp').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file1.pp', 'file2.pp']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify - should not include file3.pp from subdirectory
            assert validation_result.file_names_expected == {'file1.pp', 'file2.pp'}
            assert validation_result.file_names_actual == {'file1.pp', 'file2.pp'}

    def test_validate_file_names_with_files_not_ending_with_extension(self):
        """Test validate_file_names filters files that don't end with the exact extension."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create files with similar but different extensions
            Path(tmpdir, 'file1.pp').touch()
            Path(tmpdir, 'file2.pp2').touch()  # Different extension
            Path(tmpdir, 'file3.pp.backup').touch()  # Extension followed by more
            Path(tmpdir, 'myfile.pp').touch()

            validation_result = StreamValidationResult('ap4')
            expected_filenames = ['file1.pp', 'myfile.pp']

            # Execute
            validate_file_names(tmpdir, validation_result, expected_filenames, STREAMTYPE_PP)

            # Verify - only files ending with exact extension
            assert validation_result.file_names_expected == {'file1.pp', 'myfile.pp'}
            assert validation_result.file_names_actual == {'file1.pp', 'myfile.pp'}
