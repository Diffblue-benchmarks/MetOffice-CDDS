# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import os
import tempfile
import shutil
from cdds.common.paths.file_system import (
    construct_string_from_facet_string,
    create_directory,
    get_directories,
    PathType
)


class TestConstructStringFromFacetString:
    """Tests for construct_string_from_facet_string function"""

    def test_construct_path_basic(self):
        """Test basic path construction with PATH type"""
        facet_values = {'project': 'CMIP', 'experiment': 'amip', 'package': 'phase1'}
        result = construct_string_from_facet_string(
            'project|experiment|package',
            facet_values
        )
        assert result == os.path.join('CMIP', 'amip', 'phase1')

    def test_construct_filename_basic(self):
        """Test basic filename construction with FILE_NAME type"""
        facet_values = {'project': 'CMIP', 'experiment': 'amip', 'package': 'phase1'}
        result = construct_string_from_facet_string(
            'experiment|package|project',
            facet_values,
            string_type=PathType.FILE_NAME
        )
        assert result == 'amip_phase1_CMIP'

    def test_construct_path_different_order(self):
        """Test path construction with different ordering of facets"""
        facet_values = {'a': '1', 'b': '2', 'c': '3'}
        result = construct_string_from_facet_string(
            'c|a|b',
            facet_values,
            string_type=PathType.PATH
        )
        assert result == os.path.join('3', '1', '2')

    def test_construct_with_single_facet(self):
        """Test construction with a single facet"""
        facet_values = {'single': 'value'}
        result = construct_string_from_facet_string('single', facet_values)
        assert result == 'value'

    def test_construct_with_space_in_value(self):
        """Test that values with spaces use only the first part"""
        facet_values = {'project': 'CMIP Phase 2', 'experiment': 'test'}
        result = construct_string_from_facet_string(
            'project|experiment',
            facet_values
        )
        # Should use 'CMIP' not 'CMIP Phase 2'
        assert result == os.path.join('CMIP', 'test')

    def test_construct_filename_with_space_in_value(self):
        """Test filename construction with spaces in values"""
        facet_values = {'a': 'first word', 'b': 'second'}
        result = construct_string_from_facet_string(
            'a|b',
            facet_values,
            string_type=PathType.FILE_NAME
        )
        # Should use 'first' not 'first word'
        assert result == 'first_second'

    def test_construct_missing_facet_raises_error(self):
        """Test that missing facet raises ValueError"""
        facet_values = {'project': 'CMIP'}
        with pytest.raises(ValueError) as exc_info:
            construct_string_from_facet_string(
                'project|missing_facet',
                facet_values
            )
        assert 'missing_facet' in str(exc_info.value)
        assert 'not available' in str(exc_info.value)

    def test_construct_with_numeric_values(self):
        """Test construction with numeric values (converted to strings)"""
        facet_values = {'version': 1, 'revision': 2}
        result = construct_string_from_facet_string(
            'version|revision',
            facet_values,
            string_type=PathType.FILE_NAME
        )
        assert result == '1_2'

    def test_construct_with_empty_facet_string(self):
        """Test with empty facet string"""
        facet_values = {'a': 'value'}
        # Empty string split by | gives ['']
        with pytest.raises(ValueError):
            construct_string_from_facet_string('', facet_values)

    def test_construct_path_type_enum(self):
        """Test using PathType enum directly"""
        facet_values = {'a': '1', 'b': '2'}
        result_path = construct_string_from_facet_string(
            'a|b',
            facet_values,
            string_type=PathType.PATH
        )
        result_filename = construct_string_from_facet_string(
            'a|b',
            facet_values,
            string_type=PathType.FILE_NAME
        )
        assert result_path == os.path.join('1', '2')
        assert result_filename == '1_2'

    def test_construct_with_multiple_spaces_in_value(self):
        """Test values with multiple consecutive spaces"""
        facet_values = {'test': 'first  second  third'}
        result = construct_string_from_facet_string('test', facet_values)
        # split(' ') will split on single space, so 'first' is returned
        assert result == 'first'


