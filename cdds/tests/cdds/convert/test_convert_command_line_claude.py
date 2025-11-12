# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.command_line module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from argparse import Namespace
from cdds.convert import command_line
from cdds.convert.exceptions import (
    OrganiseEnvironmentError,
    OrganiseTransposeError,
    WrapperEnvironmentError,
    WrapperMissingFilesError
)


class TestParseArgsConcatSetup:
    """Tests for _parse_args_concat_setup function."""

    @patch('cdds.convert.command_line.load_plugin')
    @patch('sys.argv', ['script.py', '/path/to/config.conf', '/path/to/log.log'])
    def test_parse_args_concat_setup_with_minimal_arguments(self, mock_load_plugin):
        """Test _parse_args_concat_setup with only required arguments."""
        config_file, log_file, append_log = command_line._parse_args_concat_setup()

        assert config_file == '/path/to/config.conf'
        assert log_file == '/path/to/log.log'
        assert append_log is False
        mock_load_plugin.assert_called_once_with('CMIP6', '', '')

    @patch('cdds.convert.command_line.load_plugin')
    @patch('sys.argv', ['script.py', '/path/to/config.conf', '/path/to/log.log',
                        '--append_log'])
    def test_parse_args_concat_setup_with_append_log(self, mock_load_plugin):
        """Test _parse_args_concat_setup with append_log flag."""
        config_file, log_file, append_log = command_line._parse_args_concat_setup()

        assert config_file == '/path/to/config.conf'
        assert log_file == '/path/to/log.log'
        assert append_log is True
        mock_load_plugin.assert_called_once_with('CMIP6', '', '')

    @patch('cdds.convert.command_line.load_plugin')
    @patch('sys.argv', ['script.py', '/config.conf', '/log.log',
                        '--plugin_id', 'CustomPlugin'])
    def test_parse_args_concat_setup_with_plugin_id(self, mock_load_plugin):
        """Test _parse_args_concat_setup with custom plugin_id."""
        config_file, log_file, append_log = command_line._parse_args_concat_setup()

        assert config_file == '/config.conf'
        assert log_file == '/log.log'
        assert append_log is False
        mock_load_plugin.assert_called_once_with('CustomPlugin', '', '')

    @patch('cdds.convert.command_line.PluginStore')
    @patch('cdds.convert.command_line.load_plugin')
    @patch('sys.argv', ['script.py', '/config.conf', '/log.log',
                        '--external_plugin', 'my.plugin.module',
                        '--external_plugin_location', '/path/to/plugin'])
    def test_parse_args_concat_setup_with_external_plugin(
        self, mock_load_plugin, mock_plugin_store
    ):
        """Test _parse_args_concat_setup with external plugin arguments."""
        config_file, log_file, append_log = command_line._parse_args_concat_setup()

        assert config_file == '/config.conf'
        assert log_file == '/log.log'
        assert append_log is False
        mock_load_plugin.assert_called_once_with(
            'CMIP6',
            'my.plugin.module',
            '/path/to/plugin'
        )

    @patch('cdds.convert.command_line.PluginStore')
    @patch('cdds.convert.command_line.load_plugin')
    @patch('sys.argv', ['script.py', '/config.conf', '/log.log',
                        '--model_params_dir', '/path/to/model/params'])
    def test_parse_args_concat_setup_with_model_params_dir(
        self, mock_load_plugin, mock_plugin_store
    ):
        """Test _parse_args_concat_setup with model_params_dir argument."""
        mock_plugin = Mock()
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        config_file, log_file, append_log = command_line._parse_args_concat_setup()

        assert config_file == '/config.conf'
        assert log_file == '/log.log'
        assert append_log is False
        mock_plugin.overload_models_parameters.assert_called_once_with(
            '/path/to/model/params'
        )

    @patch('cdds.convert.command_line.load_plugin')
    @patch('sys.argv', ['script.py', '/config.conf', '/log.log',
                        '--append_log',
                        '--plugin_id', 'TestPlugin',
                        '--external_plugin', 'ext.plugin',
                        '--external_plugin_location', '/ext/path'])
    def test_parse_args_concat_setup_with_all_arguments(self, mock_load_plugin):
        """Test _parse_args_concat_setup with all optional arguments."""
        config_file, log_file, append_log = command_line._parse_args_concat_setup()

        assert config_file == '/config.conf'
        assert log_file == '/log.log'
        assert append_log is True
        mock_load_plugin.assert_called_once_with(
            'TestPlugin',
            'ext.plugin',
            '/ext/path'
        )

    @patch('cdds.convert.command_line.load_plugin')
    @patch('sys.argv', ['script.py'])
    def test_parse_args_concat_setup_missing_required_args(self, mock_load_plugin):
        """Test _parse_args_concat_setup with missing required arguments."""
        with pytest.raises(SystemExit):
            command_line._parse_args_concat_setup()


