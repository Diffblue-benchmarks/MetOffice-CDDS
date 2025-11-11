"""
Tests for cdds.common.request.rose_suite.suite_info.load_rose_suite_info function.

This module tests the load_rose_suite_info function which:
- Loads rose suite info from SVN URL
- Writes data to a temp file
- Loads suite info from the temp file
- Loads the appropriate plugin based on mip-era
- Returns a RoseSuiteInfo object
"""

import pytest
from unittest.mock import Mock, patch, MagicMock, call
import tempfile
import os

from cdds.common.request.rose_suite.suite_info import (
    load_rose_suite_info,
    RoseSuiteArguments,
    RoseSuiteInfo
)


class TestLoadRoseSuiteInfo:
    """Tests for the load_rose_suite_info function."""

    def test_load_rose_suite_info_basic_cmip6(self):
        """Test load_rose_suite_info with basic CMIP6 configuration."""
        svn_url = "https://example.com/rose-suite.info"
        arguments = RoseSuiteArguments()

        svn_output = """[info]
mip-era=CMIP6
experiment-id=piControl
start-date=1850-01-01
end-date=1950-01-01
"""

        with patch('cdds.common.request.rose_suite.suite_info.run_command') as mock_run_command, \
             patch('cdds.common.request.rose_suite.suite_info.write_into_temp_file') as mock_write_temp, \
             patch('cdds.common.request.rose_suite.suite_info.load_suite_info_from_file') as mock_load_file, \
             patch('cdds.common.request.rose_suite.suite_info.delete_file') as mock_delete, \
             patch('cdds.common.request.rose_suite.suite_info.load_plugin') as mock_load_plugin:

            mock_run_command.return_value = svn_output
            mock_write_temp.return_value = '/tmp/temp_file'
            mock_load_file.return_value = {
                'mip-era': 'CMIP6',
                'experiment-id': 'piControl',
                'start-date': '1850-01-01',
                'end-date': '1950-01-01'
            }

            result = load_rose_suite_info(svn_url, arguments)

            # Verify the SVN command was called correctly
            mock_run_command.assert_called_once_with(['svn', 'cat', svn_url])

            # Verify temp file operations
            mock_write_temp.assert_called_once_with(svn_output)
            mock_load_file.assert_called_once_with('/tmp/temp_file')
            mock_delete.assert_called_once_with('/tmp/temp_file')

            # Verify plugin was loaded with correct mip-era
            mock_load_plugin.assert_called_once_with('CMIP6', '', '')

            # Verify result is a RoseSuiteInfo object with correct data
            assert isinstance(result, RoseSuiteInfo)
            assert result.data['mip-era'] == 'CMIP6'
            assert result.data['experiment-id'] == 'piControl'

    def test_load_rose_suite_info_with_external_plugin(self):
        """Test load_rose_suite_info with external plugin configuration."""
        svn_url = "https://example.com/rose-suite.info"
        arguments = RoseSuiteArguments()
        arguments.external_plugin = 'my.custom.plugin'
        arguments.external_plugin_location = '/path/to/plugin'

        svn_output = "[info]\nmip-era=CUSTOM"

        with patch('cdds.common.request.rose_suite.suite_info.run_command') as mock_run_command, \
             patch('cdds.common.request.rose_suite.suite_info.write_into_temp_file') as mock_write_temp, \
             patch('cdds.common.request.rose_suite.suite_info.load_suite_info_from_file') as mock_load_file, \
             patch('cdds.common.request.rose_suite.suite_info.delete_file') as mock_delete, \
             patch('cdds.common.request.rose_suite.suite_info.load_plugin') as mock_load_plugin:

            mock_run_command.return_value = svn_output
            mock_write_temp.return_value = '/tmp/temp_file2'
            mock_load_file.return_value = {'mip-era': 'CUSTOM'}

            result = load_rose_suite_info(svn_url, arguments)

            # Verify plugin was loaded with external plugin info
            mock_load_plugin.assert_called_once_with('CUSTOM', 'my.custom.plugin', '/path/to/plugin')

            assert isinstance(result, RoseSuiteInfo)
            assert result.data['mip-era'] == 'CUSTOM'

    def test_load_rose_suite_info_default_mip_era(self):
        """Test load_rose_suite_info uses CMIP6 as default when mip-era not specified."""
        svn_url = "https://example.com/rose-suite.info"
        arguments = RoseSuiteArguments()

        svn_output = "[info]\nexperiment-id=piControl"

        with patch('cdds.common.request.rose_suite.suite_info.run_command') as mock_run_command, \
             patch('cdds.common.request.rose_suite.suite_info.write_into_temp_file') as mock_write_temp, \
             patch('cdds.common.request.rose_suite.suite_info.load_suite_info_from_file') as mock_load_file, \
             patch('cdds.common.request.rose_suite.suite_info.delete_file') as mock_delete, \
             patch('cdds.common.request.rose_suite.suite_info.load_plugin') as mock_load_plugin:

            mock_run_command.return_value = svn_output
            mock_write_temp.return_value = '/tmp/temp_file3'
            mock_load_file.return_value = {'experiment-id': 'piControl'}

            result = load_rose_suite_info(svn_url, arguments)

            # Verify plugin was loaded with default CMIP6
            mock_load_plugin.assert_called_once_with('CMIP6', '', '')

            assert isinstance(result, RoseSuiteInfo)

    def test_load_rose_suite_info_cmip6_plus(self):
        """Test load_rose_suite_info with CMIP6Plus configuration."""
        svn_url = "https://example.com/rose-suite.info"
        arguments = RoseSuiteArguments()

        svn_output = "[info]\nmip-era=CMIP6Plus"

        with patch('cdds.common.request.rose_suite.suite_info.run_command') as mock_run_command, \
             patch('cdds.common.request.rose_suite.suite_info.write_into_temp_file') as mock_write_temp, \
             patch('cdds.common.request.rose_suite.suite_info.load_suite_info_from_file') as mock_load_file, \
             patch('cdds.common.request.rose_suite.suite_info.delete_file') as mock_delete, \
             patch('cdds.common.request.rose_suite.suite_info.load_plugin') as mock_load_plugin:

            mock_run_command.return_value = svn_output
            mock_write_temp.return_value = '/tmp/temp_file4'
            mock_load_file.return_value = {'mip-era': 'CMIP6Plus'}

            result = load_rose_suite_info(svn_url, arguments)

            mock_load_plugin.assert_called_once_with('CMIP6Plus', '', '')
            assert result.data['mip-era'] == 'CMIP6Plus'

    def test_load_rose_suite_info_complex_data(self):
        """Test load_rose_suite_info with complex rose suite data."""
        svn_url = "https://example.com/rose-suite.info"
        arguments = RoseSuiteArguments()

        svn_output = """[info]
mip-era=CMIP6
experiment-id=historical
start-date=1850-01-01
end-date=2014-12-31
parent-experiment-id=piControl
branch-date=1850-01-01
source-type=AOGCM
license=CC BY 4.0
"""

        with patch('cdds.common.request.rose_suite.suite_info.run_command') as mock_run_command, \
             patch('cdds.common.request.rose_suite.suite_info.write_into_temp_file') as mock_write_temp, \
             patch('cdds.common.request.rose_suite.suite_info.load_suite_info_from_file') as mock_load_file, \
             patch('cdds.common.request.rose_suite.suite_info.delete_file') as mock_delete, \
             patch('cdds.common.request.rose_suite.suite_info.load_plugin') as mock_load_plugin:

            mock_run_command.return_value = svn_output
            mock_write_temp.return_value = '/tmp/temp_file5'
            mock_load_file.return_value = {
                'mip-era': 'CMIP6',
                'experiment-id': 'historical',
                'start-date': '1850-01-01',
                'end-date': '2014-12-31',
                'parent-experiment-id': 'piControl',
                'branch-date': '1850-01-01',
                'source-type': 'AOGCM',
                'license': 'CC BY 4.0'
            }

            result = load_rose_suite_info(svn_url, arguments)

            assert isinstance(result, RoseSuiteInfo)
            assert result.data['experiment-id'] == 'historical'
            assert result.data['parent-experiment-id'] == 'piControl'
            assert result.data['source-type'] == 'AOGCM'
            assert result.data['license'] == 'CC BY 4.0'

    def test_load_rose_suite_info_temp_file_cleanup(self):
        """Test that temporary file is always deleted even if plugin load fails."""
        svn_url = "https://example.com/rose-suite.info"
        arguments = RoseSuiteArguments()

        svn_output = "[info]\nmip-era=INVALID_MIP"

        with patch('cdds.common.request.rose_suite.suite_info.run_command') as mock_run_command, \
             patch('cdds.common.request.rose_suite.suite_info.write_into_temp_file') as mock_write_temp, \
             patch('cdds.common.request.rose_suite.suite_info.load_suite_info_from_file') as mock_load_file, \
             patch('cdds.common.request.rose_suite.suite_info.delete_file') as mock_delete, \
             patch('cdds.common.request.rose_suite.suite_info.load_plugin') as mock_load_plugin:

            mock_run_command.return_value = svn_output
            mock_write_temp.return_value = '/tmp/temp_file6'
            mock_load_file.return_value = {'mip-era': 'INVALID_MIP'}
            mock_load_plugin.side_effect = Exception("Plugin not found")

            # The function should still complete the temp file cleanup
            # before raising the exception
            with pytest.raises(Exception, match="Plugin not found"):
                load_rose_suite_info(svn_url, arguments)

            # Verify temp file was deleted before exception propagated
            mock_delete.assert_called_once_with('/tmp/temp_file6')

    def test_load_rose_suite_info_empty_external_plugin_args(self):
        """Test load_rose_suite_info with empty external plugin arguments."""
        svn_url = "https://example.com/rose-suite.info"
        arguments = RoseSuiteArguments()
        # Default values are empty strings

        svn_output = "[info]\nmip-era=CMIP6"

        with patch('cdds.common.request.rose_suite.suite_info.run_command') as mock_run_command, \
             patch('cdds.common.request.rose_suite.suite_info.write_into_temp_file') as mock_write_temp, \
             patch('cdds.common.request.rose_suite.suite_info.load_suite_info_from_file') as mock_load_file, \
             patch('cdds.common.request.rose_suite.suite_info.delete_file') as mock_delete, \
             patch('cdds.common.request.rose_suite.suite_info.load_plugin') as mock_load_plugin:

            mock_run_command.return_value = svn_output
            mock_write_temp.return_value = '/tmp/temp_file7'
            mock_load_file.return_value = {'mip-era': 'CMIP6'}

            result = load_rose_suite_info(svn_url, arguments)

            # Verify empty strings are passed for external plugin
            mock_load_plugin.assert_called_once_with('CMIP6', '', '')

    def test_load_rose_suite_info_various_mip_eras(self):
        """Test load_rose_suite_info with various MIP era values."""
        test_cases = [
            ('CMIP5', 'CMIP5'),
            ('CMIP6', 'CMIP6'),
            ('CMIP6Plus', 'CMIP6Plus'),
            ('CORDEX', 'CORDEX'),
            ('GCModelDev', 'GCModelDev'),
        ]

        for mip_era, expected_plugin_arg in test_cases:
            svn_url = f"https://example.com/{mip_era}.info"
            arguments = RoseSuiteArguments()

            svn_output = f"[info]\nmip-era={mip_era}"

            with patch('cdds.common.request.rose_suite.suite_info.run_command') as mock_run_command, \
                 patch('cdds.common.request.rose_suite.suite_info.write_into_temp_file') as mock_write_temp, \
                 patch('cdds.common.request.rose_suite.suite_info.load_suite_info_from_file') as mock_load_file, \
                 patch('cdds.common.request.rose_suite.suite_info.delete_file') as mock_delete, \
                 patch('cdds.common.request.rose_suite.suite_info.load_plugin') as mock_load_plugin:

                mock_run_command.return_value = svn_output
                mock_write_temp.return_value = f'/tmp/temp_{mip_era}'
                mock_load_file.return_value = {'mip-era': mip_era}

                result = load_rose_suite_info(svn_url, arguments)

                mock_load_plugin.assert_called_once_with(expected_plugin_arg, '', '')
                assert result.data['mip-era'] == mip_era

    def test_load_rose_suite_info_svn_command_construction(self):
        """Test that the SVN command is constructed correctly."""
        svn_url = "https://example.com/svn/roses-u/a/b/c/d/e/rose-suite.info"
        arguments = RoseSuiteArguments()

        svn_output = "[info]\nmip-era=CMIP6"

        with patch('cdds.common.request.rose_suite.suite_info.run_command') as mock_run_command, \
             patch('cdds.common.request.rose_suite.suite_info.write_into_temp_file') as mock_write_temp, \
             patch('cdds.common.request.rose_suite.suite_info.load_suite_info_from_file') as mock_load_file, \
             patch('cdds.common.request.rose_suite.suite_info.delete_file') as mock_delete, \
             patch('cdds.common.request.rose_suite.suite_info.load_plugin') as mock_load_plugin:

            mock_run_command.return_value = svn_output
            mock_write_temp.return_value = '/tmp/temp_file'
            mock_load_file.return_value = {'mip-era': 'CMIP6'}

            load_rose_suite_info(svn_url, arguments)

            # Verify exact command structure
            expected_command = ['svn', 'cat', svn_url]
            mock_run_command.assert_called_once_with(expected_command)

    def test_load_rose_suite_info_preserves_all_suite_info_fields(self):
        """Test that all fields from suite_info are preserved in RoseSuiteInfo."""
        svn_url = "https://example.com/rose-suite.info"
        arguments = RoseSuiteArguments()

        suite_info_data = {
            'mip-era': 'CMIP6',
            'experiment-id': 'piControl',
            'start-date': '1850-01-01',
            'end-date': '1950-01-01',
            'parent-experiment-id': 'no parent',
            'branch-date': '1850-01-01',
            'source-type': 'AOGCM',
            'license': 'CC BY 4.0',
            'custom-field-1': 'value1',
            'custom-field-2': 'value2',
        }

        with patch('cdds.common.request.rose_suite.suite_info.run_command') as mock_run_command, \
             patch('cdds.common.request.rose_suite.suite_info.write_into_temp_file') as mock_write_temp, \
             patch('cdds.common.request.rose_suite.suite_info.load_suite_info_from_file') as mock_load_file, \
             patch('cdds.common.request.rose_suite.suite_info.delete_file') as mock_delete, \
             patch('cdds.common.request.rose_suite.suite_info.load_plugin') as mock_load_plugin:

            mock_run_command.return_value = "[info]"
            mock_write_temp.return_value = '/tmp/temp_file'
            mock_load_file.return_value = suite_info_data

            result = load_rose_suite_info(svn_url, arguments)

            # Verify all fields are preserved
            for key, value in suite_info_data.items():
                assert key in result.data
                assert result.data[key] == value

    def test_load_rose_suite_info_call_order(self):
        """Test that functions are called in the correct order."""
        svn_url = "https://example.com/rose-suite.info"
        arguments = RoseSuiteArguments()

        svn_output = "[info]\nmip-era=CMIP6"

        call_order = []

        def track_run_command(*args, **kwargs):
            call_order.append('run_command')
            return svn_output

        def track_write_temp(*args, **kwargs):
            call_order.append('write_temp')
            return '/tmp/temp'

        def track_load_file(*args, **kwargs):
            call_order.append('load_file')
            return {'mip-era': 'CMIP6'}

        def track_delete(*args, **kwargs):
            call_order.append('delete')

        def track_load_plugin(*args, **kwargs):
            call_order.append('load_plugin')

        with patch('cdds.common.request.rose_suite.suite_info.run_command', side_effect=track_run_command), \
             patch('cdds.common.request.rose_suite.suite_info.write_into_temp_file', side_effect=track_write_temp), \
             patch('cdds.common.request.rose_suite.suite_info.load_suite_info_from_file', side_effect=track_load_file), \
             patch('cdds.common.request.rose_suite.suite_info.delete_file', side_effect=track_delete), \
             patch('cdds.common.request.rose_suite.suite_info.load_plugin', side_effect=track_load_plugin):

            load_rose_suite_info(svn_url, arguments)

            # Verify correct order of operations
            expected_order = ['run_command', 'write_temp', 'load_file', 'delete', 'load_plugin']
            assert call_order == expected_order
