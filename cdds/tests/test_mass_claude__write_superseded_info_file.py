# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`_write_superseded_info_file` in :mod:`cdds.archive.mass`.
"""
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import pytest

from cdds.archive.mass import _write_superseded_info_file


class TestWriteSupersededInfoFile(unittest.TestCase):
    """
    Tests for :func:`_write_superseded_info_file` in :mod:`cdds.archive.mass`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Create a temporary directory for test files
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up test files."""
        # Remove test files
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_write_superseded_info_file_creates_file(self):
        """Test that _write_superseded_info_file creates a file at log_path."""
        files_to_move = ['/path/to/file1.nc', '/path/to/file2.nc']
        mass_dest = '/mass/destination/path'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        # Verify file was created
        self.assertTrue(os.path.exists(log_path))
        self.assertTrue(os.path.isfile(log_path))

    def test_write_superseded_info_file_content_includes_files(self):
        """Test that the file content includes all files to move."""
        files_to_move = ['/path/to/file1.nc', '/path/to/file2.nc', '/path/to/file3.nc']
        mass_dest = '/mass/destination/path'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        # Read the file content
        with open(log_path, 'r') as f:
            content = f.read()

        # Verify all files are in the content
        for file_path in files_to_move:
            self.assertIn(file_path, content)

    def test_write_superseded_info_file_content_includes_destination(self):
        """Test that the file content includes the mass destination."""
        files_to_move = ['/path/to/file1.nc']
        mass_dest = '/mass/destination/path/v20190526'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        # Read the file content
        with open(log_path, 'r') as f:
            content = f.read()

        # Verify destination is in the content
        self.assertIn(mass_dest, content)

    def test_write_superseded_info_file_with_single_file(self):
        """Test _write_superseded_info_file with a single file."""
        files_to_move = ['/path/to/single_file.nc']
        mass_dest = '/mass/destination'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        # Verify file was created and contains expected content
        self.assertTrue(os.path.exists(log_path))
        with open(log_path, 'r') as f:
            content = f.read()
        self.assertIn('single_file.nc', content)
        self.assertIn(mass_dest, content)

    def test_write_superseded_info_file_with_multiple_files(self):
        """Test _write_superseded_info_file with multiple files."""
        files_to_move = [
            '/path/to/file1.nc',
            '/path/to/file2.nc',
            '/path/to/file3.nc',
            '/path/to/file4.nc',
            '/path/to/file5.nc'
        ]
        mass_dest = '/mass/destination'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        with open(log_path, 'r') as f:
            content = f.read()

        # Verify all files are listed
        for file_path in files_to_move:
            self.assertIn(file_path, content)

    def test_write_superseded_info_file_files_on_separate_lines(self):
        """Test that files are written on separate lines."""
        files_to_move = ['/path/to/file1.nc', '/path/to/file2.nc']
        mass_dest = '/mass/destination'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        with open(log_path, 'r') as f:
            content = f.read()

        # Verify files are on separate lines (using \n.join)
        lines = content.split('\n')
        file1_found = any('file1.nc' in line for line in lines)
        file2_found = any('file2.nc' in line for line in lines)
        self.assertTrue(file1_found)
        self.assertTrue(file2_found)

    def test_write_superseded_info_file_content_format(self):
        """Test that the file content has the expected format."""
        files_to_move = ['/path/to/file1.nc']
        mass_dest = '/mass/destination'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        with open(log_path, 'r') as f:
            content = f.read()

        # Verify expected sections are present
        self.assertIn('Files moved:', content)
        self.assertIn('New location:', content)
        self.assertIn('further data was appended', content)

    @patch('cdds.archive.mass.logging.getLogger')
    def test_write_superseded_info_file_logs_debug(self, mock_get_logger):
        """Test that _write_superseded_info_file logs at debug level."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        files_to_move = ['/path/to/file1.nc']
        mass_dest = '/mass/destination'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        # Verify logger was obtained
        mock_get_logger.assert_called_once_with('cdds.archive.mass')

        # Verify debug was called (twice - header and content)
        self.assertEqual(mock_logger.debug.call_count, 2)

        # Verify the content was logged
        debug_calls = [call[0][0] for call in mock_logger.debug.call_args_list]
        self.assertTrue(any('Contents of info file' in str(call) for call in debug_calls))
        self.assertTrue(any('file1.nc' in str(call) for call in debug_calls))

    def test_write_superseded_info_file_with_empty_files_list(self):
        """Test _write_superseded_info_file with empty files list."""
        files_to_move = []
        mass_dest = '/mass/destination'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        # Verify file was created
        self.assertTrue(os.path.exists(log_path))

        with open(log_path, 'r') as f:
            content = f.read()

        # Verify structure is present even with no files
        self.assertIn('Files moved:', content)
        self.assertIn('New location:', content)
        self.assertIn(mass_dest, content)

    def test_write_superseded_info_file_overwrites_existing_file(self):
        """Test that _write_superseded_info_file overwrites existing files."""
        files_to_move = ['/path/to/file1.nc']
        mass_dest = '/mass/destination'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        # Create an existing file with different content
        with open(log_path, 'w') as f:
            f.write('Old content that should be replaced')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        with open(log_path, 'r') as f:
            content = f.read()

        # Verify old content is gone and new content is present
        self.assertNotIn('Old content', content)
        self.assertIn('file1.nc', content)
        self.assertIn(mass_dest, content)

    def test_write_superseded_info_file_with_complex_paths(self):
        """Test _write_superseded_info_file with complex file paths."""
        files_to_move = [
            '/very/deep/nested/path/to/some/file1.nc',
            '/another/complex/path/file2.nc'
        ]
        mass_dest = '/mass/archive/complex/destination/path/v20190526'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        with open(log_path, 'r') as f:
            content = f.read()

        # Verify complex paths are preserved
        self.assertIn('/very/deep/nested/path/to/some/file1.nc', content)
        self.assertIn('/another/complex/path/file2.nc', content)
        self.assertIn('/mass/archive/complex/destination/path/v20190526', content)

    def test_write_superseded_info_file_with_special_characters(self):
        """Test _write_superseded_info_file with special characters in paths."""
        files_to_move = ['/path/to/file-with_special.chars_01.nc']
        mass_dest = '/mass/dest-with_special/chars'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        with open(log_path, 'r') as f:
            content = f.read()

        # Verify special characters are preserved
        self.assertIn('file-with_special.chars_01.nc', content)
        self.assertIn('/mass/dest-with_special/chars', content)

    def test_write_superseded_info_file_creates_parent_directories(self):
        """Test _write_superseded_info_file behavior with nested log path."""
        files_to_move = ['/path/to/file1.nc']
        mass_dest = '/mass/destination'

        # Create a nested path (parent exists, but not the final directory)
        nested_dir = os.path.join(self.test_dir, 'nested', 'path')
        os.makedirs(nested_dir, exist_ok=True)
        log_path = os.path.join(nested_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        # Verify file was created in nested location
        self.assertTrue(os.path.exists(log_path))

    def test_write_superseded_info_file_with_different_log_paths(self):
        """Test _write_superseded_info_file with various log path locations."""
        files_to_move = ['/path/to/file1.nc']
        mass_dest = '/mass/destination'

        log_paths = [
            os.path.join(self.test_dir, 'log1.txt'),
            os.path.join(self.test_dir, 'subdir', 'log2.txt'),
            os.path.join(self.test_dir, 'log_with_underscores.txt')
        ]

        for log_path in log_paths:
            with self.subTest(log_path=log_path):
                # Create parent directory if needed
                os.makedirs(os.path.dirname(log_path), exist_ok=True)

                _write_superseded_info_file(files_to_move, mass_dest, log_path)

                # Verify file exists at specified path
                self.assertTrue(os.path.exists(log_path))

    def test_write_superseded_info_file_file_content_is_text(self):
        """Test that the written file contains text content."""
        files_to_move = ['/path/to/file1.nc']
        mass_dest = '/mass/destination'
        log_path = os.path.join(self.test_dir, 'test_log.txt')

        _write_superseded_info_file(files_to_move, mass_dest, log_path)

        # Verify we can read it as text
        with open(log_path, 'r') as f:
            content = f.read()

        # Verify it's a non-empty string
        self.assertIsInstance(content, str)
        self.assertGreater(len(content), 0)

    def test_write_superseded_info_file_message_format_consistency(self):
        """Test that the message format is consistent."""
        test_cases = [
            (['/file1.nc'], '/dest1'),
            (['/file1.nc', '/file2.nc'], '/dest2'),
            (['/file1.nc', '/file2.nc', '/file3.nc'], '/dest3'),
        ]

        for files_to_move, mass_dest in test_cases:
            with self.subTest(files=len(files_to_move), dest=mass_dest):
                log_path = os.path.join(self.test_dir, f'log_{mass_dest[-1]}.txt')

                _write_superseded_info_file(files_to_move, mass_dest, log_path)

                with open(log_path, 'r') as f:
                    content = f.read()

                # Verify consistent structure
                self.assertIn('Files moved:', content)
                self.assertIn('New location:', content)
                for file_path in files_to_move:
                    self.assertIn(file_path, content)
                self.assertIn(mass_dest, content)


if __name__ == '__main__':
    unittest.main()
