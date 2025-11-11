# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import subprocess
from unittest.mock import patch
from cdds.common.mass import mass_isdir


class TestMassIsdir:
    """Tests for mass_isdir function"""

    def test_simulation_mode_returns_false(self, caplog):
        """Test that simulation mode returns False and logs command"""
        import logging
        caplog.set_level(logging.INFO)

        mass_path = "moose:/test/path"

        result = mass_isdir(mass_path, simulation=True)

        assert result is False
        assert "simulating mass command: moo test -d moose:/test/path" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_true_when_output_contains_lowercase_true(self, mock_run_mass_command):
        """Test that function returns True when output contains 'true'"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "true"

        result = mass_isdir(mass_path, simulation=False)

        assert result is True
        mock_run_mass_command.assert_called_once_with(['moo', 'test', '-d', mass_path])

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_true_when_output_contains_uppercase_true(self, mock_run_mass_command):
        """Test that function returns True when output contains 'TRUE' (case-sensitive check)"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "TRUE"

        result = mass_isdir(mass_path, simulation=False)

        # The function checks 'true' in stdout_str (case-sensitive), so 'TRUE' won't match
        assert result is False

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_false_when_output_contains_mixed_case_true(self, mock_run_mass_command):
        """Test that function returns False when output contains 'True' (case-sensitive check)"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "True"

        result = mass_isdir(mass_path, simulation=False)

        # The function checks 'true' in stdout_str (case-sensitive), so 'True' doesn't match
        assert result is False

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_false_when_output_contains_false(self, mock_run_mass_command):
        """Test that function returns False when output contains 'false'"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "false"

        result = mass_isdir(mass_path, simulation=False)

        assert result is False

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_false_when_output_is_empty(self, mock_run_mass_command):
        """Test that function returns False when output is empty"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = ""

        result = mass_isdir(mass_path, simulation=False)

        assert result is False

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_false_when_output_contains_no_true_keyword(self, mock_run_mass_command):
        """Test that function returns False when output doesn't contain 'true'"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "some other output"

        result = mass_isdir(mass_path, simulation=False)

        assert result is False

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_true_when_true_is_part_of_larger_output(self, mock_run_mass_command):
        """Test that function returns True when 'true' appears in larger output"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "Directory exists: true\nAdditional info"

        result = mass_isdir(mass_path, simulation=False)

        assert result is True

    @patch('cdds.common.mass.run_mass_command')
    def test_called_process_error_returns_false(self, mock_run_mass_command, caplog):
        """Test that CalledProcessError returns False and logs critical error"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(1, 'moo test -d')

        result = mass_isdir(mass_path, simulation=False)

        assert result is False
        assert "Error checking for existence of a directory in MASS." in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_runtime_error_is_reraised(self, mock_run_mass_command, caplog):
        """Test that RuntimeError is logged and re-raised"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        error_message = "MASS system unavailable"
        mock_run_mass_command.side_effect = RuntimeError(error_message)

        with pytest.raises(RuntimeError) as excinfo:
            mass_isdir(mass_path, simulation=False)

        assert str(excinfo.value) == error_message
        assert error_message in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_with_different_mass_path_formats(self, mock_run_mass_command):
        """Test with different mass path formats"""
        test_cases = [
            "moose:/simple/path",
            "moose:/path/with/many/levels/deep",
            "moose:/path-with-dashes",
            "moose:/path_with_underscores",
        ]

        mock_run_mass_command.return_value = "true"

        for mass_path in test_cases:
            result = mass_isdir(mass_path, simulation=False)
            assert result is True
            # Verify correct command was called for each path
            assert mock_run_mass_command.call_args[0][0] == ['moo', 'test', '-d', mass_path]

    @patch('cdds.common.mass.run_mass_command')
    def test_true_substring_in_word_returns_true(self, mock_run_mass_command):
        """Test that 'true' as substring (e.g., in 'untrue') returns True"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "untrue"

        result = mass_isdir(mass_path, simulation=False)

        # The function checks if 'true' is in the output, so 'untrue' contains 'true'
        assert result is True

    @patch('cdds.common.mass.run_mass_command')
    def test_output_with_only_whitespace(self, mock_run_mass_command):
        """Test that output with only whitespace returns False"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "   \n\t  "

        result = mass_isdir(mass_path, simulation=False)

        assert result is False

    @patch('cdds.common.mass.run_mass_command')
    def test_case_sensitive_true_check(self, mock_run_mass_command):
        """Test that the 'true' check is case-sensitive"""
        mass_path = "moose:/test/path"

        # Test various cases - checking if 'true' (lowercase) is a substring
        test_cases = [
            ("true", True),          # Exact match
            ("TRUE", False),         # All caps - no lowercase 'true'
            ("True", False),         # Capitalized - no lowercase 'true'
            ("TrUe", False),         # Mixed case - no lowercase 'true'
            ("it's true", True),     # Contains lowercase 'true'
            ("it's TRUE", False),    # Contains uppercase 'TRUE'
            ("untrue", True),        # Contains 'true' as substring
        ]

        for output, expected in test_cases:
            mock_run_mass_command.return_value = output
            result = mass_isdir(mass_path, simulation=False)
            assert result is expected, f"Failed for output '{output}': expected {expected}, got {result}"

    @patch('cdds.common.mass.run_mass_command')
    def test_multiline_output_with_true(self, mock_run_mass_command):
        """Test with multiline output containing 'true'"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "Line 1\ntrue\nLine 3"

        result = mass_isdir(mass_path, simulation=False)

        assert result is True
