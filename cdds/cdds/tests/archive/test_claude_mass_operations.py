# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.archive.mass module operations.
"""
import os
import pytest
import tempfile
from unittest.mock import Mock, patch, MagicMock, call
from datetime import datetime

from cdds.archive.mass import (
    construct_mass_paths,
    construct_archive_dir_mass_path,
    update_memberid_if_needed,
    get_archive_path,
    check_stored_status,
    get_stored_data,
    filter_archived_files,
    filter_data_files,
    archive_files,
    cleanup_archive_dir,
    get_mass_path,
    run_archiving_commands,
    move_files_for_prepending_and_appending_cmd
)


class TestConstructMassPaths:
    """Tests for construct_mass_paths function."""

    def test_construct_mass_paths_basic(self, mock_request):
        """Test basic construct_mass_paths functionality."""
        variables = [{
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon'
        }]

        with patch('cdds.archive.mass.get_archive_path', return_value='moose:/crum/test/Amon/tas'):
            result = construct_mass_paths(
                variables, mock_request, 'moose:/crum/test', 'v20231101', 'embargoed'
            )

            assert len(result) == 1
            assert result[0]['new_datestamp'] == 'v20231101'
            assert result[0]['mass_path'] == 'moose:/crum/test/Amon/tas'
            assert result[0]['mass_status_suffix'] == 'embargoed/v20231101'

    def test_construct_mass_paths_multiple_variables(self, mock_request):
        """Test construct_mass_paths with multiple variables."""
        variables = [
            {'mip_table_id': 'Amon', 'variable_id': 'tas', 'frequency': 'mon'},
            {'mip_table_id': 'Amon', 'variable_id': 'pr', 'frequency': 'mon'}
        ]

        with patch('cdds.archive.mass.get_archive_path', side_effect=[
            'moose:/crum/test/Amon/tas',
            'moose:/crum/test/Amon/pr'
        ]):
            result = construct_mass_paths(
                variables, mock_request, 'moose:/crum/test', 'v20231101', 'embargoed'
            )

            assert len(result) == 2
            assert result[0]['mass_path'] == 'moose:/crum/test/Amon/tas'
            assert result[1]['mass_path'] == 'moose:/crum/test/Amon/pr'


class TestConstructArchiveDirMassPath:
    """Tests for construct_archive_dir_mass_path function."""

    def test_construct_archive_dir_mass_path(self, mock_request, mock_plugin_store):
        """Test construct_archive_dir_mass_path."""
        result = construct_archive_dir_mass_path('moose:/crum/test', mock_request)

        assert result == 'moose:/crum/test/path/to/archive'

    def test_construct_archive_dir_mass_path_with_sub_experiment(
        self, mock_request, mock_plugin_store
    ):
        """Test construct_archive_dir_mass_path with sub_experiment_id."""
        mock_request.metadata.sub_experiment_id = 's1950'
        mock_request.metadata.variant_label = 'r1i1p1f1'

        result = construct_archive_dir_mass_path('moose:/crum/test', mock_request)

        # Check that variant_label was updated
        assert mock_request.metadata.variant_label == 's1950-r1i1p1f1'


class TestUpdateMemberIdIfNeeded:
    """Tests for update_memberid_if_needed function."""

    def test_update_memberid_with_sub_experiment(self, mock_request):
        """Test update_memberid_if_needed with sub_experiment_id."""
        mock_request.metadata.sub_experiment_id = 's1950'
        mock_request.metadata.variant_label = 'r1i1p1f1'

        update_memberid_if_needed(mock_request)

        assert mock_request.metadata.variant_label == 's1950-r1i1p1f1'

    def test_update_memberid_none_sub_experiment(self, mock_request):
        """Test update_memberid_if_needed with 'none' sub_experiment_id."""
        mock_request.metadata.sub_experiment_id = 'none'
        mock_request.metadata.variant_label = 'r1i1p1f1'

        update_memberid_if_needed(mock_request)

        assert mock_request.metadata.variant_label == 'r1i1p1f1'

    def test_update_memberid_already_in_variant(self, mock_request):
        """Test update_memberid_if_needed when already included."""
        mock_request.metadata.sub_experiment_id = 's1950'
        mock_request.metadata.variant_label = 's1950-r1i1p1f1'

        update_memberid_if_needed(mock_request)

        # Should not change
        assert mock_request.metadata.variant_label == 's1950-r1i1p1f1'


class TestGetArchivePath:
    """Tests for get_archive_path function."""

    def test_get_archive_path_basic(self, mock_request, mock_plugin_store):
        """Test basic get_archive_path functionality."""
        var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon'
        }

        with patch('cdds.common.grids.retrieve_grid_info', return_value=('', '', 'gn', '')):
            result = get_archive_path('moose:/crum/test', var_dict, mock_request)

            assert result == 'moose:/crum/test/path/to/variable'


class TestCheckStoredStatus:
    """Tests for check_stored_status function."""

    def test_check_stored_status_all_valid(self, mock_mass_commands):
        """Test check_stored_status with all valid variables."""
        variables = [{
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'mass_path': 'moose:/crum/test/Amon/tas'
        }]

        with patch('cdds.archive.mass.get_stored_data', return_value={}), \
             patch('cdds.archive.mass.get_stored_state', return_value='FIRST_PUBLICATION'):

            valid_vars, invalid_vars = check_stored_status(variables, 'moose:/crum/test')

            assert len(valid_vars) == 1
            assert len(invalid_vars) == 0

    def test_check_stored_status_some_invalid(self, mock_mass_commands):
        """Test check_stored_status with some invalid variables."""
        variables = [
            {'mip_table_id': 'Amon', 'variable_id': 'tas', 'mass_path': 'moose:/crum/test/Amon/tas'},
            {'mip_table_id': 'Amon', 'variable_id': 'pr', 'mass_path': 'moose:/crum/test/Amon/pr'}
        ]

        with patch('cdds.archive.mass.get_stored_data', return_value={}), \
             patch('cdds.archive.mass.get_stored_state', side_effect=[
                 'FIRST_PUBLICATION', 'ALREADY_PUBLISHED'
             ]):

            valid_vars, invalid_vars = check_stored_status(variables, 'moose:/crum/test')

            assert len(valid_vars) == 1
            assert len(invalid_vars) == 1
            assert invalid_vars[0]['variable_id'] == 'pr'

    def test_check_stored_status_logs_critical(self, mock_mass_commands, caplog):
        """Test check_stored_status logs critical errors for invalid variables."""
        variables = [{
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'mass_path': 'moose:/crum/test/Amon/tas'
        }]

        with patch('cdds.archive.mass.get_stored_data', return_value={}), \
             patch('cdds.archive.mass.get_stored_state', return_value='ALREADY_PUBLISHED'):

            valid_vars, invalid_vars = check_stored_status(variables, 'moose:/crum/test')

            assert len(invalid_vars) == 1
            assert 'Unable to process Amon/tas' in caplog.text


class TestGetStoredData:
    """Tests for get_stored_data function."""

    def test_get_stored_data_empty(self):
        """Test get_stored_data with no stored data."""
        var_dict = {'mass_path': 'moose:/crum/test/Amon/tas'}
        mass_records = {}

        result = get_stored_data(var_dict, mass_records)

        assert result == {}

    def test_get_stored_data_with_embargoed(self):
        """Test get_stored_data with embargoed data."""
        var_dict = {'mass_path': 'moose:/crum/test/Amon/tas'}

        # Create mock records
        embargoed_record = Mock()
        embargoed_record.is_dir = True
        embargoed_record.parent = 'moose:/crum/test/Amon/tas'

        datestamp_record = Mock()
        datestamp_record.parent = 'moose:/crum/test/Amon/tas/embargoed'

        file_record1 = Mock()
        file_record1.path = 'moose:/crum/test/Amon/tas/embargoed/v20231101/file1.nc'
        file_record1.parent = 'moose:/crum/test/Amon/tas/embargoed/v20231101'

        mass_records = {
            'moose:/crum/test/Amon/tas/embargoed': embargoed_record,
            'moose:/crum/test/Amon/tas/embargoed/v20231101': datestamp_record,
            'moose:/crum/test/Amon/tas/embargoed/v20231101/file1.nc': file_record1
        }

        result = get_stored_data(var_dict, mass_records)

        assert 'EMBARGOED' in result
        assert 'v20231101' in result['EMBARGOED']
        assert len(result['EMBARGOED']['v20231101']) == 1

    def test_get_stored_data_invalid_datestamp(self):
        """Test get_stored_data with invalid datestamp format."""
        var_dict = {'mass_path': 'moose:/crum/test/Amon/tas'}

        embargoed_record = Mock()
        embargoed_record.is_dir = True
        embargoed_record.parent = 'moose:/crum/test/Amon/tas'

        invalid_record = Mock()
        invalid_record.parent = 'moose:/crum/test/Amon/tas/embargoed'

        mass_records = {
            'moose:/crum/test/Amon/tas/embargoed': embargoed_record,
            'moose:/crum/test/Amon/tas/embargoed/invalid_date': invalid_record
        }

        result = get_stored_data(var_dict, mass_records)

        # Invalid datestamp should be ignored
        assert 'EMBARGOED' in result
        assert len(result['EMBARGOED']) == 0


class TestFilterArchivedFiles:
    """Tests for filter_archived_files function."""

    def test_filter_archived_files_removes_duplicates(self):
        """Test filter_archived_files removes already stored files."""
        var_dict = {
            'mip_output_files': [
                '/path/to/file1.nc',
                '/path/to/file2.nc',
                '/path/to/file3.nc'
            ],
            'stored_data': {
                'EMBARGOED': {
                    'v20231101': [
                        'moose:/crum/test/file1.nc',
                        'moose:/crum/test/file2.nc'
                    ]
                }
            },
            'new_datestamp': 'v20231101'
        }

        result = filter_archived_files(var_dict)

        assert len(result['mip_output_files']) == 1
        assert '/path/to/file3.nc' in result['mip_output_files']

    def test_filter_archived_files_no_stored_data(self):
        """Test filter_archived_files with no stored data."""
        var_dict = {
            'mip_output_files': ['/path/to/file1.nc', '/path/to/file2.nc'],
            'stored_data': {},
            'new_datestamp': 'v20231101'
        }

        result = filter_archived_files(var_dict)

        assert len(result['mip_output_files']) == 2

    def test_filter_archived_files_different_datestamp(self):
        """Test filter_archived_files with different datestamp."""
        var_dict = {
            'mip_output_files': ['/path/to/file1.nc'],
            'stored_data': {
                'EMBARGOED': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            },
            'new_datestamp': 'v20231101'
        }

        result = filter_archived_files(var_dict)

        # Should not filter (different datestamp)
        assert len(result['mip_output_files']) == 1


class TestFilterDataFiles:
    """Tests for filter_data_files function."""

    def test_filter_data_files_processing_continuation(self):
        """Test filter_data_files with PROCESSING_CONTINUATION status."""
        var_dict = {
            'mass_status': 'PROCESSING_CONTINUATION',
            'mip_output_files': ['/path/to/file1.nc', '/path/to/file2.nc'],
            'stored_data': {
                'EMBARGOED': {
                    'v20231101': ['moose:/crum/test/file1.nc']
                }
            },
            'new_datestamp': 'v20231101'
        }

        result = filter_data_files(var_dict)

        # Should filter out file1.nc
        assert len(result['mip_output_files']) == 1

    def test_filter_data_files_no_filter_needed(self):
        """Test filter_data_files with status that doesn't need filtering."""
        var_dict = {
            'mass_status': 'FIRST_PUBLICATION',
            'mip_output_files': ['/path/to/file1.nc', '/path/to/file2.nc']
        }

        result = filter_data_files(var_dict)

        # Should not filter
        assert len(result['mip_output_files']) == 2


