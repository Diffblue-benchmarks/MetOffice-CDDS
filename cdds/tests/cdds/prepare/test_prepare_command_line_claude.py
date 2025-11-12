# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.command_line module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from argparse import Namespace
from cdds.prepare import command_line
from cdds.prepare.constants import ACTIVATE, DEACTIVATE
from cdds.common.request.request import Request
from cdds.common.request.conversion_section import ConversionSection


class TestParseCreateCddsDirectoryStructureArgs:
    """Tests for parse_create_cdds_directory_structure_args function."""

    def test_parse_with_required_argument(self):
        """Test parsing with only the required request argument."""
        args = command_line.parse_create_cdds_directory_structure_args(
            ['/path/to/request.conf']
        )
        assert args.request == '/path/to/request.conf'

    def test_parse_returns_namespace(self):
        """Test that parse_create_cdds_directory_structure_args returns a Namespace object."""
        args = command_line.parse_create_cdds_directory_structure_args(
            ['/path/to/request.conf']
        )
        assert isinstance(args, Namespace)

    def test_parse_with_empty_list_raises_system_exit(self):
        """Test parse_create_cdds_directory_structure_args with empty argument list raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_create_cdds_directory_structure_args([])

    def test_parse_with_none_uses_sys_argv(self):
        """Test parse_create_cdds_directory_structure_args with None uses sys.argv."""
        with patch('sys.argv', ['script.py', '/path/to/request.conf']):
            args = command_line.parse_create_cdds_directory_structure_args(None)
            assert args.request == '/path/to/request.conf'


class TestParseGenerateArgs:
    """Tests for parse_generate_args function."""

    def test_parse_with_required_argument(self):
        """Test parsing with only the required request argument."""
        args = command_line.parse_generate_args(['/path/to/request.conf'])
        assert args.request == '/path/to/request.conf'
        assert args.reconfigure is False
        assert args.output_dir is None

    def test_parse_with_reconfigure_short_form(self):
        """Test parsing with -r short form for reconfigure flag."""
        args = command_line.parse_generate_args([
            '/path/to/request.conf',
            '-r'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.reconfigure is True
        assert args.output_dir is None

    def test_parse_with_reconfigure_long_form(self):
        """Test parsing with --reconfigure long form."""
        args = command_line.parse_generate_args([
            '/path/to/request.conf',
            '--reconfigure'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.reconfigure is True

    @patch('cdds.prepare.command_line.check_directory')
    def test_parse_with_output_dir_short_form(self, mock_check_directory):
        """Test parsing with -o short form for output_dir."""
        mock_check_directory.return_value = '/checked/output/dir'
        args = command_line.parse_generate_args([
            '/path/to/request.conf',
            '-o', '/output/dir'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.output_dir == '/checked/output/dir'
        mock_check_directory.assert_called_once_with('/output/dir')

    @patch('cdds.prepare.command_line.check_directory')
    def test_parse_with_output_dir_long_form(self, mock_check_directory):
        """Test parsing with --output_dir long form."""
        mock_check_directory.return_value = '/checked/output'
        args = command_line.parse_generate_args([
            '/path/to/request.conf',
            '--output_dir', '/output'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.output_dir == '/checked/output'

    @patch('cdds.prepare.command_line.check_directory')
    def test_parse_with_all_arguments(self, mock_check_directory):
        """Test parsing with all optional arguments."""
        mock_check_directory.return_value = '/checked/dir'
        args = command_line.parse_generate_args([
            '/path/to/request.conf',
            '-r',
            '-o', '/output'
        ])
        assert args.request == '/path/to/request.conf'
        assert args.reconfigure is True
        assert args.output_dir == '/checked/dir'

    def test_parse_returns_namespace(self):
        """Test that parse_generate_args returns a Namespace object."""
        args = command_line.parse_generate_args(['/path/to/request.conf'])
        assert isinstance(args, Namespace)

    def test_parse_with_empty_list_raises_system_exit(self):
        """Test parse_generate_args with empty argument list raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_generate_args([])

    def test_parse_with_none_uses_sys_argv(self):
        """Test parse_generate_args with None uses sys.argv."""
        with patch('sys.argv', ['script.py', '/path/to/request.conf']):
            args = command_line.parse_generate_args(None)
            assert args.request == '/path/to/request.conf'


