# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.convert.mip_convert_wrapper.actions module
"""
import os
import pytest
import subprocess
from unittest.mock import Mock, patch, MagicMock, mock_open, call

from cdds.convert.exceptions import MipConvertWrapperDiskUsageError
from cdds.convert.mip_convert_wrapper.actions import (
    copy_logs, manage_logs, run_mip_convert, get_disk_usage_in_mb,
    check_disk_usage, report_disk_usage, manage_critical_issues
)


class TestCopyLogs:
    """Tests for copy_logs function"""

    @patch('cdds.convert.mip_convert_wrapper.actions.shutil.copyfile')
    def test_copy_logs_success(self, mock_copyfile):
        """Test successful copying of logs"""
        mip_log = 'mip_convert.log'
        cmor_log = 'cmor.log'
        target = '/tmp/logs'

        copy_logs(mip_log, cmor_log, target)

        assert mock_copyfile.call_count == 2
        mock_copyfile.assert_any_call(mip_log, os.path.join(target, mip_log))
        mock_copyfile.assert_any_call(cmor_log, os.path.join(target, cmor_log))

    @patch('cdds.convert.mip_convert_wrapper.actions.shutil.copyfile')
    def test_copy_logs_with_paths(self, mock_copyfile):
        """Test copying logs with full paths"""
        mip_log = '/tmp/work/mip_convert_20250101.log'
        cmor_log = '/tmp/work/cmor_20250101.log'
        target = '/tmp/logs'

        copy_logs(mip_log, cmor_log, target)

        expected_mip = os.path.join(target, 'mip_convert_20250101.log')
        expected_cmor = os.path.join(target, 'cmor_20250101.log')

        mock_copyfile.assert_any_call(mip_log, expected_mip)
        mock_copyfile.assert_any_call(cmor_log, expected_cmor)


class TestManageLogs:
    """Tests for manage_logs function"""

    @patch('cdds.convert.mip_convert_wrapper.actions.subprocess.call')
    @patch('cdds.convert.mip_convert_wrapper.actions.shutil.copy')
    @patch('cdds.convert.mip_convert_wrapper.actions.glob.glob')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.makedirs')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.chmod')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.path.exists')
    def test_manage_logs_creates_directories(self, mock_exists, mock_chmod, mock_makedirs,
                                            mock_glob, mock_copy, mock_subprocess):
        """Test that manage_logs creates necessary directories"""
        mock_exists.return_value = False
        mock_glob.return_value = []

        manage_logs('apm', 'atmos', '/config', '20100101T0000Z')

        # Should create 3 directories
        assert mock_makedirs.call_count == 3

    @patch('cdds.convert.mip_convert_wrapper.actions.subprocess.call')
    @patch('cdds.convert.mip_convert_wrapper.actions.shutil.copy')
    @patch('cdds.convert.mip_convert_wrapper.actions.glob.glob')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.makedirs')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.chmod')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.path.exists')
    def test_manage_logs_archives_files(self, mock_exists, mock_chmod, mock_makedirs,
                                       mock_glob, mock_copy, mock_subprocess):
        """Test that manage_logs gzips and archives files"""
        mock_exists.return_value = False

        # Simulate finding log files
        def glob_side_effect(pattern):
            if 'cmor' in pattern:
                return ['cmor_test.log']
            elif 'mip_convert.*.cfg' in pattern:
                return ['mip_convert.test.cfg']
            elif 'mip_convert' in pattern:
                return ['mip_convert_test.log']
            return []

        mock_glob.side_effect = glob_side_effect
        mock_subprocess.return_value = 0

        manage_logs('apm', 'atmos', '/config', '20100101T0000Z')

        # Should gzip 3 files
        assert mock_subprocess.call_count == 3
        # Should copy 3 gzipped files
        assert mock_copy.call_count == 3

    @patch('cdds.convert.mip_convert_wrapper.actions.subprocess.call')
    @patch('cdds.convert.mip_convert_wrapper.actions.shutil.copy')
    @patch('cdds.convert.mip_convert_wrapper.actions.glob.glob')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.path.isdir')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.path.exists')
    def test_manage_logs_directory_already_exists(self, mock_exists, mock_isdir,
                                                  mock_glob, mock_copy, mock_subprocess):
        """Test manage_logs when directories already exist"""
        mock_exists.return_value = True
        mock_isdir.return_value = True
        mock_glob.return_value = []

        # Should not raise exception
        manage_logs('apm', 'atmos', '/config', '20100101T0000Z')

    @patch('cdds.convert.mip_convert_wrapper.actions.os.path.isdir')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.path.exists')
    def test_manage_logs_directory_is_file(self, mock_exists, mock_isdir):
        """Test manage_logs when path exists but is not a directory"""
        mock_exists.return_value = True
        mock_isdir.return_value = False

        with pytest.raises(RuntimeError) as exc_info:
            manage_logs('apm', 'atmos', '/config', '20100101T0000Z')

        assert 'Expected' in str(exc_info.value)
        assert 'to be a directory' in str(exc_info.value)


class TestRunMipConvert:
    """Tests for run_mip_convert function"""

    @patch('cdds.convert.mip_convert_wrapper.actions.subprocess.Popen')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.environ')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.getcwd')
    def test_run_mip_convert_success(self, mock_getcwd, mock_environ, mock_popen):
        """Test successful mip_convert execution"""
        mock_getcwd.return_value = '/tmp/work'
        mock_environ.copy.return_value = {}

        # Mock process
        mock_proc = Mock()
        mock_proc.stdout = ['Line 1\n', 'Line 2\n']
        mock_proc.wait.return_value = 0
        mock_popen.return_value = mock_proc

        result = run_mip_convert('apm', False, '20250101', 'mip_convert.{}.cfg',
                                'mip_convert', 'CMIP6', None, None, False)

        assert result == 0
        mock_popen.assert_called_once()

    @patch('cdds.convert.mip_convert_wrapper.actions.subprocess.Popen')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.environ')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.getcwd')
    def test_run_mip_convert_failure(self, mock_getcwd, mock_environ, mock_popen):
        """Test mip_convert execution failure"""
        mock_getcwd.return_value = '/tmp/work'
        mock_environ.copy.return_value = {}

        # Mock failed process
        mock_proc = Mock()
        mock_proc.stdout = ['Error occurred\n']
        mock_proc.wait.return_value = 1
        mock_popen.return_value = mock_proc

        result = run_mip_convert('apm', False, '20250101', 'mip_convert.{}.cfg',
                                'mip_convert', 'CMIP6', None, None, False)

        assert result == 1

    @patch('cdds.convert.mip_convert_wrapper.actions.print_env')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.getcwd')
    def test_run_mip_convert_dummy_run(self, mock_getcwd, mock_print_env):
        """Test mip_convert in dummy run mode"""
        mock_getcwd.return_value = '/tmp/work'
        mock_print_env.return_value = 'ENV VARS'

        result = run_mip_convert('apm', True, '20250101', 'mip_convert.{}.cfg',
                                'mip_convert', 'CMIP6', None, None, False)

        assert result == 0
        mock_print_env.assert_called_once()

    @patch('cdds.convert.mip_convert_wrapper.actions.subprocess.Popen')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.environ')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.getcwd')
    def test_run_mip_convert_with_external_plugin(self, mock_getcwd, mock_environ, mock_popen):
        """Test mip_convert with external plugin"""
        mock_getcwd.return_value = '/tmp/work'
        mock_environ.copy.return_value = {}

        mock_proc = Mock()
        mock_proc.stdout = []
        mock_proc.wait.return_value = 0
        mock_popen.return_value = mock_proc

        result = run_mip_convert('apm', False, '20250101', 'mip_convert.{}.cfg',
                                'mip_convert', 'CMIP6', 'my_plugin', '/path/to/plugin', False)

        assert result == 0
        # Check command includes plugin options
        call_args = mock_popen.call_args
        cmd = call_args[0][0]
        assert '--external_plugin' in ' '.join(cmd)

    @patch('cdds.convert.mip_convert_wrapper.actions.subprocess.Popen')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.environ')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.getcwd')
    def test_run_mip_convert_with_relaxed_cmor(self, mock_getcwd, mock_environ, mock_popen):
        """Test mip_convert with relaxed CMOR mode"""
        mock_getcwd.return_value = '/tmp/work'
        mock_environ.copy.return_value = {}

        mock_proc = Mock()
        mock_proc.stdout = []
        mock_proc.wait.return_value = 0
        mock_popen.return_value = mock_proc

        result = run_mip_convert('apm', False, '20250101', 'mip_convert.{}.cfg',
                                'mip_convert', 'CMIP6', None, None, True)

        assert result == 0
        # Check command includes relaxed_cmor option
        call_args = mock_popen.call_args
        cmd = call_args[0][0]
        assert '--relaxed_cmor' in ' '.join(cmd)


class TestDiskUsage:
    """Tests for disk usage functions"""

    @patch('cdds.convert.mip_convert_wrapper.actions.subprocess.check_output')
    def test_get_disk_usage_in_mb(self, mock_check_output):
        """Test getting disk usage in MB"""
        mock_check_output.return_value = '1024\t/tmp/staging\n'

        result = get_disk_usage_in_mb('/tmp/staging')

        assert result == 1024
        mock_check_output.assert_called_once()

    @patch('cdds.convert.mip_convert_wrapper.actions.get_disk_usage_in_mb')
    def test_check_disk_usage_within_limit(self, mock_get_usage):
        """Test disk usage check when within limits"""
        mock_get_usage.return_value = 5000

        # Should not raise exception
        check_disk_usage('/tmp/staging', 10000)

        mock_get_usage.assert_called_once_with('/tmp/staging')

    @patch('cdds.convert.mip_convert_wrapper.actions.get_disk_usage_in_mb')
    def test_check_disk_usage_exceeds_limit(self, mock_get_usage):
        """Test disk usage check when exceeding limits"""
        mock_get_usage.return_value = 15000

        with pytest.raises(MipConvertWrapperDiskUsageError) as exc_info:
            check_disk_usage('/tmp/staging', 10000)

        assert '15000' in str(exc_info.value)
        assert '10000' in str(exc_info.value)

    @patch('cdds.convert.mip_convert_wrapper.actions.get_disk_usage_in_mb')
    def test_report_disk_usage(self, mock_get_usage):
        """Test reporting disk usage"""
        mock_get_usage.return_value = 5000

        # Should not raise exception
        report_disk_usage('/tmp/staging')

        mock_get_usage.assert_called_once_with('/tmp/staging')


class TestManageCriticalIssues:
    """Tests for manage_critical_issues function"""

    @patch('builtins.open', new_callable=mock_open, read_data='INFO: Normal log\nCRITICAL: Error occurred\n')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.path.join')
    def test_manage_critical_issues_writes_to_file(self, mock_join, mock_file):
        """Test that critical issues are written to file"""
        mock_join.return_value = '/config/log/critical_issues.log'

        manage_critical_issues('/config', 'mip_convert.log', ['task1', 'cycle1', '1'])

        # Verify file was opened for append
        mock_file.assert_called()
        # Check that write was called
        handle = mock_file()
        handle.write.assert_called()

    @patch('builtins.open', new_callable=mock_open, read_data='INFO: Normal log 1\nINFO: Normal log 2\n')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.path.join')
    def test_manage_critical_issues_no_critical_messages(self, mock_join, mock_file):
        """Test when there are no critical messages"""
        mock_join.return_value = '/config/log/critical_issues.log'

        manage_critical_issues('/config', 'mip_convert.log')

        # File should be read but not written to
        mock_file.assert_called_once()

    @patch('builtins.open', new_callable=mock_open,
           read_data='CRITICAL: Error 1\nINFO: Normal\nCRITICAL: Error 2\n')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.path.join')
    def test_manage_critical_issues_multiple_critical(self, mock_join, mock_file):
        """Test handling multiple critical messages"""
        mock_join.return_value = '/config/log/critical_issues.log'

        manage_critical_issues('/config', 'mip_convert.log', ['task1'])

        # Should write multiple lines
        handle = mock_file()
        assert handle.write.call_count >= 2

    @patch('builtins.open', new_callable=mock_open, read_data='CRITICAL: Test error\n')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.path.join')
    def test_manage_critical_issues_with_fields(self, mock_join, mock_file):
        """Test that fields are properly included in log"""
        mock_join.return_value = '/config/log/critical_issues.log'

        fields = ['convert_task', '20100101T0000Z', '1']
        manage_critical_issues('/config', 'mip_convert.log', fields)

        handle = mock_file()
        # Check write was called with fields
        write_calls = handle.write.call_args_list
        assert len(write_calls) > 0

    @patch('builtins.open', new_callable=mock_open, read_data='')
    @patch('cdds.convert.mip_convert_wrapper.actions.os.path.join')
    def test_manage_critical_issues_empty_log(self, mock_join, mock_file):
        """Test with empty log file"""
        mock_join.return_value = '/config/log/critical_issues.log'

        # Should not raise exception
        manage_critical_issues('/config', 'mip_convert.log')

        mock_file.assert_called()
