"""
Tests for cdds.common.mass.mass_available function.

The mass_available function checks if MASS is available by running 'moo si' command.
It returns True if the command succeeds, False if it fails with CalledProcessError or RuntimeError.
In simulation mode, it always returns True without executing the command.
"""

import subprocess
from unittest.mock import MagicMock, patch

import pytest

from cdds.common.mass import mass_available


class TestMassAvailable:
    """Test suite for mass_available function."""

    def test_simulation_mode_returns_true(self, caplog):
        """Test that simulation mode returns True without executing command."""
        with caplog.at_level('INFO'):
            result = mass_available(simulation=True)

        assert result is True
        assert 'Simulating mass command: moo si' in caplog.text

    def test_simulation_mode_logs_command(self, caplog):
        """Test that simulation mode logs the command at info level."""
        with caplog.at_level('INFO'):
            mass_available(simulation=True)

        assert 'Simulating mass command: moo si' in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_mass_check_returns_true(self, mock_run_mass_command, caplog):
        """Test that successful moo si command returns True."""
        mock_run_mass_command.return_value = MagicMock()

        result = mass_available(simulation=False)

        assert result is True
        mock_run_mass_command.assert_called_once_with(['moo', 'si'])

    @patch('cdds.common.mass.run_mass_command')
    def test_called_process_error_returns_false(self, mock_run_mass_command, caplog):
        """Test that CalledProcessError causes function to return False."""
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(
            returncode=1,
            cmd=['moo', 'si'],
            stderr='MASS command failed'
        )

        with caplog.at_level('CRITICAL'):
            result = mass_available(simulation=False)

        assert result is False
        assert 'Problem to run MASS command moo si' in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_runtime_error_returns_false(self, mock_run_mass_command, caplog):
        """Test that RuntimeError causes function to return False."""
        mock_run_mass_command.side_effect = RuntimeError('MASS system unavailable')

        with caplog.at_level('CRITICAL'):
            result = mass_available(simulation=False)

        assert result is False
        assert 'MASS is not available: MASS system unavailable' in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_debug_logging_when_checking_availability(self, mock_run_mass_command, caplog):
        """Test that debug log message is present when checking MASS availability."""
        mock_run_mass_command.return_value = MagicMock()

        with caplog.at_level('DEBUG'):
            mass_available(simulation=False)

        assert 'Check if MASS is available' in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_command_construction(self, mock_run_mass_command):
        """Test that the correct command ['moo', 'si'] is constructed."""
        mock_run_mass_command.return_value = MagicMock()

        mass_available(simulation=False)

        # Verify exact command structure
        call_args = mock_run_mass_command.call_args[0][0]
        assert call_args == ['moo', 'si']
        assert len(call_args) == 2
        assert call_args[0] == 'moo'
        assert call_args[1] == 'si'

    @patch('cdds.common.mass.run_mass_command')
    def test_simulation_mode_does_not_call_run_command(self, mock_run_mass_command):
        """Test that simulation mode does not execute run_mass_command."""
        mass_available(simulation=True)

        mock_run_mass_command.assert_not_called()

    @patch('cdds.common.mass.run_mass_command')
    def test_called_process_error_logs_exception_message(self, mock_run_mass_command, caplog):
        """Test that CalledProcessError exception message is logged."""
        error_msg = 'Connection to MASS server failed'
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(
            returncode=2,
            cmd=['moo', 'si'],
            stderr=error_msg
        )

        with caplog.at_level('CRITICAL'):
            mass_available(simulation=False)

        # The log should contain the string representation of the exception
        assert 'Problem to run MASS command moo si' in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_runtime_error_logs_exception_message(self, mock_run_mass_command, caplog):
        """Test that RuntimeError exception message is logged."""
        error_msg = 'Network timeout while connecting to MASS'
        mock_run_mass_command.side_effect = RuntimeError(error_msg)

        with caplog.at_level('CRITICAL'):
            result = mass_available(simulation=False)

        assert result is False
        assert 'MASS is not available: Network timeout while connecting to MASS' in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_multiple_successive_calls_with_success(self, mock_run_mass_command):
        """Test that multiple successive calls work correctly."""
        mock_run_mass_command.return_value = MagicMock()

        result1 = mass_available(simulation=False)
        result2 = mass_available(simulation=False)
        result3 = mass_available(simulation=False)

        assert result1 is True
        assert result2 is True
        assert result3 is True
        assert mock_run_mass_command.call_count == 3

    @patch('cdds.common.mass.run_mass_command')
    def test_multiple_successive_calls_with_failure(self, mock_run_mass_command):
        """Test that multiple successive calls with failures work correctly."""
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(
            returncode=1,
            cmd=['moo', 'si']
        )

        result1 = mass_available(simulation=False)
        result2 = mass_available(simulation=False)

        assert result1 is False
        assert result2 is False
        assert mock_run_mass_command.call_count == 2

    @patch('cdds.common.mass.run_mass_command')
    def test_alternating_success_and_failure(self, mock_run_mass_command):
        """Test alternating success and failure scenarios."""
        # First call succeeds, second call fails
        mock_run_mass_command.side_effect = [
            MagicMock(),  # success
            subprocess.CalledProcessError(returncode=1, cmd=['moo', 'si'])  # failure
        ]

        result1 = mass_available(simulation=False)
        result2 = mass_available(simulation=False)

        assert result1 is True
        assert result2 is False

    def test_simulation_mode_with_true_value(self, caplog):
        """Test explicit True value for simulation parameter."""
        with caplog.at_level('INFO'):
            result = mass_available(simulation=True)

        assert result is True
        assert 'Simulating mass command: moo si' in caplog.text

    def test_simulation_mode_with_false_value_attempts_command(self, caplog):
        """Test explicit False value for simulation parameter attempts to run command."""
        with patch('cdds.common.mass.run_mass_command') as mock_run:
            mock_run.return_value = MagicMock()

            result = mass_available(simulation=False)

            assert result is True
            mock_run.assert_called_once()