class TestParseAlterArgs:
    """Tests for parse_alter_args function."""

    def test_parse_with_required_arguments_activate(self):
        """Test parsing with required arguments for activate change type."""
        args = command_line.parse_alter_args([
            '/path/to/rv_file.json',
            'activate',
            'Amon/tas',
            'Adding temperature variable'
        ])
        assert args.rvfile == '/path/to/rv_file.json'
        assert args.change_type == 'activate'
        assert args.vars == ['Amon/tas']
        assert args.comment == 'Adding temperature variable'
        assert args.override is False

    def test_parse_with_required_arguments_deactivate(self):
        """Test parsing with required arguments for deactivate change type."""
        args = command_line.parse_alter_args([
            '/path/to/rv_file.json',
            'deactivate',
            'Amon/tas',
            'Removing temperature variable'
        ])
        assert args.rvfile == '/path/to/rv_file.json'
        assert args.change_type == 'deactivate'
        assert args.vars == ['Amon/tas']
        assert args.comment == 'Removing temperature variable'

    def test_parse_with_multiple_variables(self):
        """Test parsing with multiple variables."""
        args = command_line.parse_alter_args([
            '/path/to/rv_file.json',
            'activate',
            'Amon/tas', 'Omon/tos', 'Lmon/mrso',
            'Adding multiple variables'
        ])
        assert args.vars == ['Amon/tas', 'Omon/tos', 'Lmon/mrso']

    def test_parse_with_override_short_form(self):
        """Test parsing with -r short form for override flag."""
        args = command_line.parse_alter_args([
            '/path/to/rv_file.json',
            'activate',
            'Amon/tas',
            'Override test',
            '-r'
        ])
        assert args.override is True

    def test_parse_with_override_long_form(self):
        """Test parsing with --override long form."""
        args = command_line.parse_alter_args([
            '/path/to/rv_file.json',
            'activate',
            'Amon/tas',
            'Override test',
            '--override'
        ])
        assert args.override is True

    def test_parse_with_invalid_change_type_raises_system_exit(self):
        """Test parsing with invalid change type raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_alter_args([
                '/path/to/rv_file.json',
                'invalid_type',
                'Amon/tas',
                'comment'
            ])

    def test_parse_with_no_variables_raises_system_exit(self):
        """Test parsing with no variables raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_alter_args([
                '/path/to/rv_file.json',
                'activate'
            ])

    def test_parse_returns_namespace(self):
        """Test that parse_alter_args returns a Namespace object."""
        args = command_line.parse_alter_args([
            '/path/to/rv_file.json',
            'activate',
            'Amon/tas',
            'comment'
        ])
        assert isinstance(args, Namespace)

    def test_parse_with_empty_list_raises_system_exit(self):
        """Test parse_alter_args with empty argument list raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_alter_args([])

    def test_parse_with_none_uses_sys_argv(self):
        """Test parse_alter_args with None uses sys.argv."""
        with patch('sys.argv', ['script.py', '/rv.json', 'activate', 'Amon/tas', 'comment']):
            args = command_line.parse_alter_args(None)
            assert args.rvfile == '/rv.json'


class TestParseSelectVariablesArgs:
    """Tests for parse_select_variables_args function."""

    def test_parse_with_required_arguments(self):
        """Test parsing with required arguments."""
        args = command_line.parse_select_variables_args([
            '/path/to/rv_file.json',
            'Amon/tas'
        ])
        assert args.rvfile == '/path/to/rv_file.json'
        assert args.vars == ['Amon/tas']

    def test_parse_with_multiple_variables(self):
        """Test parsing with multiple variables."""
        args = command_line.parse_select_variables_args([
            '/path/to/rv_file.json',
            'Amon/tas', 'Omon/tos', 'Lmon/mrso'
        ])
        assert args.rvfile == '/path/to/rv_file.json'
        assert args.vars == ['Amon/tas', 'Omon/tos', 'Lmon/mrso']

    def test_parse_returns_namespace(self):
        """Test that parse_select_variables_args returns a Namespace object."""
        args = command_line.parse_select_variables_args([
            '/path/to/rv_file.json',
            'Amon/tas'
        ])
        assert isinstance(args, Namespace)

    def test_parse_with_empty_list_raises_system_exit(self):
        """Test parse_select_variables_args with empty argument list raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_select_variables_args([])

    def test_parse_with_none_uses_sys_argv(self):
        """Test parse_select_variables_args with None uses sys.argv."""
        with patch('sys.argv', ['script.py', '/rv.json', 'Amon/tas', 'Omon/tos']):
            args = command_line.parse_select_variables_args(None)
            assert args.rvfile == '/rv.json'
            assert args.vars == ['Amon/tas', 'Omon/tos']

    def test_parse_with_no_variables_raises_system_exit(self):
        """Test parsing with no variables raises SystemExit."""
        with pytest.raises(SystemExit):
            command_line.parse_select_variables_args(['/path/to/rv_file.json'])


