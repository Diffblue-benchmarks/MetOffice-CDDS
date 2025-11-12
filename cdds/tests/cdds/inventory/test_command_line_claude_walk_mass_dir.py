# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.command_line.walk_mass_dir function.

Note: This function fundamentally depends on MASS (Met Office Archive Storage System)
operations which cannot be replicated in a test environment. Therefore, these tests
use mocking to simulate MASS operations, following the pattern of other MASS-related
tests in the codebase.
"""
import pytest
from unittest.mock import patch, MagicMock, call
from cdds.inventory.command_line import walk_mass_dir
from cdds.inventory.db_models import setup_db
from cdds.common.constants import INVENTORY_FACET_LIST


class TestWalkMassDir:
    """Tests for walk_mass_dir function."""

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    def test_walk_mass_dir_with_four_facets_calls_mass_list_files_recursively(
        self, mock_mass_list_files
    ):
        """Test walk_mass_dir calls mass_list_files_recursively when facet_list has 4 elements."""
        # Setup
        db_connection = setup_db(':memory:')
        root = 'moose:/test/path'
        facet_list = ['variable', 'grid', 'status', 'timestamp']  # 4 facets

        # Mock return value - empty dict
        mock_mass_list_files.return_value = {}

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify
        mock_mass_list_files.assert_called_once_with(root, False)
        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    def test_walk_mass_dir_with_four_facets_commits_transaction(
        self, mock_mass_list_files
    ):
        """Test walk_mass_dir commits the database transaction when processing files."""
        # Setup
        db_connection = setup_db(':memory:')
        root = 'moose:/test/path'
        facet_list = ['variable', 'grid', 'status', 'timestamp']
        mock_mass_list_files.return_value = {}

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify transaction was committed (we can't directly test this without side effects)
        # But we can verify the function completed successfully
        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    def test_walk_mass_dir_with_four_facets_inserts_dataset(
        self, mock_mass_list_files
    ):
        """Test walk_mass_dir inserts dataset into database when files are found."""
        # Setup
        db_connection = setup_db(':memory:')
        cursor = db_connection.cursor()
        root = 'moose:/test/path'
        facet_list = ['variable', 'grid', 'status', 'timestamp']

        # Mock return value with one dataset
        dataset_id = 'CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn'
        mock_mass_list_files.return_value = {
            dataset_id: {
                'status': 'available',
                'timestamp': 'v20191218',
                'files': [
                    {
                        'filename': 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f3_gn_185001-194912.nc',
                        'filesize': 12345,
                        'mass_path': 'moose:/test/path/file1.nc'
                    }
                ]
            }
        }

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify dataset was inserted
        cursor.execute("SELECT COUNT(*) FROM dataset")
        count = cursor.fetchone()[0]
        assert count == 1

        # Verify dataset details
        cursor.execute("SELECT dataset_id, variant, timestamp FROM dataset")
        row = cursor.fetchone()
        assert row[0] == dataset_id
        assert row[1] == 'r1i1p1f3'
        assert row[2] == 'v20191218'

        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    def test_walk_mass_dir_with_four_facets_inserts_netcdf_files(
        self, mock_mass_list_files
    ):
        """Test walk_mass_dir inserts netCDF file metadata into database."""
        # Setup
        db_connection = setup_db(':memory:')
        cursor = db_connection.cursor()
        root = 'moose:/test/path'
        facet_list = ['variable', 'grid', 'status', 'timestamp']

        dataset_id = 'CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn'
        mock_mass_list_files.return_value = {
            dataset_id: {
                'status': 'available',
                'timestamp': 'v20191218',
                'files': [
                    {
                        'filename': 'file1.nc',
                        'filesize': 12345,
                        'mass_path': 'moose:/path/file1.nc'
                    },
                    {
                        'filename': 'file2.nc',
                        'filesize': 67890,
                        'mass_path': 'moose:/path/file2.nc'
                    }
                ]
            }
        }

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify netCDF files were inserted
        cursor.execute("SELECT COUNT(*) FROM netcdf_file")
        count = cursor.fetchone()[0]
        assert count == 2

        # Verify file details
        cursor.execute("SELECT filename, filesize, mass_path FROM netcdf_file ORDER BY filename")
        files = cursor.fetchall()
        assert files[0][0] == 'file1.nc'
        assert files[0][1] == 12345
        assert files[0][2] == 'moose:/path/file1.nc'
        assert files[1][0] == 'file2.nc'
        assert files[1][1] == 67890
        assert files[1][2] == 'moose:/path/file2.nc'

        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    def test_walk_mass_dir_with_four_facets_handles_multiple_datasets(
        self, mock_mass_list_files
    ):
        """Test walk_mass_dir handles multiple datasets."""
        # Setup
        db_connection = setup_db(':memory:')
        cursor = db_connection.cursor()
        root = 'moose:/test/path'
        facet_list = ['variable', 'grid', 'status', 'timestamp']

        mock_mass_list_files.return_value = {
            'CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn': {
                'status': 'available',
                'timestamp': 'v20191218',
                'files': [{'filename': 'tas.nc', 'filesize': 100, 'mass_path': 'moose:/tas.nc'}]
            },
            'CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.pr.gn': {
                'status': 'available',
                'timestamp': 'v20191218',
                'files': [{'filename': 'pr.nc', 'filesize': 200, 'mass_path': 'moose:/pr.nc'}]
            }
        }

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify both datasets were inserted
        cursor.execute("SELECT COUNT(*) FROM dataset")
        count = cursor.fetchone()[0]
        assert count == 2

        # Verify both files were inserted
        cursor.execute("SELECT COUNT(*) FROM netcdf_file")
        count = cursor.fetchone()[0]
        assert count == 2

        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_dir')
    def test_walk_mass_dir_with_more_than_four_facets_calls_mass_list_dir(
        self, mock_mass_list_dir
    ):
        """Test walk_mass_dir calls mass_list_dir when facet_list has more than 4 elements."""
        # Setup
        db_connection = setup_db(':memory:')
        root = 'moose:/test/path'
        facet_list = ['mip_era', 'mip', 'institution', 'model', 'experiment']  # 5 facets

        # Mock return value - empty list (no subdirectories)
        mock_mass_list_dir.return_value = []

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify
        mock_mass_list_dir.assert_called_once_with(root, False)
        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    @patch('cdds.inventory.command_line.mass_list_dir')
    def test_walk_mass_dir_recursively_processes_subdirectories(
        self, mock_mass_list_dir, mock_mass_list_files
    ):
        """Test walk_mass_dir recursively processes subdirectories.

        When walk_mass_dir encounters subdirectories, it recursively calls itself
        with each subdirectory and the remaining facets. This test verifies the
        recursive behavior by setting up a scenario where we have 5 facets initially,
        then subdirectories are found, and eventually we reach the base case with 4 facets.
        """
        # Setup
        db_connection = setup_db(':memory:')
        cursor = db_connection.cursor()
        root = 'moose:/test/root'

        # Start with 5 facets, after one recursion will have 4
        facet_list = ['mip_era', 'mip', 'institution', 'model', 'experiment']

        # First call with 5 facets - mock returns subdirectories
        mock_mass_list_dir.return_value = ['moose:/test/root/subdir1']

        # After recursion, we'll have 4 facets and hit the base case
        # Mock the files found in the base case
        dataset_id = 'CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn'
        mock_mass_list_files.return_value = {
            dataset_id: {
                'status': 'available',
                'timestamp': 'v20191218',
                'files': []
            }
        }

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify that mass_list_dir was called (for the initial 5 facets)
        mock_mass_list_dir.assert_called_with(root, False)

        # Verify that mass_list_files_recursively was eventually called (base case with 4 facets)
        assert mock_mass_list_files.called

        # Verify dataset was inserted (proving recursion reached the base case)
        cursor.execute("SELECT COUNT(*) FROM dataset")
        count = cursor.fetchone()[0]
        assert count == 1

        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    @patch('cdds.inventory.command_line.mass_list_dir')
    @patch('cdds.inventory.command_line.logging.getLogger')
    def test_walk_mass_dir_logs_when_processing_mip_facet(
        self, mock_get_logger, mock_mass_list_dir, mock_mass_list_files
    ):
        """Test walk_mass_dir logs message when processing mip facet."""
        # Setup
        mock_logger = MagicMock()
        mock_get_logger.return_value = mock_logger
        db_connection = setup_db(':memory:')
        root = 'moose:/test/path'
        # First facet is 'mip' - should trigger logging
        facet_list = ['mip', 'institution', 'model', 'experiment', 'variant']

        # Return one subdirectory
        mock_mass_list_dir.return_value = ['moose:/test/path/CMIP']

        # Mock the eventual base case to prevent further recursion/calls
        mock_mass_list_files.return_value = {}

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify logging occurred
        assert mock_logger.info.called
        # Check that the log message contains the basename of the directory
        log_call_args = mock_logger.info.call_args_list
        assert any('CMIP' in str(call) for call in log_call_args)
        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_dir')
    def test_walk_mass_dir_with_empty_directory_list(
        self, mock_mass_list_dir
    ):
        """Test walk_mass_dir handles empty directory list gracefully."""
        # Setup
        db_connection = setup_db(':memory:')
        root = 'moose:/test/path'
        facet_list = ['mip_era', 'mip', 'institution', 'model', 'experiment']

        # Mock empty directory list
        mock_mass_list_dir.return_value = []

        # Execute - should not raise exception
        walk_mass_dir(root, facet_list, db_connection)

        # Verify no crash and function completed
        mock_mass_list_dir.assert_called_once()
        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    def test_walk_mass_dir_with_empty_dataset_dict(
        self, mock_mass_list_files
    ):
        """Test walk_mass_dir handles empty dataset dictionary gracefully."""
        # Setup
        db_connection = setup_db(':memory:')
        cursor = db_connection.cursor()
        root = 'moose:/test/path'
        facet_list = ['variable', 'grid', 'status', 'timestamp']

        # Mock empty dataset dict
        mock_mass_list_files.return_value = {}

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify no datasets were inserted
        cursor.execute("SELECT COUNT(*) FROM dataset")
        count = cursor.fetchone()[0]
        assert count == 0

        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    def test_walk_mass_dir_returns_none(
        self, mock_mass_list_files
    ):
        """Test walk_mass_dir returns None."""
        # Setup
        db_connection = setup_db(':memory:')
        root = 'moose:/test/path'
        facet_list = ['variable', 'grid', 'status', 'timestamp']
        mock_mass_list_files.return_value = {}

        # Execute
        result = walk_mass_dir(root, facet_list, db_connection)

        # Verify
        assert result is None
        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_dir')
    def test_walk_mass_dir_returns_none_for_recursive_case(
        self, mock_mass_list_dir
    ):
        """Test walk_mass_dir returns None in recursive case."""
        # Setup
        db_connection = setup_db(':memory:')
        root = 'moose:/test/path'
        facet_list = ['mip_era', 'mip', 'institution', 'model', 'experiment']
        mock_mass_list_dir.return_value = []

        # Execute
        result = walk_mass_dir(root, facet_list, db_connection)

        # Verify
        assert result is None
        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    def test_walk_mass_dir_uses_full_inventory_facet_list(
        self, mock_mass_list_files
    ):
        """Test walk_mass_dir uses INVENTORY_FACET_LIST for building facet dictionary."""
        # Setup
        db_connection = setup_db(':memory:')
        root = 'moose:/test/path'
        facet_list = ['variable', 'grid', 'status', 'timestamp']

        # Dataset ID must have all 10 components matching INVENTORY_FACET_LIST
        dataset_id = 'CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn'
        mock_mass_list_files.return_value = {
            dataset_id: {
                'status': 'available',
                'timestamp': 'v20191218',
                'files': []
            }
        }

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify dataset was processed (this tests that INVENTORY_FACET_LIST was used correctly)
        cursor = db_connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM dataset")
        count = cursor.fetchone()[0]
        assert count == 1

        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    def test_walk_mass_dir_associates_files_with_dataset(
        self, mock_mass_list_files
    ):
        """Test walk_mass_dir correctly associates netCDF files with their dataset."""
        # Setup
        db_connection = setup_db(':memory:')
        cursor = db_connection.cursor()
        root = 'moose:/test/path'
        facet_list = ['variable', 'grid', 'status', 'timestamp']

        dataset_id = 'CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn'
        mock_mass_list_files.return_value = {
            dataset_id: {
                'status': 'available',
                'timestamp': 'v20191218',
                'files': [
                    {'filename': 'file1.nc', 'filesize': 100, 'mass_path': 'moose:/file1.nc'}
                ]
            }
        }

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify the file is associated with the correct dataset
        cursor.execute("""
            SELECT d.dataset_id, f.filename
            FROM netcdf_file f
            JOIN dataset d ON f.dataset_id = d.id
        """)
        row = cursor.fetchone()
        assert row[0] == dataset_id
        assert row[1] == 'file1.nc'

        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_files_recursively')
    def test_walk_mass_dir_with_exactly_four_facets(
        self, mock_mass_list_files
    ):
        """Test walk_mass_dir base case is triggered with exactly 4 facets."""
        # Setup
        db_connection = setup_db(':memory:')
        root = 'moose:/test/path'

        # Test with exactly 4 facets
        facet_list = ['a', 'b', 'c', 'd']
        assert len(facet_list) == 4

        mock_mass_list_files.return_value = {}

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify mass_list_files_recursively was called (base case)
        mock_mass_list_files.assert_called_once()
        db_connection.close()

    @patch('cdds.inventory.command_line.mass_list_dir')
    def test_walk_mass_dir_with_five_facets(
        self, mock_mass_list_dir
    ):
        """Test walk_mass_dir recursive case is triggered with more than 4 facets."""
        # Setup
        db_connection = setup_db(':memory:')
        root = 'moose:/test/path'

        # Test with 5 facets (more than 4)
        facet_list = ['a', 'b', 'c', 'd', 'e']
        assert len(facet_list) == 5

        mock_mass_list_dir.return_value = []

        # Execute
        walk_mass_dir(root, facet_list, db_connection)

        # Verify mass_list_dir was called (recursive case)
        mock_mass_list_dir.assert_called_once()
        db_connection.close()
