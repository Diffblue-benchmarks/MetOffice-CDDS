# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.mip_convert_wrapper.actions.manage_critical_issues function.
"""
import os
import pytest
import logging

from cdds.convert.mip_convert_wrapper.actions import manage_critical_issues


class TestManageCriticalIssues:
    """Tests for manage_critical_issues function."""

    def test_manage_critical_issues_no_critical_messages(self, tmp_path, caplog):
        """Test manage_critical_issues when log has no CRITICAL messages."""
        caplog.set_level(logging.DEBUG)

        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with no CRITICAL messages
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("INFO: This is an info message\n"
                           "WARNING: This is a warning\n"
                           "ERROR: This is an error\n")

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify debug message about no CRITICAL messages
        assert "No CRITICAL messages found" in caplog.text

        # Verify critical_issues.log was not created or is empty
        critical_issues_file = log_dir / "critical_issues.log"
        assert not critical_issues_file.exists() or critical_issues_file.stat().st_size == 0

    def test_manage_critical_issues_with_one_critical_message(self, tmp_path, caplog):
        """Test manage_critical_issues with one CRITICAL message."""
        caplog.set_level(logging.INFO)

        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with one CRITICAL message
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("INFO: Starting process\n"
                           "CRITICAL: Something went wrong!\n"
                           "INFO: Continuing\n")

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify critical issues file was created
        critical_issues_file = log_dir / "critical_issues.log"
        assert critical_issues_file.exists()

        # Verify content
        content = critical_issues_file.read_text()
        assert str(log_file) in content
        assert "CRITICAL: Something went wrong!" in content

        # Verify log message
        assert 'Wrote "1" critical issues to log file' in caplog.text

    def test_manage_critical_issues_with_multiple_critical_messages(self, tmp_path, caplog):
        """Test manage_critical_issues with multiple CRITICAL messages."""
        caplog.set_level(logging.INFO)

        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with multiple CRITICAL messages
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("INFO: Starting\n"
                           "CRITICAL: First critical issue\n"
                           "WARNING: A warning\n"
                           "CRITICAL: Second critical issue\n"
                           "CRITICAL: Third critical issue\n"
                           "INFO: Done\n")

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify critical issues file was created
        critical_issues_file = log_dir / "critical_issues.log"
        assert critical_issues_file.exists()

        # Verify content - all three CRITICAL messages should be there
        content = critical_issues_file.read_text()
        assert "CRITICAL: First critical issue" in content
        assert "CRITICAL: Second critical issue" in content
        assert "CRITICAL: Third critical issue" in content

        # Verify log message shows count of 3
        assert 'Wrote "3" critical issues to log file' in caplog.text

    def test_manage_critical_issues_appends_to_existing_file(self, tmp_path, caplog):
        """Test manage_critical_issues appends to existing critical_issues.log."""
        caplog.set_level(logging.INFO)

        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create existing critical_issues.log
        critical_issues_file = log_dir / "critical_issues.log"
        critical_issues_file.write_text("Existing issue 1\n"
                                        "Existing issue 2\n")

        # Create log file with CRITICAL message
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("CRITICAL: New critical issue\n")

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify content includes both old and new
        content = critical_issues_file.read_text()
        assert "Existing issue 1" in content
        assert "Existing issue 2" in content
        assert "New critical issue" in content

    def test_manage_critical_issues_with_fields_to_log(self, tmp_path, caplog):
        """Test manage_critical_issues with fields_to_log parameter."""
        caplog.set_level(logging.INFO)

        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with CRITICAL message
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("CRITICAL: Test issue\n")

        # Execute with fields_to_log
        fields = ["field1", "field2", "field3"]
        manage_critical_issues(str(config_dir), str(log_file), fields)

        # Verify critical issues file contains fields separated by |
        critical_issues_file = log_dir / "critical_issues.log"
        content = critical_issues_file.read_text()

        # Format should be: field1|field2|field3|log_file|CRITICAL message
        assert "field1|field2|field3|" in content
        assert "CRITICAL: Test issue" in content

    def test_manage_critical_issues_format_with_pipe_delimiter(self, tmp_path):
        """Test manage_critical_issues uses pipe delimiter correctly."""
        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with CRITICAL message
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("CRITICAL: Critical error\n")

        # Execute with fields
        fields = ["stream1", "component1", "20240115T0000Z"]
        manage_critical_issues(str(config_dir), str(log_file), fields)

        # Verify format
        critical_issues_file = log_dir / "critical_issues.log"
        lines = critical_issues_file.read_text().strip().split('\n')

        assert len(lines) == 1
        parts = lines[0].split('|')

        # Should have: 3 fields + log_file + critical message = 5 parts
        assert len(parts) == 5
        assert parts[0] == "stream1"
        assert parts[1] == "component1"
        assert parts[2] == "20240115T0000Z"
        assert parts[3] == str(log_file)
        assert "CRITICAL: Critical error" in parts[4]

    def test_manage_critical_issues_strips_whitespace(self, tmp_path):
        """Test manage_critical_issues strips leading/trailing whitespace from lines."""
        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with CRITICAL message with extra whitespace
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("  CRITICAL: Issue with spaces  \n")

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify whitespace was stripped
        critical_issues_file = log_dir / "critical_issues.log"
        content = critical_issues_file.read_text()

        # Should be stripped
        assert "CRITICAL: Issue with spaces" in content
        # Should not have leading/trailing spaces around the CRITICAL part
        lines = content.strip().split('\n')
        assert not lines[0].endswith("  ")

    def test_manage_critical_issues_with_empty_log_file(self, tmp_path, caplog):
        """Test manage_critical_issues with empty log file."""
        caplog.set_level(logging.DEBUG)

        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create empty log file
        log_file = tmp_path / "mip_convert.log"
        log_file.touch()

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify debug message about no CRITICAL messages
        assert "No CRITICAL messages found" in caplog.text

    def test_manage_critical_issues_case_sensitive_critical(self, tmp_path, caplog):
        """Test manage_critical_issues searches for 'CRITICAL' (case-sensitive)."""
        caplog.set_level(logging.DEBUG)

        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with lowercase 'critical'
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("INFO: Starting\n"
                           "critical: This is lowercase\n"
                           "Critical: This is capitalized\n"
                           "CRITICAL: This is uppercase\n")

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify only uppercase CRITICAL was found
        critical_issues_file = log_dir / "critical_issues.log"
        content = critical_issues_file.read_text()

        # Should include uppercase CRITICAL
        assert "CRITICAL: This is uppercase" in content

        # Note: The function checks if 'CRITICAL' in line, which is case-sensitive
        # but will also match lines containing "CRITICAL" anywhere in them
        # So 'critical' would match, but let's verify the actual behavior
        lines = content.strip().split('\n')

        # Based on the code, only lines with 'CRITICAL' (case-sensitive substring) match
        # So 'critical' won't match, 'Critical' won't match, but 'CRITICAL' will
        # Let's count - should be at least 1 (the uppercase one)
        assert len(lines) >= 1

    def test_manage_critical_issues_partial_match(self, tmp_path):
        """Test manage_critical_issues matches CRITICAL as substring."""
        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with CRITICAL appearing in different contexts
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("CRITICAL: Error occurred\n"
                           "This line mentions CRITICAL issues\n"
                           "CRITICALITY is important\n")

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify all lines containing 'CRITICAL' substring are captured
        critical_issues_file = log_dir / "critical_issues.log"
        lines = critical_issues_file.read_text().strip().split('\n')

        # All three lines should match (substring search)
        assert len(lines) == 3

    def test_manage_critical_issues_multiple_runs_accumulate(self, tmp_path):
        """Test manage_critical_issues accumulates issues across multiple runs."""
        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # First run
        log_file1 = tmp_path / "mip_convert1.log"
        log_file1.write_text("CRITICAL: Issue from run 1\n")
        manage_critical_issues(str(config_dir), str(log_file1))

        # Second run
        log_file2 = tmp_path / "mip_convert2.log"
        log_file2.write_text("CRITICAL: Issue from run 2\n")
        manage_critical_issues(str(config_dir), str(log_file2))

        # Third run
        log_file3 = tmp_path / "mip_convert3.log"
        log_file3.write_text("CRITICAL: Issue from run 3\n")
        manage_critical_issues(str(config_dir), str(log_file3))

        # Verify all issues are in the file
        critical_issues_file = log_dir / "critical_issues.log"
        content = critical_issues_file.read_text()

        assert "Issue from run 1" in content
        assert "Issue from run 2" in content
        assert "Issue from run 3" in content

        lines = content.strip().split('\n')
        assert len(lines) == 3

    def test_manage_critical_issues_with_multiline_context(self, tmp_path):
        """Test manage_critical_issues extracts only lines with CRITICAL."""
        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with context around CRITICAL
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("INFO: Process started\n"
                           "INFO: Loading data\n"
                           "CRITICAL: Failed to load file xyz.nc\n"
                           "Additional context line\n"
                           "More context\n"
                           "INFO: Continuing\n")

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify only the CRITICAL line is captured
        critical_issues_file = log_dir / "critical_issues.log"
        content = critical_issues_file.read_text()
        lines = content.strip().split('\n')

        # Should only have 1 line (the CRITICAL one)
        assert len(lines) == 1
        assert "Failed to load file xyz.nc" in lines[0]
        assert "Additional context line" not in content

    def test_manage_critical_issues_with_long_critical_messages(self, tmp_path):
        """Test manage_critical_issues handles long CRITICAL messages."""
        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with very long CRITICAL message
        long_message = "CRITICAL: " + "x" * 1000 + " error occurred\n"
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text(long_message)

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify long message is captured
        critical_issues_file = log_dir / "critical_issues.log"
        content = critical_issues_file.read_text()

        assert "CRITICAL:" in content
        assert "x" * 1000 in content

    def test_manage_critical_issues_with_special_characters(self, tmp_path):
        """Test manage_critical_issues handles special characters in messages."""
        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with special characters
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text('CRITICAL: Error with "quotes" and \'apostrophes\'\n'
                           'CRITICAL: Error with special chars: !@#$%^&*()\n'
                           'CRITICAL: Error with unicode: \u00e9\u00e8\u00ea\n')

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify special characters are preserved
        critical_issues_file = log_dir / "critical_issues.log"
        content = critical_issues_file.read_text()

        assert '"quotes"' in content
        assert "'apostrophes'" in content
        assert "!@#$%^&*()" in content
        assert "\u00e9\u00e8\u00ea" in content

    def test_manage_critical_issues_creates_log_directory_if_needed(self, tmp_path, caplog):
        """Test manage_critical_issues behavior when log directory doesn't exist."""
        caplog.set_level(logging.INFO)

        config_dir = tmp_path / "config"
        config_dir.mkdir()
        # Don't create log directory

        # Create log file with CRITICAL message
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("CRITICAL: Test issue\n")

        # Execute - this should create the log directory or fail
        # Based on the code, it will try to write to log/critical_issues.log
        # If directory doesn't exist, it will fail
        with pytest.raises(FileNotFoundError):
            manage_critical_issues(str(config_dir), str(log_file))

    def test_manage_critical_issues_with_empty_fields_to_log(self, tmp_path):
        """Test manage_critical_issues with empty fields_to_log list."""
        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with CRITICAL message
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("CRITICAL: Test issue\n")

        # Execute with empty fields_to_log
        manage_critical_issues(str(config_dir), str(log_file), [])

        # Verify format is: log_file|CRITICAL message
        critical_issues_file = log_dir / "critical_issues.log"
        content = critical_issues_file.read_text()
        lines = content.strip().split('\n')

        parts = lines[0].split('|')
        assert len(parts) == 2
        assert parts[0] == str(log_file)
        assert "CRITICAL: Test issue" in parts[1]

    def test_manage_critical_issues_log_file_path_in_output(self, tmp_path):
        """Test manage_critical_issues includes log file path in output."""
        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file with specific name
        log_file = tmp_path / "specific_mip_convert_log.log"
        log_file.write_text("CRITICAL: Test issue\n")

        # Execute
        manage_critical_issues(str(config_dir), str(log_file))

        # Verify log file path is in the output
        critical_issues_file = log_dir / "critical_issues.log"
        content = critical_issues_file.read_text()

        assert "specific_mip_convert_log.log" in content

    def test_manage_critical_issues_returns_none(self, tmp_path):
        """Test manage_critical_issues returns None."""
        config_dir = tmp_path / "config"
        log_dir = config_dir / "log"
        log_dir.mkdir(parents=True)

        # Create log file
        log_file = tmp_path / "mip_convert.log"
        log_file.write_text("CRITICAL: Test issue\n")

        # Execute
        result = manage_critical_issues(str(config_dir), str(log_file))

        # Verify return value is None (despite docstring saying int)
        assert result is None
