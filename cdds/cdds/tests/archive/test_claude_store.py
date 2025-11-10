# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.archive.store module.
"""
import os
import pytest
import tempfile
from unittest.mock import Mock, patch, MagicMock, mock_open, call
from datetime import datetime

from cdds.archive.store import (
    store_mip_output_data,
    get_variables_to_process,
    get_approved_variables,
    get_active_variables,
    read_approved_vars_from_file,
    retrieve_file_paths,
    _check_variable_match
)
from cdds.archive.exception import NoDataToArchiveError


class TestStoreMainFunction:
    """Tests for store_mip_output_data main function."""

    def test_store_mip_output_data_success(
        self, mock_request, temp_dir, mock_plugin_store, mock_mass_commands
    ):
        """Test successful store_mip_output_data execution."""
        # Create approved variables file
        approved_file = os.path.join(temp_dir, 'approved_vars.txt')
        with open(approved_file, 'w') as f:
            f.write('Amon/tas=/path/to/output/Amon/tas\n')

        # Create output directory with files
        output_dir = os.path.join(temp_dir, 'output', 'Amon', 'tas')
        os.makedirs(output_dir)
        test_file = os.path.join(output_dir, 'tas_Amon_model_hist_r1i1p1f1_185001-185012.nc')
        with open(test_file, 'w') as f:
            f.write('dummy')

        # Create requested variables file
        req_vars_file = os.path.join(temp_dir, 'requested_variables.csv')
        with open(req_vars_file, 'w') as f:
            f.write('label,miptable,frequency,stream,active\n')
            f.write('tas,Amon,mon,stream1,True\n')

        with patch('cdds.archive.store.requested_variables_file', return_value=req_vars_file), \
             patch('cdds.archive.store.RequestedVariablesList') as mock_req_vars, \
             patch('cdds.archive.store.archive_files'), \
             patch('cdds.archive.store.check_stored_status', return_value=([], [])), \
             patch('cdds.archive.store.cleanup_archive_dir'), \
             patch('cdds.common.grids.retrieve_grid_info', return_value=('', '', 'gn', '')):

            # Mock RequestedVariablesList
            mock_req_vars_instance = Mock()
            mock_req_vars_instance.active_variables = [{
                'label': 'tas',
                'miptable': 'Amon',
                'frequency': 'mon',
                'stream': 'stream1'
            }]
            mock_req_vars.return_value = mock_req_vars_instance

            # Update approved file with actual path
            with open(approved_file, 'w') as f:
                f.write(f'Amon/tas={output_dir}\n')

            result = store_mip_output_data(mock_request, None, approved_file)

            assert result == 0

    def test_store_mip_output_data_invalid_data_version(self, mock_request):
        """Test store_mip_output_data with invalid data version."""
        mock_request.data.data_version = 'invalid_date'

        with pytest.raises(RuntimeError, match='Invalid data version timestamp'):
            store_mip_output_data(mock_request, None, '/fake/path')

    def test_store_mip_output_data_no_data_version(
        self, mock_request, temp_dir, mock_plugin_store, mock_mass_commands
    ):
        """Test store_mip_output_data without data version uses current time."""
        mock_request.data.data_version = None

        approved_file = os.path.join(temp_dir, 'approved_vars.txt')
        with open(approved_file, 'w') as f:
            f.write('Amon/tas=/path/to/output/Amon/tas\n')

        output_dir = os.path.join(temp_dir, 'output', 'Amon', 'tas')
        os.makedirs(output_dir)
        test_file = os.path.join(output_dir, 'tas_Amon_model_hist_r1i1p1f1_185001-185012.nc')
        with open(test_file, 'w') as f:
            f.write('dummy')

        req_vars_file = os.path.join(temp_dir, 'requested_variables.csv')
        with open(req_vars_file, 'w') as f:
            f.write('label,miptable,frequency,stream,active\n')
            f.write('tas,Amon,mon,stream1,True\n')

        with patch('cdds.archive.store.requested_variables_file', return_value=req_vars_file), \
             patch('cdds.archive.store.RequestedVariablesList') as mock_req_vars, \
             patch('cdds.archive.store.archive_files'), \
             patch('cdds.archive.store.check_stored_status', return_value=([], [])), \
             patch('cdds.archive.store.cleanup_archive_dir'), \
             patch('cdds.common.grids.retrieve_grid_info', return_value=('', '', 'gn', '')), \
             patch('cdds.archive.store.datetime') as mock_datetime:

            mock_datetime.datetime.now.return_value = datetime(2023, 11, 1, 12, 0, 0)
            mock_datetime.datetime.strptime = datetime.strptime

            mock_req_vars_instance = Mock()
            mock_req_vars_instance.active_variables = [{
                'label': 'tas',
                'miptable': 'Amon',
                'frequency': 'mon',
                'stream': 'stream1'
            }]
            mock_req_vars.return_value = mock_req_vars_instance

            with open(approved_file, 'w') as f:
                f.write(f'Amon/tas={output_dir}\n')

            result = store_mip_output_data(mock_request, None, approved_file)

            assert result == 0

    def test_store_mip_output_data_with_critical_issues(
        self, mock_request, temp_dir, mock_plugin_store, mock_mass_commands
    ):
        """Test store_mip_output_data returns number of critical issues."""
        approved_file = os.path.join(temp_dir, 'approved_vars.txt')
        with open(approved_file, 'w') as f:
            f.write('Amon/tas=/path/to/output/Amon/tas\n')

        output_dir = os.path.join(temp_dir, 'output', 'Amon', 'tas')
        os.makedirs(output_dir)
        test_file = os.path.join(output_dir, 'tas_Amon_model_hist_r1i1p1f1_185001-185012.nc')
        with open(test_file, 'w') as f:
            f.write('dummy')

        req_vars_file = os.path.join(temp_dir, 'requested_variables.csv')
        with open(req_vars_file, 'w') as f:
            f.write('label,miptable,frequency,stream,active\n')
            f.write('tas,Amon,mon,stream1,True\n')

        # Simulate invalid variables
        invalid_vars = [{'mip_table_id': 'Amon', 'variable_id': 'tas'}]

        with patch('cdds.archive.store.requested_variables_file', return_value=req_vars_file), \
             patch('cdds.archive.store.RequestedVariablesList') as mock_req_vars, \
             patch('cdds.archive.store.archive_files'), \
             patch('cdds.archive.store.check_stored_status', return_value=([], invalid_vars)), \
             patch('cdds.archive.store.cleanup_archive_dir'), \
             patch('cdds.common.grids.retrieve_grid_info', return_value=('', '', 'gn', '')):

            mock_req_vars_instance = Mock()
            mock_req_vars_instance.active_variables = [{
                'label': 'tas',
                'miptable': 'Amon',
                'frequency': 'mon',
                'stream': 'stream1'
            }]
            mock_req_vars.return_value = mock_req_vars_instance

            with open(approved_file, 'w') as f:
                f.write(f'Amon/tas={output_dir}\n')

            result = store_mip_output_data(mock_request, None, approved_file)

            assert result == 1


class TestGetVariablesToProcess:
    """Tests for get_variables_to_process function."""

    def test_get_variables_basic(self, mock_request, temp_dir, mock_plugin_store):
        """Test basic get_variables_to_process functionality."""
        # Create approved variables file
        approved_file = os.path.join(temp_dir, 'approved_vars.txt')
        with open(approved_file, 'w') as f:
            f.write('Amon/tas=/path/to/output/Amon/tas\n')

        # Create requested variables file
        req_vars_file = os.path.join(temp_dir, 'requested_variables.csv')

        with patch('cdds.archive.store.RequestedVariablesList') as mock_req_vars:
            mock_req_vars_instance = Mock()
            mock_req_vars_instance.active_variables = [{
                'label': 'tas',
                'miptable': 'Amon',
                'frequency': 'mon',
                'stream': 'stream1'
            }]
            mock_req_vars.return_value = mock_req_vars_instance

            result = get_variables_to_process(mock_request, approved_file, None)

            assert len(result) == 1
            assert result[0]['variable_id'] == 'tas'
            assert result[0]['mip_table_id'] == 'Amon'
            assert result[0]['stream_id'] == 'stream1'

    def test_get_variables_with_stream_filter(self, mock_request, temp_dir, mock_plugin_store):
        """Test get_variables_to_process with stream filter."""
        approved_file = os.path.join(temp_dir, 'approved_vars.txt')
        with open(approved_file, 'w') as f:
            f.write('Amon/tas=/path/to/output/Amon/tas\n')
            f.write('Amon/pr=/path/to/output/Amon/pr\n')

        with patch('cdds.archive.store.RequestedVariablesList') as mock_req_vars:
            mock_req_vars_instance = Mock()
            mock_req_vars_instance.active_variables = [
                {'label': 'tas', 'miptable': 'Amon', 'frequency': 'mon', 'stream': 'stream1'},
                {'label': 'pr', 'miptable': 'Amon', 'frequency': 'mon', 'stream': 'stream2'}
            ]
            mock_req_vars.return_value = mock_req_vars_instance

            result = get_variables_to_process(mock_request, approved_file, 'stream1')

            assert len(result) == 1
            assert result[0]['variable_id'] == 'tas'
            assert result[0]['stream_id'] == 'stream1'

    def test_get_variables_stream_with_slash(self, mock_request, temp_dir, mock_plugin_store):
        """Test get_variables_to_process handles streams with slashes."""
        approved_file = os.path.join(temp_dir, 'approved_vars.txt')
        with open(approved_file, 'w') as f:
            f.write('Amon/tas=/path/to/output/Amon/tas\n')

        with patch('cdds.archive.store.RequestedVariablesList') as mock_req_vars:
            mock_req_vars_instance = Mock()
            mock_req_vars_instance.active_variables = [{
                'label': 'tas',
                'miptable': 'Amon',
                'frequency': 'mon',
                'stream': 'stream1/substream'
            }]
            mock_req_vars.return_value = mock_req_vars_instance

            result = get_variables_to_process(mock_request, approved_file, None)

            assert len(result) == 1
            assert result[0]['stream_id'] == 'stream1'

    def test_get_variables_no_matching_variables(self, mock_request, temp_dir, mock_plugin_store):
        """Test get_variables_to_process with no matching variables."""
        approved_file = os.path.join(temp_dir, 'approved_vars.txt')
        with open(approved_file, 'w') as f:
            f.write('Amon/tas=/path/to/output/Amon/tas\n')

        with patch('cdds.archive.store.RequestedVariablesList') as mock_req_vars:
            mock_req_vars_instance = Mock()
            mock_req_vars_instance.active_variables = [{
                'label': 'pr',  # Different variable
                'miptable': 'Amon',
                'frequency': 'mon',
                'stream': 'stream1'
            }]
            mock_req_vars.return_value = mock_req_vars_instance

            result = get_variables_to_process(mock_request, approved_file, None)

            assert len(result) == 0


class TestGetApprovedVariables:
    """Tests for get_approved_variables function."""

    def test_get_approved_variables_from_supplied_path(self, mock_request, temp_dir):
        """Test get_approved_variables with supplied path."""
        approved_file = os.path.join(temp_dir, 'approved_vars.txt')
        with open(approved_file, 'w') as f:
            f.write('Amon/tas=/path/to/output/Amon/tas\n')

        result = get_approved_variables(mock_request, approved_file, None)

        assert len(result) == 1
        assert result[0]['variable_id'] == 'tas'
        assert result[0]['mip_table_id'] == 'Amon'

    def test_get_approved_variables_from_proc_directory(
        self, mock_request, temp_dir, mock_plugin_store
    ):
        """Test get_approved_variables from proc directory."""
        proc_dir = os.path.join(temp_dir, 'proc', 'qualitycheck')
        os.makedirs(proc_dir)

        approved_file = os.path.join(proc_dir, 'cdds_approved_variables_20231101.txt')
        with open(approved_file, 'w') as f:
            f.write('Amon/tas=/path/to/output/Amon/tas\n')

        with patch('cdds.archive.store.get_most_recent_file', return_value=approved_file):
            result = get_approved_variables(mock_request, None, None)

            assert len(result) == 1
            assert result[0]['variable_id'] == 'tas'

    def test_get_approved_variables_no_file_found(
        self, mock_request, temp_dir, mock_plugin_store
    ):
        """Test get_approved_variables raises error when no file found."""
        with patch('cdds.archive.store.get_most_recent_file', return_value=None):
            with pytest.raises(RuntimeError, match='No approved variables file found'):
                get_approved_variables(mock_request, None, None)

    def test_get_approved_variables_with_stream_filter(
        self, mock_request, temp_dir, mock_plugin_store
    ):
        """Test get_approved_variables with stream filter."""
        proc_dir = os.path.join(temp_dir, 'proc', 'qualitycheck')
        os.makedirs(proc_dir)

        approved_file = os.path.join(proc_dir, 'cdds_approved_variables_stream1_20231101.txt')
        with open(approved_file, 'w') as f:
            f.write('Amon/tas=/path/to/output/Amon/tas\n')

        with patch('cdds.archive.store.get_most_recent_file', return_value=approved_file):
            result = get_approved_variables(mock_request, None, 'stream1')

            assert len(result) == 1


class TestReadApprovedVarsFromFile:
    """Tests for read_approved_vars_from_file function."""

    def test_read_approved_vars_basic(self, temp_dir):
        """Test basic read_approved_vars_from_file."""
        approved_file = os.path.join(temp_dir, 'approved_vars.txt')
        with open(approved_file, 'w') as f:
            f.write('Amon/tas=/path/to/output/Amon/tas\n')
            f.write('Amon/pr=/path/to/output/Amon/pr\n')

        result = read_approved_vars_from_file(approved_file)

        assert len(result) == 2
        assert result[0]['variable_id'] == 'tas'
        assert result[0]['mip_table_id'] == 'Amon'
        assert result[0]['output_dir'] == '/path/to/output/Amon/tas'
        assert result[0]['out_var_name'] == 'tas'

    def test_read_approved_vars_invalid_format(self, temp_dir):
        """Test read_approved_vars_from_file with invalid format."""
        approved_file = os.path.join(temp_dir, 'approved_vars.txt')
        with open(approved_file, 'w') as f:
            f.write('invalid line\n')

        with pytest.raises(ValueError, match='does not match expected pattern'):
            read_approved_vars_from_file(approved_file)

    def test_read_approved_vars_empty_file(self, temp_dir):
        """Test read_approved_vars_from_file with empty file."""
        approved_file = os.path.join(temp_dir, 'approved_vars.txt')
        with open(approved_file, 'w') as f:
            f.write('')

        result = read_approved_vars_from_file(approved_file)

        assert len(result) == 0


class TestCheckVariableMatch:
    """Tests for _check_variable_match function."""

    def test_check_variable_match_valid(self):
        """Test _check_variable_match with valid match."""
        import re
        pattern = re.compile(r'(?P<mip_table_id>\w+)/(?P<variable_id>\w+)')
        match = pattern.search('Amon/tas')

        # Should not raise
        _check_variable_match(match, 'Amon/tas', pattern)

    def test_check_variable_match_invalid(self):
        """Test _check_variable_match with invalid match."""
        import re
        pattern = re.compile(r'(?P<mip_table_id>\w+)/(?P<variable_id>\w+)')

        with pytest.raises(ValueError, match='does not match expected pattern'):
            _check_variable_match(None, 'invalid', pattern)


class TestGetActiveVariables:
    """Tests for get_active_variables function."""

    def test_get_active_variables(self, temp_dir):
        """Test get_active_variables function."""
        req_vars_file = os.path.join(temp_dir, 'requested_variables.csv')

        with patch('cdds.archive.store.RequestedVariablesList') as mock_req_vars:
            mock_req_vars_instance = Mock()
            mock_req_vars_instance.active_variables = [
                {'label': 'tas', 'miptable': 'Amon', 'frequency': 'mon', 'stream': 'stream1'},
                {'label': 'pr', 'miptable': 'Amon', 'frequency': 'mon', 'stream': 'stream1'}
            ]
            mock_req_vars.return_value = mock_req_vars_instance

            result = get_active_variables(req_vars_file)

            assert len(result) == 2
            assert result[0]['variable_id'] == 'tas'
            assert result[0]['mip_table_id'] == 'Amon'


class TestRetrieveFilePaths:
    """Tests for retrieve_file_paths function."""

    def test_retrieve_file_paths_success(self, mock_request, temp_dir, mock_plugin_store):
        """Test successful retrieve_file_paths."""
        output_dir = os.path.join(temp_dir, 'output', 'Amon', 'tas')
        os.makedirs(output_dir)

        # Create test files
        test_file1 = os.path.join(output_dir, 'tas_Amon_model_hist_r1i1p1f1_185001-185012.nc')
        test_file2 = os.path.join(output_dir, 'tas_Amon_model_hist_r1i1p1f1_185101-185112.nc')
        with open(test_file1, 'w') as f:
            f.write('dummy')
        with open(test_file2, 'w') as f:
            f.write('dummy')

        variables = [{
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'output_dir': output_dir
        }]

        result = retrieve_file_paths(variables, mock_request)

        assert len(result) == 1
        assert 'mip_output_files' in result[0]
        assert len(result[0]['mip_output_files']) == 2
        assert 'date_range' in result[0]

    def test_retrieve_file_paths_no_directory(self, mock_request, mock_plugin_store):
        """Test retrieve_file_paths with non-existent directory."""
        variables = [{
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'output_dir': '/non/existent/path'
        }]

        with pytest.raises(NoDataToArchiveError, match='No data found to archive'):
            retrieve_file_paths(variables, mock_request)

    def test_retrieve_file_paths_empty_directory(
        self, mock_request, temp_dir, mock_plugin_store
    ):
        """Test retrieve_file_paths with empty directory."""
        output_dir = os.path.join(temp_dir, 'output', 'Amon', 'tas')
        os.makedirs(output_dir)

        variables = [{
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'output_dir': output_dir
        }]

        with pytest.raises(NoDataToArchiveError, match='No data found to archive'):
            retrieve_file_paths(variables, mock_request)

    def test_retrieve_file_paths_no_valid_files(
        self, mock_request, temp_dir, mock_plugin_store
    ):
        """Test retrieve_file_paths with no valid files."""
        output_dir = os.path.join(temp_dir, 'output', 'Amon', 'tas')
        os.makedirs(output_dir)

        # Create a file but mock is_relevant_for_archiving to return False
        test_file = os.path.join(output_dir, 'tas_Amon_model_hist_r1i1p1f1_185001-185012.nc')
        with open(test_file, 'w') as f:
            f.write('dummy')

        variables = [{
            'mip_table_id': 'Amon',
            'variable_id': 'tas',
            'frequency': 'mon',
            'output_dir': output_dir
        }]

        # Mock is_relevant_for_archiving to return False
        mock_plugin_store.get_plugin().model_file_info().is_relevant_for_archiving.return_value = False

        with pytest.raises(NoDataToArchiveError, match='No data found to archive'):
            retrieve_file_paths(variables, mock_request)
