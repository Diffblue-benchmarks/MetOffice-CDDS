"""
Tests for cdds.common.mass.mass_info function.

The mass_info function checks MASS availability and which commands can be processed.
It runs 'moo si -l' command and parses the output for command availability status.
Returns a tuple (processable: bool, cmds: dict) where cmds contains command names
and their availability (True if enabled, False otherwise).
In simulation mode, returns (True, {}) without executing the command.
"""

import subprocess
from unittest.mock import MagicMock, patch

import pytest

from cdds.common.mass import mass_info


class TestMassInfo:
    """Test suite for mass_info function."""

    def test_simulation_mode_returns_true_and_empty_dict(self, caplog):
        """Test that simulation mode returns (True, {}) without executing command."""
        with caplog.at_level('INFO'):
            processable, cmds = mass_info(simulation=True)

        assert processable is True
        assert cmds == {}
        assert 'Simulating mass command: moo si -l' in caplog.text

    def test_simulation_mode_logs_command(self, caplog):
        """Test that simulation mode logs the command at info level."""
        with caplog.at_level('INFO'):
            mass_info(simulation=True)

        assert 'Simulating mass command: moo si -l' in caplog.text

    @patch('cdds.common.mass.mass_available')
    def test_mass_unavailable_returns_false_and_empty_dict(self, mock_mass_available):
        """Test that if mass_available returns False, function returns (False, {})."""
        mock_mass_available.return_value = False

        processable, cmds = mass_info(simulation=False)

        assert processable is False
        assert cmds == {}
        mock_mass_available.assert_called_once_with(False)

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_successful_command_with_single_enabled_command(self, mock_mass_available, mock_run_mass_command):
        """Test parsing output with single enabled command."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = 'GET commands enabled: true'

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        assert cmds == {'GET': True}

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_successful_command_with_single_disabled_command(self, mock_mass_available, mock_run_mass_command):
        """Test parsing output with single disabled command."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = 'PUT commands enabled: false'

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        assert cmds == {'PUT': False}

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_successful_command_with_multiple_commands(self, mock_mass_available, mock_run_mass_command):
        """Test parsing output with multiple commands."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = '''GET commands enabled: true
PUT commands enabled: false
LS commands enabled: true
RM commands enabled: false'''

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        assert cmds == {
            'GET': True,
            'PUT': False,
            'LS': True,
            'RM': False
        }

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_case_insensitive_true_value(self, mock_mass_available, mock_run_mass_command):
        """Test that 'True', 'TRUE', 'true' are all parsed correctly."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = '''GET commands enabled: True
PUT commands enabled: TRUE
LS commands enabled: true'''

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        assert cmds == {
            'GET': True,
            'PUT': True,
            'LS': True
        }

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_case_insensitive_false_value(self, mock_mass_available, mock_run_mass_command):
        """Test that 'False', 'FALSE', 'false' are all parsed correctly."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = '''GET commands enabled: False
PUT commands enabled: FALSE
LS commands enabled: false'''

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        assert cmds == {
            'GET': False,
            'PUT': False,
            'LS': False
        }

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_output_with_non_matching_lines(self, mock_mass_available, mock_run_mass_command):
        """Test that non-matching lines are ignored."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = '''MASS System Information