class TestMainCreateCddsDirectoryStructure:
    """Tests for main_create_cdds_directory_structure function."""

    @patch('cdds.prepare.command_line.create_cdds_directory_structure')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    def test_main_success_returns_zero(
        self, mock_configure_logger, mock_get_logger, mock_create_cdds
    ):
        """Test main_create_cdds_directory_structure returns 0 on successful execution."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_create_cdds_directory_structure(
            ['/path/to/request.conf']
        )

        assert exit_code == 0
        mock_configure_logger.assert_called_once_with(
            'create_cdds_directory_structure',
            pytest.approx(20),  # logging.INFO
            False
        )
        mock_create_cdds.assert_called_once()
        assert mock_logger.info.called

    @patch('cdds.prepare.command_line.create_cdds_directory_structure')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    def test_main_with_exception_returns_one(
        self, mock_configure_logger, mock_get_logger, mock_create_cdds
    ):
        """Test main_create_cdds_directory_structure returns 1 when an exception occurs."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_create_cdds.side_effect = RuntimeError('Test error')

        exit_code = command_line.main_create_cdds_directory_structure(
            ['/path/to/request.conf']
        )

        assert exit_code == 1
        mock_logger.critical.assert_called_once()

    @patch('cdds.prepare.command_line.create_cdds_directory_structure')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    def test_main_logs_version(
        self, mock_configure_logger, mock_get_logger, mock_create_cdds
    ):
        """Test that main_create_cdds_directory_structure logs the version."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        command_line.main_create_cdds_directory_structure(['/path/to/request.conf'])

        # Verify that info was called at least once (for version logging)
        assert mock_logger.info.call_count >= 1
        version_logged = any(
            'version' in str(call).lower()
            for call in mock_logger.info.call_args_list
        )
        assert version_logged

    @patch('cdds.prepare.command_line.create_cdds_directory_structure')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    def test_main_with_base_exception_returns_one(
        self, mock_configure_logger, mock_get_logger, mock_create_cdds
    ):
        """Test main_create_cdds_directory_structure returns 1 when a BaseException occurs."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_create_cdds.side_effect = KeyboardInterrupt()

        exit_code = command_line.main_create_cdds_directory_structure(
            ['/path/to/request.conf']
        )

        assert exit_code == 1
        mock_logger.critical.assert_called_once()


