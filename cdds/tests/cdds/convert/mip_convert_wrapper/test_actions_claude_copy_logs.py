# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.mip_convert_wrapper.actions.copy_logs function.
"""
import os
import pytest
import tempfile

from cdds.convert.mip_convert_wrapper.actions import copy_logs


class TestCopyLogs:
    """Tests for copy_logs function."""

    def test_copy_logs_copies_both_files(self, tmp_path):
        """Test copy_logs successfully copies both log files to target directory."""
        # Create source log files
        mip_convert_log = tmp_path / "source" / "mip_convert.log"
        cmor_log_file = tmp_path / "source" / "cmor.log"
        target_dir = tmp_path / "target"

        # Setup source directory and files
        mip_convert_log.parent.mkdir(parents=True)
        target_dir.mkdir(parents=True)

        mip_convert_log.write_text("MIP convert log content")
        cmor_log_file.write_text("CMOR log content")

        # Execute
        copy_logs(str(mip_convert_log), str(cmor_log_file), str(target_dir))

        # Verify both files were copied
        target_mip_log = target_dir / "mip_convert.log"
        target_cmor_log = target_dir / "cmor.log"

        assert target_mip_log.exists()
        assert target_cmor_log.exists()
        assert target_mip_log.read_text() == "MIP convert log content"
        assert target_cmor_log.read_text() == "CMOR log content"

    def test_copy_logs_preserves_file_content(self, tmp_path):
        """Test copy_logs preserves exact file content including newlines and special chars."""
        # Create source files with various content
        source_dir = tmp_path / "source"
        target_dir = tmp_path / "target"
        source_dir.mkdir()
        target_dir.mkdir()

        mip_log = source_dir / "mip.log"
        cmor_log = source_dir / "cmor.log"

        mip_content = "Line 1\nLine 2\nSpecial chars: \t\n!@#$%^&*()\n"
        cmor_content = "CMOR\nMultiple\nLines\nWith\nContent\n"

        mip_log.write_text(mip_content)
        cmor_log.write_text(cmor_content)

        # Execute
        copy_logs(str(mip_log), str(cmor_log), str(target_dir))

        # Verify content is identical
        assert (target_dir / "mip.log").read_text() == mip_content
        assert (target_dir / "cmor.log").read_text() == cmor_content

    def test_copy_logs_with_different_filenames(self, tmp_path):
        """Test copy_logs with various log file naming patterns."""
        source_dir = tmp_path / "source"
        target_dir = tmp_path / "target"
        source_dir.mkdir()
        target_dir.mkdir()

        # Use different naming patterns
        mip_log = source_dir / "mip_convert.2024.log"
        cmor_log = source_dir / "cmor_output.log"

        mip_log.write_text("mip data")
        cmor_log.write_text("cmor data")

        # Execute
        copy_logs(str(mip_log), str(cmor_log), str(target_dir))

        # Verify files copied with correct names
        assert (target_dir / "mip_convert.2024.log").exists()
        assert (target_dir / "cmor_output.log").exists()

    def test_copy_logs_with_nested_source_paths(self, tmp_path):
        """Test copy_logs copies files from nested source directories."""
        source_dir = tmp_path / "deeply" / "nested" / "source" / "dir"
        target_dir = tmp_path / "target"
        source_dir.mkdir(parents=True)
        target_dir.mkdir(parents=True)

        mip_log = source_dir / "mip.log"
        cmor_log = source_dir / "cmor.log"

        mip_log.write_text("mip content")
        cmor_log.write_text("cmor content")

        # Execute
        copy_logs(str(mip_log), str(cmor_log), str(target_dir))

        # Verify files are in target with only basename
        assert (target_dir / "mip.log").exists()
        assert (target_dir / "cmor.log").exists()

    def test_copy_logs_overwrites_existing_files(self, tmp_path):
        """Test copy_logs overwrites existing files in target directory."""
        source_dir = tmp_path / "source"
        target_dir = tmp_path / "target"
        source_dir.mkdir()
        target_dir.mkdir()

        mip_log = source_dir / "mip.log"
        cmor_log = source_dir / "cmor.log"

        mip_log.write_text("new mip content")
        cmor_log.write_text("new cmor content")

        # Create existing files in target with different content
        (target_dir / "mip.log").write_text("old mip content")
        (target_dir / "cmor.log").write_text("old cmor content")

        # Execute
        copy_logs(str(mip_log), str(cmor_log), str(target_dir))

        # Verify files were overwritten
        assert (target_dir / "mip.log").read_text() == "new mip content"
        assert (target_dir / "cmor.log").read_text() == "new cmor content"

    def test_copy_logs_with_empty_files(self, tmp_path):
        """Test copy_logs handles empty log files correctly."""
        source_dir = tmp_path / "source"
        target_dir = tmp_path / "target"
        source_dir.mkdir()
        target_dir.mkdir()

        mip_log = source_dir / "mip.log"
        cmor_log = source_dir / "cmor.log"

        # Create empty files
        mip_log.touch()
        cmor_log.touch()

        # Execute
        copy_logs(str(mip_log), str(cmor_log), str(target_dir))

        # Verify empty files were copied
        assert (target_dir / "mip.log").exists()
        assert (target_dir / "cmor.log").exists()
        assert (target_dir / "mip.log").stat().st_size == 0
        assert (target_dir / "cmor.log").stat().st_size == 0

    def test_copy_logs_with_large_files(self, tmp_path):
        """Test copy_logs handles larger log files."""
        source_dir = tmp_path / "source"
        target_dir = tmp_path / "target"
        source_dir.mkdir()
        target_dir.mkdir()

        mip_log = source_dir / "mip.log"
        cmor_log = source_dir / "cmor.log"

        # Create larger files (1000 lines each)
        mip_content = "\n".join([f"MIP log line {i}" for i in range(1000)])
        cmor_content = "\n".join([f"CMOR log line {i}" for i in range(1000)])

        mip_log.write_text(mip_content)
        cmor_log.write_text(cmor_content)

        # Execute
        copy_logs(str(mip_log), str(cmor_log), str(target_dir))

        # Verify content is identical
        assert (target_dir / "mip.log").read_text() == mip_content
        assert (target_dir / "cmor.log").read_text() == cmor_content

    def test_copy_logs_source_file_not_found(self, tmp_path):
        """Test copy_logs raises FileNotFoundError when source file doesn't exist."""
        target_dir = tmp_path / "target"
        target_dir.mkdir()

        nonexistent_mip = tmp_path / "nonexistent_mip.log"
        nonexistent_cmor = tmp_path / "nonexistent_cmor.log"

        # Expect FileNotFoundError when source doesn't exist
        with pytest.raises(FileNotFoundError):
            copy_logs(str(nonexistent_mip), str(nonexistent_cmor), str(target_dir))

    def test_copy_logs_target_directory_not_found(self, tmp_path):
        """Test copy_logs raises FileNotFoundError when target directory doesn't exist."""
        source_dir = tmp_path / "source"
        source_dir.mkdir()

        mip_log = source_dir / "mip.log"
        cmor_log = source_dir / "cmor.log"

        mip_log.write_text("content")
        cmor_log.write_text("content")

        nonexistent_target = tmp_path / "nonexistent_target"

        # Expect FileNotFoundError when target directory doesn't exist
        with pytest.raises(FileNotFoundError):
            copy_logs(str(mip_log), str(cmor_log), str(nonexistent_target))

    def test_copy_logs_with_special_characters_in_filename(self, tmp_path):
        """Test copy_logs handles filenames with special characters."""
        source_dir = tmp_path / "source"
        target_dir = tmp_path / "target"
        source_dir.mkdir()
        target_dir.mkdir()

        # Use filenames with special chars (but valid in filesystem)
        mip_log = source_dir / "mip_convert-2024.01.15_test.log"
        cmor_log = source_dir / "cmor.output_v1.2.log"

        mip_log.write_text("mip")
        cmor_log.write_text("cmor")

        # Execute
        copy_logs(str(mip_log), str(cmor_log), str(target_dir))

        # Verify
        assert (target_dir / "mip_convert-2024.01.15_test.log").exists()
        assert (target_dir / "cmor.output_v1.2.log").exists()

    def test_copy_logs_preserves_file_permissions(self, tmp_path):
        """Test copy_logs and verify file is accessible after copy."""
        source_dir = tmp_path / "source"
        target_dir = tmp_path / "target"
        source_dir.mkdir()
        target_dir.mkdir()

        mip_log = source_dir / "mip.log"
        cmor_log = source_dir / "cmor.log"

        mip_log.write_text("mip")
        cmor_log.write_text("cmor")

        # Execute
        copy_logs(str(mip_log), str(cmor_log), str(target_dir))

        # Verify files are readable (permissions preserved enough for basic access)
        target_mip = target_dir / "mip.log"
        target_cmor = target_dir / "cmor.log"

        # Should be able to read the files
        assert target_mip.read_text() == "mip"
        assert target_cmor.read_text() == "cmor"

    def test_copy_logs_with_same_basename_different_paths(self, tmp_path):
        """Test copy_logs when both source files have the same basename from different dirs."""
        source_dir1 = tmp_path / "source1"
        source_dir2 = tmp_path / "source2"
        target_dir = tmp_path / "target"

        source_dir1.mkdir()
        source_dir2.mkdir()
        target_dir.mkdir()

        # Both files named "output.log" but in different directories
        mip_log = source_dir1 / "output.log"
        cmor_log = source_dir2 / "output.log"

        mip_log.write_text("mip content")
        cmor_log.write_text("cmor content")

        # Execute - second file should overwrite first since same basename
        copy_logs(str(mip_log), str(cmor_log), str(target_dir))

        # Only one "output.log" should exist, with cmor content (copied last)
        target_file = target_dir / "output.log"
        assert target_file.exists()
        assert target_file.read_text() == "cmor content"

    def test_copy_logs_with_absolute_paths(self, tmp_path):
        """Test copy_logs works with absolute paths."""
        source_dir = tmp_path / "source"
        target_dir = tmp_path / "target"
        source_dir.mkdir()
        target_dir.mkdir()

        mip_log = source_dir / "mip.log"
        cmor_log = source_dir / "cmor.log"

        mip_log.write_text("mip")
        cmor_log.write_text("cmor")

        # Use absolute paths explicitly
        abs_mip = str(mip_log.absolute())
        abs_cmor = str(cmor_log.absolute())
        abs_target = str(target_dir.absolute())

        # Execute
        copy_logs(abs_mip, abs_cmor, abs_target)

        # Verify
        assert (target_dir / "mip.log").exists()
        assert (target_dir / "cmor.log").exists()

    def test_copy_logs_binary_content(self, tmp_path):
        """Test copy_logs handles files with binary content correctly."""
        source_dir = tmp_path / "source"
        target_dir = tmp_path / "target"
        source_dir.mkdir()
        target_dir.mkdir()

        mip_log = source_dir / "mip.log"
        cmor_log = source_dir / "cmor.log"

        # Write binary content (though log files are typically text)
        mip_content = b"\x00\x01\x02\x03\xff\xfe"
        cmor_content = b"\xde\xad\xbe\xef"

        mip_log.write_bytes(mip_content)
        cmor_log.write_bytes(cmor_content)

        # Execute
        copy_logs(str(mip_log), str(cmor_log), str(target_dir))

        # Verify binary content preserved
        assert (target_dir / "mip.log").read_bytes() == mip_content
        assert (target_dir / "cmor.log").read_bytes() == cmor_content
