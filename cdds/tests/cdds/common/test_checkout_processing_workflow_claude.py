# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.checkout_processing_workflow module.
"""
import argparse
import os
import shutil
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock, call

import pytest

from cdds.common.checkout_processing_workflow import (
    main_checkout_workflow,
    export_processing_workflow,
    parse_user_input,
    validate_arguments,
    update_rose_conf,
    get_request_files,
    update_workflow_names,
    parse_args,
)


class TestParseArgs:
    """Tests for parse_args function."""

    def test_parse_args_required_arguments(self):
        """Test that parse_args parses required arguments."""
        args = parse_args(['my_workflow', '/path/to/request.cfg'])
        assert args.workflow_name == 'my_workflow'
        assert args.request_path == '/path/to/request.cfg'
        assert args.workflow_destination == '~/roses'

    def test_parse_args_with_workflow_destination(self):
        """Test that parse_args accepts workflow_destination option."""
        args = parse_args(['my_workflow', '/path/to/request.cfg', '--workflow_destination', '/custom/path'])
        assert args.workflow_name == 'my_workflow'
        assert args.request_path == '/path/to/request.cfg'
        assert args.workflow_destination == '/custom/path'

    def test_parse_args_none_input(self):
        """Test that parse_args handles None input (uses sys.argv)."""
        with patch('sys.argv', ['script.py', 'workflow', '/path/request.cfg']):
            args = parse_args(None)
            assert args.workflow_name == 'workflow'
            assert args.request_path == '/path/request.cfg'


class TestValidateArguments:
    """Tests for validate_arguments function."""

    def test_validate_arguments_existing_request(self, tmp_path):
        """Test that validate_arguments passes for existing request file."""
        request_file = tmp_path / "request.cfg"
        request_file.write_text("[metadata]\n")

        args = argparse.Namespace(request_path=str(request_file))
        validate_arguments(args)

    def test_validate_arguments_missing_request_raises_error(self):
        """Test that validate_arguments raises RuntimeError for missing request file."""
        args = argparse.Namespace(request_path='/non/existent/request.cfg')

        with pytest.raises(RuntimeError) as exc_info:
            validate_arguments(args)
        assert 'No request file at /non/existent/request.cfg' in str(exc_info.value)


class TestExportProcessingWorkflow:
    """Tests for export_processing_workflow function."""

    @patch('shutil.copytree')
    def test_export_processing_workflow_copies_workflow(self, mock_copytree, tmp_path):
        """Test that export_processing_workflow copies workflow to destination."""
        destination = tmp_path / "workflow_dest"

        export_processing_workflow(destination)

        mock_copytree.assert_called_once()
        args = mock_copytree.call_args
        assert str(destination) in str(args[0])
        assert args[1]['dirs_exist_ok'] is True

    @patch('shutil.copytree')
    def test_export_processing_workflow_source_path(self, mock_copytree, tmp_path):
        """Test that export_processing_workflow uses correct source path."""
        destination = tmp_path / "workflow_dest"

        export_processing_workflow(destination)

        source_path = mock_copytree.call_args[0][0]
        assert 'workflows' in source_path
        assert 'processing' in source_path


class TestParseUserInput:
    """Tests for parse_user_input function."""

    @patch('builtins.input', return_value='y')
    @patch('shutil.rmtree')
    def test_parse_user_input_yes_deletes_directory(self, mock_rmtree, mock_input, tmp_path):
        """Test that parse_user_input deletes directory when user inputs 'y'."""
        workflow_dst = tmp_path / "workflow"
        workflow_dst.mkdir()

        result = parse_user_input(workflow_dst)

        mock_rmtree.assert_called_once_with(workflow_dst)
        assert result is None

    @patch('builtins.input', return_value='n')
    def test_parse_user_input_no_raises_eof_error(self, mock_input, tmp_path):
        """Test that parse_user_input raises EOFError when user inputs 'n'."""
        workflow_dst = tmp_path / "workflow"

        with pytest.raises(EOFError):
            parse_user_input(workflow_dst)

    @patch('builtins.input', side_effect=['invalid', 'y'])
    @patch('shutil.rmtree')
    def test_parse_user_input_invalid_then_valid(self, mock_rmtree, mock_input, tmp_path):
        """Test that parse_user_input recursively prompts on invalid input."""
        workflow_dst = tmp_path / "workflow"
        workflow_dst.mkdir()

        result = parse_user_input(workflow_dst)

        assert mock_input.call_count == 2
        mock_rmtree.assert_called_once_with(workflow_dst)


class TestGetRequestFiles:
    """Tests for get_request_files function."""

    def test_get_request_files_single_file(self, tmp_path):
        """Test that get_request_files returns single file when path is a file."""
        request_file = tmp_path / "request.cfg"
        request_file.write_text("[metadata]\n")

        result = get_request_files(str(request_file))

        assert result == [str(request_file)]

    def test_get_request_files_directory_with_files(self, tmp_path):
        """Test that get_request_files returns all matching files in directory."""
        request1 = tmp_path / "request1.cfg"
        request2 = tmp_path / "request2.cfg"
        other_file = tmp_path / "other.txt"

        request1.write_text("[metadata]\n")
        request2.write_text("[metadata]\n")
        other_file.write_text("content")

        result = get_request_files(str(tmp_path))

        assert len(result) == 2
        assert str(request1) in result
        assert str(request2) in result

    def test_get_request_files_directory_no_matching_files(self, tmp_path):
        """Test that get_request_files raises IOError when no matching files in directory."""
        other_file = tmp_path / "other.txt"
        other_file.write_text("content")

        with pytest.raises(IOError) as exc_info:
            get_request_files(str(tmp_path))
        assert "No request files matching the glob" in str(exc_info.value)

    def test_get_request_files_invalid_path_raises_error(self):
        """Test that get_request_files raises IOError for invalid path."""
        with pytest.raises(IOError) as exc_info:
            get_request_files('/non/existent/path')
        assert 'is not a file/directory' in str(exc_info.value)


class TestUpdateWorkflowNames:
    """Tests for update_workflow_names function."""

    @patch('cdds.common.checkout_processing_workflow.update_suite_conf_file')
    @patch('cdds.common.checkout_processing_workflow.read_request')
    @patch('cdds.common.checkout_processing_workflow.get_request_files')
    def test_update_workflow_names_single_request(self, mock_get_files, mock_read_request, mock_update_conf, tmp_path):
        """Test that update_workflow_names updates with single request file."""
        request_file = str(tmp_path / "request.cfg")
        conf_file = tmp_path / "rose-suite.conf"

        mock_get_files.return_value = [request_file]
        mock_request = Mock()
        mock_request.common.workflow_basename = 'test_workflow'
        mock_read_request.return_value = mock_request
        mock_update_conf.return_value = "Changes applied"

        update_workflow_names(request_file, conf_file)

        mock_get_files.assert_called_once_with(request_file)
        mock_read_request.assert_called_once_with(request_file)
        mock_update_conf.assert_called_once()

        call_args = mock_update_conf.call_args
        assert call_args[0][0] == conf_file
        assert call_args[0][1] == "template variables"
        assert 'WORKFLOW_NAMES' in call_args[0][2]
        workflow_names = call_args[0][2]['WORKFLOW_NAMES']
        assert len(workflow_names) == 1
        assert workflow_names[0] == ('cdds_test_workflow', request_file)

    @patch('cdds.common.checkout_processing_workflow.update_suite_conf_file')
    @patch('cdds.common.checkout_processing_workflow.read_request')
    @patch('cdds.common.checkout_processing_workflow.get_request_files')
    def test_update_workflow_names_multiple_requests(self, mock_get_files, mock_read_request, mock_update_conf, tmp_path):
        """Test that update_workflow_names handles multiple request files."""
        request1 = str(tmp_path / "request1.cfg")
        request2 = str(tmp_path / "request2.cfg")
        conf_file = tmp_path / "rose-suite.conf"

        mock_get_files.return_value = [request1, request2]

        mock_request1 = Mock()
        mock_request1.common.workflow_basename = 'workflow1'
        mock_request2 = Mock()
        mock_request2.common.workflow_basename = 'workflow2'

        mock_read_request.side_effect = [mock_request1, mock_request2]
        mock_update_conf.return_value = "Changes applied"

        update_workflow_names(str(tmp_path), conf_file)

        assert mock_read_request.call_count == 2

        call_args = mock_update_conf.call_args
        workflow_names = call_args[0][2]['WORKFLOW_NAMES']
        assert len(workflow_names) == 2
        assert workflow_names[0] == ('cdds_workflow1', request1)
        assert workflow_names[1] == ('cdds_workflow2', request2)


class TestUpdateRoseConf:
    """Tests for update_rose_conf function."""

    @patch('cdds.common.checkout_processing_workflow.update_workflow_names')
    @patch('cdds.common.checkout_processing_workflow.update_suite_conf_file')
    @patch('cdds.common.checkout_processing_workflow._NUMERICAL_VERSION', '1.2.3')
    def test_update_rose_conf_updates_version(self, mock_update_conf, mock_update_names, tmp_path):
        """Test that update_rose_conf updates CDDS_VERSION."""
        request_file = tmp_path / "request.cfg"
        request_file.write_text("[metadata]\n")
        workflow_dst = tmp_path / "workflow"
        workflow_dst.mkdir()
        conf_file = workflow_dst / "rose-suite.conf"

        args = argparse.Namespace(request_path=str(request_file))
        mock_update_conf.return_value = "Updated"

        update_rose_conf(args, workflow_dst)

        mock_update_conf.assert_called_once()
        call_args = mock_update_conf.call_args
        assert call_args[0][1] == "env"
        assert 'CDDS_VERSION' in call_args[0][2]
        assert call_args[0][2]['CDDS_VERSION'] == '1.2.3'
        assert call_args[1]['raw_value'] is True

    @patch('cdds.common.checkout_processing_workflow.update_workflow_names')
    @patch('cdds.common.checkout_processing_workflow.update_suite_conf_file')
    def test_update_rose_conf_calls_update_workflow_names(self, mock_update_conf, mock_update_names, tmp_path):
        """Test that update_rose_conf calls update_workflow_names."""
        request_file = tmp_path / "request.cfg"
        request_file.write_text("[metadata]\n")
        workflow_dst = tmp_path / "workflow"
        workflow_dst.mkdir()

        args = argparse.Namespace(request_path=str(request_file))
        mock_update_conf.return_value = "Updated"

        update_rose_conf(args, workflow_dst)

        mock_update_names.assert_called_once()
        call_args = mock_update_names.call_args
        assert str(request_file.absolute()) in str(call_args[0][0])

    @patch('cdds.common.checkout_processing_workflow.update_workflow_names')
    @patch('cdds.common.checkout_processing_workflow.update_suite_conf_file')
    def test_update_rose_conf_expands_path(self, mock_update_conf, mock_update_names, tmp_path):
        """Test that update_rose_conf expands user paths."""
        request_file = tmp_path / "request.cfg"
        request_file.write_text("[metadata]\n")
        workflow_dst = tmp_path / "workflow"
        workflow_dst.mkdir()

        args = argparse.Namespace(request_path=str(request_file))
        mock_update_conf.return_value = "Updated"

        update_rose_conf(args, workflow_dst)

        call_args = mock_update_names.call_args
        request_path = call_args[0][0]
        # Should be absolute path
        assert os.path.isabs(request_path)


class TestMainCheckoutWorkflow:
    """Tests for main_checkout_workflow function."""

    @patch('cdds.common.checkout_processing_workflow.update_rose_conf')
    @patch('cdds.common.checkout_processing_workflow.export_processing_workflow')
    @patch('cdds.common.checkout_processing_workflow.validate_arguments')
    @patch('cdds.common.checkout_processing_workflow.parse_args')
    def test_main_checkout_workflow_calls_functions_in_order(
            self, mock_parse, mock_validate, mock_export, mock_update, tmp_path):
        """Test that main_checkout_workflow calls functions in correct order."""
        request_file = tmp_path / "request.cfg"
        request_file.write_text("[metadata]\n")

        args = argparse.Namespace(
            workflow_name='test_workflow',
            request_path=str(request_file),
            workflow_destination=str(tmp_path)
        )
        mock_parse.return_value = args

        main_checkout_workflow(['test_workflow', str(request_file)])

        mock_parse.assert_called_once_with(['test_workflow', str(request_file)])
        mock_validate.assert_called_once_with(args)
        mock_export.assert_called_once()
        mock_update.assert_called_once()

    @patch('cdds.common.checkout_processing_workflow.update_rose_conf')
    @patch('cdds.common.checkout_processing_workflow.export_processing_workflow')
    @patch('cdds.common.checkout_processing_workflow.validate_arguments')
    @patch('cdds.common.checkout_processing_workflow.parse_args')
    def test_main_checkout_workflow_constructs_correct_path(
            self, mock_parse, mock_validate, mock_export, mock_update, tmp_path):
        """Test that main_checkout_workflow constructs correct workflow destination path."""
        request_file = tmp_path / "request.cfg"
        request_file.write_text("[metadata]\n")

        args = argparse.Namespace(
            workflow_name='test_workflow',
            request_path=str(request_file),
            workflow_destination=str(tmp_path)
        )
        mock_parse.return_value = args

        main_checkout_workflow(['test_workflow', str(request_file)])

        export_call_args = mock_export.call_args
        workflow_dst = export_call_args[0][0]
        assert workflow_dst == Path(tmp_path) / 'test_workflow'

    @patch('cdds.common.checkout_processing_workflow.update_rose_conf')
    @patch('cdds.common.checkout_processing_workflow.export_processing_workflow')
    @patch('cdds.common.checkout_processing_workflow.validate_arguments')
    @patch('cdds.common.checkout_processing_workflow.parse_args')
    def test_main_checkout_workflow_expands_tilde(
            self, mock_parse, mock_validate, mock_export, mock_update, tmp_path):
        """Test that main_checkout_workflow expands tilde in workflow destination."""
        request_file = tmp_path / "request.cfg"
        request_file.write_text("[metadata]\n")

        args = argparse.Namespace(
            workflow_name='test_workflow',
            request_path=str(request_file),
            workflow_destination='~/test_dir'
        )
        mock_parse.return_value = args

        main_checkout_workflow(['test_workflow', str(request_file)])

        export_call_args = mock_export.call_args
        workflow_dst = export_call_args[0][0]
        # Should not contain tilde
        assert '~' not in str(workflow_dst)

    @patch('cdds.common.checkout_processing_workflow.update_rose_conf')
    @patch('cdds.common.checkout_processing_workflow.export_processing_workflow')
    @patch('cdds.common.checkout_processing_workflow.validate_arguments')
    @patch('cdds.common.checkout_processing_workflow.parse_args')
    def test_main_checkout_workflow_none_arguments(
            self, mock_parse, mock_validate, mock_export, mock_update):
        """Test that main_checkout_workflow handles None arguments."""
        args = argparse.Namespace(
            workflow_name='test_workflow',
            request_path='/tmp/request.cfg',
            workflow_destination='/tmp'
        )
        mock_parse.return_value = args

        main_checkout_workflow(None)

        mock_parse.assert_called_once_with(None)
