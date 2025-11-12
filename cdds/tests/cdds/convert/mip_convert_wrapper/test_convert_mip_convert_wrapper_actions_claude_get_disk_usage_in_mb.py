# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.mip_convert_wrapper.actions.get_disk_usage_in_mb function.
"""
import os
import pytest
import subprocess

from cdds.convert.mip_convert_wrapper.actions import get_disk_usage_in_mb


class TestGetDiskUsageInMb:
    """Tests for get_disk_usage_in_mb function."""

    def test_get_disk_usage_in_mb_empty_directory(self, tmp_path):
        """Test get_disk_usage_in_mb returns non-negative value for empty directory."""
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()

        # Execute
        result = get_disk_usage_in_mb(str(empty_dir))

        # Verify result is an integer and non-negative
        assert isinstance(result, int)
        assert result >= 0

    def test_get_disk_usage_in_mb_with_small_file(self, tmp_path):
        """Test get_disk_usage_in_mb with a small file (less than 1MB)."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create a small file (1KB)
        small_file = test_dir / "small.txt"
        small_file.write_text("x" * 1024)

        # Execute
        result = get_disk_usage_in_mb(str(test_dir))

        # Verify result is non-negative (may be 0 or 1 depending on filesystem)
        assert isinstance(result, int)
        assert result >= 0

    def test_get_disk_usage_in_mb_with_1mb_file(self, tmp_path):
        """Test get_disk_usage_in_mb with approximately 1MB file."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create a file of approximately 1MB
        large_file = test_dir / "1mb.dat"
        large_file.write_bytes(b"x" * (1024 * 1024))

        # Execute
        result = get_disk_usage_in_mb(str(test_dir))

        # Verify result is at least 1MB (could be slightly more due to filesystem overhead)
        assert isinstance(result, int)
        assert result >= 1

    def test_get_disk_usage_in_mb_with_multiple_files(self, tmp_path):
        """Test get_disk_usage_in_mb with multiple files."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create several files totaling approximately 3MB
        for i in range(3):
            file_path = test_dir / f"file_{i}.dat"
            file_path.write_bytes(b"x" * (1024 * 1024))

        # Execute
        result = get_disk_usage_in_mb(str(test_dir))

        # Verify result is at least 3MB
        assert isinstance(result, int)
        assert result >= 3

    def test_get_disk_usage_in_mb_with_nested_directories(self, tmp_path):
        """Test get_disk_usage_in_mb includes nested directories."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create nested structure with files
        subdir1 = test_dir / "subdir1"
        subdir1.mkdir()
        (subdir1 / "file1.dat").write_bytes(b"x" * (1024 * 1024))

        subdir2 = test_dir / "subdir2"
        subdir2.mkdir()
        (subdir2 / "file2.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute
        result = get_disk_usage_in_mb(str(test_dir))

        # Verify result includes both files (at least 2MB)
        assert isinstance(result, int)
        assert result >= 2

    def test_get_disk_usage_in_mb_with_deeply_nested_structure(self, tmp_path):
        """Test get_disk_usage_in_mb with deeply nested directory structure."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create deeply nested structure
        current = test_dir
        for i in range(5):
            current = current / f"level_{i}"
            current.mkdir()

        # Add a file at the deepest level
        (current / "deep_file.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute
        result = get_disk_usage_in_mb(str(test_dir))

        # Verify result includes the deep file
        assert isinstance(result, int)
        assert result >= 1

    def test_get_disk_usage_in_mb_returns_integer(self, tmp_path):
        """Test get_disk_usage_in_mb always returns an integer."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create file with non-round MB size
        file_path = test_dir / "file.dat"
        file_path.write_bytes(b"x" * (1024 * 1024 + 512 * 1024))  # 1.5MB

        # Execute
        result = get_disk_usage_in_mb(str(test_dir))

        # Verify result is integer (not float)
        assert isinstance(result, int)
        assert not isinstance(result, bool)  # int but not bool

    def test_get_disk_usage_in_mb_nonexistent_directory_raises_error(self, tmp_path):
        """Test get_disk_usage_in_mb raises error for nonexistent directory."""
        nonexistent = tmp_path / "does_not_exist"

        # Execute and expect subprocess.CalledProcessError
        with pytest.raises(subprocess.CalledProcessError):
            get_disk_usage_in_mb(str(nonexistent))

    def test_get_disk_usage_in_mb_with_absolute_path(self, tmp_path):
        """Test get_disk_usage_in_mb works with absolute path."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create a file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute with absolute path
        abs_path = str(test_dir.absolute())
        result = get_disk_usage_in_mb(abs_path)

        # Verify result is valid
        assert isinstance(result, int)
        assert result >= 1

    def test_get_disk_usage_in_mb_with_relative_path(self, tmp_path):
        """Test get_disk_usage_in_mb works with relative path."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create a file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Change to parent directory and use relative path
        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)

            # Execute with relative path
            result = get_disk_usage_in_mb("test")

            # Verify result is valid
            assert isinstance(result, int)
            assert result >= 1

        finally:
            os.chdir(original_cwd)

    def test_get_disk_usage_in_mb_with_symlinks(self, tmp_path):
        """Test get_disk_usage_in_mb behavior with symlinks."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create a file
        real_file = test_dir / "real_file.dat"
        real_file.write_bytes(b"x" * (1024 * 1024))

        # Create a symlink to the file
        symlink = test_dir / "symlink.dat"
        try:
            symlink.symlink_to(real_file)

            # Execute
            result = get_disk_usage_in_mb(str(test_dir))

            # Verify result is valid (du typically doesn't double-count symlinks)
            assert isinstance(result, int)
            assert result >= 1

        except OSError:
            # Skip if symlinks not supported on this platform
            pytest.skip("Symlinks not supported on this platform")

    def test_get_disk_usage_in_mb_with_large_directory(self, tmp_path):
        """Test get_disk_usage_in_mb with larger directory (10MB+)."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create multiple files totaling approximately 10MB
        for i in range(10):
            file_path = test_dir / f"large_{i}.dat"
            file_path.write_bytes(b"x" * (1024 * 1024))

        # Execute
        result = get_disk_usage_in_mb(str(test_dir))

        # Verify result is at least 10MB
        assert isinstance(result, int)
        assert result >= 10

    def test_get_disk_usage_in_mb_with_mixed_file_sizes(self, tmp_path):
        """Test get_disk_usage_in_mb with various file sizes."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create files of various sizes
        (test_dir / "tiny.txt").write_bytes(b"x" * 100)  # 100 bytes
        (test_dir / "small.txt").write_bytes(b"x" * 10240)  # 10KB
        (test_dir / "medium.dat").write_bytes(b"x" * (512 * 1024))  # 512KB
        (test_dir / "large.dat").write_bytes(b"x" * (2 * 1024 * 1024))  # 2MB

        # Execute
        result = get_disk_usage_in_mb(str(test_dir))

        # Verify result is at least 2MB (from large.dat)
        assert isinstance(result, int)
        assert result >= 2

    def test_get_disk_usage_in_mb_with_subdirectories_and_files(self, tmp_path):
        """Test get_disk_usage_in_mb with complex directory structure."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create files at root level
        (test_dir / "root1.dat").write_bytes(b"x" * (1024 * 1024))

        # Create subdirectories with files
        subdir1 = test_dir / "sub1"
        subdir1.mkdir()
        (subdir1 / "sub1_file.dat").write_bytes(b"x" * (1024 * 1024))

        subdir2 = test_dir / "sub2"
        subdir2.mkdir()
        (subdir2 / "sub2_file.dat").write_bytes(b"x" * (1024 * 1024))

        # Create nested subdirectory
        subdir3 = subdir1 / "nested"
        subdir3.mkdir()
        (subdir3 / "nested_file.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute
        result = get_disk_usage_in_mb(str(test_dir))

        # Verify result includes all files (at least 4MB)
        assert isinstance(result, int)
        assert result >= 4

    def test_get_disk_usage_in_mb_consistency(self, tmp_path):
        """Test get_disk_usage_in_mb returns consistent results."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create some files
        (test_dir / "file1.dat").write_bytes(b"x" * (1024 * 1024))
        (test_dir / "file2.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute multiple times
        result1 = get_disk_usage_in_mb(str(test_dir))
        result2 = get_disk_usage_in_mb(str(test_dir))
        result3 = get_disk_usage_in_mb(str(test_dir))

        # Verify results are consistent
        assert result1 == result2 == result3
        assert result1 >= 2

    def test_get_disk_usage_in_mb_with_empty_subdirectories(self, tmp_path):
        """Test get_disk_usage_in_mb with empty subdirectories."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create empty subdirectories
        (test_dir / "empty1").mkdir()
        (test_dir / "empty2").mkdir()
        (test_dir / "empty3").mkdir()

        # Add one file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute
        result = get_disk_usage_in_mb(str(test_dir))

        # Verify result is at least 1MB (empty dirs contribute minimal space)
        assert isinstance(result, int)
        assert result >= 1