class TestMainConcatenationSetup:
    """Tests for main_concatenation_setup function."""

    @patch('cdds.convert.command_line.concatenation_setup')
    @patch('cdds.convert.command_line._parse_args_concat_setup')
    def test_main_concatenation_setup_success(
        self, mock_parse_args, mock_concat_setup
    ):
        """Test main_concatenation_setup returns 0 on success."""
        mock_parse_args.return_value = ('/config.conf', '/log.log', False)

        exit_code = command_line.main_concatenation_setup()

        assert exit_code == 0
        mock_concat_setup.assert_called_once_with('/config.conf', '/log.log', False)

    @patch('cdds.convert.command_line.logging.getLogger')
    @patch('cdds.convert.command_line.concatenation_setup')
    @patch('cdds.convert.command_line._parse_args_concat_setup')
    def test_main_concatenation_setup_with_exception(
        self, mock_parse_args, mock_concat_setup, mock_get_logger
    ):
        """Test main_concatenation_setup returns 1 when exception occurs."""
        mock_parse_args.return_value = ('/config.conf', '/log.log', False)
        mock_concat_setup.side_effect = RuntimeError("Setup failed")
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_concatenation_setup()

        assert exit_code == 1

    @patch('cdds.convert.command_line.logging.getLogger')
    @patch('cdds.convert.command_line.concatenation_setup')
    @patch('cdds.convert.command_line._parse_args_concat_setup')
    def test_main_concatenation_setup_with_keyboard_interrupt(
        self, mock_parse_args, mock_concat_setup, mock_get_logger
    ):
        """Test main_concatenation_setup handles KeyboardInterrupt."""
        mock_parse_args.return_value = ('/config.conf', '/log.log', True)
        mock_concat_setup.side_effect = KeyboardInterrupt()
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_concatenation_setup()

        assert exit_code == 1

    @patch('cdds.convert.command_line.concatenation_setup')
    @patch('cdds.convert.command_line._parse_args_concat_setup')
    def test_main_concatenation_setup_with_append_log(
        self, mock_parse_args, mock_concat_setup
    ):
        """Test main_concatenation_setup with append_log flag set."""
        mock_parse_args.return_value = ('/config.conf', '/log.log', True)

        exit_code = command_line.main_concatenation_setup()

        assert exit_code == 0
        mock_concat_setup.assert_called_once_with('/config.conf', '/log.log', True)


