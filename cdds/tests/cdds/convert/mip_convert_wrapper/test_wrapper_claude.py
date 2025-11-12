# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.mip_convert_wrapper.wrapper module.
"""
import os
import tempfile
import pytest
from unittest.mock import Mock, patch, MagicMock, call

from metomi.isodatetime.parsers import TimePointParser

from cdds.convert.mip_convert_wrapper.wrapper import run_mip_convert_wrapper
from cdds.convert.exceptions import (
    WrapperEnvironmentError,
    WrapperMissingFilesError,
    MipConvertWrapperDiskUsageError,
)


class TestRunMipConvertWrapper:
    """Tests for the run_mip_convert_wrapper function."""

    @pytest.fixture
    def base_env_vars(self):
        """Provide a base set of environment variables for testing."""
        return {
            'ALLOCATED_TMPDIR_SPACE_IN_MB': '10000',
            'COMPONENT': 'atmos',
            'CYCLE_DURATION': 'P1Y',
            'CYLC_TASK_NAME': 'test_task',
            'CYLC_TASK_TRY_NUMBER': '1',
            'CYLC_TASK_WORK_DIR': '/tmp/work',
            'CYLC_TASK_CYCLE_POINT': '20100101T000000Z',
            'CYLC_TASK_LOG_DIR': '/tmp/logs',
            'DUMMY_RUN': 'FALSE',
            'END_DATE': '20200101T000000Z',
            'OUTPUT_DIR': '/tmp/output',
            'STREAM': 'ap1',
            'SUBSTREAM': 'substream1',
            'SUITE_NAME': 'test_suite',
            'REQUEST_CONFIG_PATH': '/tmp/request.json',
        }

    @pytest.fixture
    def mock_request(self):
        """Create a mock request object."""
        request = Mock()
        request.metadata.model_id = 'test_model'
        request.metadata.mip_era = 'CMIP6'
        request.common.force_plugin = None
        request.common.external_plugin = None
        request.common.external_plugin_location = None
        request.common.is_relaxed_cmor = Mock(return_value=False)
        request.conversion.continue_if_mip_convert_failed = False
        return request

    def test_missing_environment_variable_raises_error(self, base_env_vars):
        """Test that missing required environment variable raises WrapperEnvironmentError."""
        # Remove a required environment variable
        incomplete_env = base_env_vars.copy()
        del incomplete_env['COMPONENT']

        with patch.dict(os.environ, incomplete_env, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with pytest.raises(WrapperEnvironmentError) as exc_info:
                    run_mip_convert_wrapper()

                assert 'COMPONENT' in str(exc_info.value)

    def test_no_work_when_job_days_is_zero(self, base_env_vars, mock_request):
        """Test that function returns 0 when there's no work (job_days == 0)."""
        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                # Set start and end to same date (job_days == 0)
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20100101T000000Z')
                                mock_bounds.return_value = (start, end)

                                result = run_mip_convert_wrapper()

                                assert result == 0

    def test_no_work_when_job_days_is_negative(self, base_env_vars, mock_request):
        """Test that function returns 0 when job_days is negative (end before start)."""
        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                # Set end before start (job_days < 0)
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20090101T000000Z')
                                mock_bounds.return_value = (start, end)

                                result = run_mip_convert_wrapper()

                                assert result == 0

    def test_no_files_processed_raises_error(self, base_env_vars, mock_request):
        """Test that WrapperMissingFilesError is raised when no files are processed."""
        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        # No files processed
                                        mock_link_data.return_value = (0, '/tmp/new')

                                        with pytest.raises(WrapperMissingFilesError) as exc_info:
                                            run_mip_convert_wrapper()

                                        assert 'No files processed' in str(exc_info.value)

    def test_successful_run_without_staging_dir(self, base_env_vars, mock_request):
        """Test successful execution without staging directory (using symlinks)."""
        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert', return_value=0):
                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                        result = run_mip_convert_wrapper()

                                                        assert result == 0

    def test_successful_run_with_staging_dir(self, base_env_vars, mock_request):
        """Test successful execution with staging directory."""
        env_with_staging = base_env_vars.copy()
        env_with_staging['STAGING_DIR'] = '/tmp/staging'

        with patch.dict(os.environ, env_with_staging, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/staging/input')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_to_staging_dir', return_value=1):
                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.check_disk_usage'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert', return_value=0):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.report_disk_usage'):
                                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                                with patch('os.listdir', return_value=[]):
                                                                    result = run_mip_convert_wrapper()

                                                                    assert result == 0

    def test_mip_convert_exit_code_1_without_continue_flag(self, base_env_vars, mock_request):
        """Test that exit code 1 from mip_convert is preserved when continue flag is False."""
        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert', return_value=1):
                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_critical_issues'):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                            result = run_mip_convert_wrapper()

                                                            assert result == 1

    def test_mip_convert_exit_code_1_with_continue_flag(self, base_env_vars, mock_request):
        """Test that exit code 1 becomes 0 when continue_if_mip_convert_failed is True."""
        mock_request.conversion.continue_if_mip_convert_failed = True

        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert', return_value=1):
                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_critical_issues'):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                            result = run_mip_convert_wrapper()

                                                            assert result == 0

    def test_mip_convert_exit_code_2_with_continue_flag(self, base_env_vars, mock_request):
        """Test that exit code 2 becomes 0 when continue_if_mip_convert_failed is True."""
        mock_request.conversion.continue_if_mip_convert_failed = True

        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert', return_value=2):
                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_critical_issues'):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                            result = run_mip_convert_wrapper()

                                                            assert result == 0

    def test_mip_convert_exit_code_3_not_converted_to_zero(self, base_env_vars, mock_request):
        """Test that exit code 3 is not converted to 0 even with continue flag."""
        mock_request.conversion.continue_if_mip_convert_failed = True

        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert', return_value=3):
                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_critical_issues'):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                            result = run_mip_convert_wrapper()

                                                            # Exit code 3 is not 1 or 2, so not converted
                                                            assert result == 3

    def test_force_plugin_overrides_mip_era(self, base_env_vars, mock_request):
        """Test that force_plugin overrides the mip_era when set."""
        mock_request.common.force_plugin = 'custom_plugin'

        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert') as mock_run:
                                                mock_run.return_value = 0

                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                        run_mip_convert_wrapper()

                                                        # Verify that custom_plugin was passed to run_mip_convert
                                                        assert mock_run.called
                                                        call_args = mock_run.call_args
                                                        # plugin_id is the 6th positional argument
                                                        assert call_args[0][5] == 'custom_plugin'

    def test_filepathstype_defaults_to_metoffice(self, base_env_vars, mock_request):
        """Test that FILEPATHSTYPE defaults to FILEPATH_METOFFICE when not set."""
        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert', return_value=0):
                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                        run_mip_convert_wrapper()

                                                        # Verify get_paths was called with FILEPATH_METOFFICE
                                                        from cdds.convert.constants import FILEPATH_METOFFICE
                                                        mock_get_paths.assert_called_once()
                                                        call_kwargs = mock_get_paths.call_args[1]
                                                        assert call_kwargs['filepath_type'] == FILEPATH_METOFFICE

    def test_filepathstype_uses_environment_variable(self, base_env_vars, mock_request):
        """Test that FILEPATHSTYPE environment variable is used when set."""
        env_with_filepath = base_env_vars.copy()
        env_with_filepath['FILEPATHSTYPE'] = 'JASMIN'

        with patch.dict(os.environ, env_with_filepath, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert', return_value=0):
                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                        run_mip_convert_wrapper()

                                                        # Verify get_paths was called with JASMIN
                                                        mock_get_paths.assert_called_once()
                                                        call_kwargs = mock_get_paths.call_args[1]
                                                        assert call_kwargs['filepath_type'] == 'JASMIN'

    def test_link_data_exception_is_reraised(self, base_env_vars, mock_request):
        """Test that exceptions from link_data are reraised after logging."""
        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.side_effect = RuntimeError('Link error')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.print_env', return_value='env_info'):
                                            with pytest.raises(RuntimeError) as exc_info:
                                                run_mip_convert_wrapper()

                                            assert 'Link error' in str(exc_info.value)

    def test_setup_cfg_file_exception_is_reraised(self, base_env_vars, mock_request):
        """Test that exceptions from setup_cfg_file are reraised after logging."""
        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file') as mock_setup:
                                            mock_setup.side_effect = RuntimeError('Config error')

                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.print_env', return_value='env_info'):
                                                with pytest.raises(RuntimeError) as exc_info:
                                                    run_mip_convert_wrapper()

                                                assert 'Config error' in str(exc_info.value)

    def test_staging_dir_copies_output_to_final_destination(self, base_env_vars, mock_request):
        """Test that output is copied from staging to final destination when staging is used."""
        env_with_staging = base_env_vars.copy()
        env_with_staging['STAGING_DIR'] = '/tmp/staging'

        with patch.dict(os.environ, env_with_staging, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/staging/input')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_to_staging_dir', return_value=1):
                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.check_disk_usage'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert', return_value=0):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.report_disk_usage'):
                                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                                with patch('os.listdir', return_value=['comp1', 'comp2']):
                                                                    with patch('os.path.isdir', return_value=False):
                                                                        with patch('shutil.copytree') as mock_copytree:
                                                                            result = run_mip_convert_wrapper()

                                                                            # Verify copytree was called for each component
                                                                            assert mock_copytree.call_count == 2
                                                                            assert result == 0

    def test_staging_dir_deletes_existing_output_directory(self, base_env_vars, mock_request):
        """Test that existing output directories are deleted when using staging."""
        env_with_staging = base_env_vars.copy()
        env_with_staging['STAGING_DIR'] = '/tmp/staging'

        with patch.dict(os.environ, env_with_staging, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/staging/input')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_to_staging_dir', return_value=1):
                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.check_disk_usage'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert', return_value=0):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.report_disk_usage'):
                                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                                with patch('os.listdir', return_value=['comp1']):
                                                                    with patch('os.path.isdir', return_value=True):
                                                                        with patch('shutil.rmtree') as mock_rmtree:
                                                                            with patch('shutil.copytree'):
                                                                                result = run_mip_convert_wrapper()

                                                                                # Verify rmtree was called to delete old directory
                                                                                assert mock_rmtree.called
                                                                                assert result == 0

    def test_dummy_run_environment_variable(self, base_env_vars, mock_request):
        """Test that DUMMY_RUN=TRUE triggers dummy run behavior."""
        env_with_dummy = base_env_vars.copy()
        env_with_dummy['DUMMY_RUN'] = 'TRUE'

        with patch.dict(os.environ, env_with_dummy, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert') as mock_run:
                                                mock_run.return_value = 0

                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                        result = run_mip_convert_wrapper()

                                                        # Verify dummy_run=True was passed to run_mip_convert
                                                        assert mock_run.called
                                                        call_args = mock_run.call_args
                                                        # dummy_run is the 2nd positional argument
                                                        assert call_args[0][1] is True
                                                        assert result == 0

    def test_relaxed_cmor_flag_is_passed(self, base_env_vars, mock_request):
        """Test that relaxed_cmor flag is correctly passed to run_mip_convert."""
        mock_request.common.is_relaxed_cmor = Mock(return_value=True)

        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert') as mock_run:
                                                mock_run.return_value = 0

                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                        run_mip_convert_wrapper()

                                                        # Verify relaxed_cmor=True was passed (last argument)
                                                        assert mock_run.called
                                                        call_args = mock_run.call_args
                                                        assert call_args[0][8] is True

    def test_external_plugin_parameters_are_passed(self, base_env_vars, mock_request):
        """Test that external plugin parameters are correctly passed to run_mip_convert."""
        mock_request.common.external_plugin = 'my.plugin.module'
        mock_request.common.external_plugin_location = '/path/to/plugin'

        with patch.dict(os.environ, base_env_vars, clear=True):
            with patch('cdds.convert.mip_convert_wrapper.wrapper.configure_logger'):
                with patch('cdds.convert.mip_convert_wrapper.wrapper.read_request', return_value=mock_request):
                    with patch('cdds.convert.mip_convert_wrapper.wrapper.component_directory', return_value='/tmp/component'):
                        with patch('cdds.convert.mip_convert_wrapper.wrapper.input_data_directory', return_value='/tmp/input'):
                            with patch('cdds.convert.mip_convert_wrapper.wrapper.calculate_mip_convert_run_bounds') as mock_bounds:
                                start = TimePointParser().parse('20100101T000000Z')
                                end = TimePointParser().parse('20110101T000000Z')
                                mock_bounds.return_value = (start, end)

                                with patch('cdds.convert.mip_convert_wrapper.wrapper.get_paths') as mock_get_paths:
                                    mock_get_paths.return_value = ({'file1': 'path1'}, '/tmp/old', '/tmp/new')

                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.link_data') as mock_link_data:
                                        mock_link_data.return_value = (1, '/tmp/new')

                                        with patch('cdds.convert.mip_convert_wrapper.wrapper.setup_cfg_file'):
                                            with patch('cdds.convert.mip_convert_wrapper.wrapper.run_mip_convert') as mock_run:
                                                mock_run.return_value = 0

                                                with patch('cdds.convert.mip_convert_wrapper.wrapper.copy_logs'):
                                                    with patch('cdds.convert.mip_convert_wrapper.wrapper.manage_logs'):
                                                        run_mip_convert_wrapper()

                                                        # Verify external plugin params were passed
                                                        assert mock_run.called
                                                        call_args = mock_run.call_args
                                                        assert call_args[0][6] == 'my.plugin.module'
                                                        assert call_args[0][7] == '/path/to/plugin'
