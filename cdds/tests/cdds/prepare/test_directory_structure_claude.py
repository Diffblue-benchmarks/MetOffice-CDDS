# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.directory_structure module.
"""
import os
import pytest
import shutil
import tempfile
from argparse import Namespace
from unittest.mock import Mock, patch, MagicMock, call

from cdds.prepare.directory_structure import create_cdds_directory_structure
from cdds.common.constants import INPUT_DATA_DIRECTORY, OUTPUT_DATA_DIRECTORY, LOG_DIRECTORY, COMPONENT_LIST


class TestCreateCddsDirectoryStructure:
    """Tests for create_cdds_directory_structure function."""

    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_creates_basic_directory_structure(
        self, mock_read_request, mock_plugin_store, mock_create_directory
    ):
        """Test that the basic directory structure is created."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = False
        mock_request.conversion.delete_preexisting_proc_dir = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/test/data'
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify
        mock_read_request.assert_called_once_with('/path/to/request.conf')
        mock_plugin_store.instance.assert_called_once()

        # Verify data directories are created
        expected_calls = [
            call('/test/data/input'),
            call('/test/data/output'),
        ]
        # Add proc/component/log directories
        for component in COMPONENT_LIST:
            expected_calls.append(call(f'/test/proc/{component}/log'))

        mock_create_directory.assert_has_calls(expected_calls, any_order=True)
        assert mock_create_directory.call_count == 2 + len(COMPONENT_LIST)

    @patch('cdds.prepare.directory_structure.shutil.rmtree')
    @patch('cdds.prepare.directory_structure.os.path.exists')
    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_deletes_preexisting_data_dir_when_flag_set(
        self, mock_read_request, mock_plugin_store, mock_create_directory,
        mock_exists, mock_rmtree
    ):
        """Test that preexisting data directory is deleted when flag is True."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = True
        mock_request.conversion.delete_preexisting_proc_dir = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/test/data'
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_exists.side_effect = lambda path: path == '/test/data'

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify data directory was deleted
        mock_rmtree.assert_any_call('/test/data')

    @patch('cdds.prepare.directory_structure.shutil.rmtree')
    @patch('cdds.prepare.directory_structure.os.path.exists')
    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_deletes_preexisting_proc_dir_when_flag_set(
        self, mock_read_request, mock_plugin_store, mock_create_directory,
        mock_exists, mock_rmtree
    ):
        """Test that preexisting proc directory is deleted when flag is True."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = False
        mock_request.conversion.delete_preexisting_proc_dir = True
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/test/data'
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_exists.side_effect = lambda path: path == '/test/proc'

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify proc directory was deleted
        mock_rmtree.assert_any_call('/test/proc')

    @patch('cdds.prepare.directory_structure.shutil.rmtree')
    @patch('cdds.prepare.directory_structure.os.path.exists')
    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_deletes_both_dirs_when_both_flags_set(
        self, mock_read_request, mock_plugin_store, mock_create_directory,
        mock_exists, mock_rmtree
    ):
        """Test that both directories are deleted when both flags are True."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = True
        mock_request.conversion.delete_preexisting_proc_dir = True
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/test/data'
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_exists.return_value = True

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify both directories were deleted
        mock_rmtree.assert_any_call('/test/data')
        mock_rmtree.assert_any_call('/test/proc')
        assert mock_rmtree.call_count == 2

    @patch('cdds.prepare.directory_structure.shutil.rmtree')
    @patch('cdds.prepare.directory_structure.os.path.exists')
    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_does_not_delete_if_dirs_dont_exist(
        self, mock_read_request, mock_plugin_store, mock_create_directory,
        mock_exists, mock_rmtree
    ):
        """Test that rmtree is not called if directories don't exist."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = True
        mock_request.conversion.delete_preexisting_proc_dir = True
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/test/data'
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_exists.return_value = False

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify rmtree was not called
        mock_rmtree.assert_not_called()

    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_creates_all_component_log_directories(
        self, mock_read_request, mock_plugin_store, mock_create_directory
    ):
        """Test that log directories are created for all components."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = False
        mock_request.conversion.delete_preexisting_proc_dir = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/test/data'
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify log directories for all components
        for component in COMPONENT_LIST:
            expected_log_dir = f'/test/proc/{component}/log'
            mock_create_directory.assert_any_call(expected_log_dir)

    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_uses_correct_input_output_directory_names(
        self, mock_read_request, mock_plugin_store, mock_create_directory
    ):
        """Test that correct input and output directory names are used."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = False
        mock_request.conversion.delete_preexisting_proc_dir = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/test/data'
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify correct directory names are used
        mock_create_directory.assert_any_call(f'/test/data/{INPUT_DATA_DIRECTORY}')
        mock_create_directory.assert_any_call(f'/test/data/{OUTPUT_DATA_DIRECTORY}')

    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_plugin_methods_called_with_request(
        self, mock_read_request, mock_plugin_store, mock_create_directory
    ):
        """Test that plugin methods are called with the correct request object."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = False
        mock_request.conversion.delete_preexisting_proc_dir = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/test/data'
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify plugin methods called with request
        assert mock_plugin.data_directory.call_count >= 1
        assert mock_plugin.proc_directory.call_count >= 1
        mock_plugin.data_directory.assert_any_call(mock_request)
        mock_plugin.proc_directory.assert_any_call(mock_request)

    @patch('cdds.prepare.directory_structure.shutil.rmtree')
    @patch('cdds.prepare.directory_structure.os.path.exists')
    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_deletion_happens_before_creation(
        self, mock_read_request, mock_plugin_store, mock_create_directory,
        mock_exists, mock_rmtree
    ):
        """Test that directory deletion happens before directory creation."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = True
        mock_request.conversion.delete_preexisting_proc_dir = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/test/data'
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_exists.side_effect = lambda path: path == '/test/data'

        # Track call order
        call_order = []
        mock_rmtree.side_effect = lambda path: call_order.append(('rmtree', path))
        mock_create_directory.side_effect = lambda path: call_order.append(('create', path))

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify rmtree called before any create_directory calls
        rmtree_indices = [i for i, (op, _) in enumerate(call_order) if op == 'rmtree']
        create_indices = [i for i, (op, _) in enumerate(call_order) if op == 'create']

        assert len(rmtree_indices) > 0
        assert len(create_indices) > 0
        assert all(rm_idx < create_indices[0] for rm_idx in rmtree_indices)

    @patch('cdds.prepare.directory_structure.logging.getLogger')
    @patch('cdds.prepare.directory_structure.shutil.rmtree')
    @patch('cdds.prepare.directory_structure.os.path.exists')
    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_logs_directory_deletion(
        self, mock_read_request, mock_plugin_store, mock_create_directory,
        mock_exists, mock_rmtree, mock_get_logger
    ):
        """Test that directory deletion is logged."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = True
        mock_request.conversion.delete_preexisting_proc_dir = True
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/test/data'
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_exists.return_value = True

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify logging was called with deletion messages
        info_calls = [call.args[0] for call in mock_logger.info.call_args_list]
        assert any('Delete existing CDDS data directory' in msg for msg in info_calls)
        assert any('Delete existing CDDS proc directory' in msg for msg in info_calls)

    @patch('cdds.prepare.directory_structure.logging.getLogger')
    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_logs_directory_information(
        self, mock_read_request, mock_plugin_store, mock_create_directory,
        mock_get_logger
    ):
        """Test that directory information and useful commands are logged."""
        # Setup mocks
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = False
        mock_request.conversion.delete_preexisting_proc_dir = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/test/data'
        mock_plugin.proc_directory.return_value = '/test/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify logging includes directory paths and useful commands
        info_calls = [call.args[0] for call in mock_logger.info.call_args_list]

        # Check for directory information
        assert any('Directories:' in msg for msg in info_calls)
        assert any('proc' in msg and '/test/proc' in msg for msg in info_calls)
        assert any('data' in msg and '/test/data' in msg for msg in info_calls)

        # Check for useful commands (symlink commands)
        assert any('Useful commands:' in msg for msg in info_calls)
        assert any('ln -s' in msg and '/test/proc' in msg and 'proc' in msg for msg in info_calls)
        assert any('ln -s' in msg and '/test/data' in msg and 'data' in msg for msg in info_calls)

    @patch('cdds.prepare.directory_structure.create_directory')
    @patch('cdds.prepare.directory_structure.PluginStore')
    @patch('cdds.prepare.directory_structure.read_request')
    def test_with_different_directory_paths(
        self, mock_read_request, mock_plugin_store, mock_create_directory
    ):
        """Test function works with different directory paths."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.delete_preexisting_data_dir = False
        mock_request.conversion.delete_preexisting_proc_dir = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin.data_directory.return_value = '/custom/path/to/data'
        mock_plugin.proc_directory.return_value = '/another/custom/proc'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        args = Namespace(request='/path/to/request.conf')

        # Execute
        create_cdds_directory_structure(args)

        # Verify correct paths are used
        mock_create_directory.assert_any_call('/custom/path/to/data/input')
        mock_create_directory.assert_any_call('/custom/path/to/data/output')
        mock_create_directory.assert_any_call('/another/custom/proc/prepare/log')