class TestArchiveFiles:
    """Tests for archive_files function."""

    def test_archive_files_simulation_mode(self, mock_mass_commands, caplog):
        """Test archive_files in simulation mode."""
        variables = [{
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'mass_status': 'FIRST_PUBLICATION',
            'mass_path': 'moose:/crum/test/Amon/tas',
            'mass_status_suffix': 'embargoed/v20231101',
            'mip_output_files': ['/path/to/file1.nc']
        }]

        with caplog.at_level('INFO'):
            archive_files(variables, simulation=True)

        assert 'Archiving simulation complete' in caplog.text
        assert 'Dataset archiving simulated for 1 variables' in caplog.text

    def test_archive_files_success(self, mock_mass_commands):
        """Test successful archive_files."""
        variables = [{
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'mass_status': 'FIRST_PUBLICATION',
            'mass_path': 'moose:/crum/test/Amon/tas',
            'mass_status_suffix': 'embargoed/v20231101',
            'mip_output_files': ['/path/to/file1.nc']
        }]

        archive_files(variables, simulation=False)

        # Check that mass_mkdir and mass_put were called
        mock_mass_commands['mkdir'].assert_called()
        mock_mass_commands['put'].assert_called()

    def test_archive_files_empty_file_list(self, mock_mass_commands, caplog):
        """Test archive_files with empty file list."""
        variables = [{
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'mass_status': 'FIRST_PUBLICATION',
            'mass_path': 'moose:/crum/test/Amon/tas',
            'mass_status_suffix': 'embargoed/v20231101',
            'mip_output_files': []
        }]

        with caplog.at_level('INFO'):
            archive_files(variables, simulation=False)

        assert 'All files already found in MASS' in caplog.text


