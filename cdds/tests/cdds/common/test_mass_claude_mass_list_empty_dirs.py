# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import subprocess
from unittest.mock import patch, MagicMock
from cdds.common.mass import mass_list_empty_dirs
from cdds.common.mass_exception import FileNotExistMassError


class TestMassListEmptyDirs:
    """Tests for mass_list_empty_dirs function"""

    def test_simulation_mode_returns_empty_list(self, caplog):
        """Test that simulation mode returns empty list and logs command"""
        import logging
        caplog.set_level(logging.INFO)

        mass_path = "moose:/test/path"

        result = mass_list_empty_dirs(mass_path, simulation=True)

        assert result == []
        assert "Simulating mass command: moo ls -Rl moose:/test/path" in caplog.text

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_successful_execution_with_empty_directories(self, mock_run_mass_command, mock_get_records):
        """Test successful execution returns list of empty directories"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "D moose:/test/path/empty1\nD moose:/test/path/empty2"

        # Mock MassRecord objects
        mock_record1 = MagicMock()
        mock_record1.is_dir = True
        mock_record1.is_empty = True

        mock_record2 = MagicMock()
        mock_record2.is_dir = True
        mock_record2.is_empty = True

        mock_get_records.return_value = {
            "moose:/test/path/empty1": mock_record1,
            "moose:/test/path/empty2": mock_record2
        }

        result = mass_list_empty_dirs(mass_path, simulation=False)

        assert result == ["moose:/test/path/empty1", "moose:/test/path/empty2"]
        mock_run_mass_command.assert_called_once_with(['moo', 'ls', '-Rl', mass_path])
        mock_get_records.assert_called_once_with("D moose:/test/path/empty1\nD moose:/test/path/empty2", None)

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_successful_execution_with_no_empty_directories(self, mock_run_mass_command, mock_get_records):
        """Test successful execution with no empty directories returns empty list"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "D moose:/test/path/nonempty"

        # Mock a non-empty directory
        mock_record = MagicMock()
        mock_record.is_dir = True
        mock_record.is_empty = False

        mock_get_records.return_value = {
            "moose:/test/path/nonempty": mock_record
        }

        result = mass_list_empty_dirs(mass_path, simulation=False)

        assert result == []

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_filters_out_non_directory_records(self, mock_run_mass_command, mock_get_records):
        """Test that non-directory records (files) are filtered out"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "output"

        # Mock records: one empty dir, one file
        mock_empty_dir = MagicMock()
        mock_empty_dir.is_dir = True
        mock_empty_dir.is_empty = True

        mock_file = MagicMock()
        mock_file.is_dir = False
        mock_file.is_empty = True  # Files can't really be empty, but testing the filter

        mock_get_records.return_value = {
            "moose:/test/path/emptydir": mock_empty_dir,
            "moose:/test/path/file.nc": mock_file
        }

        result = mass_list_empty_dirs(mass_path, simulation=False)

        # Only the directory should be returned
        assert result == ["moose:/test/path/emptydir"]

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_filters_out_non_empty_directories(self, mock_run_mass_command, mock_get_records):
        """Test that non-empty directories are filtered out"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "output"

        # Mock records: one empty dir, one non-empty dir
        mock_empty_dir = MagicMock()
        mock_empty_dir.is_dir = True
        mock_empty_dir.is_empty = True

        mock_nonempty_dir = MagicMock()
        mock_nonempty_dir.is_dir = True
        mock_nonempty_dir.is_empty = False

        mock_get_records.return_value = {
            "moose:/test/path/emptydir": mock_empty_dir,
            "moose:/test/path/nonemptydir": mock_nonempty_dir
        }

        result = mass_list_empty_dirs(mass_path, simulation=False)

        # Only the empty directory should be returned
        assert result == ["moose:/test/path/emptydir"]

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_file_not_exist_error_returns_empty_list(self, mock_run_mass_command, mock_get_records):
        """Test that FileNotExistMassError returns empty list"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = FileNotExistMassError(['moo', 'ls', '-Rl', mass_path])

        mock_get_records.return_value = {}

        result = mass_list_empty_dirs(mass_path, simulation=False)

        assert result == []
        # get_records_from_stdout should be called with empty string
        mock_get_records.assert_called_once_with('', None)

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_called_process_error_returns_empty_list(self, mock_run_mass_command, mock_get_records, caplog):
        """Test that CalledProcessError returns empty list and logs critical"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(1, 'moo ls -Rl')

        mock_get_records.return_value = {}

        result = mass_list_empty_dirs(mass_path, simulation=False)

        assert result == []
        assert "Error getting listing of a directory in MASS." in caplog.text
        # get_records_from_stdout should be called with empty string
        mock_get_records.assert_called_once_with('', None)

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
            mass_list_empty_dirs(mass_path, simulation=False)

        assert str(excinfo.value) == error_message
        assert error_message in caplog.text
        # get_records_from_stdout should not be called when RuntimeError is raised
        mock_get_records.assert_not_called()

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_with_search_mass_paths_parameter(self, mock_run_mass_command, mock_get_records):
        """Test that search_mass_paths parameter is passed to get_records_from_stdout"""
        mass_path = "moose:/test/path"
        search_paths = ["moose:/test/path/a", "moose:/test/path/b"]
        mock_run_mass_command.return_value = "output"

        mock_empty_dir = MagicMock()
        mock_empty_dir.is_dir = True
        mock_empty_dir.is_empty = True

        mock_get_records.return_value = {
            "moose:/test/path/a/empty": mock_empty_dir
        }

        result = mass_list_empty_dirs(mass_path, search_mass_paths=search_paths, simulation=False)

        assert result == ["moose:/test/path/a/empty"]
        # Verify search_paths passed to get_records_from_stdout
        mock_get_records.assert_called_once_with("output", search_paths)

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_debug_logging_on_success(self, mock_run_mass_command, mock_get_records, caplog):
        """Test that debug logging occurs on successful execution"""
        import logging
        caplog.set_level(logging.DEBUG)

        mass_path = "moose:/test/path"
        output = "D moose:/test/path/empty"
        mock_run_mass_command.return_value = output

        mock_get_records.return_value = {}

        mass_list_empty_dirs(mass_path, simulation=False)

        assert "moo ls -Rl moose:/test/path output:" in caplog.text
        assert output in caplog.text

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_default_parameters(self, mock_run_mass_command, mock_get_records):
        """Test function with only required parameter (defaults for optional parameters)"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "output"

        mock_get_records.return_value = {}

        result = mass_list_empty_dirs(mass_path)

        assert result == []
        # Verify defaults: search_mass_paths=None, simulation=False
        mock_run_mass_command.assert_called_once_with(['moo', 'ls', '-Rl', mass_path])
        mock_get_records.assert_called_once_with("output", None)

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_multiple_empty_directories_mixed_with_files(self, mock_run_mass_command, mock_get_records):
        """Test with a mix of empty dirs, non-empty dirs, and files"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "output"

        # Create various record types
        mock_empty_dir1 = MagicMock()
        mock_empty_dir1.is_dir = True
        mock_empty_dir1.is_empty = True

        mock_empty_dir2 = MagicMock()
        mock_empty_dir2.is_dir = True
        mock_empty_dir2.is_empty = True

        mock_nonempty_dir = MagicMock()
        mock_nonempty_dir.is_dir = True
        mock_nonempty_dir.is_empty = False

        mock_file = MagicMock()
        mock_file.is_dir = False
        mock_file.is_empty = False

        mock_get_records.return_value = {
            "moose:/test/path/empty1": mock_empty_dir1,
            "moose:/test/path/nonempty": mock_nonempty_dir,
            "moose:/test/path/file.nc": mock_file,
            "moose:/test/path/empty2": mock_empty_dir2
        }

        result = mass_list_empty_dirs(mass_path, simulation=False)

        # Only empty directories should be returned
        assert len(result) == 2
        assert "moose:/test/path/empty1" in result
        assert "moose:/test/path/empty2" in result

    @patch('cdds.common.mass.get_records_from_stdout')
    @patch('cdds.common.mass.run_mass_command')
    def test_empty_stdout_returns_empty_list(self, mock_run_mass_command, mock_get_records):
        """Test that empty stdout returns empty list"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = ""

        mock_get_records.return_value = {}

        result = mass_list_empty_dirs(mass_path, simulation=False)

        assert result == []
        mock_get_records.assert_called_once_with("", None)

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

            result = mass_list_empty_dirs(mass_path, simulation=False)

            assert result == []
            # Verify correct command was called for each path
            assert mock_run_mass_command.call_args[0][0] == ['moo', 'ls', '-Rl', mass_path]
