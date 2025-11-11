# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import subprocess
from unittest.mock import patch
from cdds.common.mass import mass_test


class TestMassTest:
    """Tests for mass_test function"""

    def test_simulation_mode_returns_true(self, caplog):
        """Test that simulation mode returns True and logs command"""
        import logging
        caplog.set_level(logging.INFO)

        mass_path = "moose:/test/path"

        result = mass_test(mass_path, simulation=True)

        assert result is True
        assert "Simulating mass command: moo test moose:/test/path" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_true_when_output_contains_lowercase_true(self, mock_run_mass_command):
        """Test that function returns True when output contains 'true'"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "true"

        result = mass_test(mass_path, simulation=False)

        assert result is True
        mock_run_mass_command.assert_called_once_with(['moo', 'test', mass_path])

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_true_when_output_contains_uppercase_true(self, mock_run_mass_command):
        """Test that function returns True when output contains 'TRUE' (case-insensitive)"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "TRUE"

        result = mass_test(mass_path, simulation=False)

        assert result is True
        mock_run_mass_command.assert_called_once_with(['moo', 'test', mass_path])

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_true_when_output_contains_mixed_case_true(self, mock_run_mass_command):
        """Test that function returns True when output contains 'True' in mixed case"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "True"

        result = mass_test(mass_path, simulation=False)

        assert result is True

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_false_when_output_contains_false(self, mock_run_mass_command):
        """Test that function returns False when output contains 'false'"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "false"

        result = mass_test(mass_path, simulation=False)

        assert result is False
        mock_run_mass_command.assert_called_once_with(['moo', 'test', mass_path])

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_false_when_output_is_empty(self, mock_run_mass_command):
        """Test that function returns False when output is empty"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = ""

        result = mass_test(mass_path, simulation=False)

        assert result is False

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_false_when_output_contains_no_true_keyword(self, mock_run_mass_command):
        """Test that function returns False when output doesn't contain 'true'"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "some other output"

        result = mass_test(mass_path, simulation=False)

        assert result is False

    @patch('cdds.common.mass.run_mass_command')
    def test_returns_true_when_true_is_part_of_larger_output(self, mock_run_mass_command):
        """Test that function returns True when 'true' appears in larger output"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "The path exists: true\nAdditional info here"

        result = mass_test(mass_path, simulation=False)

        assert result is True

    @patch('cdds.common.mass.run_mass_command')
    def test_called_process_error_raises_unbound_local_error(self, mock_run_mass_command, caplog):
        """Test that CalledProcessError causes UnboundLocalError due to code bug

        Note: This test documents a bug in the mass_test function where CalledProcessError
        is caught but stdout is not initialized, causing UnboundLocalError on line 82.
        """
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(1, 'moo test')

        # The function has a bug: it catches CalledProcessError but then tries to use
        # stdout which was never assigned, causing UnboundLocalError
        with pytest.raises(UnboundLocalError):
            mass_test(mass_path, simulation=False)

        assert "Error testing if MASS location exists." in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_runtime_error_is_reraised(self, mock_run_mass_command, caplog):
        """Test that RuntimeError is logged and re-raised"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        error_message = "MASS system unavailable"
        mock_run_mass_command.side_effect = RuntimeError(error_message)

        with pytest.raises(RuntimeError) as excinfo:
            mass_test(mass_path, simulation=False)

        assert str(excinfo.value) == error_message
        assert error_message in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_debug_logging_on_success(self, mock_run_mass_command, caplog):
        """Test that debug logging occurs on successful execution"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_path = "moose:/test/path"
        output = "true"
        mock_run_mass_command.return_value = output

        mass_test(mass_path, simulation=False)

        assert "moo test moose:/test/path output:" in caplog.text
        assert output in caplog.text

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
            result = mass_test(mass_path, simulation=False)
            assert result is True

    @patch('cdds.common.mass.run_mass_command')
    def test_true_substring_in_word_returns_true(self, mock_run_mass_command):
        """Test that 'true' as substring (e.g., in 'untrue') still returns True"""
        mass_path = "moose:/test/path"
        # The function checks if 'true' is in the lowercase output, so 'untrue' contains 'true'
        mock_run_mass_command.return_value = "untrue"

        result = mass_test(mass_path, simulation=False)

        assert result is True

    @patch('cdds.common.mass.run_mass_command')
    def test_output_with_only_whitespace(self, mock_run_mass_command):
        """Test that output with only whitespace returns False"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "   \n\t  "

        result = mass_test(mass_path, simulation=False)

        assert result is False
