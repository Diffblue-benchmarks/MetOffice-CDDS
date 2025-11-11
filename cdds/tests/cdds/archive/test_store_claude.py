# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.archive.store module.
"""
import datetime
import os
import re
import tempfile
import pytest
from unittest.mock import Mock, MagicMock, patch, call

from cdds.archive import store
from cdds.archive.constants import DATA_PUBLICATION_STATUS_DICT
from cdds.archive.exception import NoDataToArchiveError
from cdds.common.request.request import Request


class TestProcessApprovedVarStr:
    """Tests for process_approved_var_str function (defined inside read_approved_vars_from_file)."""

    def test_process_approved_var_str_valid_input(self):
        """Test that a valid approved variable string is parsed correctly."""
        pattern = re.compile(r'(?P<mip_table_id>[a-zA-Z0-9]+)/'
                           r'(?P<variable_id>[a-zA-Z0-9]+);'
                           r'(?P<outdir>[a-zA-Z0-9-/_.]+)')
        var_str = 'Amon/tas;/output/path/to/tas'

        match = pattern.search(var_str)
        assert match is not None

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data != ''][-1]

        variable_dict = {
            'mip_table_id': match.group('mip_table_id'),
            'variable_id': match.group('variable_id'),
            'output_dir': output_dir,
            'out_var_name': out_var_name,
        }

        assert variable_dict['mip_table_id'] == 'Amon'
        assert variable_dict['variable_id'] == 'tas'
        assert variable_dict['output_dir'] == '/output/path/to/tas'
        assert variable_dict['out_var_name'] == 'tas'


class TestCheckVariableMatch:
    """Tests for _check_variable_match function."""

    def test_check_variable_match_with_valid_match(self):
        """Test that no exception is raised when match is valid."""
        pattern = re.compile(r'(?P<var>\w+)')
        match = pattern.search('test')
        variable_str = 'test'

        # Should not raise an exception
        store._check_variable_match(match, variable_str, pattern)

    def test_check_variable_match_with_no_match(self):
        """Test that ValueError is raised when match is None."""
        pattern = re.compile(r'(?P<var>\w+)')
        match = None
        variable_str = 'test!!!invalid'

        with pytest.raises(ValueError) as exc_info:
            store._check_variable_match(match, variable_str, pattern)

        assert 'does not match expected pattern' in str(exc_info.value)
        assert variable_str in str(exc_info.value)


class TestReadApprovedVarsFromFile:
    """Tests for read_approved_vars_from_file function."""

    def test_read_approved_vars_from_file_single_variable(self, tmp_path):
        """Test reading a file with a single approved variable."""
        approved_vars_file = tmp_path / "approved_vars.txt"
        approved_vars_file.write_text("Amon/tas;/output/path/to/tas\n")

        result = store.read_approved_vars_from_file(str(approved_vars_file))

        assert len(result) == 1
        assert result[0]['mip_table_id'] == 'Amon'
        assert result[0]['variable_id'] == 'tas'
        assert result[0]['output_dir'] == '/output/path/to/tas'
        assert result[0]['out_var_name'] == 'tas'

    def test_read_approved_vars_from_file_multiple_variables(self, tmp_path):
        """Test reading a file with multiple approved variables."""
        approved_vars_file = tmp_path / "approved_vars.txt"
        approved_vars_file.write_text(
            "Amon/tas;/output/path/to/tas\n"
            "Omon/tos;/output/path/to/tos\n"
            "day/pr;/output/path/to/pr\n"
        )

        result = store.read_approved_vars_from_file(str(approved_vars_file))

        assert len(result) == 3
        assert result[0]['mip_table_id'] == 'Amon'
        assert result[0]['variable_id'] == 'tas'
        assert result[1]['mip_table_id'] == 'Omon'
        assert result[1]['variable_id'] == 'tos'
        assert result[2]['mip_table_id'] == 'day'
        assert result[2]['variable_id'] == 'pr'

    def test_read_approved_vars_from_file_invalid_format(self, tmp_path):
        """Test that ValueError is raised for invalid variable format."""
        approved_vars_file = tmp_path / "approved_vars.txt"
        approved_vars_file.write_text("invalid_format_line\n")

        with pytest.raises(ValueError) as exc_info:
            store.read_approved_vars_from_file(str(approved_vars_file))

        assert 'does not match expected pattern' in str(exc_info.value)

    def test_read_approved_vars_from_file_complex_path(self, tmp_path):
        """Test reading a file with complex output directory paths."""
        approved_vars_file = tmp_path / "approved_vars.txt"
        approved_vars_file.write_text(
            "Amon/tas;/long/complex/output_path-with-dashes/tas_v2\n"
        )

        result = store.read_approved_vars_from_file(str(approved_vars_file))

        assert len(result) == 1
        assert result[0]['out_var_name'] == 'tas_v2'
        assert result[0]['output_dir'] == '/long/complex/output_path-with-dashes/tas_v2'


class TestGetActiveVariables:
    """Tests for get_active_variables function."""

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_with_active_vars(self, mock_requested_vars_list):
        """Test getting active variables from requested variables list."""
        mock_instance = Mock()
        mock_instance.active_variables = [
            {
                'miptable': 'Amon',
                'label': 'tas',
                'frequency': 'mon',
                'stream': 'atmos'
            },
            {
                'miptable': 'Omon',
                'label': 'tos',
                'frequency': 'mon',
                'stream': 'ocean'
            }
        ]
        mock_requested_vars_list.return_value = mock_instance

        result = store.get_active_variables('/path/to/requested_vars.json')

        assert len(result) == 2
        assert result[0]['mip_table_id'] == 'Amon'
        assert result[0]['variable_id'] == 'tas'
        assert result[0]['frequency'] == 'mon'
        assert result[0]['stream'] == 'atmos'
        assert result[1]['mip_table_id'] == 'Omon'
        assert result[1]['variable_id'] == 'tos'

    @patch('cdds.archive.store.RequestedVariablesList')
    def test_get_active_variables_empty_list(self, mock_requested_vars_list):
        """Test getting active variables when there are none."""
        mock_instance = Mock()
        mock_instance.active_variables = []
        mock_requested_vars_list.return_value = mock_instance

        result = store.get_active_variables('/path/to/requested_vars.json')

        assert result == []


class TestGetApprovedVariables:
    """Tests for get_approved_variables function."""

    @patch('cdds.archive.store.read_approved_vars_from_file')
    def test_get_approved_variables_with_supplied_path(self, mock_read_approved):
        """Test getting approved variables with a supplied file path."""
        mock_read_approved.return_value = [
            {'mip_table_id': 'Amon', 'variable_id': 'tas'}
        ]

        request = Mock(spec=Request)
        result = store.get_approved_variables(
            request, '/custom/path/to/approved_vars.txt', None
        )

        assert len(result) == 1
        assert result[0]['mip_table_id'] == 'Amon'
        mock_read_approved.assert_called_once_with('/custom/path/to/approved_vars.txt')

    @patch('cdds.archive.store.PluginStore')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    def test_get_approved_variables_from_proc_directory(
        self, mock_read_approved, mock_get_recent, mock_plugin_store
    ):
        """Test getting approved variables from proc directory."""
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_recent.return_value = '/proc/dir/qualitycheck/approved_variables_2023-01-01T120000.txt'
        mock_read_approved.return_value = [
            {'mip_table_id': 'Amon', 'variable_id': 'tas'}
        ]

        request = Mock(spec=Request)
        result = store.get_approved_variables(request, None, None)

        assert len(result) == 1
        mock_get_recent.assert_called_once()
        mock_read_approved.assert_called_once()

    @patch('cdds.archive.store.PluginStore')
    @patch('cdds.archive.store.get_most_recent_file')
    def test_get_approved_variables_no_file_found(
        self, mock_get_recent, mock_plugin_store
    ):
        """Test that RuntimeError is raised when no approved variables file is found."""
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_recent.return_value = None

        request = Mock(spec=Request)
        with pytest.raises(RuntimeError) as exc_info:
            store.get_approved_variables(request, None, None)

        assert 'No approved variables file found' in str(exc_info.value)

    @patch('cdds.archive.store.PluginStore')
    @patch('cdds.archive.store.get_most_recent_file')
    @patch('cdds.archive.store.read_approved_vars_from_file')
    def test_get_approved_variables_with_stream_filter(
        self, mock_read_approved, mock_get_recent, mock_plugin_store
    ):
        """Test getting approved variables with stream filter."""
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_recent.return_value = '/proc/dir/qualitycheck/approved_variables_atm_2023-01-01T120000.txt'
        mock_read_approved.return_value = [
            {'mip_table_id': 'Amon', 'variable_id': 'tas'}
        ]

        request = Mock(spec=Request)
        result = store.get_approved_variables(request, None, 'atm')

        assert len(result) == 1
        # Check that the correct prefix was used in get_most_recent_file
        call_args = mock_get_recent.call_args
        assert 'approved_variables_atm' in call_args[0][1]


class TestGetVariablesToProcess:
    """Tests for get_variables_to_process function."""

    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_matching_vars(
        self, mock_req_vars_file, mock_get_approved, mock_get_active
    ):
        """Test merging active and approved variables with matching entries."""
        mock_req_vars_file.return_value = '/path/to/requested_vars.json'

        mock_get_active.return_value = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'frequency': 'mon',
                'stream': 'atmos'
            }
        ]

        mock_get_approved.return_value = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/tas',
                'out_var_name': 'tas'
            }
        ]

        request = Mock(spec=Request)
        result = store.get_variables_to_process(request, '/approved/vars.txt', None)

        assert len(result) == 1
        assert result[0]['variable_id'] == 'tas'
        assert result[0]['mip_table_id'] == 'Amon'
        assert result[0]['frequency'] == 'mon'
        assert result[0]['output_dir'] == '/output/tas'
        assert result[0]['stream_id'] == 'atmos'

    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_no_matching_vars(
        self, mock_req_vars_file, mock_get_approved, mock_get_active
    ):
        """Test that non-matching variables are filtered out."""
        mock_req_vars_file.return_value = '/path/to/requested_vars.json'

        mock_get_active.return_value = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'frequency': 'mon',
                'stream': 'atmos'
            }
        ]

        mock_get_approved.return_value = [
            {
                'variable_id': 'tos',  # Different variable
                'mip_table_id': 'Omon',
                'output_dir': '/output/tos',
                'out_var_name': 'tos'
            }
        ]

        request = Mock(spec=Request)
        result = store.get_variables_to_process(request, '/approved/vars.txt', None)

        assert len(result) == 0

    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_with_stream_filter(
        self, mock_req_vars_file, mock_get_approved, mock_get_active
    ):
        """Test filtering variables by stream ID."""
        mock_req_vars_file.return_value = '/path/to/requested_vars.json'

        mock_get_active.return_value = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'frequency': 'mon',
                'stream': 'atmos'
            },
            {
                'variable_id': 'tos',
                'mip_table_id': 'Omon',
                'frequency': 'mon',
                'stream': 'ocean'
            }
        ]

        mock_get_approved.return_value = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/tas',
                'out_var_name': 'tas'
            },
            {
                'variable_id': 'tos',
                'mip_table_id': 'Omon',
                'output_dir': '/output/tos',
                'out_var_name': 'tos'
            }
        ]

        request = Mock(spec=Request)
        result = store.get_variables_to_process(request, '/approved/vars.txt', 'atmos')

        assert len(result) == 1
        assert result[0]['variable_id'] == 'tas'
        assert result[0]['stream_id'] == 'atmos'

    @patch('cdds.archive.store.get_active_variables')
    @patch('cdds.archive.store.get_approved_variables')
    @patch('cdds.archive.store.requested_variables_file')
    def test_get_variables_to_process_with_substream(
        self, mock_req_vars_file, mock_get_approved, mock_get_active
    ):
        """Test that stream_id is correctly extracted when stream contains substream."""
        mock_req_vars_file.return_value = '/path/to/requested_vars.json'

        mock_get_active.return_value = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'frequency': 'mon',
                'stream': 'atmos/daily'  # Stream with substream
            }
        ]

        mock_get_approved.return_value = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/tas',
                'out_var_name': 'tas'
            }
        ]

        request = Mock(spec=Request)
        result = store.get_variables_to_process(request, '/approved/vars.txt', None)

        assert len(result) == 1
        assert result[0]['stream_id'] == 'atmos'
        assert result[0]['stream'] == 'atmos/daily'


class TestRetrieveFilePaths:
    """Tests for retrieve_file_paths function."""

    @patch('cdds.archive.store.PluginStore')
    @patch('os.path.isdir')
    @patch('os.listdir')
    def test_retrieve_file_paths_with_valid_data(
        self, mock_listdir, mock_isdir, mock_plugin_store
    ):
        """Test retrieving file paths for variables with valid output data."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.is_relevant_for_archiving.return_value = True
        mock_model_file_info.get_date_range.return_value = ('20200101', '20201231')
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_isdir.return_value = True
        mock_listdir.return_value = ['tas_20200101.nc', 'tas_20200601.nc']

        mip_approved_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/tas',
                'frequency': 'mon'
            }
        ]

        request = Mock(spec=Request)
        result = store.retrieve_file_paths(mip_approved_variables, request)

        assert len(result) == 1
        assert 'mip_output_files' in result[0]
        assert len(result[0]['mip_output_files']) == 2
        assert 'date_range' in result[0]
        assert result[0]['date_range'] == ('20200101', '20201231')

    @patch('cdds.archive.store.PluginStore')
    @patch('os.path.isdir')
    def test_retrieve_file_paths_no_valid_directory(
        self, mock_isdir, mock_plugin_store
    ):
        """Test that NoDataToArchiveError is raised when no valid directories exist."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_isdir.return_value = False

        mip_approved_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/nonexistent/tas',
                'frequency': 'mon'
            }
        ]

        request = Mock(spec=Request)

        with pytest.raises(NoDataToArchiveError) as exc_info:
            store.retrieve_file_paths(mip_approved_variables, request)

        assert 'No data found to archive' in str(exc_info.value)

    @patch('cdds.archive.store.PluginStore')
    @patch('os.path.isdir')
    @patch('os.listdir')
    def test_retrieve_file_paths_directory_with_no_files(
        self, mock_listdir, mock_isdir, mock_plugin_store
    ):
        """Test behavior when directory exists but has no files."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_isdir.return_value = True
        mock_listdir.return_value = []

        mip_approved_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/tas',
                'frequency': 'mon'
            }
        ]

        request = Mock(spec=Request)

        with pytest.raises(NoDataToArchiveError) as exc_info:
            store.retrieve_file_paths(mip_approved_variables, request)

        assert 'No data found to archive' in str(exc_info.value)

    @patch('cdds.archive.store.PluginStore')
    @patch('os.path.isdir')
    @patch('os.listdir')
    def test_retrieve_file_paths_mixed_valid_invalid(
        self, mock_listdir, mock_isdir, mock_plugin_store
    ):
        """Test with a mix of valid and invalid variables."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()

        def mock_is_relevant(request, var_dict, fname):
            # Only first variable has valid files
            return var_dict['variable_id'] == 'tas'

        mock_model_file_info.is_relevant_for_archiving = mock_is_relevant
        mock_model_file_info.get_date_range.return_value = ('20200101', '20201231')
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        def isdir_side_effect(path):
            return path in ['/output/tas', '/output/pr']

        mock_isdir.side_effect = isdir_side_effect

        def listdir_side_effect(path):
            if path == '/output/tas':
                return ['tas_20200101.nc']
            return []

        mock_listdir.side_effect = listdir_side_effect

        mip_approved_variables = [
            {
                'variable_id': 'tas',
                'mip_table_id': 'Amon',
                'output_dir': '/output/tas',
                'frequency': 'mon'
            },
            {
                'variable_id': 'pr',
                'mip_table_id': 'Amon',
                'output_dir': '/output/pr',
                'frequency': 'mon'
            }
        ]

        request = Mock(spec=Request)
        result = store.retrieve_file_paths(mip_approved_variables, request)

        # Only the variable with valid data should be in the result
        assert len(result) == 1
        assert result[0]['variable_id'] == 'tas'


class TestStoreMipOutputData:
    """Tests for store_mip_output_data function."""

    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    def test_store_mip_output_data_success(
        self, mock_get_vars, mock_retrieve_paths, mock_construct_paths,
        mock_construct_dir, mock_cleanup, mock_check_status, mock_archive
    ):
        """Test successful execution of store_mip_output_data."""
        # Setup mock request
        request = Mock(spec=Request)
        request.common = Mock()
        request.common.package = 'test_package'
        request.common.simulation = 'test_simulation'
        request.data = Mock()
        request.data.model_workflow_id = 'test_workflow_id'
        request.data.data_version = 'v20230101'
        request.data.output_mass_root = '/mass/root'
        request.data.output_mass_suffix = 'suffix'

        # Setup mock returns
        mock_vars = [{'variable_id': 'tas', 'mip_table_id': 'Amon'}]
        mock_get_vars.return_value = mock_vars
        mock_retrieve_paths.return_value = mock_vars
        mock_construct_paths.return_value = mock_vars
        mock_construct_dir.return_value = '/archive/dir'
        mock_check_status.return_value = (mock_vars, [])

        result = store.store_mip_output_data(request, 'atmos', '/approved/vars.txt')

        assert result == 0
        mock_get_vars.assert_called_once()
        mock_retrieve_paths.assert_called_once()
        mock_construct_paths.assert_called_once()
        mock_cleanup.assert_called_once()
        mock_check_status.assert_called_once()
        mock_archive.assert_called_once()

    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    def test_store_mip_output_data_with_invalid_variables(
        self, mock_get_vars, mock_retrieve_paths, mock_construct_paths,
        mock_construct_dir, mock_cleanup, mock_check_status, mock_archive
    ):
        """Test store_mip_output_data returns count of invalid variables."""
        request = Mock(spec=Request)
        request.common = Mock()
        request.common.package = 'test_package'
        request.common.simulation = 'test_simulation'
        request.data = Mock()
        request.data.model_workflow_id = 'test_workflow_id'
        request.data.data_version = 'v20230101'
        request.data.output_mass_root = '/mass/root'
        request.data.output_mass_suffix = 'suffix'

        mock_vars = [{'variable_id': 'tas', 'mip_table_id': 'Amon'}]
        mock_get_vars.return_value = mock_vars
        mock_retrieve_paths.return_value = mock_vars
        mock_construct_paths.return_value = mock_vars
        mock_construct_dir.return_value = '/archive/dir'

        # Simulate 3 invalid variables found during check_stored_status
        invalid_vars = [
            {'variable_id': 'tas'},
            {'variable_id': 'pr'},
            {'variable_id': 'tos'}
        ]
        mock_check_status.return_value = ([], invalid_vars)

        result = store.store_mip_output_data(request, None, '/approved/vars.txt')

        assert result == 3
        mock_archive.assert_called_once()

    @patch('cdds.archive.store.get_variables_to_process')
    def test_store_mip_output_data_invalid_data_version(self, mock_get_vars):
        """Test that RuntimeError is raised for invalid data version format."""
        request = Mock(spec=Request)
        request.common = Mock()
        request.common.package = 'test_package'
        request.data = Mock()
        request.data.model_workflow_id = 'test_workflow_id'
        request.data.data_version = 'invalid_format'

        with pytest.raises(RuntimeError) as exc_info:
            store.store_mip_output_data(request, None, '/approved/vars.txt')

        assert 'Invalid data version timestamp' in str(exc_info.value)

    @patch('cdds.archive.store.archive_files')
    @patch('cdds.archive.store.check_stored_status')
    @patch('cdds.archive.store.cleanup_archive_dir')
    @patch('cdds.archive.store.construct_archive_dir_mass_path')
    @patch('cdds.archive.store.construct_mass_paths')
    @patch('cdds.archive.store.retrieve_file_paths')
    @patch('cdds.archive.store.get_variables_to_process')
    def test_store_mip_output_data_no_data_version(
        self, mock_get_vars, mock_retrieve_paths, mock_construct_paths,
        mock_construct_dir, mock_cleanup, mock_check_status, mock_archive
    ):
        """Test that current time is used when no data version is provided."""
        request = Mock(spec=Request)
        request.common = Mock()
        request.common.package = 'test_package'
        request.common.simulation = 'test_simulation'
        request.data = Mock()
        request.data.model_workflow_id = 'test_workflow_id'
        request.data.data_version = None  # No data version provided
        request.data.output_mass_root = '/mass/root'
        request.data.output_mass_suffix = 'suffix'

        mock_vars = [{'variable_id': 'tas', 'mip_table_id': 'Amon'}]
        mock_get_vars.return_value = mock_vars
        mock_retrieve_paths.return_value = mock_vars
        mock_construct_paths.return_value = mock_vars
        mock_construct_dir.return_value = '/archive/dir'
        mock_check_status.return_value = (mock_vars, [])

        # Use a fixed time for testing
        with patch('cdds.archive.store.datetime') as mock_datetime_module:
            mock_now = datetime.datetime(2023, 6, 15, 10, 30, 0)
            mock_datetime_module.datetime.now.return_value = mock_now
            mock_datetime_module.datetime.strptime = datetime.datetime.strptime

            result = store.store_mip_output_data(request, None, '/approved/vars.txt')

            assert result == 0
            # Check that construct_mass_paths was called with a datestamp based on current time
            call_args = mock_construct_paths.call_args
            datestamp_arg = call_args[0][3]
            assert datestamp_arg == 'v20230615'