class TestMainConcatenationBatch:
    """Tests for main_concatenation_batch function."""

    @patch('cdds.convert.command_line.batch_concatenation')
    @patch('cdds.convert.command_line.configure_logger')
    @patch('sys.argv', ['script.py', '/path/to/db.sqlite', '/path/to/log.log'])
    def test_main_concatenation_batch_with_minimal_arguments(
        self, mock_configure_logger, mock_batch_concat
    ):
        """Test main_concatenation_batch with only required arguments."""
        exit_code = command_line.main_concatenation_batch()

        assert exit_code == 0
        mock_configure_logger.assert_called_once_with(
            '/path/to/log.log', 0, False, threaded=True
        )
        mock_batch_concat.assert_called_once_with(
            '/path/to/db.sqlite', 1, dummy_run=False
        )

    @patch('cdds.convert.command_line.batch_concatenation')
    @patch('cdds.convert.command_line.configure_logger')
    @patch('sys.argv', ['script.py', '/db.sqlite', '/log.log', '-a'])
    def test_main_concatenation_batch_with_append_log_short_form(
        self, mock_configure_logger, mock_batch_concat
    ):
        """Test main_concatenation_batch with -a append_log flag."""
        exit_code = command_line.main_concatenation_batch()

        assert exit_code == 0
        mock_configure_logger.assert_called_once_with(
            '/log.log', 0, True, threaded=True
        )

    @patch('cdds.convert.command_line.batch_concatenation')
    @patch('cdds.convert.command_line.configure_logger')
    @patch('sys.argv', ['script.py', '/db.sqlite', '/log.log', '--append_log'])
    def test_main_concatenation_batch_with_append_log_long_form(
        self, mock_configure_logger, mock_batch_concat
    ):
        """Test main_concatenation_batch with --append_log flag."""
        exit_code = command_line.main_concatenation_batch()

        assert exit_code == 0
        mock_configure_logger.assert_called_once_with(
            '/log.log', 0, True, threaded=True
        )

    @patch('cdds.convert.command_line.batch_concatenation')
    @patch('cdds.convert.command_line.configure_logger')
    @patch('sys.argv', ['script.py', '/db.sqlite', '/log.log', '-n', '4'])
    def test_main_concatenation_batch_with_nthreads_short_form(
        self, mock_configure_logger, mock_batch_concat
    ):
        """Test main_concatenation_batch with -n nthreads argument."""
        exit_code = command_line.main_concatenation_batch()

        assert exit_code == 0
        mock_batch_concat.assert_called_once_with(
            '/db.sqlite', 4, dummy_run=False
        )

    @patch('cdds.convert.command_line.batch_concatenation')
    @patch('cdds.convert.command_line.configure_logger')
    @patch('sys.argv', ['script.py', '/db.sqlite', '/log.log', '--nthreads', '8'])
    def test_main_concatenation_batch_with_nthreads_long_form(
        self, mock_configure_logger, mock_batch_concat
    ):
        """Test main_concatenation_batch with --nthreads argument."""
        exit_code = command_line.main_concatenation_batch()

        assert exit_code == 0
        mock_batch_concat.assert_called_once_with(
            '/db.sqlite', 8, dummy_run=False
        )

    @patch('cdds.convert.command_line.batch_concatenation')
    @patch('cdds.convert.command_line.configure_logger')
    @patch('sys.argv', ['script.py', '/db.sqlite', '/log.log', '--simulate'])
    def test_main_concatenation_batch_with_simulate_flag(
        self, mock_configure_logger, mock_batch_concat
    ):
        """Test main_concatenation_batch with --simulate flag."""
        exit_code = command_line.main_concatenation_batch()

        assert exit_code == 0
        mock_batch_concat.assert_called_once_with(
            '/db.sqlite', 1, dummy_run=True
        )

    @patch('cdds.convert.command_line.batch_concatenation')
    @patch('cdds.convert.command_line.configure_logger')
    @patch('sys.argv', ['script.py', '/db.sqlite', '/log.log', '-a', '-n', '4',
                        '--simulate'])
    def test_main_concatenation_batch_with_all_arguments(
        self, mock_configure_logger, mock_batch_concat
    ):
        """Test main_concatenation_batch with all optional arguments."""
        exit_code = command_line.main_concatenation_batch()

        assert exit_code == 0
        mock_configure_logger.assert_called_once_with(
            '/log.log', 0, True, threaded=True
        )
        mock_batch_concat.assert_called_once_with(
            '/db.sqlite', 4, dummy_run=True
        )

    @patch('cdds.convert.command_line.logging.getLogger')
    @patch('cdds.convert.command_line.batch_concatenation')
    @patch('cdds.convert.command_line.configure_logger')
    @patch('sys.argv', ['script.py', '/db.sqlite', '/log.log'])
    def test_main_concatenation_batch_with_exception(
        self, mock_configure_logger, mock_batch_concat, mock_get_logger
    ):
        """Test main_concatenation_batch returns 1 when exception occurs."""
        mock_batch_concat.side_effect = RuntimeError("Concatenation failed")
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_concatenation_batch()

        assert exit_code == 1
        mock_logger.critical.assert_called_once_with(
            'Concatenation failed', exc_info=1
        )

    @patch('cdds.convert.command_line.logging.getLogger')
    @patch('cdds.convert.command_line.batch_concatenation')
    @patch('cdds.convert.command_line.configure_logger')
    @patch('sys.argv', ['script.py', '/db.sqlite', '/log.log'])
    def test_main_concatenation_batch_with_keyboard_interrupt(
        self, mock_configure_logger, mock_batch_concat, mock_get_logger
    ):
        """Test main_concatenation_batch handles KeyboardInterrupt."""
        mock_batch_concat.side_effect = KeyboardInterrupt()
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_concatenation_batch()

        assert exit_code == 1
        mock_logger.critical.assert_called_once()