class TestCleanupArchiveDir:
    """Tests for cleanup_archive_dir function."""

    def test_cleanup_archive_dir_simulation(self, mock_mass_commands, caplog):
        """Test cleanup_archive_dir in simulation mode."""
        variables = [{
            'mass_path': 'moose:/crum/test/Amon/tas',
            'mass_status_suffix': 'embargoed/v20231101'
        }]

        mock_mass_commands['rm_empty'].return_value = ['dir1', 'dir2']

        with caplog.at_level('INFO'):
            cleanup_archive_dir('moose:/crum/test', variables, simulation=True)

        assert 'Clean up simulation complete' in caplog.text
        assert 'dir1, dir2' in caplog.text

    def test_cleanup_archive_dir_success(self, mock_mass_commands):
        """Test successful cleanup_archive_dir."""
        variables = [{
            'mass_path': 'moose:/crum/test/Amon/tas',
            'mass_status_suffix': 'embargoed/v20231101'
        }]

        mock_mass_commands['rm_empty'].return_value = []

        cleanup_archive_dir('moose:/crum/test', variables, simulation=False)

        mock_mass_commands['rm_empty'].assert_called_once()


class TestGetMassPath:
    """Tests for get_mass_path function."""

    def test_get_mass_path(self):
        """Test get_mass_path."""
        var_dict = {
            'mass_path': 'moose:/crum/test/Amon/tas',
            'mass_status_suffix': 'embargoed/v20231101'
        }

        result = get_mass_path(var_dict)

        assert result == 'moose:/crum/test/Amon/tas/embargoed/v20231101'