class TestMainGenerateVariableList:
    """Tests for main_generate_variable_list function."""

    @patch('cdds.prepare.command_line.generate_variable_list')
    @patch('cdds.prepare.command_line.load_mapping_plugin')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    @patch('cdds.prepare.command_line.update_log_dir')
    @patch('cdds.prepare.command_line.read_request')
    def test_main_success_returns_zero(
        self, mock_read_request, mock_update_log_dir, mock_configure_logger,
        mock_get_logger, mock_load_plugin, mock_generate
    ):
        """Test main_generate_variable_list returns 0 on successful execution."""
        # Setup mocks
        mock_request = Mock(spec=Request)
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'test_log_name'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_generate_variable_list(
            ['/path/to/request.conf']
        )

        assert exit_code == 0
        mock_read_request.assert_called_once_with('/path/to/request.conf')
        mock_load_plugin.assert_called_once_with(
            'test_plugin', None, None
        )
        mock_update_log_dir.assert_called_once()
        mock_configure_logger.assert_called_once()
        mock_generate.assert_called_once()

    @patch('cdds.prepare.command_line.generate_variable_list')
    @patch('cdds.prepare.command_line.load_mapping_plugin')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    @patch('cdds.prepare.command_line.update_log_dir')
    @patch('cdds.prepare.command_line.read_request')
    def test_main_with_exception_returns_one(
        self, mock_read_request, mock_update_log_dir, mock_configure_logger,
        mock_get_logger, mock_load_plugin, mock_generate
    ):
        """Test main_generate_variable_list returns 1 when an exception occurs."""
        mock_request = Mock(spec=Request)
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'test_log_name'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_generate.side_effect = RuntimeError('Test error')

        exit_code = command_line.main_generate_variable_list(
            ['/path/to/request.conf']
        )

        assert exit_code == 1
        mock_logger.exception.assert_called_once()

    @patch('cdds.prepare.command_line.generate_variable_list')
    @patch('cdds.prepare.command_line.load_mapping_plugin')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    @patch('cdds.prepare.command_line.read_request')
    def test_main_with_output_dir_uses_custom_log_name(
        self, mock_read_request, mock_configure_logger, mock_get_logger,
        mock_load_plugin, mock_generate
    ):
        """Test main_generate_variable_list uses custom log path when output_dir is provided."""
        mock_request = Mock(spec=Request)
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        with patch('cdds.prepare.command_line.check_directory', return_value='/output'):
            exit_code = command_line.main_generate_variable_list(
                ['/path/to/request.conf', '-o', '/output']
            )

        assert exit_code == 0
        # Verify configure_logger was called with a path containing output_dir
        log_name_arg = mock_configure_logger.call_args[0][0]
        assert '/output' in log_name_arg

    @patch('cdds.prepare.command_line.generate_variable_list')
    @patch('cdds.prepare.command_line.load_mapping_plugin')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    @patch('cdds.prepare.command_line.update_log_dir')
    @patch('cdds.prepare.command_line.read_request')
    def test_main_logs_version(
        self, mock_read_request, mock_update_log_dir, mock_configure_logger,
        mock_get_logger, mock_load_plugin, mock_generate
    ):
        """Test that main_generate_variable_list logs the version."""
        mock_request = Mock(spec=Request)
        mock_request.conversion = Mock(spec=ConversionSection)
        mock_request.conversion.mip_convert_plugin = 'test_plugin'
        mock_request.conversion.mip_convert_external_plugin = None
        mock_request.conversion.mip_convert_external_plugin_location = None
        mock_read_request.return_value = mock_request
        mock_update_log_dir.return_value = 'test_log'
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        command_line.main_generate_variable_list(['/path/to/request.conf'])

        # Verify that info was called for version logging
        assert mock_logger.info.call_count >= 1
        version_logged = any(
            'version' in str(call).lower()
            for call in mock_logger.info.call_args_list
        )
        assert version_logged


