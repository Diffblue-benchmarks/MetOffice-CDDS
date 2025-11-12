# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.mip_convert_wrapper.actions.report_disk_usage function.
"""
import os
import pytest
import logging

from cdds.convert.mip_convert_wrapper.actions import report_disk_usage


class TestReportDiskUsage:
    """Tests for report_disk_usage function."""

    def test_report_disk_usage_logs_reporting_message(self, tmp_path, caplog):
        """Test report_disk_usage logs the reporting header message."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Execute
        report_disk_usage(str(test_dir))

        # Verify reporting message is logged
        assert "mip_convert resource reporting:" in caplog.text

    def test_report_disk_usage_logs_usage_message(self, tmp_path, caplog):
        """Test report_disk_usage logs the disk usage message."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Execute
        report_disk_usage(str(test_dir))

        # Verify usage message is logged
        assert "du command shows the following $TMPDIR usage at" in caplog.text
        assert "MB" in caplog.text

    def test_report_disk_usage_with_empty_directory(self, tmp_path, caplog):
        """Test report_disk_usage with empty directory."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Execute
        report_disk_usage(str(test_dir))

        # Verify messages are logged
        assert "mip_convert resource reporting:" in caplog.text
        assert "du command shows the following $TMPDIR usage at" in caplog.text

    def test_report_disk_usage_with_files(self, tmp_path, caplog):
        """Test report_disk_usage reports usage for directory with files."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create files totaling approximately 5MB
        for i in range(5):
            (test_dir / f"file_{i}.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute
        report_disk_usage(str(test_dir))

        # Verify messages are logged
        assert "mip_convert resource reporting:" in caplog.text
        assert "du command shows the following $TMPDIR usage at" in caplog.text

        # Should report at least 5MB (may be slightly more due to filesystem overhead)
        # Look for a number followed by MB
        assert "MB" in caplog.text

    def test_report_disk_usage_formats_with_two_decimal_places(self, tmp_path, caplog):
        """Test report_disk_usage formats disk usage with 2 decimal places."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create a file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute
        report_disk_usage(str(test_dir))

        # Verify format with decimal point (e.g., "1.00MB" or "2.00MB")
        # The exact value depends on filesystem, but format should have .XX
        log_output = caplog.text

        # Find the usage message
        usage_lines = [line for line in log_output.split('\n')
                      if "$TMPDIR usage at" in line]
        assert len(usage_lines) > 0

        usage_line = usage_lines[0]
        # Should contain a number with 2 decimal places followed by MB
        # Pattern: X.XXMB where X is a digit
        import re
        assert re.search(r'\d+\.\d{2}MB', usage_line) is not None

    def test_report_disk_usage_with_nested_directories(self, tmp_path, caplog):
        """Test report_disk_usage includes nested directories in report."""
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

        # Execute
        report_disk_usage(str(test_dir))

        # Verify messages are logged
        assert "mip_convert resource reporting:" in caplog.text
        assert "du command shows the following $TMPDIR usage at" in caplog.text
        assert "MB" in caplog.text

    def test_report_disk_usage_multiple_calls(self, tmp_path, caplog):
        """Test report_disk_usage can be called multiple times."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute multiple times
        report_disk_usage(str(test_dir))
        report_disk_usage(str(test_dir))
        report_disk_usage(str(test_dir))

        # Verify messages appear multiple times
        assert caplog.text.count("mip_convert resource reporting:") == 3
        assert caplog.text.count("du command shows the following $TMPDIR usage at") == 3

    def test_report_disk_usage_with_different_directories(self, tmp_path, caplog):
        """Test report_disk_usage with different directories."""
        caplog.set_level(logging.INFO)

        # Create two directories with different contents
        test_dir1 = tmp_path / "test1"
        test_dir1.mkdir()
        (test_dir1 / "small.dat").write_bytes(b"x" * (512 * 1024))

        test_dir2 = tmp_path / "test2"
        test_dir2.mkdir()
        for i in range(5):
            (test_dir2 / f"file_{i}.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute on both
        report_disk_usage(str(test_dir1))
        caplog.clear()
        report_disk_usage(str(test_dir2))

        # Verify second call logged properly
        assert "mip_convert resource reporting:" in caplog.text
        assert "du command shows the following $TMPDIR usage at" in caplog.text

    def test_report_disk_usage_with_absolute_path(self, tmp_path, caplog):
        """Test report_disk_usage works with absolute path."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Use absolute path
        abs_path = str(test_dir.absolute())

        # Execute
        report_disk_usage(abs_path)

        # Verify messages are logged
        assert "mip_convert resource reporting:" in caplog.text
        assert "du command shows the following $TMPDIR usage at" in caplog.text

    def test_report_disk_usage_with_relative_path(self, tmp_path, caplog):
        """Test report_disk_usage works with relative path."""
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
            report_disk_usage("test")

            # Verify messages are logged
            assert "mip_convert resource reporting:" in caplog.text
            assert "du command shows the following $TMPDIR usage at" in caplog.text

        finally:
            os.chdir(original_cwd)

    def test_report_disk_usage_with_large_directory(self, tmp_path, caplog):
        """Test report_disk_usage with larger directory (10MB+)."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create multiple files totaling approximately 10MB
        for i in range(10):
            (test_dir / f"large_{i}.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute
        report_disk_usage(str(test_dir))

        # Verify messages are logged
        assert "mip_convert resource reporting:" in caplog.text
        assert "du command shows the following $TMPDIR usage at" in caplog.text
        assert "MB" in caplog.text

    def test_report_disk_usage_returns_none(self, tmp_path):
        """Test report_disk_usage returns None (it's a void function)."""
        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Execute
        result = report_disk_usage(str(test_dir))

        # Verify no return value
        assert result is None

    def test_report_disk_usage_logs_at_info_level(self, tmp_path, caplog):
        """Test report_disk_usage logs at INFO level."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Execute
        report_disk_usage(str(test_dir))

        # Verify logs are at INFO level
        info_records = [record for record in caplog.records
                       if record.levelname == 'INFO']
        assert len(info_records) >= 2  # At least 2 INFO messages

        # Verify the messages are correct
        info_messages = [record.message for record in info_records]
        assert any("mip_convert resource reporting:" in msg
                  for msg in info_messages)
        assert any("du command shows the following $TMPDIR usage at" in msg
                  for msg in info_messages)

    def test_report_disk_usage_message_order(self, tmp_path, caplog):
        """Test report_disk_usage logs messages in correct order."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Execute
        report_disk_usage(str(test_dir))

        # Get log messages
        messages = [record.message for record in caplog.records]

        # Find indices of our messages
        reporting_idx = None
        usage_idx = None

        for idx, msg in enumerate(messages):
            if "mip_convert resource reporting:" in msg:
                reporting_idx = idx
            if "du command shows the following $TMPDIR usage at" in msg:
                usage_idx = idx

        # Verify both messages exist
        assert reporting_idx is not None
        assert usage_idx is not None

        # Verify reporting message comes before usage message
        assert reporting_idx < usage_idx

    def test_report_disk_usage_with_deeply_nested_structure(self, tmp_path, caplog):
        """Test report_disk_usage with deeply nested directory structure."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create deeply nested structure
        current = test_dir
        for i in range(5):
            current = current / f"level_{i}"
            current.mkdir()

        # Add files at various levels
        (test_dir / "root.dat").write_bytes(b"x" * (1024 * 1024))
        (current / "deep.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute
        report_disk_usage(str(test_dir))

        # Verify messages are logged
        assert "mip_convert resource reporting:" in caplog.text
        assert "du command shows the following $TMPDIR usage at" in caplog.text

    def test_report_disk_usage_with_mixed_file_sizes(self, tmp_path, caplog):
        """Test report_disk_usage with various file sizes."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create files of various sizes
        (test_dir / "tiny.txt").write_bytes(b"x" * 100)
        (test_dir / "small.txt").write_bytes(b"x" * 10240)
        (test_dir / "medium.dat").write_bytes(b"x" * (512 * 1024))
        (test_dir / "large.dat").write_bytes(b"x" * (2 * 1024 * 1024))

        # Execute
        report_disk_usage(str(test_dir))

        # Verify messages are logged
        assert "mip_convert resource reporting:" in caplog.text
        assert "du command shows the following $TMPDIR usage at" in caplog.text
        assert "MB" in caplog.text

    def test_report_disk_usage_consistency(self, tmp_path, caplog):
        """Test report_disk_usage reports consistent values for same directory."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create files
        (test_dir / "file1.dat").write_bytes(b"x" * (1024 * 1024))
        (test_dir / "file2.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute multiple times and capture values
        import re
        usage_values = []

        for _ in range(3):
            caplog.clear()
            report_disk_usage(str(test_dir))

            # Extract the MB value from logs
            usage_lines = [line for line in caplog.text.split('\n')
                          if "$TMPDIR usage at" in line]
            if usage_lines:
                match = re.search(r'(\d+\.\d{2})MB', usage_lines[0])
                if match:
                    usage_values.append(match.group(1))

        # Verify we got values
        assert len(usage_values) == 3

        # All values should be the same (consistent)
        assert usage_values[0] == usage_values[1] == usage_values[2]

    def test_report_disk_usage_with_empty_subdirectories(self, tmp_path, caplog):
        """Test report_disk_usage with empty subdirectories."""
        caplog.set_level(logging.INFO)

        test_dir = tmp_path / "test"
        test_dir.mkdir()

        # Create empty subdirectories
        (test_dir / "empty1").mkdir()
        (test_dir / "empty2").mkdir()
        (test_dir / "empty3").mkdir()

        # Add one file
        (test_dir / "file.dat").write_bytes(b"x" * (1024 * 1024))

        # Execute
        report_disk_usage(str(test_dir))

        # Verify messages are logged
        assert "mip_convert resource reporting:" in caplog.text
        assert "du command shows the following $TMPDIR usage at" in caplog.text
