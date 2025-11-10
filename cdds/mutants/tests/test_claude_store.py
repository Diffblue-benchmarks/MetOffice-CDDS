# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.archive.store module.
"""
import datetime
import os
import tempfile
import pytest
from unittest.mock import Mock, patch, MagicMock, call, mock_open

from cdds.archive.store import (
    store_mip_output_data,
    get_variables_to_process,
    get_approved_variables,
    get_active_variables,
    read_approved_vars_from_file,
    _check_variable_match,
    retrieve_file_paths,
)
from cdds.archive.constants import DATA_PUBLICATION_STATUS_DICT
from cdds.archive.exception import NoDataToArchiveError
from cdds.common.constants import (
    APPROVED_VARS_PREFIX,
    APPROVED_VARS_FILENAME_REGEX,
    APPROVED_VARS_FILENAME_STREAM_REGEX,
    APPROVED_VARS_VARIABLE_REGEX,
    DATESTAMP_TEMPLATE,
    DATESTAMP_PARSER_STR,
)


class TestStoreMipOutputData:
    """Tests for store_mip_output_data function."""

    def test_store_mip_output_data_with_data_version(self):
        """Test storing MIP output data with a provided data version."""
        mock_request = Mock()
        mock_request.data.data_version = 'v20200101'
        mock_request.data.model_workflow_id = 'test_workflow_123'
        mock_request.common.package = 'test_package'
        mock_request.common.simulation = 'test_sim'
        mock_request.data.output_mass_root = '/mass/root'
        mock_request.data.output_mass_suffix = 'suffix'

        stream = 'ap8'
        approved_vars_file = '/path/to/approved.txt'

        mock_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/tas',
                'mip_output_files': ['/output/Amon/tas/file1.nc'],
            }
        ]

        with patch('cdds.archive.store.get_variables_to_process', return_value=mock_variables) as mock_get_vars, \
             patch('cdds.archive.store.retrieve_file_paths', return_value=mock_variables) as mock_retrieve, \
             patch('cdds.archive.store.construct_mass_paths', return_value=mock_variables) as mock_construct, \
             patch('cdds.archive.store.construct_archive_dir_mass_path', return_value='/archive/dir') as mock_archive_dir, \
             patch('cdds.archive.store.cleanup_archive_dir') as mock_cleanup, \
             patch('cdds.archive.store.check_stored_status', return_value=(mock_variables, [])) as mock_check, \
             patch('cdds.archive.store.archive_files') as mock_archive:

            result = store_mip_output_data(mock_request, stream, approved_vars_file)

            assert result == 0
            mock_get_vars.assert_called_once_with(mock_request, approved_vars_file, stream)
            mock_retrieve.assert_called_once_with(mock_variables, mock_request)
            mock_construct.assert_called_once()
            mock_archive.assert_called_once_with(mock_variables, 'test_sim')

    def test_store_mip_output_data_without_data_version(self):
        """Test storing MIP output data without a provided data version."""
        mock_request = Mock()
        mock_request.data.data_version = None
        mock_request.data.model_workflow_id = 'test_workflow_456'
        mock_request.common.package = 'test_package'
        mock_request.common.simulation = 'test_sim'
        mock_request.data.output_mass_root = '/mass/root'
        mock_request.data.output_mass_suffix = 'suffix'

        stream = None
        approved_vars_file = '/path/to/approved.txt'

        mock_variables = [
            {
                'variable_id': 'pr',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/pr',
                'mip_output_files': ['/output/Amon/pr/file1.nc'],
            }
        ]

        with patch('cdds.archive.store.get_variables_to_process', return_value=mock_variables), \
             patch('cdds.archive.store.retrieve_file_paths', return_value=mock_variables), \
             patch('cdds.archive.store.construct_mass_paths', return_value=mock_variables), \
             patch('cdds.archive.store.construct_archive_dir_mass_path', return_value='/archive/dir'), \
             patch('cdds.archive.store.cleanup_archive_dir'), \
             patch('cdds.archive.store.check_stored_status', return_value=(mock_variables, [])), \
             patch('cdds.archive.store.archive_files'), \
             patch('cdds.archive.store.datetime') as mock_datetime:

            # Mock datetime.now() to return a specific date
            mock_now = datetime.datetime(2020, 6, 15, 10, 30, 0)
            mock_datetime.datetime.now.return_value = mock_now
            mock_datetime.datetime.strptime = datetime.datetime.strptime

            result = store_mip_output_data(mock_request, stream, approved_vars_file)

            assert result == 0

    def test_store_mip_output_data_invalid_data_version(self):
        """Test with invalid data version format."""
        mock_request = Mock()
        mock_request.data.data_version = 'invalid_version'
        mock_request.data.model_workflow_id = 'test_workflow_789'
        mock_request.common.package = 'test_package'

        stream = 'ap8'
        approved_vars_file = '/path/to/approved.txt'

        with pytest.raises(RuntimeError, match='Invalid data version timestamp supplied'):
            store_mip_output_data(mock_request, stream, approved_vars_file)

    def test_store_mip_output_data_with_critical_issues(self):
        """Test when check_stored_status finds critical issues."""
        mock_request = Mock()
        mock_request.data.data_version = 'v20200101'
        mock_request.data.model_workflow_id = 'test_workflow_999'
        mock_request.common.package = 'test_package'
        mock_request.common.simulation = 'test_sim'
        mock_request.data.output_mass_root = '/mass/root'
        mock_request.data.output_mass_suffix = 'suffix'

        stream = 'ap8'
        approved_vars_file = '/path/to/approved.txt'

        mock_variables = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon'},
            {'variable_id': 'pr', 'mip_table_id': 'Amon'},
        ]
        invalid_variables = [
            {'variable_id': 'ua', 'mip_table_id': 'Amon'},
            {'variable_id': 'va', 'mip_table_id': 'Amon'},
        ]

        with patch('cdds.archive.store.get_variables_to_process', return_value=mock_variables), \
             patch('cdds.archive.store.retrieve_file_paths', return_value=mock_variables), \
             patch('cdds.archive.store.construct_mass_paths', return_value=mock_variables), \
             patch('cdds.archive.store.construct_archive_dir_mass_path', return_value='/archive/dir'), \
             patch('cdds.archive.store.cleanup_archive_dir'), \
             patch('cdds.archive.store.check_stored_status', return_value=(mock_variables, invalid_variables)), \
             patch('cdds.archive.store.archive_files'):

            result = store_mip_output_data(mock_request, stream, approved_vars_file)

            assert result == 2


class TestGetVariablesToProcess:
    """Tests for get_variables_to_process function."""

    def test_get_variables_to_process_basic(self):
        """Test basic variable processing."""
        mock_request = Mock()
        approved_vars_file = '/path/to/approved.txt'
        selected_stream = None

        active_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap8'},
            {'variable_id': 'pr', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap8'},
        ]

        approved_vars = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/tas',
                'out_var_name': 'tas',
            },
            {
                'variable_id': 'pr',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/pr',
                'out_var_name': 'pr',
            },
        ]

        with patch('cdds.archive.store.requested_variables_file', return_value='/path/to/requested_vars.json'), \
             patch('cdds.archive.store.get_active_variables', return_value=active_vars), \
             patch('cdds.archive.store.get_approved_variables', return_value=approved_vars):

            result = get_variables_to_process(mock_request, approved_vars_file, selected_stream)

            assert len(result) == 2
            assert result[0]['variable_id'] == 'tas'
            assert result[0]['stream_id'] == 'ap8'
            assert result[0]['output_dir'] == '/output/Amon/tas'
            assert result[1]['variable_id'] == 'pr'

    def test_get_variables_to_process_with_stream_selection(self):
        """Test filtering variables by stream."""
        mock_request = Mock()
        approved_vars_file = '/path/to/approved.txt'
        selected_stream = 'ap8'

        active_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap8'},
            {'variable_id': 'pr', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap9'},
        ]

        approved_vars = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/tas',
                'out_var_name': 'tas',
            },
            {
                'variable_id': 'pr',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/pr',
                'out_var_name': 'pr',
            },
        ]

        with patch('cdds.archive.store.requested_variables_file', return_value='/path/to/requested_vars.json'), \
             patch('cdds.archive.store.get_active_variables', return_value=active_vars), \
             patch('cdds.archive.store.get_approved_variables', return_value=approved_vars):

            result = get_variables_to_process(mock_request, approved_vars_file, selected_stream)

            assert len(result) == 1
            assert result[0]['variable_id'] == 'tas'
            assert result[0]['stream_id'] == 'ap8'

    def test_get_variables_to_process_with_substream(self):
        """Test processing variables with substream notation."""
        mock_request = Mock()
        approved_vars_file = '/path/to/approved.txt'
        selected_stream = None

        active_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap8/sub1'},
        ]

        approved_vars = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/tas',
                'out_var_name': 'tas',
            },
        ]

        with patch('cdds.archive.store.requested_variables_file', return_value='/path/to/requested_vars.json'), \
             patch('cdds.archive.store.get_active_variables', return_value=active_vars), \
             patch('cdds.archive.store.get_approved_variables', return_value=approved_vars):

            result = get_variables_to_process(mock_request, approved_vars_file, selected_stream)

            assert len(result) == 1
            assert result[0]['stream_id'] == 'ap8'
            assert result[0]['stream'] == 'ap8/sub1'

    def test_get_variables_to_process_no_matching_variables(self):
        """Test when no variables match between active and approved lists."""
        mock_request = Mock()
        approved_vars_file = '/path/to/approved.txt'
        selected_stream = None

        active_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon', 'stream': 'ap8'},
        ]

        approved_vars = [
            {
                'variable_id': 'pr',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/pr',
                'out_var_name': 'pr',
            },
        ]

        with patch('cdds.archive.store.requested_variables_file', return_value='/path/to/requested_vars.json'), \
             patch('cdds.archive.store.get_active_variables', return_value=active_vars), \
             patch('cdds.archive.store.get_approved_variables', return_value=approved_vars):

            result = get_variables_to_process(mock_request, approved_vars_file, selected_stream)

            assert len(result) == 0

    def test_get_variables_to_process_empty_lists(self):
        """Test with empty active and approved lists."""
        mock_request = Mock()
        approved_vars_file = '/path/to/approved.txt'
        selected_stream = None

        with patch('cdds.archive.store.requested_variables_file', return_value='/path/to/requested_vars.json'), \
             patch('cdds.archive.store.get_active_variables', return_value=[]), \
             patch('cdds.archive.store.get_approved_variables', return_value=[]):

            result = get_variables_to_process(mock_request, approved_vars_file, selected_stream)

            assert len(result) == 0


class TestGetApprovedVariables:
    """Tests for get_approved_variables function."""

    def test_get_approved_variables_with_supplied_path(self):
        """Test getting approved variables from supplied path."""
        mock_request = Mock()
        approved_vars_path = '/supplied/path/approved.txt'
        selected_stream = None

        approved_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon'},
        ]

        with patch('cdds.archive.store.read_approved_vars_from_file', return_value=approved_vars) as mock_read:
            result = get_approved_variables(mock_request, approved_vars_path, selected_stream)

            assert result == approved_vars
            mock_read.assert_called_once_with(approved_vars_path)

    def test_get_approved_variables_from_proc_directory(self):
        """Test getting approved variables from proc directory."""
        mock_request = Mock()
        approved_vars_path = None
        selected_stream = None

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc/dir'

        approved_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon'},
        ]

        with patch('cdds.archive.store.PluginStore.instance') as mock_plugin_store, \
             patch('cdds.archive.store.get_most_recent_file', return_value='/proc/dir/qualitycheck/approved_variables_2020-01-01T120000.txt') as mock_get_recent, \
             patch('cdds.archive.store.read_approved_vars_from_file', return_value=approved_vars) as mock_read:

            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_approved_variables(mock_request, approved_vars_path, selected_stream)

            assert result == approved_vars
            mock_plugin.proc_directory.assert_called_once_with(mock_request)
            mock_get_recent.assert_called_once()

    def test_get_approved_variables_with_stream_from_proc_directory(self):
        """Test getting approved variables for specific stream from proc directory."""
        mock_request = Mock()
        approved_vars_path = None
        selected_stream = 'ap8'

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc/dir'

        approved_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon'},
        ]

        with patch('cdds.archive.store.PluginStore.instance') as mock_plugin_store, \
             patch('cdds.archive.store.get_most_recent_file', return_value='/proc/dir/qualitycheck/approved_variables_ap8_2020-01-01T120000.txt') as mock_get_recent, \
             patch('cdds.archive.store.read_approved_vars_from_file', return_value=approved_vars) as mock_read:

            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = get_approved_variables(mock_request, approved_vars_path, selected_stream)

            assert result == approved_vars
            # Verify the prefix used includes stream
            args = mock_get_recent.call_args[0]
            assert args[1] == APPROVED_VARS_PREFIX + '_' + selected_stream

    def test_get_approved_variables_no_file_found(self):
        """Test when no approved variables file is found in proc directory."""
        mock_request = Mock()
        approved_vars_path = None
        selected_stream = None

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc/dir'

        with patch('cdds.archive.store.PluginStore.instance') as mock_plugin_store, \
             patch('cdds.archive.store.get_most_recent_file', return_value=None):

            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            with pytest.raises(RuntimeError, match='No approved variables file found'):
                get_approved_variables(mock_request, approved_vars_path, selected_stream)


class TestGetActiveVariables:
    """Tests for get_active_variables function."""

    def test_get_active_variables_basic(self):
        """Test getting active variables from requested variables list."""
        request_vars_path = '/path/to/requested_vars.json'

        mock_requested_variables = Mock()
        mock_requested_variables.active_variables = [
            {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap8'},
            {'miptable': 'Amon', 'label': 'pr', 'frequency': 'mon', 'stream': 'ap8'},
        ]

        with patch('cdds.archive.store.RequestedVariablesList', return_value=mock_requested_variables):
            result = get_active_variables(request_vars_path)

            assert len(result) == 2
            assert result[0] == {
                'mip_table_id': 'Amon',
                'variable_id': 'tas',
                'frequency': 'mon',
                'stream': 'ap8'
            }
            assert result[1] == {
                'mip_table_id': 'Amon',
                'variable_id': 'pr',
                'frequency': 'mon',
                'stream': 'ap8'
            }

    def test_get_active_variables_empty_list(self):
        """Test with no active variables."""
        request_vars_path = '/path/to/requested_vars.json'

        mock_requested_variables = Mock()
        mock_requested_variables.active_variables = []

        with patch('cdds.archive.store.RequestedVariablesList', return_value=mock_requested_variables):
            result = get_active_variables(request_vars_path)

            assert len(result) == 0


class TestReadApprovedVarsFromFile:
    """Tests for read_approved_vars_from_file function."""

    def test_read_approved_vars_from_file_basic(self):
        """Test reading approved variables from file."""
        file_content = "Amon/tas;/output/path/Amon/tas/\nAmon/pr;/output/path/Amon/pr/\n"

        with patch('builtins.open', mock_open(read_data=file_content)):
            result = read_approved_vars_from_file('/path/to/approved.txt')

            assert len(result) == 2
            assert result[0]['mip_table_id'] == 'Amon'
            assert result[0]['variable_id'] == 'tas'
            assert result[0]['output_dir'] == '/output/path/Amon/tas/'
            assert result[0]['out_var_name'] == 'tas'
            assert result[1]['mip_table_id'] == 'Amon'
            assert result[1]['variable_id'] == 'pr'

    def test_read_approved_vars_from_file_complex_paths(self):
        """Test with complex output directory paths."""
        file_content = "Amon/tas;/complex/output-path/with_underscore/Amon/tas/\n"

        with patch('builtins.open', mock_open(read_data=file_content)):
            result = read_approved_vars_from_file('/path/to/approved.txt')

            assert len(result) == 1
            assert result[0]['variable_id'] == 'tas'
            assert result[0]['out_var_name'] == 'tas'
            assert result[0]['output_dir'] == '/complex/output-path/with_underscore/Amon/tas/'

    def test_read_approved_vars_from_file_invalid_format(self):
        """Test with invalid line format."""
        file_content = "InvalidLine\n"

        with patch('builtins.open', mock_open(read_data=file_content)):
            with pytest.raises(ValueError, match='does not match expected pattern'):
                read_approved_vars_from_file('/path/to/approved.txt')

    def test_read_approved_vars_from_file_empty(self):
        """Test with empty file."""
        file_content = ""

        with patch('builtins.open', mock_open(read_data=file_content)):
            result = read_approved_vars_from_file('/path/to/approved.txt')

            assert len(result) == 0


class TestCheckVariableMatch:
    """Tests for _check_variable_match function."""

    def test_check_variable_match_valid(self):
        """Test with valid match."""
        mock_match = Mock()
        mock_match.group.return_value = 'value'
        variable_str = "Amon/tas;/path/to/output"
        pattern = Mock()

        # Should not raise any exception
        _check_variable_match(mock_match, variable_str, pattern)

    def test_check_variable_match_none(self):
        """Test with None match."""
        mock_match = None
        variable_str = "InvalidLine"
        pattern = Mock()
        pattern.__str__ = Mock(return_value='expected_pattern')

        with pytest.raises(ValueError, match='does not match expected pattern'):
            _check_variable_match(mock_match, variable_str, pattern)


class TestRetrieveFilePaths:
    """Tests for retrieve_file_paths function."""

    def test_retrieve_file_paths_valid_files(self):
        """Test retrieving file paths for valid variables."""
        mock_request = Mock()

        mip_approved_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/tas',
                'frequency': 'mon',
            },
        ]

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01', '2000-12')
        mock_plugin.model_file_info.return_value = mock_model_file_info

        with patch('cdds.archive.store.PluginStore.instance') as mock_plugin_store, \
             patch('cdds.archive.store.os.path.isdir', return_value=True), \
             patch('cdds.archive.store.os.listdir', return_value=['tas_Amon_model_2000.nc']), \
             patch('cdds.archive.store.os.path.join', side_effect=lambda *args: '/'.join(args)):

            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = retrieve_file_paths(mip_approved_variables, mock_request)

            assert len(result) == 1
            assert result[0]['variable_id'] == 'tas'
            assert 'mip_output_files' in result[0]
            assert 'date_range' in result[0]
            assert result[0]['date_range'] == ('2000-01', '2000-12')

    def test_retrieve_file_paths_directory_not_found(self):
        """Test when output directory does not exist."""
        mock_request = Mock()

        mip_approved_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/nonexistent/path',
                'frequency': 'mon',
            },
        ]

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_plugin.model_file_info.return_value = mock_model_file_info

        with patch('cdds.archive.store.PluginStore.instance') as mock_plugin_store, \
             patch('cdds.archive.store.os.path.isdir', return_value=False):

            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            with pytest.raises(NoDataToArchiveError, match='No data found to archive'):
                retrieve_file_paths(mip_approved_variables, mock_request)

    def test_retrieve_file_paths_empty_directory(self):
        """Test when output directory is empty."""
        mock_request = Mock()

        mip_approved_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/tas',
                'frequency': 'mon',
            },
        ]

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_plugin.model_file_info.return_value = mock_model_file_info

        with patch('cdds.archive.store.PluginStore.instance') as mock_plugin_store, \
             patch('cdds.archive.store.os.path.isdir', return_value=True), \
             patch('cdds.archive.store.os.listdir', return_value=[]):

            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            with pytest.raises(NoDataToArchiveError, match='No data found to archive'):
                retrieve_file_paths(mip_approved_variables, mock_request)

    def test_retrieve_file_paths_no_relevant_files(self):
        """Test when directory has files but none are relevant for archiving."""
        mock_request = Mock()

        mip_approved_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/tas',
                'frequency': 'mon',
            },
        ]

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.is_relevant_for_archiving.return_value = False
        mock_model_file_info.get_date_range.return_value = ('2000-01', '2000-12')
        mock_plugin.model_file_info.return_value = mock_model_file_info

        with patch('cdds.archive.store.PluginStore.instance') as mock_plugin_store, \
             patch('cdds.archive.store.os.path.isdir', return_value=True), \
             patch('cdds.archive.store.os.listdir', return_value=['irrelevant_file.txt']):

            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            with pytest.raises(NoDataToArchiveError, match='No data found to archive'):
                retrieve_file_paths(mip_approved_variables, mock_request)

    def test_retrieve_file_paths_multiple_variables_mixed_results(self):
        """Test with multiple variables where some have valid files and others don't."""
        mock_request = Mock()

        mip_approved_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/tas',
                'frequency': 'mon',
            },
            {
                'variable_id': 'pr',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/pr',
                'frequency': 'mon',
            },
        ]

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01', '2000-12')
        mock_plugin.model_file_info.return_value = mock_model_file_info

        def mock_isdir(path):
            return path == '/output/Amon/tas'

        def mock_listdir(path):
            if path == '/output/Amon/tas':
                return ['tas_Amon_model_2000.nc']
            return []

        with patch('cdds.archive.store.PluginStore.instance') as mock_plugin_store, \
             patch('cdds.archive.store.os.path.isdir', side_effect=mock_isdir), \
             patch('cdds.archive.store.os.listdir', side_effect=mock_listdir), \
             patch('cdds.archive.store.os.path.join', side_effect=lambda *args: '/'.join(args)):

            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = retrieve_file_paths(mip_approved_variables, mock_request)

            # Only tas should be in the result
            assert len(result) == 1
            assert result[0]['variable_id'] == 'tas'

    def test_retrieve_file_paths_multiple_files_per_variable(self):
        """Test retrieving multiple files for a single variable."""
        mock_request = Mock()

        mip_approved_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/Amon/tas',
                'frequency': 'mon',
            },
        ]

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('2000-01', '2005-12')
        mock_plugin.model_file_info.return_value = mock_model_file_info

        files = [
            'tas_Amon_model_2000-2001.nc',
            'tas_Amon_model_2002-2003.nc',
            'tas_Amon_model_2004-2005.nc',
        ]

        with patch('cdds.archive.store.PluginStore.instance') as mock_plugin_store, \
             patch('cdds.archive.store.os.path.isdir', return_value=True), \
             patch('cdds.archive.store.os.listdir', return_value=files), \
             patch('cdds.archive.store.os.path.join', side_effect=lambda *args: '/'.join(args)):

            mock_plugin_store.return_value.get_plugin.return_value = mock_plugin

            result = retrieve_file_paths(mip_approved_variables, mock_request)

            assert len(result) == 1
            assert len(result[0]['mip_output_files']) == 3


