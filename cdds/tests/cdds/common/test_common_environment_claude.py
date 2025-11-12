# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import sys
from cdds.common.environment import add_to_path


class TestAddToPath:
    """Tests for add_to_path function"""

    def test_add_single_path(self):
        """Test adding a single path to sys.path"""
        # Store original sys.path length
        original_length = len(sys.path)
        test_path = "/test/path/one"

        # Add the path
        add_to_path(test_path)

        # Verify the path was added
        assert len(sys.path) == original_length + 1
        assert sys.path[-1] == test_path

        # Cleanup
        sys.path.remove(test_path)

    def test_add_multiple_paths(self):
        """Test adding multiple paths sequentially"""
        # Store original sys.path length
        original_length = len(sys.path)
        test_paths = ["/test/path/first", "/test/path/second", "/test/path/third"]

        # Add multiple paths
        for path in test_paths:
            add_to_path(path)

        # Verify all paths were added in order
        assert len(sys.path) == original_length + len(test_paths)
        for i, path in enumerate(test_paths):
            assert sys.path[original_length + i] == path

        # Cleanup
        for path in test_paths:
            sys.path.remove(path)

    def test_add_duplicate_path(self):
        """Test that adding a duplicate path still appends it (sys.path allows duplicates)"""
        # Store original sys.path length
        original_length = len(sys.path)
        test_path = "/test/path/duplicate"

        # Add the same path twice
        add_to_path(test_path)
        add_to_path(test_path)

        # Verify both instances were added
        assert len(sys.path) == original_length + 2
        assert sys.path[-2] == test_path
        assert sys.path[-1] == test_path

        # Cleanup
        sys.path.remove(test_path)
        sys.path.remove(test_path)

    def test_add_empty_string(self):
        """Test adding an empty string path"""
        # Store original sys.path length
        original_length = len(sys.path)
        test_path = ""

        # Add empty string
        add_to_path(test_path)

        # Verify it was added
        assert len(sys.path) == original_length + 1
        assert sys.path[-1] == test_path

        # Cleanup
        sys.path.remove(test_path)

    def test_add_relative_path(self):
        """Test adding a relative path"""
        # Store original sys.path length
        original_length = len(sys.path)
        test_path = "../relative/path"

        # Add relative path
        add_to_path(test_path)

        # Verify it was added
        assert len(sys.path) == original_length + 1
        assert sys.path[-1] == test_path

        # Cleanup
        sys.path.remove(test_path)

    def test_add_path_with_special_characters(self):
        """Test adding a path with special characters"""
        # Store original sys.path length
        original_length = len(sys.path)
        test_path = "/test/path with spaces/and-dashes_underscores"

        # Add path with special characters
        add_to_path(test_path)

        # Verify it was added
        assert len(sys.path) == original_length + 1
        assert sys.path[-1] == test_path

        # Cleanup
        sys.path.remove(test_path)

    def test_add_path_persists_in_sys_path(self):
        """Test that added path is accessible from sys.path"""
        test_path = "/test/path/verify"

        # Add the path
        add_to_path(test_path)

        # Verify it can be found in sys.path
        assert test_path in sys.path

        # Cleanup
        sys.path.remove(test_path)

    def test_add_windows_style_path(self):
        """Test adding a Windows-style path (with backslashes)"""
        # Store original sys.path length
        original_length = len(sys.path)
        test_path = "C:\\test\\windows\\path"

        # Add Windows-style path
        add_to_path(test_path)

        # Verify it was added
        assert len(sys.path) == original_length + 1
        assert sys.path[-1] == test_path

        # Cleanup
        sys.path.remove(test_path)

    def test_add_path_with_trailing_slash(self):
        """Test adding a path with trailing slash"""
        # Store original sys.path length
        original_length = len(sys.path)
        test_path = "/test/path/with/trailing/slash/"

        # Add path with trailing slash
        add_to_path(test_path)

        # Verify it was added exactly as provided
        assert len(sys.path) == original_length + 1
        assert sys.path[-1] == test_path

        # Cleanup
        sys.path.remove(test_path)

    def test_add_dot_path(self):
        """Test adding current directory notation"""
        # Store original sys.path length
        original_length = len(sys.path)
        test_path = "."

        # Add dot path
        add_to_path(test_path)

        # Verify it was added
        assert len(sys.path) == original_length + 1
        assert sys.path[-1] == test_path

        # Cleanup
        sys.path.remove(test_path)
