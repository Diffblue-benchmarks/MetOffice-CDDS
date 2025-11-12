# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.command_line.main_populate_inventory function.
"""
import pytest
import os
import tempfile
import gzip
from unittest.mock import Mock, patch, MagicMock, call
from argparse import Namespace
from cdds.inventory import command_line
from cdds.inventory.dao import DBVariableStatus


class TestMainPopulateInventory:
    """Tests for main_populate_inventory function."""

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_file')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    def test_main_populate_inventory_success_from_crepp_file(
        self, mock_parse_args, mock_configure_logger, mock_get_log_datestamp,
        mock_setup_db, mock_populate_from_file, mock_archive_and_replace
    ):
        """Test main_populate_inventory successfully processes CREPP file."""
        # Setup mocks
        mock_args = Namespace(
            log_name='inventory',
            log_level=20,  # INFO
            append_log=False,
            root_inventory_dir='/tmp/inventory',
            crepp_filepath='/tmp/crepp_data.txt',
            output_mass_suffix=None,
            output_mass_root=None
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T120000'
        mock_db_connection = Mock()
        mock_setup_db.return_value = mock_db_connection

        # Execute
        exit_code = command_line.main_populate_inventory(['--crepp_filepath', '/tmp/crepp_data.txt'])

        # Verify
        assert exit_code == 0
        mock_configure_logger.assert_called_once_with('inventory', 20, False)
        mock_setup_db.assert_called_once_with('/tmp/inventory/inventory_20251112T120000.db')
        mock_populate_from_file.assert_called_once_with(mock_db_connection, '/tmp/crepp_data.txt')
        mock_archive_and_replace.assert_called_once_with(
            '/tmp/inventory/inventory_20251112T120000.db',
            '/tmp/inventory/inventory.db'
        )

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_mass')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    def test_main_populate_inventory_success_from_mass(
        self, mock_parse_args, mock_configure_logger, mock_get_log_datestamp,
        mock_setup_db, mock_populate_from_mass, mock_archive_and_replace
    ):
        """Test main_populate_inventory successfully processes MASS location."""
        # Setup mocks
        mock_args = Namespace(
            log_name='inventory',
            log_level=20,
            append_log=False,
            root_inventory_dir='/tmp/inventory',
            crepp_filepath=None,
            output_mass_suffix='cdds/output',
            output_mass_root='/mass/root'
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T120000'
        mock_db_connection = Mock()
        mock_setup_db.return_value = mock_db_connection

        # Execute
        exit_code = command_line.main_populate_inventory()

        # Verify
        assert exit_code == 0
        mock_setup_db.assert_called_once_with('/tmp/inventory/inventory_20251112T120000.db')
        mock_populate_from_mass.assert_called_once_with(mock_db_connection, '/mass/root/cdds/output')
        mock_archive_and_replace.assert_called_once()

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_file')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    @patch('cdds.inventory.command_line.logging.getLogger')
    def test_main_populate_inventory_logs_version(
        self, mock_get_logger, mock_parse_args, mock_configure_logger,
        mock_get_log_datestamp, mock_setup_db, mock_populate_from_file,
        mock_archive_and_replace
    ):
        """Test main_populate_inventory logs the CDDS version."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Namespace(
            log_name='test_log',
            log_level=10,
            append_log=True,
            root_inventory_dir='/tmp/inventory',
            crepp_filepath='/tmp/data.txt',
            output_mass_suffix=None,
            output_mass_root=None
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T120000'
        mock_db_connection = Mock()
        mock_setup_db.return_value = mock_db_connection

        # Execute
        command_line.main_populate_inventory()

        # Verify logger.info was called with version
        assert any('version' in str(call_args).lower()
                   for call_args in mock_logger.info.call_args_list)

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_file')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    @patch('cdds.inventory.command_line.logging.getLogger')
    def test_main_populate_inventory_with_exception_returns_1(
        self, mock_get_logger, mock_parse_args, mock_configure_logger,
        mock_get_log_datestamp, mock_setup_db, mock_populate_from_file,
        mock_archive_and_replace
    ):
        """Test main_populate_inventory returns 1 when exception occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Namespace(
            log_name='inventory',
            log_level=20,
            append_log=False,
            root_inventory_dir='/tmp/inventory',
            crepp_filepath='/tmp/data.txt',
            output_mass_suffix=None,
            output_mass_root=None
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T120000'
        mock_db_connection = Mock()
        mock_setup_db.return_value = mock_db_connection
        mock_populate_from_file.side_effect = RuntimeError("Failed to populate")

        # Execute
        exit_code = command_line.main_populate_inventory()

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_file')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    @patch('cdds.inventory.command_line.logging.getLogger')
    def test_main_populate_inventory_with_io_error_propagates_exception(
        self, mock_get_logger, mock_parse_args, mock_configure_logger,
        mock_get_log_datestamp, mock_setup_db, mock_populate_from_file,
        mock_archive_and_replace
    ):
        """Test main_populate_inventory propagates exception when setup_db fails.

        Note: setup_db is called outside the try-except block, so exceptions
        from it will propagate up to the caller.
        """
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Namespace(
            log_name='inventory',
            log_level=20,
            append_log=False,
            root_inventory_dir='/tmp/inventory',
            crepp_filepath='/tmp/data.txt',
            output_mass_suffix=None,
            output_mass_root=None
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T120000'
        mock_setup_db.side_effect = IOError("Cannot create database")

        # Execute and verify exception is raised
        with pytest.raises(IOError, match="Cannot create database"):
            command_line.main_populate_inventory()

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_mass')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    @patch('cdds.inventory.command_line.logging.getLogger')
    def test_main_populate_inventory_with_keyboard_interrupt_returns_1(
        self, mock_get_logger, mock_parse_args, mock_configure_logger,
        mock_get_log_datestamp, mock_setup_db, mock_populate_from_mass,
        mock_archive_and_replace
    ):
        """Test main_populate_inventory returns 1 when KeyboardInterrupt occurs."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_args = Namespace(
            log_name='inventory',
            log_level=20,
            append_log=False,
            root_inventory_dir='/tmp/inventory',
            crepp_filepath=None,
            output_mass_suffix='cdds',
            output_mass_root='/mass'
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T120000'
        mock_db_connection = Mock()
        mock_setup_db.return_value = mock_db_connection
        mock_populate_from_mass.side_effect = KeyboardInterrupt()

        # Execute
        exit_code = command_line.main_populate_inventory()

        # Verify
        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_file')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    def test_main_populate_inventory_constructs_correct_paths(
        self, mock_parse_args, mock_configure_logger, mock_get_log_datestamp,
        mock_setup_db, mock_populate_from_file, mock_archive_and_replace
    ):
        """Test main_populate_inventory constructs correct file paths."""
        # Setup mocks
        mock_args = Namespace(
            log_name='inventory',
            log_level=20,
            append_log=False,
            root_inventory_dir='/custom/inventory/path',
            crepp_filepath='/custom/crepp.txt',
            output_mass_suffix=None,
            output_mass_root=None
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T123456'
        mock_db_connection = Mock()
        mock_setup_db.return_value = mock_db_connection

        # Execute
        exit_code = command_line.main_populate_inventory()

        # Verify
        assert exit_code == 0
        mock_setup_db.assert_called_once_with('/custom/inventory/path/inventory_20251112T123456.db')
        mock_archive_and_replace.assert_called_once_with(
            '/custom/inventory/path/inventory_20251112T123456.db',
            '/custom/inventory/path/inventory.db'
        )

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_mass')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    def test_main_populate_inventory_constructs_correct_mass_path(
        self, mock_parse_args, mock_configure_logger, mock_get_log_datestamp,
        mock_setup_db, mock_populate_from_mass, mock_archive_and_replace
    ):
        """Test main_populate_inventory constructs correct MASS path."""
        # Setup mocks
        mock_args = Namespace(
            log_name='inventory',
            log_level=20,
            append_log=False,
            root_inventory_dir='/tmp/inventory',
            crepp_filepath=None,
            output_mass_suffix='suffix/path',
            output_mass_root='/root/mass/location'
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T120000'
        mock_db_connection = Mock()
        mock_setup_db.return_value = mock_db_connection

        # Execute
        exit_code = command_line.main_populate_inventory()

        # Verify
        assert exit_code == 0
        mock_populate_from_mass.assert_called_once_with(
            mock_db_connection,
            '/root/mass/location/suffix/path'
        )

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_file')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    def test_main_populate_inventory_respects_log_settings(
        self, mock_parse_args, mock_configure_logger, mock_get_log_datestamp,
        mock_setup_db, mock_populate_from_file, mock_archive_and_replace
    ):
        """Test main_populate_inventory respects log configuration settings."""
        # Setup mocks
        mock_args = Namespace(
            log_name='custom_log_name',
            log_level=10,  # DEBUG
            append_log=True,
            root_inventory_dir='/tmp/inventory',
            crepp_filepath='/tmp/data.txt',
            output_mass_suffix=None,
            output_mass_root=None
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T120000'
        mock_db_connection = Mock()
        mock_setup_db.return_value = mock_db_connection

        # Execute
        exit_code = command_line.main_populate_inventory()

        # Verify
        assert exit_code == 0
        mock_configure_logger.assert_called_once_with('custom_log_name', 10, True)

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_file')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    def test_main_populate_inventory_no_exception_before_archive_called(
        self, mock_parse_args, mock_configure_logger, mock_get_log_datestamp,
        mock_setup_db, mock_populate_from_file, mock_archive_and_replace
    ):
        """Test archive_and_replace_file is only called after successful population."""
        # Setup mocks
        mock_args = Namespace(
            log_name='inventory',
            log_level=20,
            append_log=False,
            root_inventory_dir='/tmp/inventory',
            crepp_filepath='/tmp/data.txt',
            output_mass_suffix=None,
            output_mass_root=None
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T120000'
        mock_db_connection = Mock()
        mock_setup_db.return_value = mock_db_connection
        mock_populate_from_file.side_effect = RuntimeError("Population failed")

        # Execute
        exit_code = command_line.main_populate_inventory()

        # Verify
        assert exit_code == 1
        mock_archive_and_replace.assert_not_called()

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_file')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    def test_main_populate_inventory_with_custom_arguments(
        self, mock_parse_args, mock_configure_logger, mock_get_log_datestamp,
        mock_setup_db, mock_populate_from_file, mock_archive_and_replace
    ):
        """Test main_populate_inventory with custom arguments passed."""
        # Setup mocks
        mock_args = Namespace(
            log_name='inventory',
            log_level=20,
            append_log=False,
            root_inventory_dir='/tmp/inventory',
            crepp_filepath='/tmp/data.txt',
            output_mass_suffix=None,
            output_mass_root=None
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T120000'
        mock_db_connection = Mock()
        mock_setup_db.return_value = mock_db_connection

        # Execute with custom arguments
        custom_args = ['-i', '/custom/path', '--crepp_filepath', '/custom/data.txt']
        exit_code = command_line.main_populate_inventory(custom_args)

        # Verify
        assert exit_code == 0
        mock_parse_args.assert_called_once_with(custom_args)

    @patch('cdds.inventory.command_line.archive_and_replace_file')
    @patch('cdds.inventory.command_line.populate_inventory_from_file')
    @patch('cdds.inventory.command_line.setup_db')
    @patch('cdds.inventory.command_line.get_log_datestamp')
    @patch('cdds.inventory.command_line.configure_logger')
    @patch('cdds.inventory.command_line.parse_args')
    def test_main_populate_inventory_calls_functions_in_correct_order(
        self, mock_parse_args, mock_configure_logger, mock_get_log_datestamp,
        mock_setup_db, mock_populate_from_file, mock_archive_and_replace
    ):
        """Test main_populate_inventory calls functions in the correct order."""
        # Setup mocks
        mock_args = Namespace(
            log_name='inventory',
            log_level=20,
            append_log=False,
            root_inventory_dir='/tmp/inventory',
            crepp_filepath='/tmp/data.txt',
            output_mass_suffix=None,
            output_mass_root=None
        )
        mock_parse_args.return_value = mock_args
        mock_get_log_datestamp.return_value = '20251112T120000'
        mock_db_connection = Mock()
        mock_setup_db.return_value = mock_db_connection

        # Create a manager to track call order
        manager = Mock()
        manager.attach_mock(mock_parse_args, 'parse_args')
        manager.attach_mock(mock_configure_logger, 'configure_logger')
        manager.attach_mock(mock_get_log_datestamp, 'get_log_datestamp')
        manager.attach_mock(mock_setup_db, 'setup_db')
        manager.attach_mock(mock_populate_from_file, 'populate_from_file')
        manager.attach_mock(mock_archive_and_replace, 'archive_and_replace')

        # Execute
        exit_code = command_line.main_populate_inventory()

        # Verify order
        assert exit_code == 0
        expected_calls = [
            call.parse_args(None),
            call.configure_logger('inventory', 20, False),
            call.get_log_datestamp(),
            call.setup_db('/tmp/inventory/inventory_20251112T120000.db'),
            call.populate_from_file(mock_db_connection, '/tmp/data.txt'),
            call.archive_and_replace('/tmp/inventory/inventory_20251112T120000.db',
                                     '/tmp/inventory/inventory.db')
        ]
        assert manager.mock_calls == expected_calls
