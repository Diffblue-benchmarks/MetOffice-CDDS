# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.command_line.symlink_files
"""
import os
import pytest
import tempfile
from pathlib import Path

from cdds.extract.command_line import symlink_files


class TestSymlinkFiles:
    """Test symlink_files function."""

    def test_symlink_files_creates_single_symlink(self, tmp_path, capsys):
        """Test creating a single symlink."""
        # Create source file
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        source_file = source_dir / "file1.nc"
        source_file.write_text("test data")

        # Create input directory
        input_dir = tmp_path / "input"
        input_dir.mkdir()

        # Prepare links
        links = [('12345', 'onm', str(source_dir), 'file1.nc')]

        # Execute
        result = symlink_files(links, str(input_dir))

        # Verify
        assert result is None
        dest_file = input_dir / "onm" / "file1.nc"
        assert dest_file.exists()
        assert dest_file.is_symlink()
        assert os.readlink(dest_file) == str(source_file.resolve())

        # Verify output
        captured = capsys.readouterr()
        assert f"Linking {dest_file} to {source_file.resolve()}" in captured.out

    def test_symlink_files_creates_multiple_symlinks(self, tmp_path, capsys):
        """Test creating multiple symlinks."""
        # Create source files
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        file1 = source_dir / "file1.nc"
        file2 = source_dir / "file2.nc"
        file1.write_text("data1")
        file2.write_text("data2")

        # Create input directory
        input_dir = tmp_path / "input"
        input_dir.mkdir()

        # Prepare links
        links = [
            ('12345', 'onm', str(source_dir), 'file1.nc'),
            ('12345', 'ond', str(source_dir), 'file2.nc')
        ]

        # Execute
        symlink_files(links, str(input_dir))

        # Verify both symlinks created
        dest1 = input_dir / "onm" / "file1.nc"
        dest2 = input_dir / "ond" / "file2.nc"
        assert dest1.exists() and dest1.is_symlink()
        assert dest2.exists() and dest2.is_symlink()
        assert os.readlink(dest1) == str(file1.resolve())
        assert os.readlink(dest2) == str(file2.resolve())

    def test_symlink_files_creates_stream_subdirectories(self, tmp_path):
        """Test that stream subdirectories are created."""
        # Create source file
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        source_file = source_dir / "test.nc"
        source_file.write_text("test")

        # Create input directory but not stream subdirectory
        input_dir = tmp_path / "input"
        input_dir.mkdir()

        # Verify stream dir doesn't exist yet
        stream_dir = input_dir / "onm"
        assert not stream_dir.exists()

        # Prepare links
        links = [('12345', 'onm', str(source_dir), 'test.nc')]

        # Execute
        symlink_files(links, str(input_dir))

        # Verify stream subdirectory was created
        assert stream_dir.exists()
        assert stream_dir.is_dir()

    def test_symlink_files_handles_existing_symlink(self, tmp_path, capsys):
        """Test that existing symlinks are skipped with message."""
        # Create source file
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        source_file = source_dir / "file.nc"
        source_file.write_text("data")

        # Create input directory and stream subdirectory
        input_dir = tmp_path / "input"
        input_dir.mkdir()
        stream_dir = input_dir / "onm"
        stream_dir.mkdir()

        # Create existing symlink
        dest_file = stream_dir / "file.nc"
        dest_file.symlink_to(source_file)

        # Prepare links (trying to create same symlink again)
        links = [('12345', 'onm', str(source_dir), 'file.nc')]

        # Execute
        symlink_files(links, str(input_dir))

        # Verify symlink still exists and wasn't recreated
        assert dest_file.exists()
        assert dest_file.is_symlink()

        # Verify skip message was printed
        captured = capsys.readouterr()
        assert "file.nc exists, skipping..." in captured.out

    def test_symlink_files_with_empty_links_list(self, tmp_path):
        """Test with empty links list."""
        input_dir = tmp_path / "input"
        input_dir.mkdir()

        # Execute with empty list
        result = symlink_files([], str(input_dir))

        # Verify
        assert result is None
        # No subdirectories should be created
        assert len(list(input_dir.iterdir())) == 0

    def test_symlink_files_with_multiple_files_same_stream(self, tmp_path):
        """Test multiple files in the same stream."""
        # Create source files
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        file1 = source_dir / "file1.nc"
        file2 = source_dir / "file2.nc"
        file1.write_text("data1")
        file2.write_text("data2")

        # Create input directory
        input_dir = tmp_path / "input"
        input_dir.mkdir()

        # Prepare links - both files in same stream
        links = [
            ('12345', 'onm', str(source_dir), 'file1.nc'),
            ('12345', 'onm', str(source_dir), 'file2.nc')
        ]

        # Execute
        symlink_files(links, str(input_dir))

        # Verify both files in same stream directory
        stream_dir = input_dir / "onm"
        assert stream_dir.exists()
        dest1 = stream_dir / "file1.nc"
        dest2 = stream_dir / "file2.nc"
        assert dest1.exists() and dest1.is_symlink()
        assert dest2.exists() and dest2.is_symlink()

    def test_symlink_files_uses_absolute_path_for_source(self, tmp_path):
        """Test that source paths are converted to absolute paths."""
        # Create source file with relative path reference
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        source_file = source_dir / "file.nc"
        source_file.write_text("data")

        # Create input directory
        input_dir = tmp_path / "input"
        input_dir.mkdir()

        # Use relative path for directory
        relative_source = os.path.relpath(source_dir)

        # Prepare links with relative path
        links = [('12345', 'onm', relative_source, 'file.nc')]

        # Execute
        symlink_files(links, str(input_dir))

        # Verify symlink was created with absolute path
        dest_file = input_dir / "onm" / "file.nc"
        assert dest_file.exists()
        symlink_target = os.readlink(dest_file)
        assert os.path.isabs(symlink_target)

    def test_symlink_files_with_different_source_directories(self, tmp_path):
        """Test files from different source directories."""
        # Create multiple source directories
        source_dir1 = tmp_path / "source1"
        source_dir2 = tmp_path / "source2"
        source_dir1.mkdir()
        source_dir2.mkdir()

        file1 = source_dir1 / "file1.nc"
        file2 = source_dir2 / "file2.nc"
        file1.write_text("data1")
        file2.write_text("data2")

        # Create input directory
        input_dir = tmp_path / "input"
        input_dir.mkdir()

        # Prepare links from different source dirs
        links = [
            ('12345', 'onm', str(source_dir1), 'file1.nc'),
            ('12345', 'ond', str(source_dir2), 'file2.nc')
        ]

        # Execute
        symlink_files(links, str(input_dir))

        # Verify both symlinks created correctly
        dest1 = input_dir / "onm" / "file1.nc"
        dest2 = input_dir / "ond" / "file2.nc"
        assert os.readlink(dest1) == str(file1.resolve())
        assert os.readlink(dest2) == str(file2.resolve())

    def test_symlink_files_does_not_recreate_existing_stream_dir(self, tmp_path):
        """Test that existing stream directories are not recreated."""
        # Create source file
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        file1 = source_dir / "file1.nc"
        file2 = source_dir / "file2.nc"
        file1.write_text("data1")
        file2.write_text("data2")

        # Create input directory and stream subdirectory
        input_dir = tmp_path / "input"
        input_dir.mkdir()
        stream_dir = input_dir / "onm"
        stream_dir.mkdir()

        # Create a marker file in stream dir
        marker = stream_dir / "marker.txt"
        marker.write_text("existing")

        # Prepare links - multiple files in existing stream
        links = [
            ('12345', 'onm', str(source_dir), 'file1.nc'),
            ('12345', 'onm', str(source_dir), 'file2.nc')
        ]

        # Execute
        symlink_files(links, str(input_dir))

        # Verify stream dir still exists with marker file
        assert marker.exists()
        assert marker.read_text() == "existing"
        # And new symlinks were created
        assert (stream_dir / "file1.nc").exists()
        assert (stream_dir / "file2.nc").exists()

    def test_symlink_files_with_various_stream_names(self, tmp_path):
        """Test with various stream name patterns."""
        # Create source files
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        for i in range(4):
            (source_dir / f"file{i}.nc").write_text(f"data{i}")

        # Create input directory
        input_dir = tmp_path / "input"
        input_dir.mkdir()

        # Prepare links with different stream names
        links = [
            ('12345', 'onm', str(source_dir), 'file0.nc'),
            ('12345', 'ond', str(source_dir), 'file1.nc'),
            ('12345', 'inm', str(source_dir), 'file2.nc'),
            ('12345', 'ap1', str(source_dir), 'file3.nc')
        ]

        # Execute
        symlink_files(links, str(input_dir))

        # Verify all stream directories and symlinks created
        for stream in ['onm', 'ond', 'inm', 'ap1']:
            stream_dir = input_dir / stream
            assert stream_dir.exists()
            assert stream_dir.is_dir()

    def test_symlink_files_preserves_file_workflow_id_parameter(self, tmp_path):
        """Test that file_workflow_id parameter is accepted but not used in paths."""
        # Create source file
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        source_file = source_dir / "file.nc"
        source_file.write_text("data")

        # Create input directory
        input_dir = tmp_path / "input"
        input_dir.mkdir()

        # Prepare links with various workflow IDs
        links = [
            ('99999', 'onm', str(source_dir), 'file.nc')
        ]

        # Execute
        symlink_files(links, str(input_dir))

        # Verify symlink created (workflow_id not in path)
        dest_file = input_dir / "onm" / "file.nc"
        assert dest_file.exists()
        # Path should not contain workflow_id
        assert '99999' not in str(dest_file)

    def test_symlink_files_handles_pp_file_extension(self, tmp_path):
        """Test with .pp file extension (atmosphere files)."""
        # Create source file with .pp extension
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        source_file = source_dir / "atmos.pp"
        source_file.write_text("pp data")

        # Create input directory
        input_dir = tmp_path / "input"
        input_dir.mkdir()

        # Prepare links
        links = [('12345', 'ap1', str(source_dir), 'atmos.pp')]

        # Execute
        symlink_files(links, str(input_dir))

        # Verify
        dest_file = input_dir / "ap1" / "atmos.pp"
        assert dest_file.exists()
        assert dest_file.is_symlink()