class TestIntegration:
    """Integration tests combining multiple functions."""

    def test_full_workflow_store_to_archive(self):
        """Test a complete workflow from store_mip_output_data to archive."""
        mock_request = Mock()
        mock_request.data.data_version = 'v20200101'
        mock_request.data.model_workflow_id = 'workflow_integration'
        mock_request.common.package = 'test_package'
        mock_request.common.simulation = 'test_sim'
        mock_request.data.output_mass_root = '/mass/root'
        mock_request.data.output_mass_suffix = 'suffix'

        stream = 'ap8'

        # Create a temporary file for approved variables
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('Amon/tas;/output/Amon/tas/\n')
            f.write('Amon/pr;/output/Amon/pr/\n')
            approved_vars_file = f.name

        try:
            # Mock the requested variables list
            mock_requested_variables = Mock()
            mock_requested_variables.active_variables = [
                {'miptable': 'Amon', 'label': 'tas', 'frequency': 'mon', 'stream': 'ap8'},
                {'miptable': 'Amon', 'label': 'pr', 'frequency': 'mon', 'stream': 'ap8'},
            ]

            # Mock plugin
            mock_plugin = Mock()
            mock_model_file_info = Mock()
            mock_model_file_info.is_relevant_for_archiving.return_value = True
            mock_model_file_info.get_date_range.return_value = ('2000-01', '2000-12')
            mock_plugin.model_file_info.return_value = mock_model_file_info

            with patch('cdds.archive.store.RequestedVariablesList', return_value=mock_requested_variables), \
                 patch('cdds.archive.store.PluginStore.instance') as mock_plugin_store, \
                 patch('cdds.archive.store.os.path.isdir', return_value=True), \
                 patch('cdds.archive.store.os.listdir', return_value=['tas_Amon_2000.nc', 'pr_Amon_2000.nc']), \
                 patch('cdds.archive.store.os.path.join', side_effect=lambda *args: '/'.join(args)), \
                 patch('cdds.archive.store.construct_mass_paths') as mock_construct, \
                 patch('cdds.archive.store.construct_archive_dir_mass_path', return_value='/archive/dir'), \
                 patch('cdds.archive.store.cleanup_archive_dir'), \
                 patch('cdds.archive.store.check_stored_status') as mock_check_status, \
                 patch('cdds.archive.store.archive_files'), \
                 patch('cdds.archive.store.requested_variables_file', return_value='/path/to/requested_vars.json'):

                mock_plugin_store.return_value.get_plugin.return_value = mock_plugin
                mock_construct.side_effect = lambda vars, *args: vars
                mock_check_status.return_value = (
                    [{'variable_id': 'tas'}, {'variable_id': 'pr'}],
                    []
                )

                result = store_mip_output_data(mock_request, stream, approved_vars_file)

                assert result == 0

        finally:
            # Clean up temporary file
            if os.path.exists(approved_vars_file):
                os.unlink(approved_vars_file)