class TestMainAlterVariableList:
    """Tests for main_alter_variable_list function."""

    @patch('cdds.prepare.command_line.alter_variable_list')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    def test_main_success_returns_zero(
        self, mock_configure_logger, mock_get_logger, mock_alter
    ):
        """Test main_alter_variable_list returns 0 on successful execution."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_alter_variable_list([
            '/path/to/rv_file.json',
            'activate',
            'Amon/tas',
            'Test comment'
        ])

        assert exit_code == 0
        mock_configure_logger.assert_called_once_with(
            'cdds_prepare_alter',
            pytest.approx(20),  # logging.INFO
            False
        )
        mock_alter.assert_called_once()

    @patch('cdds.prepare.command_line.alter_variable_list')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    def test_main_with_exception_returns_one(
        self, mock_configure_logger, mock_get_logger, mock_alter
    ):
        """Test main_alter_variable_list returns 1 when an exception occurs."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger
        mock_alter.side_effect = RuntimeError('Test error')

        exit_code = command_line.main_alter_variable_list([
            '/path/to/rv_file.json',
            'activate',
            'Amon/tas',
            'Test comment'
        ])

        assert exit_code == 1
        mock_logger.critical.assert_called_once()

    @patch('cdds.prepare.command_line.alter_variable_list')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    def test_main_logs_version(
        self, mock_configure_logger, mock_get_logger, mock_alter
    ):
        """Test that main_alter_variable_list logs the version."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        command_line.main_alter_variable_list([
            '/path/to/rv_file.json',
            'activate',
            'Amon/tas',
            'Test comment'
        ])

        # Verify that info was called for version logging
        assert mock_logger.info.call_count >= 1
        version_logged = any(
            'version' in str(call).lower()
            for call in mock_logger.info.call_args_list
        )
        assert version_logged

    @patch('cdds.prepare.command_line.alter_variable_list')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    def test_main_with_deactivate_change_type(
        self, mock_configure_logger, mock_get_logger, mock_alter
    ):
        """Test main_alter_variable_list with deactivate change type."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_alter_variable_list([
            '/path/to/rv_file.json',
            'deactivate',
            'Amon/tas',
            'Deactivating variable'
        ])

        assert exit_code == 0
        mock_alter.assert_called_once()
        # Verify the args passed to alter_variable_list
        args = mock_alter.call_args[0][0]
        assert args.change_type == 'deactivate'


class TestMainSelectVariables:
    """Tests for main_select_variables function."""

    @patch('cdds.prepare.command_line.select_variables')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    def test_main_returns_zero(
        self, mock_configure_logger, mock_get_logger, mock_select
    ):
        """Test main_select_variables returns 0 on successful execution."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_select_variables([
            '/path/to/rv_file.json',
            'Amon/tas'
        ])

        assert exit_code == 0
        mock_configure_logger.assert_called_once_with(
            'prepare_select_variables',
            pytest.approx(20),  # logging.INFO
            False
        )
        mock_select.assert_called_once_with(
            '/path/to/rv_file.json',
            ['Amon/tas']
        )

    @patch('cdds.prepare.command_line.select_variables')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    def test_main_with_multiple_variables(
        self, mock_configure_logger, mock_get_logger, mock_select
    ):
        """Test main_select_variables with multiple variables."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = command_line.main_select_variables([
            '/path/to/rv_file.json',
            'Amon/tas', 'Omon/tos'
        ])

        assert exit_code == 0
        mock_select.assert_called_once_with(
            '/path/to/rv_file.json',
            ['Amon/tas', 'Omon/tos']
        )

    @patch('cdds.prepare.command_line.select_variables')
    @patch('cdds.prepare.command_line.logging.getLogger')
    @patch('cdds.prepare.command_line.configure_logger')
    def test_main_logs_version(
        self, mock_configure_logger, mock_get_logger, mock_select
    ):
        """Test that main_select_variables logs the version."""
        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        command_line.main_select_variables([
            '/path/to/rv_file.json',
            'Amon/tas'
        ])

        # Verify that info was called for version logging
        assert mock_logger.info.call_count >= 1
        version_logged = any(
            'version' in str(call).lower()
            for call in mock_logger.info.call_args_list
        )
        assert version_logged
