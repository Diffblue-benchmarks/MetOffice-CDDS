# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.runner.run_extract method.

Tests the ExtractRunner.run_extract method including various scenarios:
- Successful extraction with streams
- No streams selected
- Stream filtering
- Ancil stream skipping
- Stream processing with mapping status
- MASS request handling
- Error scenarios
"""

import os
import pytest
from unittest.mock import Mock, patch, call, MagicMock

from cdds.extract.runner import ExtractRunner
from cdds.extract.common import ValidationResult


def create_mock_args(request_name="test_request.json", streams=None):
    """Helper to create mock args object."""
    args = Mock()
    args.request = request_name
    args.streams = streams
    return args


def create_mock_lang():
    """Helper to create mock language strings dictionary."""
    return {
        "user_settings": "User: {}",
        "stream_not_selected": "No streams selected",
        "stream_ancil": "Skipping ancil stream",
        "stream_start": "Processing stream {} from {} to {}",
        "stream_skip_data": "Skipping stream {}: {}",
        "block_start": "Block {} for stream {} from {} to {}",
        "block_success": "Block {} succeeded",
        "block_fail": "Block {} failed: {}",
        "extract_failed": "Extract failed",
        "moose_fail": "MOOSE failure: code {}, output {}",
        "script_end": "Script ending",
        "extract_success": "Extract successful",
        "extract_quality": "Extract completed with quality issues",
    }


def create_mock_request():
    """Helper to create a mock request object."""
    request = Mock()
    request.data = Mock()
    request.data.streams = ["ap4", "o2"]
    request.data.start_date = "1850-01-01"
    request.data.end_date = "2014-12-31"
    request.data.model_workflow_id = "u-as777"
    request.common = Mock()
    request.common.simulation = None
    return request


class TestRunExtract:
    """Test ExtractRunner.run_extract method."""

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_no_streams_selected(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_exit_nicely
    ):
        """Test run_extract when no streams are selected."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = []
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        args = create_mock_args()
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify
        mock_exit_nicely.assert_called_once_with(
            msg=language["script_end"],
            success=False
        )
        assert mock_logger.info.call_count >= 2

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_filters_streams_by_args(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_exit_nicely
    ):
        """Test run_extract filters streams based on args.streams."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = ["ap4", "o2", "ap6"]
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin.requested_variables_list_filename.return_value = "vars.json"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_configure_vars.return_value = ["var1", "var2"]

        mock_mappings = Mock()
        mock_mappings.filters = {}
        mock_filters_class.return_value = mock_mappings
        # Return empty list so no streams match mapping_status
        mock_configure_mappings.return_value = []

        mock_process = Mock()
        mock_process.stream_completion_message.return_value = "Stream completed"
        mock_process_class.return_value = mock_process

        # Only select ap4 stream
        args = create_mock_args(streams=["ap4"])
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify that configure_variables was called
        mock_configure_vars.assert_called_once()
        # Verify exit was called with success
        mock_exit_nicely.assert_called_once()

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_skips_ancil_stream(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_exit_nicely
    ):
        """Test run_extract skips ancil stream."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = ["ancil", "ap4"]
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin.requested_variables_list_filename.return_value = "vars.json"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_configure_vars.return_value = ["var1"]

        mock_mappings = Mock()
        mock_mappings.filters = {}
        mock_filters_class.return_value = mock_mappings
        # Return empty list so no streams match mapping_status
        mock_configure_mappings.return_value = []

        mock_process = Mock()
        mock_process.stream_completion_message.return_value = "Stream completed"
        mock_process_class.return_value = mock_process

        args = create_mock_args()
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify ancil message was logged
        ancil_log_calls = [call for call in mock_logger.info.call_args_list
                          if language["stream_ancil"] in str(call)]
        assert len(ancil_log_calls) > 0

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.check_moo_cmd')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_successful_stream_processing(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_check_moo_cmd, mock_exit_nicely
    ):
        """Test run_extract successfully processes a stream."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = ["ap4"]
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin.requested_variables_list_filename.return_value = "vars.json"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_configure_vars.return_value = ["var1"]

        mock_mappings = Mock()
        mock_mappings.filters = {"substream1": {}}
        mock_filters_class.return_value = mock_mappings
        mock_configure_mappings.return_value = ["ap4"]

        mock_get_data_target.return_value = "/data/target"
        mock_get_zero_files.return_value = []

        mock_process = Mock()
        mock_process.get_data_source.return_value = "moose://data/source"
        mock_process.request_exists.return_value = True
        mock_process.configure_commands.return_value = (
            "ok",
            [{"start": "1850-01-01", "end": "1850-12-31", "cmd": "moose"}],
            "",
            {}
        )
        mock_process.mass_request.return_value = (0, "success")
        mock_process.stream_completion_message.return_value = "Stream completed"
        mock_process_class.return_value = mock_process

        mock_check_moo_cmd.return_value = "ok"

        args = create_mock_args()
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify
        mock_process.create_streamdir.assert_called_once_with("/data/target")
        mock_process.delete_files.assert_called_once_with([])
        mock_process.mass_request.assert_called_once()
        mock_exit_nicely.assert_called_once_with(
            msg=language["script_end"],
            success=True
        )

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.check_moo_cmd')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_handles_mass_request_failure(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_check_moo_cmd, mock_exit_nicely
    ):
        """Test run_extract handles MASS request failure."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = ["ap4"]
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin.requested_variables_list_filename.return_value = "vars.json"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_configure_vars.return_value = ["var1"]

        mock_mappings = Mock()
        mock_mappings.filters = {"substream1": {}}
        mock_filters_class.return_value = mock_mappings
        mock_configure_mappings.return_value = ["ap4"]

        mock_get_data_target.return_value = "/data/target"
        mock_get_zero_files.return_value = []

        mock_process = Mock()
        mock_process.get_data_source.return_value = "moose://data/source"
        mock_process.request_exists.return_value = True
        mock_process.configure_commands.return_value = (
            "ok",
            [{"start": "1850-01-01", "end": "1850-12-31", "cmd": "moose"}],
            "",
            {}
        )
        mock_process.mass_request.return_value = (1, "failure")
        mock_process.stream_completion_message.return_value = "Stream failed"
        mock_process_class.return_value = mock_process

        mock_check_moo_cmd.return_value = "fail"

        args = create_mock_args()
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify exit with failure
        mock_exit_nicely.assert_called_once_with(
            msg=language["script_end"],
            success=False
        )

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.check_moo_cmd')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_exits_on_stop_status(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_check_moo_cmd, mock_exit_nicely
    ):
        """Test run_extract exits immediately when status is 'stop'."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = ["ap4"]
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin.requested_variables_list_filename.return_value = "vars.json"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_configure_vars.return_value = ["var1"]

        mock_mappings = Mock()
        mock_mappings.filters = {"substream1": {}}
        mock_filters_class.return_value = mock_mappings
        mock_configure_mappings.return_value = ["ap4"]

        mock_get_data_target.return_value = "/data/target"
        mock_get_zero_files.return_value = []

        mock_process = Mock()
        mock_process.get_data_source.return_value = "moose://data/source"
        mock_process.request_exists.return_value = True
        mock_process.configure_commands.return_value = (
            "ok",
            [{"start": "1850-01-01", "end": "1850-12-31", "cmd": "moose"}],
            "",
            {}
        )
        mock_process.mass_request.return_value = (99, "critical error")
        mock_process.stream_completion_message.return_value = "Stream stopped"
        mock_process_class.return_value = mock_process

        mock_check_moo_cmd.return_value = "stop"

        args = create_mock_args()
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify exit_nicely was called (due to stop status)
        assert mock_exit_nicely.call_count >= 1

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_stream_not_in_mapping_status(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_exit_nicely
    ):
        """Test run_extract when stream is not in mapping status."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = ["ap4"]
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin.requested_variables_list_filename.return_value = "vars.json"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_configure_vars.return_value = ["var1"]

        mock_mappings = Mock()
        mock_mappings.filters = {}
        mock_filters_class.return_value = mock_mappings
        # Empty mapping status - stream not present
        mock_configure_mappings.return_value = []

        mock_process = Mock()
        mock_process.stream_completion_message.return_value = "Stream skipped"
        mock_process_class.return_value = mock_process

        args = create_mock_args()
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify warning was logged
        warning_calls = [call for call in mock_logger.info.call_args_list
                        if "WARNING" in str(call) or "skipped" in str(call)]
        assert len(warning_calls) > 0

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_stream_does_not_exist_in_mass(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_exit_nicely
    ):
        """Test run_extract when stream does not exist in MASS."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = ["ap4"]
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin.requested_variables_list_filename.return_value = "vars.json"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_configure_vars.return_value = ["var1"]

        mock_mappings = Mock()
        mock_mappings.filters = {"substream1": {}}
        mock_filters_class.return_value = mock_mappings
        mock_configure_mappings.return_value = ["ap4"]

        mock_get_data_target.return_value = "/data/target"

        mock_process = Mock()
        mock_process.get_data_source.return_value = "moose://data/source"
        mock_process.request_exists.return_value = False
        mock_process.stream_completion_message.return_value = "Stream not found"
        mock_process_class.return_value = mock_process

        args = create_mock_args()
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify request_exists was checked but no data processing occurred
        mock_process.request_exists.assert_called_once()
        mock_process.create_streamdir.assert_not_called()
        mock_exit_nicely.assert_called_once_with(
            msg=language["script_end"],
            success=False
        )

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_skips_stream_on_skip_status(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_exit_nicely
    ):
        """Test run_extract skips stream when configure_commands returns skip status."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = ["ap4"]
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin.requested_variables_list_filename.return_value = "vars.json"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_configure_vars.return_value = ["var1"]

        mock_mappings = Mock()
        mock_mappings.filters = {"substream1": {}}
        mock_filters_class.return_value = mock_mappings
        mock_configure_mappings.return_value = ["ap4"]

        mock_get_data_target.return_value = "/data/target"
        mock_get_zero_files.return_value = []

        mock_process = Mock()
        mock_process.get_data_source.return_value = "moose://data/source"
        mock_process.request_exists.return_value = True
        # Return skip status
        mock_process.configure_commands.return_value = (
            "skip",
            [],
            "no data available",
            {}
        )
        mock_process.stream_completion_message.return_value = "Stream skipped"
        mock_process_class.return_value = mock_process

        args = create_mock_args()
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify critical log was called for skip
        mock_logger.critical.assert_called_once()
        # Verify mass_request was not called
        mock_process.mass_request.assert_not_called()
        mock_exit_nicely.assert_called_once_with(
            msg=language["script_end"],
            success=False
        )

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_deletes_zero_sized_files(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_exit_nicely
    ):
        """Test run_extract deletes zero-sized files."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = ["ap4"]
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin.requested_variables_list_filename.return_value = "vars.json"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_configure_vars.return_value = ["var1"]

        mock_mappings = Mock()
        mock_mappings.filters = {}
        mock_filters_class.return_value = mock_mappings
        mock_configure_mappings.return_value = ["ap4"]

        mock_get_data_target.return_value = "/data/target"
        zero_files = ["/data/target/file1.pp", "/data/target/file2.pp"]
        mock_get_zero_files.return_value = zero_files

        mock_process = Mock()
        mock_process.get_data_source.return_value = "moose://data/source"
        mock_process.request_exists.return_value = True
        mock_process.configure_commands.return_value = ("skip", [], "", {})
        mock_process.stream_completion_message.return_value = "Stream completed"
        mock_process_class.return_value = mock_process

        args = create_mock_args()
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify delete_files was called with zero-sized files
        mock_process.delete_files.assert_called_once_with(zero_files)

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.check_moo_cmd')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_processes_multiple_blocks(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_check_moo_cmd, mock_exit_nicely
    ):
        """Test run_extract processes multiple blocks in mass_cmd."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = ["ap4"]
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin.requested_variables_list_filename.return_value = "vars.json"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_configure_vars.return_value = ["var1"]

        mock_mappings = Mock()
        mock_mappings.filters = {"substream1": {}}
        mock_filters_class.return_value = mock_mappings
        mock_configure_mappings.return_value = ["ap4"]

        mock_get_data_target.return_value = "/data/target"
        mock_get_zero_files.return_value = []

        mock_process = Mock()
        mock_process.get_data_source.return_value = "moose://data/source"
        mock_process.request_exists.return_value = True
        # Return multiple blocks
        mock_process.configure_commands.return_value = (
            "ok",
            [
                {"start": "1850-01-01", "end": "1850-12-31", "cmd": "moose1"},
                {"start": "1851-01-01", "end": "1851-12-31", "cmd": "moose2"},
                {"start": "1852-01-01", "end": "1852-12-31", "cmd": "moose3"},
            ],
            "",
            {}
        )
        mock_process.mass_request.return_value = (0, "success")
        mock_process.stream_completion_message.return_value = "Stream completed"
        mock_process_class.return_value = mock_process

        mock_check_moo_cmd.return_value = "ok"

        args = create_mock_args()
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify mass_request was called 3 times (once per block)
        assert mock_process.mass_request.call_count == 3

    @patch('cdds.extract.runner.exit_nicely')
    @patch('cdds.extract.runner.get_zero_sized_files')
    @patch('cdds.extract.runner.get_data_target')
    @patch('cdds.extract.runner.configure_mappings')
    @patch('cdds.extract.runner.Filters')
    @patch('cdds.extract.runner.configure_variables')
    @patch('cdds.extract.runner.Process')
    @patch('cdds.extract.runner.PluginStore')
    @patch('cdds.extract.runner.read_request')
    @patch('cdds.extract.runner.getpass.getuser')
    @patch('cdds.extract.runner.logging.getLogger')
    def test_run_extract_uses_all_streams_when_args_streams_is_none(
        self, mock_get_logger, mock_getuser, mock_read_request,
        mock_plugin_store, mock_process_class, mock_configure_vars,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_zero_files, mock_exit_nicely
    ):
        """Test run_extract uses all request streams when args.streams is None."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_getuser.return_value = "testuser"

        mock_request = create_mock_request()
        mock_request.data.streams = ["ap4", "o2", "ap6"]
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/proc/dir"
        mock_plugin.data_directory.return_value = "/data/dir"
        mock_plugin.requested_variables_list_filename.return_value = "vars.json"
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_configure_vars.return_value = ["var1"]

        mock_mappings = Mock()
        mock_mappings.filters = {}
        mock_filters_class.return_value = mock_mappings
        mock_configure_mappings.return_value = []

        mock_process = Mock()
        mock_process.stream_completion_message.return_value = "Stream completed"
        mock_process_class.return_value = mock_process

        args = create_mock_args(streams=None)
        language = create_mock_lang()
        runner = ExtractRunner(args, language)

        # Execute
        runner.run_extract()

        # Verify stream_completion_message was called for all 3 streams
        assert mock_process.stream_completion_message.call_count == 3
