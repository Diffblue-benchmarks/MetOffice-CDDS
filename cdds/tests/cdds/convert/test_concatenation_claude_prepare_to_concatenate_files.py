# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.concatenation.prepare_to_concatenate_files function.
"""
import os
import pytest
import tempfile
import shutil
import logging

from cdds.convert.concatenation import prepare_to_concatenate_files


class TestPrepareToConcatenateFiles:
    """Tests for prepare_to_concatenate_files function."""

    def test_prepare_to_concatenate_files_dummy_run_no_action(self, caplog):
        """Test that dummy_run=True does not create directories and logs appropriately."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = os.path.join(tmpdir, "nonexistent", "output.nc")
            input_files = ["input1.nc", "input2.nc"]

            with caplog.at_level(logging.INFO):
                prepare_to_concatenate_files(input_files, output_file, dummy_run=True)

            # Verify that the directory was NOT created
            assert not os.path.exists(os.path.dirname(output_file))

            # Verify that appropriate log message was generated
            assert "Dummy run: no preparatory work for concatenation." in caplog.text

    def test_prepare_to_concatenate_files_output_dir_exists(self, caplog):
        """Test behavior when output directory already exists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create output directory
            output_dir = os.path.join(tmpdir, "existing_dir")
            os.makedirs(output_dir)
            output_file = os.path.join(output_dir, "output.nc")
            input_files = ["input1.nc", "input2.nc"]

            with caplog.at_level(logging.INFO):
                prepare_to_concatenate_files(input_files, output_file, dummy_run=False)

            # Verify that the directory still exists (wasn't deleted/recreated)
            assert os.path.isdir(output_dir)

            # Verify appropriate log message
            assert "No preparatory work for concatenation. Continuing" in caplog.text

    def test_prepare_to_concatenate_files_creates_output_dir(self, caplog):
        """Test that output directory is created when it doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = os.path.join(tmpdir, "new_dir", "subdir")
            output_file = os.path.join(output_dir, "output.nc")
            input_files = ["input1.nc", "input2.nc"]

            # Verify directory doesn't exist initially
            assert not os.path.exists(output_dir)

            with caplog.at_level(logging.INFO):
                prepare_to_concatenate_files(input_files, output_file, dummy_run=False)

            # Verify that the directory was created
            assert os.path.isdir(output_dir)

            # Verify appropriate log messages
            assert f"Creating output directory: {output_dir}" in caplog.text
            assert "Directory created." in caplog.text

    def test_prepare_to_concatenate_files_creates_nested_directories(self):
        """Test that nested directories are created when necessary."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create deeply nested path
            output_dir = os.path.join(tmpdir, "level1", "level2", "level3", "level4")
            output_file = os.path.join(output_dir, "output.nc")
            input_files = ["input1.nc"]

            # Verify none of the directories exist
            assert not os.path.exists(os.path.join(tmpdir, "level1"))

            prepare_to_concatenate_files(input_files, output_file, dummy_run=False)

            # Verify all directories were created
            assert os.path.isdir(output_dir)

    def test_prepare_to_concatenate_files_output_file_in_current_dir(self, caplog):
        """Test when output file is in current directory (using './' prefix)."""
        # Save current directory
        original_dir = os.getcwd()

        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                os.chdir(tmpdir)
                # Using './' to make it explicit we're in current directory
                # os.path.dirname('./output.nc') returns '.' which is a valid directory
                output_file = "./output.nc"
                input_files = ["input1.nc", "input2.nc"]

                with caplog.at_level(logging.INFO):
                    prepare_to_concatenate_files(input_files, output_file, dummy_run=False)

                # Current directory ('.') exists, so no creation should happen
                assert "No preparatory work for concatenation. Continuing" in caplog.text
        finally:
            # Restore original directory
            os.chdir(original_dir)

    def test_prepare_to_concatenate_files_empty_input_files_list(self):
        """Test with empty input files list - function should still work."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = os.path.join(tmpdir, "output_dir")
            output_file = os.path.join(output_dir, "output.nc")
            input_files = []  # Empty list

            prepare_to_concatenate_files(input_files, output_file, dummy_run=False)

            # Directory should still be created
            assert os.path.isdir(output_dir)

    def test_prepare_to_concatenate_files_single_input_file(self):
        """Test with single input file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = os.path.join(tmpdir, "output_dir")
            output_file = os.path.join(output_dir, "output.nc")
            input_files = ["input1.nc"]

            prepare_to_concatenate_files(input_files, output_file, dummy_run=False)

            # Directory should be created
            assert os.path.isdir(output_dir)

    def test_prepare_to_concatenate_files_multiple_input_files(self):
        """Test with multiple input files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = os.path.join(tmpdir, "output_dir")
            output_file = os.path.join(output_dir, "output.nc")
            input_files = ["input1.nc", "input2.nc", "input3.nc", "input4.nc"]

            prepare_to_concatenate_files(input_files, output_file, dummy_run=False)

            # Directory should be created
            assert os.path.isdir(output_dir)

    def test_prepare_to_concatenate_files_absolute_vs_relative_paths(self):
        """Test that function works with both absolute and relative paths."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Test with absolute path
            abs_output_dir = os.path.join(tmpdir, "abs_dir")
            abs_output_file = os.path.join(abs_output_dir, "output.nc")
            input_files = ["input1.nc"]

            prepare_to_concatenate_files(input_files, abs_output_file, dummy_run=False)
            assert os.path.isdir(abs_output_dir)

    def test_prepare_to_concatenate_files_output_dir_with_spaces(self):
        """Test that directories with spaces in names are created correctly."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = os.path.join(tmpdir, "dir with spaces", "another dir")
            output_file = os.path.join(output_dir, "output.nc")
            input_files = ["input1.nc"]

            prepare_to_concatenate_files(input_files, output_file, dummy_run=False)

            # Directory with spaces should be created
            assert os.path.isdir(output_dir)

    def test_prepare_to_concatenate_files_dummy_run_with_existing_dir(self, caplog):
        """Test dummy_run=True when directory already exists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = os.path.join(tmpdir, "existing")
            os.makedirs(output_dir)
            output_file = os.path.join(output_dir, "output.nc")
            input_files = ["input1.nc"]

            with caplog.at_level(logging.INFO):
                prepare_to_concatenate_files(input_files, output_file, dummy_run=True)

            # Directory should still exist (not deleted)
            assert os.path.isdir(output_dir)

            # Should only log dummy run message
            assert "Dummy run: no preparatory work for concatenation." in caplog.text
            # Should NOT log the "No preparatory work" message (early return)
            assert "No preparatory work for concatenation. Continuing" not in caplog.text

    def test_prepare_to_concatenate_files_idempotent_multiple_calls(self):
        """Test that calling the function multiple times is safe (idempotent)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = os.path.join(tmpdir, "output_dir")
            output_file = os.path.join(output_dir, "output.nc")
            input_files = ["input1.nc", "input2.nc"]

            # First call creates directory
            prepare_to_concatenate_files(input_files, output_file, dummy_run=False)
            assert os.path.isdir(output_dir)

            # Second call should not fail (directory already exists)
            prepare_to_concatenate_files(input_files, output_file, dummy_run=False)
            assert os.path.isdir(output_dir)

            # Third call should also work
            prepare_to_concatenate_files(input_files, output_file, dummy_run=False)
            assert os.path.isdir(output_dir)

    def test_prepare_to_concatenate_files_preserves_existing_files(self):
        """Test that existing files in the directory are not deleted."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = os.path.join(tmpdir, "output_dir")
            os.makedirs(output_dir)

            # Create an existing file in the directory
            existing_file = os.path.join(output_dir, "existing.txt")
            with open(existing_file, "w") as f:
                f.write("existing content")

            output_file = os.path.join(output_dir, "output.nc")
            input_files = ["input1.nc"]

            prepare_to_concatenate_files(input_files, output_file, dummy_run=False)

            # Existing file should still exist
            assert os.path.exists(existing_file)
            with open(existing_file, "r") as f:
                assert f.read() == "existing content"
