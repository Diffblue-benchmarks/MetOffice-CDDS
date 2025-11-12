# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.lang
"""
import pytest

from cdds.extract.lang import set_language


class TestSetLanguage:
    """Test set_language function."""

    def test_returns_dict(self):
        """Test that set_language returns a dictionary."""
        result = set_language()
        assert isinstance(result, dict)

    def test_returns_non_empty_dict(self):
        """Test that the returned dictionary is not empty."""
        result = set_language()
        assert len(result) > 0

    def test_all_values_are_strings(self):
        """Test that all values in the dictionary are strings."""
        result = set_language()
        for key, value in result.items():
            assert isinstance(value, str), f"Value for key '{key}' is not a string"

    def test_all_keys_are_strings(self):
        """Test that all keys in the dictionary are strings."""
        result = set_language()
        for key in result.keys():
            assert isinstance(key, str), f"Key '{key}' is not a string"

    def test_contains_expected_script_keys(self):
        """Test that dictionary contains expected script-related keys."""
        result = set_language()
        expected_keys = [
            "script_end",
            "script_suspend",
            "script_suspend_email",
            "script_sigint",
            "script_info"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_config_keys(self):
        """Test that dictionary contains expected configuration-related keys."""
        result = set_language()
        expected_keys = [
            "config_fail",
            "config_project_fail",
            "config_project_success",
            "config_dir",
            "config_json_err"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_dbase_keys(self):
        """Test that dictionary contains expected database-related keys."""
        result = set_language()
        expected_keys = [
            "dbase_unknown",
            "dbase_connect_fail",
            "dbase_content_error"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_dir_keys(self):
        """Test that dictionary contains expected directory-related keys."""
        result = set_language()
        expected_keys = [
            "dir_success",
            "dir_exists",
            "dir_fail",
            "dir_log_fail",
            "dir_file_access_fail"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_filter_keys(self):
        """Test that dictionary contains expected filter-related keys."""
        result = set_language()
        expected_keys = [
            "filter_incomplete_stop",
            "filter_list",
            "filter_ok",
            "filter_not_ok",
            "filter_missing",
            "filter_embargo"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_request_keys(self):
        """Test that dictionary contains expected request-related keys."""
        result = set_language()
        expected_keys = [
            "request_detail",
            "data_detail",
            "request_init_error",
            "request_json_missing",
            "request_json_invalid",
            "request_already_running"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_extract_keys(self):
        """Test that dictionary contains expected extract status keys."""
        result = set_language()
        expected_keys = [
            "extract_success",
            "extract_quality",
            "extract_failed",
            "extract_suspend",
            "extract_unknown"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_stream_keys(self):
        """Test that dictionary contains expected stream-related keys."""
        result = set_language()
        expected_keys = [
            "stream_ancil",
            "stream_size_fail",
            "stream_exists_ok",
            "stream_exists_fail",
            "stream_start",
            "stream_skip",
            "stream_skip_data",
            "stream_not_selected",
            "stream_type_invalid",
            "stream_end_success",
            "stream_end_fail"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_block_keys(self):
        """Test that dictionary contains expected block-related keys."""
        result = set_language()
        expected_keys = [
            "block_start",
            "block_fail",
            "block_success"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_moose_keys(self):
        """Test that dictionary contains expected MOOSE-related keys."""
        result = set_language()
        expected_keys = [
            "moose_request",
            "moose_output",
            "moose_fail"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_cli_keys(self):
        """Test that dictionary contains expected CLI-related keys."""
        result = set_language()
        expected_keys = [
            "cli_desc",
            "cli_epilog",
            "cli_project",
            "cli_database",
            "cli_jsondb",
            "cli_requestid",
            "cli_user",
            "cli_email",
            "cli_check",
            "cli_logverbose",
            "cli_filter",
            "cli_overwrite",
            "cli_stream",
            "cli_dberror",
            "arg_settings",
            "user_settings"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_email_keys(self):
        """Test that dictionary contains expected email-related keys."""
        result = set_language()
        expected_keys = [
            "start_email_subject",
            "start_email_msg",
            "end_email_subject",
            "end_email_msg"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_validation_keys(self):
        """Test that dictionary contains expected validation-related keys."""
        result = set_language()
        expected_keys = [
            "val_title",
            "val_file_count",
            "val_file_count_error",
            "val_stash_codes_error",
            "val_nc_file_error",
            "val_type_unknown",
            "val_none",
            "val_stash_start",
            "val_stash_end",
            "val_stash_ok",
            "val_stash_reference",
            "val_ok"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_expected_variables_keys(self):
        """Test that dictionary contains expected variables-related keys."""
        result = set_language()
        expected_keys = [
            "variables_file_missing",
            "variables_file_found",
            "variables_bad_status",
            "variables_to_extract",
            "variables_not_to_extract"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_contains_logger_keys(self):
        """Test that dictionary contains expected logger-related keys."""
        result = set_language()
        expected_keys = [
            "tmplog_close"
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' not found"

    def test_format_placeholders_in_strings(self):
        """Test that strings with format placeholders can be formatted."""
        result = set_language()

        # Test a few strings with placeholders
        assert "{}" in result["script_suspend"]
        assert result["script_suspend"].format("test") == "test process suspended"

        assert "{}" in result["config_dir"]
        assert result["config_dir"].format("/path/to/config") == "configuration directory used: /path/to/config"

        assert "{}" in result["dbase_unknown"]
        assert result["dbase_unknown"].format("testdb") == "CRITICAL: database [testdb] not configured for CDDS"

    def test_multiple_calls_return_same_structure(self):
        """Test that multiple calls return dictionaries with the same keys."""
        result1 = set_language()
        result2 = set_language()

        assert result1.keys() == result2.keys()

    def test_multiple_calls_return_same_values(self):
        """Test that multiple calls return dictionaries with the same values."""
        result1 = set_language()
        result2 = set_language()

        for key in result1.keys():
            assert result1[key] == result2[key], f"Value for key '{key}' differs between calls"

    def test_no_none_values(self):
        """Test that no values in the dictionary are None."""
        result = set_language()
        for key, value in result.items():
            assert value is not None, f"Value for key '{key}' is None"

    def test_no_empty_string_values(self):
        """Test that no values in the dictionary are empty strings."""
        result = set_language()
        for key, value in result.items():
            assert value != "", f"Value for key '{key}' is an empty string"

    def test_script_end_value(self):
        """Test the specific value of script_end."""
        result = set_language()
        assert result["script_end"] == "-- script end --"

    def test_extract_success_value(self):
        """Test the specific value of extract_success."""
        result = set_language()
        assert result["extract_success"] == "complete / success"

    def test_extract_failed_value(self):
        """Test the specific value of extract_failed."""
        result = set_language()
        assert result["extract_failed"] == "failed"

    def test_all_critical_messages_contain_critical(self):
        """Test that messages intended as critical contain the word CRITICAL."""
        result = set_language()
        critical_keys = [
            "config_fail",
            "config_project_fail",
            "config_json_err",
            "dbase_unknown",
            "dbase_connect_fail",
            "dbase_content_error",
            "dir_fail",
            "dir_file_access_fail",
            "stream_size_fail",
            "stream_exists_fail",
            "stream_not_selected",
            "stream_type_invalid",
            "block_fail",
            "request_init_error",
            "request_json_missing",
            "request_json_invalid",
            "val_file_count_error",
            "val_stash_codes_error",
            "val_nc_file_error",
            "val_none",
            "variables_file_missing"
        ]

        for key in critical_keys:
            assert "CRITICAL" in result[key], f"Expected 'CRITICAL' in '{key}'"

    def test_multiline_strings_preserved(self):
        """Test that multiline strings are properly preserved."""
        result = set_language()

        # Check that multiline strings contain newlines
        multiline_keys = [
            "script_suspend_email",
            "request_detail",
            "data_detail",
            "dir_fail",
            "arg_settings",
            "user_settings",
            "start_email_msg",
            "end_email_msg",
            "variables_file_found",
            "variables_bad_status"
        ]

        for key in multiline_keys:
            assert "\n" in result[key], f"Expected newline in multiline key '{key}'"

    def test_total_number_of_keys(self):
        """Test that the dictionary has the expected number of keys."""
        result = set_language()
        # Count based on the actual implementation
        # This serves as a regression test if keys are accidentally removed
        assert len(result) >= 70, f"Expected at least 70 keys, got {len(result)}"