class TestMainRunMipConvert:
    """Tests for main_run_mip_convert function."""

    @patch('cdds.convert.command_line.run_mip_convert_wrapper')
    def test_main_run_mip_convert_success(self, mock_run_wrapper):
        """Test main_run_mip_convert returns 0 on success."""
        mock_run_wrapper.return_value = 0

        exit_code = command_line.main_run_mip_convert()

        assert exit_code == 0
        mock_run_wrapper.assert_called_once()

    @patch('cdds.convert.command_line.logging.getLogger')
    @patch('cdds.convert.command_line.run_mip_convert_wrapper')
    def test_main_run_mip_convert_with_wrapper_environment_error(
        self, mock_run_wrapper, mock_get_logger
    ):
        """Test main_run_mip_convert returns 2 for WrapperEnvironmentError."""
        mock_run_wrapper.side_effect = WrapperEnvironmentError("Env error")
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_run_mip_convert()

        assert exit_code == 2

    @patch('cdds.convert.command_line.logging.getLogger')
    @patch('cdds.convert.command_line.run_mip_convert_wrapper')
    def test_main_run_mip_convert_with_wrapper_missing_files_error(
        self, mock_run_wrapper, mock_get_logger
    ):
        """Test main_run_mip_convert returns 3 for WrapperMissingFilesError."""
        mock_run_wrapper.side_effect = WrapperMissingFilesError("Missing files")
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_run_mip_convert()

        assert exit_code == 3

    @patch('cdds.convert.command_line.logging.getLogger')
    @patch('cdds.convert.command_line.run_mip_convert_wrapper')
    def test_main_run_mip_convert_with_generic_exception(
        self, mock_run_wrapper, mock_get_logger
    ):
        """Test main_run_mip_convert returns 1 for generic exceptions."""
        mock_run_wrapper.side_effect = RuntimeError("Generic error")
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_run_mip_convert()

        assert exit_code == 1

    @patch('cdds.convert.command_line.logging.getLogger')
    @patch('cdds.convert.command_line.run_mip_convert_wrapper')
    def test_main_run_mip_convert_with_keyboard_interrupt(
        self, mock_run_wrapper, mock_get_logger
    ):
        """Test main_run_mip_convert handles KeyboardInterrupt."""
        mock_run_wrapper.side_effect = KeyboardInterrupt()
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_run_mip_convert()

        assert exit_code == 1

    @patch('cdds.convert.command_line.run_mip_convert_wrapper')
    def test_main_run_mip_convert_with_non_zero_exit_code(self, mock_run_wrapper):
        """Test main_run_mip_convert returns non-zero exit code from wrapper."""
        mock_run_wrapper.return_value = 5

        exit_code = command_line.main_run_mip_convert()

        assert exit_code == 5

    @patch('cdds.convert.command_line.logging.getLogger')
    @patch('cdds.convert.command_line.run_mip_convert_wrapper')
    def test_main_run_mip_convert_with_value_error(
        self, mock_run_wrapper, mock_get_logger
    ):
        """Test main_run_mip_convert handles ValueError."""
        mock_run_wrapper.side_effect = ValueError("Invalid value")
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_run_mip_convert()

        assert exit_code == 1


class TestMainOrganiseFiles:
    """Tests for main_organise_files function."""

    @patch('cdds.convert.command_line.organise_files')
    @patch('cdds.convert.command_line.logging.getLogger')
    def test_main_organise_files_success(self, mock_get_logger, mock_organise):
        """Test main_organise_files returns 0 on success."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_organise_files()

        assert exit_code == 0
        mock_organise.assert_called_once()

    @patch('cdds.convert.command_line.organise_files')
    @patch('cdds.convert.command_line.logging.getLogger')
    def test_main_organise_files_with_environment_error(
        self, mock_get_logger, mock_organise
    ):
        """Test main_organise_files returns 2 for OrganiseEnvironmentError."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_organise.side_effect = OrganiseEnvironmentError("Env error")

        exit_code = command_line.main_organise_files()

        assert exit_code == 2

    @patch('cdds.convert.command_line.organise_files')
    @patch('cdds.convert.command_line.logging.getLogger')
    def test_main_organise_files_with_transpose_error(
        self, mock_get_logger, mock_organise
    ):
        """Test main_organise_files returns 3 for OrganiseTransposeError."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_organise.side_effect = OrganiseTransposeError("Transpose error")

        exit_code = command_line.main_organise_files()

        assert exit_code == 3

    @patch('cdds.convert.command_line.organise_files')
    @patch('cdds.convert.command_line.logging.getLogger')
    def test_main_organise_files_with_generic_exception(
        self, mock_get_logger, mock_organise
    ):
        """Test main_organise_files returns 1 for generic exceptions."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_organise.side_effect = RuntimeError("Generic error")

        exit_code = command_line.main_organise_files()

        assert exit_code == 1

    @patch('cdds.convert.command_line.organise_files')
    @patch('cdds.convert.command_line.logging.getLogger')
    def test_main_organise_files_with_keyboard_interrupt(
        self, mock_get_logger, mock_organise
    ):
        """Test main_organise_files handles KeyboardInterrupt."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_organise.side_effect = KeyboardInterrupt()

        exit_code = command_line.main_organise_files()

        assert exit_code == 1

    @patch('cdds.convert.command_line.organise_files')
    @patch('cdds.convert.command_line.logging.getLogger')
    def test_main_organise_files_with_io_error(
        self, mock_get_logger, mock_organise
    ):
        """Test main_organise_files handles IOError."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_organise.side_effect = IOError("File error")

        exit_code = command_line.main_organise_files()

        assert exit_code == 1


class TestConstants:
    """Tests for module constants."""

    def test_component_constant(self):
        """Test COMPONENT constant is set correctly."""
        assert command_line.COMPONENT == 'convert'

    def test_convert_log_name_constant(self):
        """Test CONVERT_LOG_NAME constant is set correctly."""
        assert command_line.CONVERT_LOG_NAME == 'cdds_convert'
