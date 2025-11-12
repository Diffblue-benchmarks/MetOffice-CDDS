# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.concatenation.move_single_file function.
"""
import os
import pytest
import tempfile
import logging

from cdds.convert.concatenation import move_single_file


class TestMoveSingleFile:
    """Tests for move_single_file function."""

    def test_move_single_file_dummy_run_returns_message(self, caplog):
        """Test that dummy_run=True returns the message without moving files."""
        input_file = "input.nc"
        output_file = "output.nc"

        with caplog.at_level(logging.INFO):
            result = move_single_file(input_file, output_file, dummy_run=True)

        # Verify the message string is returned
        assert isinstance(result, str)
        assert 'Moving "input.nc" to "output.nc"' == result

        # Verify appropriate log message
        assert "Dummy command:" in caplog.text
        assert 'Moving "input.nc" to "output.nc"' in caplog.text

    def test_move_single_file_dummy_run_does_not_move_file(self):
        """Test that dummy_run=True does not actually move the file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "input.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Create input file
            with open(input_file, 'w') as f:
                f.write("test data")

            move_single_file(input_file, output_file, dummy_run=True)

            # Verify input file still exists and output file doesn't
            assert os.path.exists(input_file)
            assert not os.path.exists(output_file)

    def test_move_single_file_moves_file_successfully(self):
        """Test that the file is moved when dummy_run=False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "input.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Create input file with content
            test_content = "test netcdf data"
            with open(input_file, 'w') as f:
                f.write(test_content)

            result = move_single_file(input_file, output_file, dummy_run=False)

            # Verify file was moved
            assert not os.path.exists(input_file)
            assert os.path.exists(output_file)

            # Verify content was preserved
            with open(output_file, 'r') as f:
                assert f.read() == test_content

            # Verify return value
            assert 'Moving "{}" to "{}"'.format(input_file, output_file) == result

    def test_move_single_file_returns_correct_message_format(self):
        """Test that the returned message has the correct format."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "input.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Create input file
            with open(input_file, 'w') as f:
                f.write("data")

            result = move_single_file(input_file, output_file, dummy_run=False)

            # Verify format
            assert result.startswith('Moving "')
            assert '" to "' in result
            assert result.endswith('"')
            assert input_file in result
            assert output_file in result

    def test_move_single_file_logs_message_non_dummy(self, caplog):
        """Test that the move message is logged when dummy_run=False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "input.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Create input file
            with open(input_file, 'w') as f:
                f.write("data")

            with caplog.at_level(logging.INFO):
                move_single_file(input_file, output_file, dummy_run=False)

            # Verify the message was logged (not as "Dummy command:")
            assert "Dummy command:" not in caplog.text
            assert f'Moving "{input_file}" to "{output_file}"' in caplog.text

    def test_move_single_file_with_paths_containing_spaces(self):
        """Test that files with spaces in paths are moved correctly."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create subdirectories with spaces
            input_dir = os.path.join(tmpdir, "input dir")
            output_dir = os.path.join(tmpdir, "output dir")
            os.makedirs(input_dir)
            os.makedirs(output_dir)

            input_file = os.path.join(input_dir, "file with spaces.nc")
            output_file = os.path.join(output_dir, "output file.nc")

            # Create input file
            with open(input_file, 'w') as f:
                f.write("data")

            result = move_single_file(input_file, output_file, dummy_run=False)

            # Verify file was moved
            assert not os.path.exists(input_file)
            assert os.path.exists(output_file)

            # Verify message contains paths with spaces
            assert "file with spaces.nc" in result
            assert "output file.nc" in result

    def test_move_single_file_preserves_file_permissions(self):
        """Test that file permissions are preserved during move."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "input.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Create input file with specific permissions
            with open(input_file, 'w') as f:
                f.write("data")
            os.chmod(input_file, 0o644)

            original_stat = os.stat(input_file)

            move_single_file(input_file, output_file, dummy_run=False)

            # Verify permissions are preserved
            new_stat = os.stat(output_file)
            assert original_stat.st_mode == new_stat.st_mode

    def test_move_single_file_can_move_to_different_directory(self):
        """Test moving a file to a different directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_dir = os.path.join(tmpdir, "input_dir")
            output_dir = os.path.join(tmpdir, "output_dir")
            os.makedirs(input_dir)
            os.makedirs(output_dir)

            input_file = os.path.join(input_dir, "file.nc")
            output_file = os.path.join(output_dir, "file.nc")

            # Create input file
            with open(input_file, 'w') as f:
                f.write("data")

            move_single_file(input_file, output_file, dummy_run=False)

            # Verify file was moved to different directory
            assert not os.path.exists(input_file)
            assert os.path.exists(output_file)

    def test_move_single_file_can_rename_in_same_directory(self):
        """Test renaming a file in the same directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "old_name.nc")
            output_file = os.path.join(tmpdir, "new_name.nc")

            # Create input file
            test_content = "original content"
            with open(input_file, 'w') as f:
                f.write(test_content)

            move_single_file(input_file, output_file, dummy_run=False)

            # Verify rename worked
            assert not os.path.exists(input_file)
            assert os.path.exists(output_file)

            # Verify content
            with open(output_file, 'r') as f:
                assert f.read() == test_content

    def test_move_single_file_overwrites_existing_file(self):
        """Test that os.rename behavior overwrites existing destination file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "input.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Create both files with different content
            with open(input_file, 'w') as f:
                f.write("new content")
            with open(output_file, 'w') as f:
                f.write("old content")

            move_single_file(input_file, output_file, dummy_run=False)

            # Verify input file is gone
            assert not os.path.exists(input_file)
            # Verify output file has new content
            with open(output_file, 'r') as f:
                assert f.read() == "new content"

    def test_move_single_file_raises_error_if_input_not_exists(self):
        """Test that an error is raised if input file doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "nonexistent.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Don't create the input file
            with pytest.raises(FileNotFoundError):
                move_single_file(input_file, output_file, dummy_run=False)

    def test_move_single_file_raises_error_if_output_dir_not_exists(self):
        """Test that an error is raised if output directory doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "input.nc")
            output_file = os.path.join(tmpdir, "nonexistent_dir", "output.nc")

            # Create input file but not output directory
            with open(input_file, 'w') as f:
                f.write("data")

            with pytest.raises((FileNotFoundError, OSError)):
                move_single_file(input_file, output_file, dummy_run=False)

    def test_move_single_file_dummy_run_with_nonexistent_file(self):
        """Test that dummy_run doesn't raise error even if file doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "nonexistent.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Don't create the file - should not raise error in dummy_run
            result = move_single_file(input_file, output_file, dummy_run=True)

            # Should return message even though file doesn't exist
            assert isinstance(result, str)
            assert input_file in result
            assert output_file in result

    def test_move_single_file_preserves_file_content_exactly(self):
        """Test that binary content is preserved exactly during move."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "input.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Create input file with binary content
            test_content = b'\x00\x01\x02\x03\xff\xfe\xfd'
            with open(input_file, 'wb') as f:
                f.write(test_content)

            move_single_file(input_file, output_file, dummy_run=False)

            # Verify binary content was preserved
            with open(output_file, 'rb') as f:
                assert f.read() == test_content

    def test_move_single_file_with_large_file(self):
        """Test moving a larger file to ensure it works with real data."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "large_input.nc")
            output_file = os.path.join(tmpdir, "large_output.nc")

            # Create a larger file (1MB)
            large_content = b"x" * (1024 * 1024)
            with open(input_file, 'wb') as f:
                f.write(large_content)

            move_single_file(input_file, output_file, dummy_run=False)

            # Verify file was moved
            assert not os.path.exists(input_file)
            assert os.path.exists(output_file)

            # Verify size
            assert os.path.getsize(output_file) == 1024 * 1024

    def test_move_single_file_dummy_run_default_false(self):
        """Test that dummy_run parameter defaults to False."""
        import inspect
        sig = inspect.signature(move_single_file)
        assert 'dummy_run' in sig.parameters
        assert sig.parameters['dummy_run'].default is False

    def test_move_single_file_with_absolute_paths(self):
        """Test with absolute paths."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.abspath(os.path.join(tmpdir, "input.nc"))
            output_file = os.path.abspath(os.path.join(tmpdir, "output.nc"))

            # Create input file
            with open(input_file, 'w') as f:
                f.write("data")

            result = move_single_file(input_file, output_file, dummy_run=False)

            # Verify move worked with absolute paths
            assert not os.path.exists(input_file)
            assert os.path.exists(output_file)
            assert input_file in result
            assert output_file in result

    def test_move_single_file_message_format_consistency(self):
        """Test that message format is consistent between dummy and non-dummy runs."""
        with tempfile.TemporaryDirectory() as tmpdir:
            input_file = os.path.join(tmpdir, "input.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Get message from dummy run
            dummy_result = move_single_file(input_file, output_file, dummy_run=True)

            # Create file and get message from actual run
            with open(input_file, 'w') as f:
                f.write("data")
            actual_result = move_single_file(input_file, output_file, dummy_run=False)

            # Both should return the same base message
            assert dummy_result == actual_result
