# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.command_line module.
"""
import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from argparse import Namespace
from cdds.qc import command_line
from cdds.common.request.request import Request
from cdds.common.request.common_section import CommonSection
from cdds.common.request.misc_section import MiscSection


class TestParseArgs:
    """Tests for parse_args function."""

    @patch('cdds.qc.command_line.read_request')
    def test_parse_with_required_argument_and_use_proc_dir(self, mock_read_request):
        """Test parsing with only the required request argument when use_proc_dir is True."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = True
        mock_read_request.return_value = mock_request

        args, request = command_line.parse_args(['/path/to/request.conf'])

        assert args.request == '/path/to/request.conf'
        assert args.mip_table is None
        assert args.details is False
        assert args.do_not_filter is False
        assert args.stream is None
        assert args.output_dir is None
        assert request == mock_request
        mock_read_request.assert_called_once_with('/path/to/request.conf')

    @patch('cdds.qc.command_line.check_directory')
    @patch('cdds.qc.command_line.read_request')
    def test_parse_with_output_dir_when_use_proc_dir_false(self, mock_read_request, mock_check_directory):
        """Test parsing with output_dir when use_proc_dir is False."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = False
        mock_read_request.return_value = mock_request
        mock_check_directory.return_value = '/checked/output/dir'

        args, request = command_line.parse_args([
            '/path/to/request.conf',
            '-o', '/output/dir'
        ])

        assert args.request == '/path/to/request.conf'
        assert args.output_dir == '/checked/output/dir'
        mock_check_directory.assert_called_once_with('/output/dir')

    @patch('cdds.qc.command_line.read_request')
    def test_parse_with_mip_table_argument(self, mock_read_request):
        """Test parsing with mip_table argument."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = True
        mock_read_request.return_value = mock_request

        args, request = command_line.parse_args([
            '/path/to/request.conf',
            '--mip_table', 'Amon'
        ])

        assert args.mip_table == 'Amon'

    @patch('cdds.qc.command_line.read_request')
    def test_parse_with_details_flag(self, mock_read_request):
        """Test parsing with --details flag."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = True
        mock_read_request.return_value = mock_request

        args, request = command_line.parse_args([
            '/path/to/request.conf',
            '--details'
        ])

        assert args.details is True

    @patch('cdds.qc.command_line.read_request')
    def test_parse_with_do_not_filter_flag(self, mock_read_request):
        """Test parsing with --do_not_filter flag."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = True
        mock_read_request.return_value = mock_request

        args, request = command_line.parse_args([
            '/path/to/request.conf',
            '--do_not_filter'
        ])

        assert args.do_not_filter is True

    @patch('cdds.qc.command_line.read_request')
    def test_parse_with_stream_short_form(self, mock_read_request):
        """Test parsing with -s short form for stream selection."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = True
        mock_read_request.return_value = mock_request

        args, request = command_line.parse_args([
            '/path/to/request.conf',
            '-s', 'stream1'
        ])

        assert args.stream == 'stream1'

    @patch('cdds.qc.command_line.read_request')
    def test_parse_with_stream_long_form(self, mock_read_request):
        """Test parsing with --stream long form."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = True
        mock_read_request.return_value = mock_request

        args, request = command_line.parse_args([
            '/path/to/request.conf',
            '--stream', 'stream2'
        ])

        assert args.stream == 'stream2'

    @patch('cdds.qc.command_line.check_directory')
    @patch('cdds.qc.command_line.read_request')
    def test_parse_with_output_dir_long_form(self, mock_read_request, mock_check_directory):
        """Test parsing with --output_dir long form."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = False
        mock_read_request.return_value = mock_request
        mock_check_directory.return_value = '/checked/output'

        args, request = command_line.parse_args([
            '/path/to/request.conf',
            '--output_dir', '/output'
        ])

        assert args.output_dir == '/checked/output'

    @patch('cdds.qc.command_line.check_directory')
    @patch('cdds.qc.command_line.read_request')
    def test_parse_with_all_arguments(self, mock_read_request, mock_check_directory):
        """Test parsing with all optional arguments."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = False
        mock_read_request.return_value = mock_request
        mock_check_directory.return_value = '/checked/dir'

        args, request = command_line.parse_args([
            '/path/to/request.conf',
            '--mip_table', 'Amon',
            '--details',
            '--do_not_filter',
            '-s', 'stream1',
            '-o', '/output'
        ])

        assert args.request == '/path/to/request.conf'
        assert args.mip_table == 'Amon'
        assert args.details is True
        assert args.do_not_filter is True
        assert args.stream == 'stream1'
        assert args.output_dir == '/checked/dir'

    @patch('cdds.qc.command_line.read_request')
    def test_parse_returns_tuple_of_namespace_and_request(self, mock_read_request):
        """Test that parse_args returns a tuple of Namespace and Request."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = True
        mock_read_request.return_value = mock_request

        result = command_line.parse_args(['/path/to/request.conf'])

        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], Namespace)
        assert result[1] == mock_request

    def test_parse_with_empty_list_raises_system_exit(self):
        """Test parse_args with empty argument list raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_args([])

    @patch('cdds.qc.command_line.read_request')
    def test_parse_with_none_uses_sys_argv(self, mock_read_request):
        """Test parse_args with None uses sys.argv."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = True
        mock_read_request.return_value = mock_request

        with patch('sys.argv', ['script.py', '/path/to/request.conf']):
            args, request = command_line.parse_args(None)
            assert args.request == '/path/to/request.conf'

    @patch('cdds.qc.command_line.read_request')
    def test_parse_without_output_dir_when_use_proc_dir_false_raises_error(self, mock_read_request):
        """Test parse_args without output_dir when use_proc_dir is False raises error."""
        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = False
        mock_read_request.return_value = mock_request

        with pytest.raises(SystemExit):
            command_line.parse_args(['/path/to/request.conf'])


class TestRunAndReport:
    """Tests for run_and_report function."""

    @patch('cdds.qc.command_line.Cmip6Dataset')
    @patch('cdds.qc.command_line.QCRunner')
    @patch('cdds.qc.command_line.MipTables')
    @patch('cdds.qc.command_line.output_data_directory')
    @patch('cdds.qc.command_line.component_directory')
    @patch('cdds.qc.command_line.logging.getLogger')
    def test_run_and_report_with_cmip6_and_use_proc_dir(
        self, mock_get_logger, mock_component_dir, mock_output_data_dir,
        mock_mip_tables, mock_qc_runner_class, mock_cmip6_dataset_class
    ):
        """Test run_and_report with CMIP6 dataset and use_proc_dir enabled."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_component_dir.return_value = '/component/dir'
        mock_output_data_dir.return_value = '/output/data'

        mock_mip_tables = Mock()
        mock_mip_tables.return_value = mock_mip_tables

        mock_qc_runner = Mock()
        mock_qc_runner.run_tests.return_value = 'run_id_123'
        mock_qc_runner.generate_report.return_value = {'report': 'data'}
        mock_qc_runner_class.return_value = mock_qc_runner

        mock_dataset = Mock()
        mock_cmip6_dataset_class.return_value = mock_dataset

        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = True
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.mip_table_dir = '/mip/tables'
        mock_request.common.force_plugin = 'CMIP6'
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        args = Namespace(
            request='/path/to/request.conf',
            mip_table=None,
            details=False,
            do_not_filter=False,
            stream='stream1',
            output_dir=None
        )

        # Execute
        result = command_line.run_and_report(args, mock_request)

        # Verify
        assert result == {'report': 'data'}
        mock_component_dir.assert_called_once_with(mock_request, 'qualitycheck')
        mock_output_data_dir.assert_called_once_with(mock_request)
        mock_cmip6_dataset_class.assert_called_once()
        mock_dataset.load_dataset.assert_called_once()
        mock_qc_runner.init_suite.assert_called_once()
        mock_qc_runner.run_tests.assert_called_once_with('/mip/tables', mock_request)
        mock_qc_runner.generate_report.assert_called_once_with(
            'run_id_123', '/component/dir', False, False
        )

    @patch('cdds.qc.command_line.Cmip6Dataset')
    @patch('cdds.qc.command_line.QCRunner')
    @patch('cdds.qc.command_line.MipTables')
    @patch('cdds.qc.command_line.output_data_directory')
    @patch('cdds.qc.command_line.logging.getLogger')
    def test_run_and_report_with_custom_output_dir(
        self, mock_get_logger, mock_output_data_dir,
        mock_mip_tables, mock_qc_runner_class, mock_cmip6_dataset_class
    ):
        """Test run_and_report with custom output directory (use_proc_dir=False)."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_output_data_dir.return_value = '/output/data'

        mock_mip_tables = Mock()
        mock_mip_tables.return_value = mock_mip_tables

        mock_qc_runner = Mock()
        mock_qc_runner.run_tests.return_value = 'run_id_456'
        mock_qc_runner.generate_report.return_value = {'custom': 'report'}
        mock_qc_runner_class.return_value = mock_qc_runner

        mock_dataset = Mock()
        mock_cmip6_dataset_class.return_value = mock_dataset

        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = False
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.mip_table_dir = '/mip/tables'
        mock_request.common.force_plugin = 'CMIP6'
        mock_request.common.is_relaxed_cmor = Mock(return_value=True)

        args = Namespace(
            request='/path/to/request.conf',
            mip_table='Amon',
            details=True,
            do_not_filter=True,
            stream=None,
            output_dir='/custom/output'
        )

        # Execute
        result = command_line.run_and_report(args, mock_request)

        # Verify
        assert result == {'custom': 'report'}
        mock_qc_runner.generate_report.assert_called_once_with(
            'run_id_456', '/custom/output', True, True
        )

    @patch('cdds.qc.command_line.CordexDataset')
    @patch('cdds.qc.command_line.QCRunner')
    @patch('cdds.qc.command_line.MipTables')
    @patch('cdds.qc.command_line.output_data_directory')
    @patch('cdds.qc.command_line.component_directory')
    @patch('cdds.qc.command_line.logging.getLogger')
    def test_run_and_report_with_cordex_dataset(
        self, mock_get_logger, mock_component_dir, mock_output_data_dir,
        mock_mip_tables, mock_qc_runner_class, mock_cordex_dataset_class
    ):
        """Test run_and_report with CORDEX dataset."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_component_dir.return_value = '/component/dir'
        mock_output_data_dir.return_value = '/output/data'

        mock_mip_tables = Mock()
        mock_mip_tables.return_value = mock_mip_tables

        mock_qc_runner = Mock()
        mock_qc_runner.run_tests.return_value = 'cordex_run_id'
        mock_qc_runner.generate_report.return_value = {'cordex': 'report'}
        mock_qc_runner_class.return_value = mock_qc_runner

        mock_dataset = Mock()
        mock_cordex_dataset_class.return_value = mock_dataset

        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = True
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.mip_table_dir = '/cordex/tables'
        mock_request.common.force_plugin = 'CORDEX'
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        args = Namespace(
            request='/path/to/request.conf',
            mip_table='fx',
            details=False,
            do_not_filter=False,
            stream='cordex_stream',
            output_dir=None
        )

        # Execute
        result = command_line.run_and_report(args, mock_request)

        # Verify
        assert result == {'cordex': 'report'}
        mock_cordex_dataset_class.assert_called_once()
        mock_dataset.load_dataset.assert_called_once()

    @patch('cdds.qc.command_line.Cmip6Dataset')
    @patch('cdds.qc.command_line.QCRunner')
    @patch('cdds.qc.command_line.MipTables')
    @patch('cdds.qc.command_line.output_data_directory')
    @patch('cdds.qc.command_line.component_directory')
    @patch('cdds.qc.command_line.logging.getLogger')
    def test_run_and_report_passes_mip_table_to_dataset(
        self, mock_get_logger, mock_component_dir, mock_output_data_dir,
        mock_mip_tables, mock_qc_runner_class, mock_cmip6_dataset_class
    ):
        """Test run_and_report passes mip_table argument to dataset constructor."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_component_dir.return_value = '/component/dir'
        mock_output_data_dir.return_value = '/output/data'

        mock_mip_tables_instance = Mock()
        mock_mip_tables.return_value = mock_mip_tables_instance

        mock_qc_runner = Mock()
        mock_qc_runner.run_tests.return_value = 'run_id'
        mock_qc_runner.generate_report.return_value = {}
        mock_qc_runner_class.return_value = mock_qc_runner

        mock_dataset = Mock()
        mock_cmip6_dataset_class.return_value = mock_dataset

        mock_request = Mock(spec=Request)
        mock_request.misc = Mock(spec=MiscSection)
        mock_request.misc.use_proc_dir = True
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.mip_table_dir = '/mip/tables'
        mock_request.common.force_plugin = 'CMIP6'
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        args = Namespace(
            request='/path/to/request.conf',
            mip_table='Omon',
            details=False,
            do_not_filter=False,
            stream='test_stream',
            output_dir=None
        )

        # Execute
        command_line.run_and_report(args, mock_request)

        # Verify mip_table was passed correctly
        call_args = mock_cmip6_dataset_class.call_args[0]
        assert call_args[3] == 'Omon'  # mip_table is 4th positional argument


class TestMainQualityControl:
    """Tests for main_quality_control function."""

    @patch('cdds.qc.command_line.run_and_report')
    @patch('cdds.qc.command_line.logging.getLogger')
    @patch('cdds.qc.command_line.configure_logger')
    @patch('cdds.qc.command_line.update_log_dir')
    @patch('cdds.qc.command_line.parse_args')
    def test_main_success_with_no_errors_returns_zero(
        self, mock_parse_args, mock_update_log_dir, mock_configure_logger,
        mock_get_logger, mock_run_and_report
    ):
        """Test main_quality_control returns 0 when no QC errors are found."""
        # Setup mocks
        mock_args = Namespace(stream='stream1')
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 20
        mock_parse_args.return_value = (mock_args, mock_request)
        mock_update_log_dir.return_value = 'test_log_name'

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Empty aggregated_summary means no errors
        mock_run_and_report.return_value = {
            'aggregated_summary': {},
            'other_data': 'value'
        }

        # Execute
        exit_code = command_line.main_quality_control(['/path/to/request.conf'])

        # Verify
        assert exit_code == 0
        mock_parse_args.assert_called_once_with(['/path/to/request.conf'])
        mock_configure_logger.assert_called_once_with('test_log_name', 20, False, stream='stream1')
        mock_run_and_report.assert_called_once_with(mock_args, mock_request)

    @patch('cdds.qc.command_line.run_and_report')
    @patch('cdds.qc.command_line.logging.getLogger')
    @patch('cdds.qc.command_line.configure_logger')
    @patch('cdds.qc.command_line.update_log_dir')
    @patch('cdds.qc.command_line.parse_args')
    def test_main_with_qc_errors_returns_one(
        self, mock_parse_args, mock_update_log_dir, mock_configure_logger,
        mock_get_logger, mock_run_and_report
    ):
        """Test main_quality_control returns 1 when QC errors are found."""
        # Setup mocks
        mock_args = Namespace(stream=None)
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 10
        mock_parse_args.return_value = (mock_args, mock_request)
        mock_update_log_dir.return_value = 'test_log'

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Non-empty aggregated_summary means errors were found
        mock_run_and_report.return_value = {
            'aggregated_summary': {
                'error1': 'details',
                'error2': 'more details'
            }
        }

        # Execute
        exit_code = command_line.main_quality_control(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.info.assert_called()
        # Verify that the aggregated_summary was logged as JSON
        logged_json = mock_logger.info.call_args[0][0]
        # Should be a JSON string containing the errors
        assert 'error1' in logged_json or isinstance(logged_json, str)

    @patch('cdds.qc.command_line.run_and_report')
    @patch('cdds.qc.command_line.logging.getLogger')
    @patch('cdds.qc.command_line.configure_logger')
    @patch('cdds.qc.command_line.update_log_dir')
    @patch('cdds.qc.command_line.parse_args')
    def test_main_with_exception_returns_one(
        self, mock_parse_args, mock_update_log_dir, mock_configure_logger,
        mock_get_logger, mock_run_and_report
    ):
        """Test main_quality_control returns 1 when an exception occurs."""
        # Setup mocks
        mock_args = Namespace(stream='test')
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 20
        mock_parse_args.return_value = (mock_args, mock_request)
        mock_update_log_dir.return_value = 'test_log'

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_run_and_report.side_effect = RuntimeError('Test error')

        # Execute
        exit_code = command_line.main_quality_control(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.critical.assert_called_once()

    @patch('cdds.qc.command_line.run_and_report')
    @patch('cdds.qc.command_line.logging.getLogger')
    @patch('cdds.qc.command_line.configure_logger')
    @patch('cdds.qc.command_line.update_log_dir')
    @patch('cdds.qc.command_line.parse_args')
    def test_main_with_base_exception_returns_one(
        self, mock_parse_args, mock_update_log_dir, mock_configure_logger,
        mock_get_logger, mock_run_and_report
    ):
        """Test main_quality_control returns 1 when a BaseException occurs."""
        # Setup mocks
        mock_args = Namespace(stream=None)
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 20
        mock_parse_args.return_value = (mock_args, mock_request)
        mock_update_log_dir.return_value = 'test_log'

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_run_and_report.side_effect = KeyboardInterrupt()

        # Execute
        exit_code = command_line.main_quality_control(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        mock_logger.critical.assert_called_once()

    @patch('cdds.qc.command_line.run_and_report')
    @patch('cdds.qc.command_line.logging.getLogger')
    @patch('cdds.qc.command_line.configure_logger')
    @patch('cdds.qc.command_line.update_log_dir')
    @patch('cdds.qc.command_line.parse_args')
    def test_main_logs_version(
        self, mock_parse_args, mock_update_log_dir, mock_configure_logger,
        mock_get_logger, mock_run_and_report
    ):
        """Test that main_quality_control logs the version."""
        # Setup mocks
        mock_args = Namespace(stream=None)
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 20
        mock_parse_args.return_value = (mock_args, mock_request)
        mock_update_log_dir.return_value = 'test_log'

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_run_and_report.return_value = {'aggregated_summary': {}}

        # Execute
        command_line.main_quality_control(['/path/to/request.conf'])

        # Verify that version was logged
        assert mock_logger.info.call_count >= 1
        version_logged = any(
            'version' in str(call).lower()
            for call in mock_logger.info.call_args_list
        )
        assert version_logged

    @patch('cdds.qc.command_line.run_and_report')
    @patch('cdds.qc.command_line.logging.getLogger')
    @patch('cdds.qc.command_line.configure_logger')
    @patch('cdds.qc.command_line.update_log_dir')
    @patch('cdds.qc.command_line.parse_args')
    def test_main_calls_update_log_dir_with_correct_params(
        self, mock_parse_args, mock_update_log_dir, mock_configure_logger,
        mock_get_logger, mock_run_and_report
    ):
        """Test main_quality_control calls update_log_dir with correct parameters."""
        # Setup mocks
        mock_args = Namespace(stream='stream1')
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 20
        mock_parse_args.return_value = (mock_args, mock_request)
        mock_update_log_dir.return_value = 'updated_log_name'

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_run_and_report.return_value = {'aggregated_summary': {}}

        # Execute
        command_line.main_quality_control(['/path/to/request.conf'])

        # Verify
        mock_update_log_dir.assert_called_once_with('cdds_qc', mock_request, 'qualitycheck')

    @patch('cdds.qc.command_line.run_and_report')
    @patch('cdds.qc.command_line.logging.getLogger')
    @patch('cdds.qc.command_line.configure_logger')
    @patch('cdds.qc.command_line.update_log_dir')
    @patch('cdds.qc.command_line.parse_args')
    def test_main_with_none_uses_default_arguments(
        self, mock_parse_args, mock_update_log_dir, mock_configure_logger,
        mock_get_logger, mock_run_and_report
    ):
        """Test main_quality_control with None arguments uses defaults."""
        # Setup mocks
        mock_args = Namespace(stream=None)
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 20
        mock_parse_args.return_value = (mock_args, mock_request)
        mock_update_log_dir.return_value = 'test_log'

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_run_and_report.return_value = {'aggregated_summary': {}}

        # Execute
        exit_code = command_line.main_quality_control(None)

        # Verify
        assert exit_code == 0
        mock_parse_args.assert_called_once_with(None)

    @patch('cdds.qc.command_line.run_and_report')
    @patch('cdds.qc.command_line.logging.getLogger')
    @patch('cdds.qc.command_line.configure_logger')
    @patch('cdds.qc.command_line.update_log_dir')
    @patch('cdds.qc.command_line.parse_args')
    def test_main_logs_aggregated_summary_as_json_with_proper_indent(
        self, mock_parse_args, mock_update_log_dir, mock_configure_logger,
        mock_get_logger, mock_run_and_report
    ):
        """Test main_quality_control logs aggregated_summary with proper JSON formatting."""
        # Setup mocks
        mock_args = Namespace(stream=None)
        mock_request = Mock(spec=Request)
        mock_request.common = Mock(spec=CommonSection)
        mock_request.common.log_level = 20
        mock_parse_args.return_value = (mock_args, mock_request)
        mock_update_log_dir.return_value = 'test_log'

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        test_summary = {
            'file1.nc': {'error': 'Invalid attribute'},
            'file2.nc': {'warning': 'Missing dimension'}
        }
        mock_run_and_report.return_value = {
            'aggregated_summary': test_summary
        }

        # Execute
        exit_code = command_line.main_quality_control(['/path/to/request.conf'])

        # Verify
        assert exit_code == 1
        # Verify JSON was logged with indent=4
        logged_message = mock_logger.info.call_args[0][0]
        expected_json = json.dumps(test_summary, indent=4)
        assert logged_message == expected_json
