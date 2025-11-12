# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.mip_convert_wrapper.actions.check_disk_usage function.
"""
import os
import pytest
import logging

from cdds.convert.mip_convert_wrapper.actions import check_disk_usage
from cdds.convert.exceptions import MipConvertWrapperDiskUsageError


class TestCheckDiskUsage:
    """Tests for check_disk_usage function."""

    def test_check_disk_usage_within_limit(self, tmp_path, caplog):
        """Test check_disk_usage does not raise when usage is within limit."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create a 1MB file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Set max_space higher than actual usage (allow 10MB)
        max_space_in_mb = 10

        # Execute - should not raise
        check_disk_usage(str(test_dir), max_space_in_mb)

        # Verify success message was logged
        assert "usage within allocation" in caplog.text
        assert str(test_dir) in caplog.text

    def test_check_disk_usage_at_exact_limit(self, tmp_path, caplog):
        """Test check_disk_usage does not raise when usage equals limit."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create files totaling approximately 5MB
        for i in range(5):
            (test_dir / f"file_{i}.dat").write_bytes(b"x" * (1024 * 1024))

        # Get actual usage
        from cdds.convert.mip_convert_wrapper.actions import get_disk_usage_in_mb
        actual_usage = get_disk_usage_in_mb(str(test_dir))

        # Set max_space equal to actual usage
        max_space_in_mb = actual_usage

        # Execute - should not raise (usage == limit is OK)
        check_disk_usage(str(test_dir), max_space_in_mb)

        # Verify success message was logged
        assert "usage within allocation" in caplog.text

    def test_check_disk_usage_exceeds_limit_raises_error(self, tmp_path, caplog):
        """Test check_disk_usage raises error when usage exceeds limit."""
        caplog.set_level(logging.ERROR)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create files totaling approximately 5MB
        for i in range(5):
            (test_dir / f"file_{i}.dat").write_bytes(b"x" * (1024 * 1024))

        # Set max_space lower than actual usage (allow only 2MB)
        max_space_in_mb = 2

        # Execute - should raise MipConvertWrapperDiskUsageError
        with pytest.raises(MipConvertWrapperDiskUsageError) as excinfo:
            check_disk_usage(str(test_dir), max_space_in_mb)

        # Verify error message content
        error_message = str(excinfo.value)
        assert "Usage of $TMPDIR measured at" in error_message
        assert "which exceeds allocation of" in error_message
        assert "2MB" in error_message

        # Verify error was logged
        assert "Usage of $TMPDIR measured at" in caplog.text
        assert "which exceeds allocation of" in caplog.text

    def test_check_disk_usage_exceeds_limit_by_one(self, tmp_path):
        """Test check_disk_usage raises error when usage exceeds limit by 1MB."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create files totaling approximately 3MB
        for i in range(3):
            (test_dir / f"file_{i}.dat").write_bytes(b"x" * (1024 * 1024))

        # Get actual usage
        from cdds.convert.mip_convert_wrapper.actions import get_disk_usage_in_mb
        actual_usage = get_disk_usage_in_mb(str(test_dir))

        # Set max_space to be 1 less than actual usage
        max_space_in_mb = actual_usage - 1

        # Execute - should raise
        with pytest.raises(MipConvertWrapperDiskUsageError):
            check_disk_usage(str(test_dir), max_space_in_mb)

    def test_check_disk_usage_with_empty_directory(self, tmp_path, caplog):
        """Test check_disk_usage with empty directory."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Empty directory - usage should be 0 or minimal
        max_space_in_mb = 1

        # Execute - should not raise
        check_disk_usage(str(test_dir), max_space_in_mb)

        # Verify success message
        assert "usage within allocation" in caplog.text

    def test_check_disk_usage_with_large_limit(self, tmp_path, caplog):
        """Test check_disk_usage with very large limit."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create 2MB file
        (test_dir / "file.dat").write_bytes(b"x" * (2 * 1024 * 1024))

        # Set very large limit (1000MB)
        max_space_in_mb = 1000

        # Execute - should not raise
        check_disk_usage(str(test_dir), max_space_in_mb)

        # Verify success message
        assert "usage within allocation" in caplog.text

    def test_check_disk_usage_with_zero_limit(self, tmp_path):
        """Test check_disk_usage with zero limit raises error for non-empty directory."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create small file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Set limit to 0
        max_space_in_mb = 0

        # Execute - should raise since file exists
        with pytest.raises(MipConvertWrapperDiskUsageError) as excinfo:
            check_disk_usage(str(test_dir), max_space_in_mb)

        # Verify error mentions 0MB allocation
        assert "0MB" in str(excinfo.value)

    def test_check_disk_usage_error_message_format(self, tmp_path):
        """Test check_disk_usage error message has correct format."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create 10MB of files
        for i in range(10):
            (test_dir / f"file_{i}.dat").write_bytes(b"x" * (1024 * 1024))

        # Set limit to 5MB
        max_space_in_mb = 5

        # Execute and capture error
        with pytest.raises(MipConvertWrapperDiskUsageError) as excinfo:
            check_disk_usage(str(test_dir), max_space_in_mb)

        error_message = str(excinfo.value)

        # Verify message format
        assert "Usage of $TMPDIR measured at" in error_message
        assert "MB, which exceeds allocation of" in error_message
        assert "5MB" in error_message

    def test_check_disk_usage_with_nested_directories(self, tmp_path, caplog):
        """Test check_disk_usage includes nested directories in calculation."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create nested structure
        subdir1 = test_dir / "subdir1"
        subdir1.mkdir()
        (subdir1 / "file1.dat").write_bytes(b"x" * (1024 * 1024))

        subdir2 = test_dir / "subdir2"
        subdir2.mkdir()
        (subdir2 / "file2.dat").write_bytes(b"x" * (1024 * 1024))

        # Total usage should be at least 2MB
        # Set limit to 5MB - should not raise
        max_space_in_mb = 5

        # Execute - should not raise
        check_disk_usage(str(test_dir), max_space_in_mb)

        # Verify success
        assert "usage within allocation" in caplog.text

    def test_check_disk_usage_nested_exceeds_limit(self, tmp_path):
        """Test check_disk_usage raises error when nested directories exceed limit."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create nested structure with files
        for i in range(3):
            subdir = test_dir / f"sub_{i}"
            subdir.mkdir()
            (subdir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Total is at least 3MB, set limit to 1MB
        max_space_in_mb = 1

        # Execute - should raise
        with pytest.raises(MipConvertWrapperDiskUsageError):
            check_disk_usage(str(test_dir), max_space_in_mb)

    def test_check_disk_usage_logs_staging_dir_path(self, tmp_path, caplog):
        """Test check_disk_usage logs the staging directory path."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "specific_test_dir"
        test_dir.mkdir()

        # Create small file
        (test_dir / "file.dat").write_bytes(b"x" * (512 * 1024))

        max_space_in_mb = 10

        # Execute
        check_disk_usage(str(test_dir), max_space_in_mb)

        # Verify directory path appears in log
        assert "specific_test_dir" in caplog.text
        assert "usage within allocation" in caplog.text

    def test_check_disk_usage_multiple_checks_same_directory(self, tmp_path, caplog):
        """Test check_disk_usage can be called multiple times on same directory."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        max_space_in_mb = 10

        # Execute multiple times - all should succeed
        check_disk_usage(str(test_dir), max_space_in_mb)
        check_disk_usage(str(test_dir), max_space_in_mb)
        check_disk_usage(str(test_dir), max_space_in_mb)

        # Verify success messages (should appear 3 times)
        assert caplog.text.count("usage within allocation") == 3

    def test_check_disk_usage_with_different_limits(self, tmp_path):
        """Test check_disk_usage with same directory but different limits."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create files totaling approximately 5MB
        for i in range(5):
            (test_dir / f"file_{i}.dat").write_bytes(b"x" * (1024 * 1024))

        # Test with limit above usage - should not raise
        check_disk_usage(str(test_dir), 10)

        # Test with limit at or near usage - should not raise
        check_disk_usage(str(test_dir), 6)

        # Test with limit below usage - should raise
        with pytest.raises(MipConvertWrapperDiskUsageError):
            check_disk_usage(str(test_dir), 2)

    def test_check_disk_usage_boundary_condition(self, tmp_path):
        """Test check_disk_usage at the boundary where usage == limit."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create files
        for i in range(3):
            (test_dir / f"file_{i}.dat").write_bytes(b"x" * (1024 * 1024))

        # Get exact usage
        from cdds.convert.mip_convert_wrapper.actions import get_disk_usage_in_mb
        actual_usage = get_disk_usage_in_mb(str(test_dir))

        # Test at exact limit - should not raise
        check_disk_usage(str(test_dir), actual_usage)

        # Test just below limit - should raise
        with pytest.raises(MipConvertWrapperDiskUsageError):
            check_disk_usage(str(test_dir), actual_usage - 1)

        # Test just above limit - should not raise
        check_disk_usage(str(test_dir), actual_usage + 1)

    def test_check_disk_usage_with_absolute_path(self, tmp_path, caplog):
        """Test check_disk_usage works with absolute path."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Use absolute path
        abs_path = str(test_dir.absolute())

        # Execute
        check_disk_usage(abs_path, 10)

        # Verify success
        assert "usage within allocation" in caplog.text

    def test_check_disk_usage_with_relative_path(self, tmp_path, caplog):
        """Test check_disk_usage works with relative path."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Change to parent directory
        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)

            # Execute with relative path
            check_disk_usage("test", 10)

            # Verify success
            assert "usage within allocation" in caplog.text

        finally:
            os.chdir(original_cwd)

    def test_check_disk_usage_error_contains_actual_usage(self, tmp_path):
        """Test check_disk_usage error message contains actual measured usage."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create files
        for i in range(8):
            (test_dir / f"file_{i}.dat").write_bytes(b"x" * (1024 * 1024))

        # Get actual usage
        from cdds.convert.mip_convert_wrapper.actions import get_disk_usage_in_mb
        actual_usage = get_disk_usage_in_mb(str(test_dir))

        # Set limit below usage
        max_space_in_mb = 3

        # Execute and check error
        with pytest.raises(MipConvertWrapperDiskUsageError) as excinfo:
            check_disk_usage(str(test_dir), max_space_in_mb)

        # Error should mention actual usage
        error_message = str(excinfo.value)
        assert f"{actual_usage}MB" in error_message
        assert f"{max_space_in_mb}MB" in error_message

    def test_check_disk_usage_with_large_files(self, tmp_path, caplog):
        """Test check_disk_usage with larger files."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create 20MB of files
        for i in range(20):
            (test_dir / f"file_{i}.dat").write_bytes(b"x" * (1024 * 1024))

        # Set limit to 30MB - should not raise
        check_disk_usage(str(test_dir), 30)

        # Verify success
        assert "usage within allocation" in caplog.text

        # Now try with limit too low - should raise
        with pytest.raises(MipConvertWrapperDiskUsageError):
            check_disk_usage(str(test_dir), 10)