class TestCreateDirectory:
    """Tests for create_directory function"""

    def test_create_new_directory(self, tmp_path):
        """Test creating a new directory that doesn't exist"""
        new_dir = tmp_path / "new_directory"
        assert not new_dir.exists()

        create_directory(str(new_dir))

        assert new_dir.exists()
        assert new_dir.is_dir()

    def test_create_nested_directories(self, tmp_path):
        """Test creating nested directories"""
        nested_dir = tmp_path / "level1" / "level2" / "level3"
        assert not nested_dir.exists()

        create_directory(str(nested_dir))

        assert nested_dir.exists()
        assert nested_dir.is_dir()

    def test_create_existing_directory(self, tmp_path, caplog):
        """Test creating a directory that already exists logs warning"""
        existing_dir = tmp_path / "existing"
        existing_dir.mkdir()
        assert existing_dir.exists()

        create_directory(str(existing_dir))

        # Directory should still exist
        assert existing_dir.exists()
        # Should log a warning
        assert any('already exists' in record.message for record in caplog.records)

    def test_create_directory_with_trailing_slash(self, tmp_path):
        """Test creating directory with trailing slash"""
        new_dir = tmp_path / "with_slash"

        create_directory(str(new_dir) + "/")

        assert new_dir.exists()

    def test_create_absolute_path(self, tmp_path):
        """Test creating directory with absolute path"""
        abs_dir = tmp_path / "absolute_test"

        create_directory(str(abs_dir))

        assert abs_dir.exists()


class TestGetDirectories:
    """Tests for get_directories function"""

    def test_get_directories_simple_path(self):
        """Test getting directories from a simple path"""
        result = get_directories('my/test/path')
        expected = ['my', os.path.join('my', 'test'), os.path.join('my', 'test', 'path')]
        assert result == expected

    def test_get_directories_with_leading_separator(self):
        """Test getting directories from path starting with separator"""
        result = get_directories('/starts/with/sep')
        expected = [
            os.path.join(os.sep, 'starts'),
            os.path.join(os.sep, 'starts', 'with'),
            os.path.join(os.sep, 'starts', 'with', 'sep')
        ]
        assert result == expected

    def test_get_directories_single_directory(self):
        """Test with single directory"""
        result = get_directories('single')
        assert result == ['single']

    def test_get_directories_with_trailing_separator(self):
        """Test with trailing separator"""
        result = get_directories('path/with/trailing/')
        expected = ['path', os.path.join('path', 'with'), os.path.join('path', 'with', 'trailing')]
        assert result == expected

    def test_get_directories_empty_string(self):
        """Test with empty string"""
        result = get_directories('')
        assert result == []

    def test_get_directories_only_separator(self):
        """Test with only separator"""
        result = get_directories('/')
        assert result == []

    def test_get_directories_with_root_dir_matching(self):
        """Test with root_dir parameter when path is child of root"""
        result = get_directories('/root/child/grandchild', root_dir='/root')
        expected = [
            os.path.join(os.sep, 'root', 'child'),
            os.path.join(os.sep, 'root', 'child', 'grandchild')
        ]
        assert result == expected

    def test_get_directories_with_root_dir_not_matching(self):
        """Test with root_dir when path is not a child of root"""
        result = get_directories('/different/path/here', root_dir='/root')
        expected = [
            os.path.join(os.sep, 'different'),
            os.path.join(os.sep, 'different', 'path'),
            os.path.join(os.sep, 'different', 'path', 'here')
        ]
        assert result == expected

    def test_get_directories_with_root_dir_relative_path(self):
        """Test with root_dir on a relative path"""
        result = get_directories('relative/path', root_dir='some/root')
        # Path doesn't start with root, so root_dir is ignored
        expected = ['relative', os.path.join('relative', 'path')]
        assert result == expected

    def test_get_directories_multiple_separators(self):
        """Test with multiple consecutive separators"""
        result = get_directories('path//with///multiple')
        # Multiple separators should be handled by split which filters empty strings
        expected = ['path', os.path.join('path', 'with'), os.path.join('path', 'with', 'multiple')]
        assert result == expected

    def test_get_directories_root_dir_same_as_path(self):
        """Test when root_dir is the same as path"""
        result = get_directories('/root/dir', root_dir='/root/dir')
        # Should return empty list since all directories are filtered out
        assert result == []

    def test_get_directories_root_dir_longer_than_path(self):
        """Test when root_dir is longer than path"""
        result = get_directories('/short', root_dir='/short/and/long')
        # Path is not a child of root_dir
        expected = [os.path.join(os.sep, 'short')]
        assert result == expected

    def test_get_directories_with_root_dir_trailing_slash(self):
        """Test with root_dir having trailing slash"""
        result = get_directories('/root/child/path', root_dir='/root/')
        expected = [
            os.path.join(os.sep, 'root', 'child'),
            os.path.join(os.sep, 'root', 'child', 'path')
        ]
        assert result == expected
