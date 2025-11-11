# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import subprocess
from unittest.mock import patch, MagicMock
from cdds.common.mass import mass_list_records
from cdds.common.mass_exception import FileNotExistMassError


class TestMassListRecords:
    """Tests for mass_list_records function"""

    def test_simulation_mode_returns_empty_list(self, caplog):
        """Test that simulation mode returns empty list and logs command"""
        import logging
        caplog.set_level(logging.INFO)

        mass_path = "moose:/test/path"

        result = mass_list_records(mass_path, simulation=True)

        assert result == []
        assert "Simulating mass command: moo ls -Rl moose:/test/path" in caplog.text

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_successful_execution_returns_record_map(self, mock_run_mass_command, mock_get_records):
        """Test successful execution returns dictionary of records"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "D moose:/test/path/dir1\nF moose:/test/path/file1.nc"

        # Mock record objects
        mock_record1 = MagicMock()
        mock_record2 = MagicMock()

        expected_records = {
            "moose:/test/path/dir1": mock_record1,
            "moose:/test/path/file1.nc": mock_record2
        }
        mock_get_records.return_value = expected_records

        result = mass_list_records(mass_path, simulation=False)

        assert result == expected_records
        mock_run_mass_command.assert_called_once_with(['moo', 'ls', '-Rl', mass_path])
        # Note: get_records_from_stdout is called without search_mass_paths parameter
        mock_get_records.assert_called_once_with("D moose:/test/path/dir1\nF moose:/test/path/file1.nc")

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_file_not_exist_error_returns_empty_dict(self, mock_run_mass_command, mock_get_records, caplog):
        """Test that FileNotExistMassError returns empty dict and logs debug"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = FileNotExistMassError(['moo', 'ls', '-Rl', mass_path])

        mock_get_records.return_value = {}

        result = mass_list_records(mass_path, simulation=False)

        assert result == {}
        assert f'The MASS URI "{mass_path}" does not exist.' in caplog.text
        # get_records_from_stdout should be called with empty string
        mock_get_records.assert_called_once_with('')

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_called_process_error_returns_empty_dict(self, mock_run_mass_command, mock_get_records, caplog):
        """Test that CalledProcessError returns empty dict and logs critical"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(1, 'moo ls -Rl')

        mock_get_records.return_value = {}

        result = mass_list_records(mass_path, simulation=False)

        assert result == {}
        assert "Error getting listing of a directory in MASS." in caplog.text
        # get_records_from_stdout should be called with empty string
        mock_get_records.assert_called_once_with('')

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_runtime_error_is_reraised(self, mock_run_mass_command, mock_get_records, caplog):
        """Test that RuntimeError is logged and re-raised"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        error_message = "MASS system unavailable"
        mock_run_mass_command.side_effect = RuntimeError(error_message)

        with pytest.raises(RuntimeError) as excinfo:
            mass_list_records(mass_path, simulation=False)

        assert str(excinfo.value) == error_message
        assert error_message in caplog.text
        # get_records_from_stdout should not be called when RuntimeError is raised
        mock_get_records.assert_not_called()

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_debug_logging_on_success(self, mock_run_mass_command, mock_get_records, caplog):
        """Test that debug logging occurs on successful execution"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_path = "moose:/test/path"
        output = "D moose:/test/path/dir"
        mock_run_mass_command.return_value = output

        mock_get_records.return_value = {}

        mass_list_records(mass_path, simulation=False)

        assert "moo ls -Rl moose:/test/path output:" in caplog.text
        assert output in caplog.text

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_default_simulation_parameter(self, mock_run_mass_command, mock_get_records):
        """Test function with only required parameter (simulation defaults to False)"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "output"

        mock_get_records.return_value = {}

        result = mass_list_records(mass_path)

        assert result == {}
        # Verify simulation=False by default (run_mass_command should be called)
        mock_run_mass_command.assert_called_once_with(['moo', 'ls', '-Rl', mass_path])
        mock_get_records.assert_called_once_with("output")

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_empty_stdout_returns_empty_dict(self, mock_run_mass_command, mock_get_records):
        """Test that empty stdout returns empty dict"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = ""

        mock_get_records.return_value = {}

        result = mass_list_records(mass_path, simulation=False)

        assert result == {}
        mock_get_records.assert_called_once_with("")

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_multiple_records_returned(self, mock_run_mass_command, mock_get_records):
        """Test with multiple records of different types"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "output"

        # Create various record types
        mock_dir1 = MagicMock()
        mock_dir2 = MagicMock()
        mock_file1 = MagicMock()
        mock_file2 = MagicMock()

        expected_records = {
            "moose:/test/path/dir1": mock_dir1,
            "moose:/test/path/dir2": mock_dir2,
            "moose:/test/path/file1.nc": mock_file1,
            "moose:/test/path/file2.nc": mock_file2
        }
        mock_get_records.return_value = expected_records

        result = mass_list_records(mass_path, simulation=False)

        assert result == expected_records
        assert len(result) == 4

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_with_different_mass_path_formats(self, mock_run_mass_command, mock_get_records):
        """Test with different mass path formats"""
        test_cases = [
            "moose:/simple/path",
            "moose:/path/with/many/levels/deep",
            "moose:/path-with-dashes",
            "moose:/path_with_underscores",
        ]

        mock_get_records.return_value = {}

        for mass_path in test_cases:
            mock_run_mass_command.return_value = "output"

            result = mass_list_records(mass_path, simulation=False)

            assert result == {}
            # Verify correct command was called for each path
            assert mock_run_mass_command.call_args[0][0] == ['moo', 'ls', '-Rl', mass_path]

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_preserves_record_structure(self, mock_run_mass_command, mock_get_records):
        """Test that the returned dictionary structure is preserved from get_records_from_stdout"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "output"

        # Create records with specific paths as keys
        mock_record1 = MagicMock()
        mock_record1.path = "moose:/test/path/a"
        mock_record2 = MagicMock()
        mock_record2.path = "moose:/test/path/b"

        expected_records = {
            "moose:/test/path/a": mock_record1,
            "moose:/test/path/b": mock_record2
        }
        mock_get_records.return_value = expected_records

        result = mass_list_records(mass_path, simulation=False)

        # Verify the exact structure is returned
        assert result is expected_records
        assert result["moose:/test/path/a"] is mock_record1
        assert result["moose:/test/path/b"] is mock_record2

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_no_search_paths_parameter_passed(self, mock_run_mass_command, mock_get_records):
        """Test that get_records_from_stdout is called without search_mass_paths parameter

        Note: Unlike mass_list_empty_dirs, mass_list_records does not accept or pass
        a search_mass_paths parameter to get_records_from_stdout.
        """
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "output"
        mock_get_records.return_value = {}

        mass_list_records(mass_path, simulation=False)

        # Verify get_records_from_stdout called with only stdout (no search_paths)
        mock_get_records.assert_called_once()
        call_args = mock_get_records.call_args[0]
        assert len(call_args) == 1
        assert call_args[0] == "output"

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_simulation_false_explicitly(self, mock_run_mass_command, mock_get_records):
        """Test explicitly setting simulation=False"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "output"
        mock_get_records.return_value = {}

        result = mass_list_records(mass_path, simulation=False)

        assert result == {}
        mock_run_mass_command.assert_called_once()
        mock_get_records.assert_called_once()