class TestRunArchivingCommands:
    """Tests for run_archiving_commands function."""

    def test_run_archiving_commands_first_publication(self, mock_mass_commands):
        """Test run_archiving_commands for first publication."""
        var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'mass_status': 'FIRST_PUBLICATION',
            'mass_path': 'moose:/crum/test/Amon/tas',
            'mass_status_suffix': 'embargoed/v20231101',
            'mip_output_files': ['/path/to/file1.nc']
        }

        run_archiving_commands(var_dict, simulation=False)

        mock_mass_commands['mkdir'].assert_called()
        mock_mass_commands['put'].assert_called()

    def test_run_archiving_commands_appending(self, mock_mass_commands):
        """Test run_archiving_commands for appending data."""
        var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'mass_status': 'APPENDING',
            'mass_path': 'moose:/crum/test/Amon/tas',
            'mass_status_suffix': 'embargoed/v20231101',
            'new_datestamp': 'v20231101',
            'mip_output_files': ['/path/to/file1.nc'],
            'stored_data': {
                'AVAILABLE': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            }
        }

        run_archiving_commands(var_dict, simulation=False)

        # Should call move files
        mock_mass_commands['move'].assert_called()


class TestMoveFilesForPrependingAndAppending:
    """Tests for move_files_for_prepending_and_appending_cmd function."""

    def test_move_files_success(self, mock_mass_commands, temp_dir):
        """Test move_files_for_prepending_and_appending_cmd."""
        var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'mass_path': 'moose:/crum/test/Amon/tas',
            'new_datestamp': 'v20231101',
            'stored_data': {
                'AVAILABLE': {
                    'v20231001': [
                        'moose:/crum/test/Amon/tas/available/v20231001/file1.nc'
                    ]
                }
            }
        }

        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)

        # Should call mass_move, mass_rmdir, and mass_put
        mock_mass_commands['move'].assert_called()
        mock_mass_commands['rmdir'].assert_called()
        mock_mass_commands['put'].assert_called()

    def test_move_files_simulation(self, mock_mass_commands, caplog):
        """Test move_files_for_prepending_and_appending_cmd in simulation mode."""
        var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'mass_path': 'moose:/crum/test/Amon/tas',
            'new_datestamp': 'v20231101',
            'stored_data': {
                'AVAILABLE': {
                    'v20231001': [
                        'moose:/crum/test/Amon/tas/available/v20231001/file1.nc'
                    ]
                }
            }
        }

        with caplog.at_level('INFO'):
            move_files_for_prepending_and_appending_cmd(var_dict, simulation=True)

        assert 'Moving files to new datestamp' in caplog.text

    def test_move_files_no_available_data(self, mock_mass_commands):
        """Test move_files_for_prepending_and_appending_cmd with no available data."""
        var_dict = {
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'mass_path': 'moose:/crum/test/Amon/tas',
            'new_datestamp': 'v20231101',
            'stored_data': {
                'AVAILABLE': {}
            }
        }

        # Should handle gracefully
        move_files_for_prepending_and_appending_cmd(var_dict, simulation=False)