Version: 1.2.3
GET commands enabled: true
Some other info
PUT commands enabled: false'''

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        assert cmds == {
            'GET': True,
            'PUT': False
        }

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_empty_stdout(self, mock_mass_available, mock_run_mass_command):
        """Test handling of empty stdout."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = ''

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        assert cmds == {}

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_called_process_error_sets_processable_false(self, mock_mass_available, mock_run_mass_command, caplog):
        """Test that CalledProcessError sets processable to False and logs critical message."""
        mock_mass_available.return_value = True
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(
            returncode=1,
            cmd=['moo', 'si', '-l'],
            stderr='Command failed'
        )

        with caplog.at_level('CRITICAL'):
            processable, cmds = mass_info(simulation=False)

        assert processable is False
        assert cmds == {}
        assert 'Problem to run MASS command moo si -l' in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_runtime_error_raises_exception(self, mock_mass_available, mock_run_mass_command, caplog):
        """Test that RuntimeError is raised and logged at critical level."""
        mock_mass_available.return_value = True
        mock_run_mass_command.side_effect = RuntimeError('MASS system unavailable')

        with caplog.at_level('CRITICAL'):
            with pytest.raises(RuntimeError, match='MASS system unavailable'):
                mass_info(simulation=False)

        assert 'MASS is not available: MASS system unavailable' in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_debug_logging_when_checking_commands(self, mock_mass_available, mock_run_mass_command, caplog):
        """Test that debug log message is present when checking MASS commands."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = 'GET commands enabled: true'

        with caplog.at_level('DEBUG'):
            mass_info(simulation=False)

        assert 'Check if MASS can process commands' in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_command_construction(self, mock_mass_available, mock_run_mass_command):
        """Test that the correct command ['moo', 'si', '-l'] is constructed."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = ''

        mass_info(simulation=False)

        # Verify exact command structure
        call_args = mock_run_mass_command.call_args[0][0]
        assert call_args == ['moo', 'si', '-l']
        assert len(call_args) == 3
        assert call_args[0] == 'moo'
        assert call_args[1] == 'si'
        assert call_args[2] == '-l'

    @patch('cdds.common.mass.mass_available')
    def test_simulation_mode_does_not_call_mass_available(self, mock_mass_available):
        """Test that simulation mode does not call mass_available."""
        mass_info(simulation=True)

        mock_mass_available.assert_not_called()

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_regex_pattern_matches_uppercase_commands(self, mock_mass_available, mock_run_mass_command):
        """Test that regex pattern matches uppercase command names."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = '''GET commands enabled: true
PUT commands enabled: true
MKDIR commands enabled: false
RMDIR commands enabled: true'''

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        assert 'GET' in cmds
        assert 'PUT' in cmds
        assert 'MKDIR' in cmds
        assert 'RMDIR' in cmds

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_regex_pattern_requires_exact_format(self, mock_mass_available, mock_run_mass_command):
        """Test that regex pattern matches specific format and allows empty command names."""
        mock_mass_available.return_value = True
        # The regex allows empty command names (zero uppercase letters)
        mock_run_mass_command.return_value = '''GET commands enabled: true
GETcommandsenabled:true
GET commands disabled: false'''

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        # Only the line with exact format "UPPERCASE commands enabled: value" matches
        assert cmds == {'GET': True}

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_whitespace_handling_in_output(self, mock_mass_available, mock_run_mass_command):
        """Test handling of output with extra whitespace."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = '''

GET commands enabled: true

PUT commands enabled: false

'''

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        assert cmds == {
            'GET': True,
            'PUT': False
        }

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_returns_processable_true_after_successful_command(self, mock_mass_available, mock_run_mass_command):
        """Test that processable is True after successful run_mass_command."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = 'GET commands enabled: true'

        processable, cmds = mass_info(simulation=False)

        assert processable is True

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_called_process_error_exception_message_logged(self, mock_mass_available, mock_run_mass_command, caplog):
        """Test that CalledProcessError exception message is logged."""
        mock_mass_available.return_value = True
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(
            returncode=2,
            cmd=['moo', 'si', '-l'],
            stderr='Connection timeout'
        )

        with caplog.at_level('CRITICAL'):
            processable, cmds = mass_info(simulation=False)

        assert processable is False
        assert 'Problem to run MASS command moo si -l' in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_multiple_uppercase_commands(self, mock_mass_available, mock_run_mass_command):
        """Test parsing multiple uppercase command names."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = '''GET commands enabled: true
PUT commands enabled: true
MV commands enabled: false
RMDIR commands enabled: true'''

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        assert cmds == {'GET': True, 'PUT': True, 'MV': False, 'RMDIR': True}

    @patch('cdds.common.mass.run_mass_command')
    @patch('cdds.common.mass.mass_available')
    def test_command_value_other_than_true_is_false(self, mock_mass_available, mock_run_mass_command):
        """Test that any value other than 'true' (case-insensitive) results in False."""
        mock_mass_available.return_value = True
        mock_run_mass_command.return_value = '''GET commands enabled: yes
PUT commands enabled: enabled
LS commands enabled: True
RM commands enabled: false
SI commands enabled: unknown'''

        processable, cmds = mass_info(simulation=False)

        assert processable is True
        # Only 'LS' with 'True' should be True, all others False
        assert cmds == {
            'GET': False,  # 'yes' != 'true'
            'PUT': False,  # 'enabled' != 'true'
            'LS': True,    # 'True'.lower() == 'true'
            'RM': False,   # 'false' != 'true'
            'SI': False    # 'unknown' != 'true'
        }
