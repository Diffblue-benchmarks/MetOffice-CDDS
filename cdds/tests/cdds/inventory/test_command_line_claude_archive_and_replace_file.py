# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.command_line.archive_and_replace_file function.
"""
import pytest
import tempfile
import os
import gzip
from cdds.inventory.command_line import archive_and_replace_file


class TestArchiveAndReplaceFile:
    """Tests for archive_and_replace_file function."""

    def test_archive_and_replace_file_creates_gzipped_file(self):
        """Test archive_and_replace_file creates a gzipped version of the input file."""
        # Setup - create a temporary file with some content
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            f.write("test database content")
            new_inventory_path = f.name

        old_inventory_path = new_inventory_path.replace('.db', '_old.db')
        gzipped_path = new_inventory_path + '.gz'

        try:
            # Execute
            archive_and_replace_file(new_inventory_path, old_inventory_path)

            # Verify gzipped file was created
            assert os.path.exists(gzipped_path)

            # Verify gzipped file contains the same content
            with gzip.open(gzipped_path, 'rb') as f:
                content = f.read().decode('utf-8')
                assert content == "test database content"
        finally:
            # Cleanup
            if os.path.exists(old_inventory_path):
                os.unlink(old_inventory_path)
            if os.path.exists(gzipped_path):
                os.unlink(gzipped_path)

    def test_archive_and_replace_file_moves_file_to_old_path(self):
        """Test archive_and_replace_file moves the new file to old path."""
        # Setup
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            f.write("inventory data")
            new_inventory_path = f.name

        old_inventory_path = new_inventory_path.replace('.db', '_old.db')
        gzipped_path = new_inventory_path + '.gz'

        try:
            # Execute
            archive_and_replace_file(new_inventory_path, old_inventory_path)

            # Verify file was moved to old path
            assert os.path.exists(old_inventory_path)

            # Verify content at old path
            with open(old_inventory_path, 'r') as f:
                content = f.read()
                assert content == "inventory data"

            # Verify original file no longer exists at new path
            assert not os.path.exists(new_inventory_path)
        finally:
            # Cleanup
            if os.path.exists(old_inventory_path):
                os.unlink(old_inventory_path)
            if os.path.exists(gzipped_path):
                os.unlink(gzipped_path)

    def test_archive_and_replace_file_overwrites_existing_old_file(self):
        """Test archive_and_replace_file overwrites existing file at old path."""
        # Setup - create both new and old files
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            f.write("new inventory content")
            new_inventory_path = f.name

        old_inventory_path = new_inventory_path.replace('.db', '_old.db')
        gzipped_path = new_inventory_path + '.gz'

        # Create an existing old file
        with open(old_inventory_path, 'w') as f:
            f.write("old inventory content")

        try:
            # Execute
            archive_and_replace_file(new_inventory_path, old_inventory_path)

            # Verify old file was overwritten with new content
            with open(old_inventory_path, 'r') as f:
                content = f.read()
                assert content == "new inventory content"
        finally:
            # Cleanup
            if os.path.exists(old_inventory_path):
                os.unlink(old_inventory_path)
            if os.path.exists(gzipped_path):
                os.unlink(gzipped_path)

    def test_archive_and_replace_file_with_binary_content(self):
        """Test archive_and_replace_file handles binary content correctly."""
        # Setup - create a file with binary content
        binary_content = b'\x00\x01\x02\x03\x04\x05\xff\xfe\xfd'
        with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.db') as f:
            f.write(binary_content)
            new_inventory_path = f.name

        old_inventory_path = new_inventory_path.replace('.db', '_old.db')
        gzipped_path = new_inventory_path + '.gz'

        try:
            # Execute
            archive_and_replace_file(new_inventory_path, old_inventory_path)

            # Verify gzipped content
            with gzip.open(gzipped_path, 'rb') as f:
                gzipped_content = f.read()
                assert gzipped_content == binary_content

            # Verify moved file content
            with open(old_inventory_path, 'rb') as f:
                moved_content = f.read()
                assert moved_content == binary_content
        finally:
            # Cleanup
            if os.path.exists(old_inventory_path):
                os.unlink(old_inventory_path)
            if os.path.exists(gzipped_path):
                os.unlink(gzipped_path)

    def test_archive_and_replace_file_with_large_file(self):
        """Test archive_and_replace_file handles larger files correctly."""
        # Setup - create a file with more content
        large_content = "x" * 10000  # 10KB of data
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            f.write(large_content)
            new_inventory_path = f.name

        old_inventory_path = new_inventory_path.replace('.db', '_old.db')
        gzipped_path = new_inventory_path + '.gz'

        try:
            # Execute
            archive_and_replace_file(new_inventory_path, old_inventory_path)

            # Verify gzipped file size is smaller (compression worked)
            original_size = len(large_content.encode('utf-8'))
            gzipped_size = os.path.getsize(gzipped_path)
            assert gzipped_size < original_size

            # Verify decompressed content matches
            with gzip.open(gzipped_path, 'rb') as f:
                content = f.read().decode('utf-8')
                assert content == large_content
        finally:
            # Cleanup
            if os.path.exists(old_inventory_path):
                os.unlink(old_inventory_path)
            if os.path.exists(gzipped_path):
                os.unlink(gzipped_path)

    def test_archive_and_replace_file_with_empty_file(self):
        """Test archive_and_replace_file handles empty files."""
        # Setup - create an empty file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            new_inventory_path = f.name

        old_inventory_path = new_inventory_path.replace('.db', '_old.db')
        gzipped_path = new_inventory_path + '.gz'

        try:
            # Execute
            archive_and_replace_file(new_inventory_path, old_inventory_path)

            # Verify gzipped file was created
            assert os.path.exists(gzipped_path)

            # Verify gzipped content is empty
            with gzip.open(gzipped_path, 'rb') as f:
                content = f.read()
                assert content == b''

            # Verify moved file exists and is empty
            assert os.path.exists(old_inventory_path)
            with open(old_inventory_path, 'rb') as f:
                content = f.read()
                assert content == b''
        finally:
            # Cleanup
            if os.path.exists(old_inventory_path):
                os.unlink(old_inventory_path)
            if os.path.exists(gzipped_path):
                os.unlink(gzipped_path)

    def test_archive_and_replace_file_gzip_path_is_correct(self):
        """Test archive_and_replace_file creates .gz file with correct path."""
        # Setup
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            f.write("content")
            new_inventory_path = f.name

        old_inventory_path = new_inventory_path.replace('.db', '_old.db')
        expected_gzipped_path = new_inventory_path + '.gz'

        try:
            # Execute
            archive_and_replace_file(new_inventory_path, old_inventory_path)

            # Verify gzipped file has expected path (new_inventory_path + '.gz')
            assert os.path.exists(expected_gzipped_path)
        finally:
            # Cleanup
            if os.path.exists(old_inventory_path):
                os.unlink(old_inventory_path)
            if os.path.exists(expected_gzipped_path):
                os.unlink(expected_gzipped_path)

    def test_archive_and_replace_file_with_nonexistent_file_raises_error(self):
        """Test archive_and_replace_file raises error when input file doesn't exist."""
        # Setup - use a path that doesn't exist
        new_inventory_path = '/nonexistent/path/to/file.db'
        old_inventory_path = '/nonexistent/path/to/old_file.db'

        # Execute and verify exception is raised
        with pytest.raises(FileNotFoundError):
            archive_and_replace_file(new_inventory_path, old_inventory_path)

    def test_archive_and_replace_file_preserves_file_content_exactly(self):
        """Test archive_and_replace_file preserves exact file content during move."""
        # Setup - create a file with specific content
        test_content = "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            f.write(test_content)
            new_inventory_path = f.name

        old_inventory_path = new_inventory_path.replace('.db', '_old.db')
        gzipped_path = new_inventory_path + '.gz'

        try:
            # Execute
            archive_and_replace_file(new_inventory_path, old_inventory_path)

            # Verify exact content is preserved
            with open(old_inventory_path, 'r') as f:
                content = f.read()
                assert content == test_content
                assert len(content) == len(test_content)
        finally:
            # Cleanup
            if os.path.exists(old_inventory_path):
                os.unlink(old_inventory_path)
            if os.path.exists(gzipped_path):
                os.unlink(gzipped_path)

    def test_archive_and_replace_file_with_same_paths_behavior(self):
        """Test archive_and_replace_file when new and old paths are the same.

        This is an edge case - when the same path is used for both new and old,
        the file should be moved to itself (essentially a no-op for the move).
        """
        # Setup
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            f.write("same path content")
            file_path = f.name

        gzipped_path = file_path + '.gz'

        try:
            # Execute - using same path for both new and old
            archive_and_replace_file(file_path, file_path)

            # Verify file still exists
            assert os.path.exists(file_path)

            # Verify gzipped version was created
            assert os.path.exists(gzipped_path)

            # Verify content is preserved
            with open(file_path, 'r') as f:
                content = f.read()
                assert content == "same path content"
        finally:
            # Cleanup
            if os.path.exists(file_path):
                os.unlink(file_path)
            if os.path.exists(gzipped_path):
                os.unlink(gzipped_path)

    def test_archive_and_replace_file_creates_gzip_before_moving(self):
        """Test archive_and_replace_file creates gzip file before moving the original.

        The function should create the .gz file while the original file still exists
        at new_inventory_path, then move it to old_inventory_path.
        """
        # Setup
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            f.write("test content")
            new_inventory_path = f.name

        old_inventory_path = new_inventory_path.replace('.db', '_old.db')
        gzipped_path = new_inventory_path + '.gz'

        try:
            # Execute
            archive_and_replace_file(new_inventory_path, old_inventory_path)

            # Both gzipped and moved files should exist
            assert os.path.exists(gzipped_path)
            assert os.path.exists(old_inventory_path)

            # Original path should not exist (it was moved)
            assert not os.path.exists(new_inventory_path)
        finally:
            # Cleanup
            if os.path.exists(old_inventory_path):
                os.unlink(old_inventory_path)
            if os.path.exists(gzipped_path):
                os.unlink(gzipped_path)

    def test_archive_and_replace_file_with_multiline_content(self):
        """Test archive_and_replace_file handles multiline content."""
        # Setup
        multiline_content = "line1\nline2\nline3\nline4\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            f.write(multiline_content)
            new_inventory_path = f.name

        old_inventory_path = new_inventory_path.replace('.db', '_old.db')
        gzipped_path = new_inventory_path + '.gz'

        try:
            # Execute
            archive_and_replace_file(new_inventory_path, old_inventory_path)

            # Verify content with newlines is preserved
            with open(old_inventory_path, 'r') as f:
                content = f.read()
                assert content == multiline_content
                assert content.count('\n') == 4
        finally:
            # Cleanup
            if os.path.exists(old_inventory_path):
                os.unlink(old_inventory_path)
            if os.path.exists(gzipped_path):
                os.unlink(gzipped_path)
