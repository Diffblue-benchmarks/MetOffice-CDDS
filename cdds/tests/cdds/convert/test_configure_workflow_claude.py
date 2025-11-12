# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow module.
"""
import argparse
import pytest
from unittest.mock import Mock, MagicMock, patch, call
from metomi.isodatetime.data import Duration

from cdds.convert.configure_workflow import (
    main_cdds_convert,
    parse_args_cdds_convert,
    run_cdds_convert,
    stream_jinja2_variables,
    restructure_dictionary,
)
from cdds.convert.arguments import ConvertArguments
from cdds.convert.exceptions import ArgumentError


class TestRestructureDictionary:
    """Tests for restructure_dictionary function."""

    def test_restructure_dictionary_simple_case(self):
        """Test restructuring a simple dictionary with two streams."""
        input_dict = {
            'stream1': {'key1': 'value1', 'key2': 'value2'},
            'stream2': {'key1': 'value3', 'key2': 'value4'}
        }
        expected = {
            'key1': {'stream1': 'value1', 'stream2': 'value3'},
            'key2': {'stream1': 'value2', 'stream2': 'value4'}
        }
        result = restructure_dictionary(input_dict)
        assert result == expected

    def test_restructure_dictionary_single_stream(self):
        """Test restructuring with a single stream."""
        input_dict = {
            'stream1': {'key1': 'value1', 'key2': 'value2'}
        }
        expected = {
            'key1': {'stream1': 'value1'},
            'key2': {'stream1': 'value2'}
        }
        result = restructure_dictionary(input_dict)
        assert result == expected

    def test_restructure_dictionary_empty_dict(self):
        """Test restructuring an empty dictionary."""
        input_dict = {}
        expected = {}
        result = restructure_dictionary(input_dict)
        assert result == expected

    def test_restructure_dictionary_multiple_keys(self):
        """Test restructuring with multiple keys and streams."""
        input_dict = {
            'stream1': {'a': 1, 'b': 2, 'c': 3},
            'stream2': {'a': 4, 'b': 5, 'c': 6},
            'stream3': {'a': 7, 'b': 8, 'c': 9}
        }
        expected = {
            'a': {'stream1': 1, 'stream2': 4, 'stream3': 7},
            'b': {'stream1': 2, 'stream2': 5, 'stream3': 8},
            'c': {'stream1': 3, 'stream2': 6, 'stream3': 9}
        }
        result = restructure_dictionary(input_dict)
        assert result == expected

    def test_restructure_dictionary_different_keys_per_stream(self):
        """Test restructuring when streams have different keys."""
        input_dict = {
            'stream1': {'key1': 'value1', 'key2': 'value2'},
            'stream2': {'key2': 'value3', 'key3': 'value4'}
        }
        expected = {
            'key1': {'stream1': 'value1'},
            'key2': {'stream1': 'value2', 'stream2': 'value3'},
            'key3': {'stream2': 'value4'}
        }
        result = restructure_dictionary(input_dict)
        assert result == expected

    def test_restructure_dictionary_preserves_value_types(self):
        """Test that restructuring preserves various value types."""
        input_dict = {
            'stream1': {'str': 'text', 'int': 42, 'list': [1, 2], 'dict': {'nested': 'value'}},
            'stream2': {'str': 'other', 'int': 99, 'list': [3, 4], 'dict': {'nested': 'data'}}
        }
        result = restructure_dictionary(input_dict)

        assert result['str'] == {'stream1': 'text', 'stream2': 'other'}
        assert result['int'] == {'stream1': 42, 'stream2': 99}
        assert result['list'] == {'stream1': [1, 2], 'stream2': [3, 4]}
        assert result['dict'] == {'stream1': {'nested': 'value'}, 'stream2': {'nested': 'data'}}


class TestParseArgsCddsConvert:
    """Tests for parse_args_cdds_convert function."""

    @patch('cdds.convert.configure_workflow.PluginStore')
    @patch('cdds.convert.configure_workflow.read_request')
    @patch('cdds.convert.configure_workflow.add_user_config_data_files')
    @patch('cdds.convert.configure_workflow._DEV', False)
    def test_parse_args_cdds_convert_basic(
        self,
        mock_add_user_config,
        mock_read_request,
        mock_plugin_store
    ):
        """Test parse_args_cdds_convert with basic arguments."""
        mock_request = Mock()
        mock_request.data.output_mass_suffix = "test"
        mock_request.conversion.model_params_dir = None
        mock_request.conversion.skip_configure = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin_instance = Mock()
        mock_plugin_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_instance

        mock_add_user_config.return_value = ConvertArguments(
            request_path='test_request.cfg',
            streams=[],
            no_submit=False
        )

        with patch('sys.argv', ['cdds_convert', 'test_request.cfg']):
            arguments, request = parse_args_cdds_convert()

        assert arguments.request_path == 'test_request.cfg'
        assert arguments.streams == []
        assert arguments.no_submit is False
        mock_read_request.assert_called_once_with('test_request.cfg')

    @patch('cdds.convert.configure_workflow.PluginStore')
    @patch('cdds.convert.configure_workflow.read_request')
    @patch('cdds.convert.configure_workflow.add_user_config_data_files')
    @patch('cdds.convert.configure_workflow._DEV', False)
    def test_parse_args_cdds_convert_with_streams(
        self,
        mock_add_user_config,
        mock_read_request,
        mock_plugin_store
    ):
        """Test parse_args_cdds_convert with stream arguments."""
        mock_request = Mock()
        mock_request.data.output_mass_suffix = "test"
        mock_request.conversion.model_params_dir = None
        mock_request.conversion.skip_configure = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin_instance = Mock()
        mock_plugin_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_instance

        mock_add_user_config.return_value = ConvertArguments(
            request_path='test_request.cfg',
            streams=['stream1', 'stream2'],
            no_submit=False
        )

        with patch('sys.argv', ['cdds_convert', 'test_request.cfg', '-s', 'stream1', 'stream2']):
            arguments, request = parse_args_cdds_convert()

        assert arguments.streams == ['stream1', 'stream2']

    @patch('cdds.convert.configure_workflow.PluginStore')
    @patch('cdds.convert.configure_workflow.read_request')
    @patch('cdds.convert.configure_workflow.add_user_config_data_files')
    @patch('cdds.convert.configure_workflow._DEV', False)
    def test_parse_args_cdds_convert_with_no_submit(
        self,
        mock_add_user_config,
        mock_read_request,
        mock_plugin_store
    ):
        """Test parse_args_cdds_convert with --no-submit flag."""
        mock_request = Mock()
        mock_request.data.output_mass_suffix = "test"
        mock_request.conversion.model_params_dir = None
        mock_request.conversion.skip_configure = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin_instance = Mock()
        mock_plugin_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_instance

        mock_add_user_config.return_value = ConvertArguments(
            request_path='test_request.cfg',
            streams=[],
            no_submit=True
        )

        with patch('sys.argv', ['cdds_convert', 'test_request.cfg', '--no-submit']):
            arguments, request = parse_args_cdds_convert()

        assert arguments.no_submit is True

    @patch('cdds.convert.configure_workflow.PluginStore')
    @patch('cdds.convert.configure_workflow.read_request')
    @patch('cdds.convert.configure_workflow._DEV', True)
    def test_parse_args_cdds_convert_dev_mode_production_error(
        self,
        mock_read_request,
        mock_plugin_store
    ):
        """Test that dev mode raises error for production output."""
        mock_request = Mock()
        mock_request.data.output_mass_suffix = "production"
        mock_request.conversion.model_params_dir = None
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin_instance = Mock()
        mock_plugin_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_instance

        with patch('sys.argv', ['cdds_convert', 'test_request.cfg']):
            with pytest.raises(ArgumentError, match="Cannot archive data to production location in development mode"):
                parse_args_cdds_convert()

    @patch('cdds.convert.configure_workflow.PluginStore')
    @patch('cdds.convert.configure_workflow.check_directory')
    @patch('cdds.convert.configure_workflow.read_request')
    @patch('cdds.convert.configure_workflow.add_user_config_data_files')
    @patch('cdds.convert.configure_workflow._DEV', False)
    def test_parse_args_cdds_convert_with_model_params_dir(
        self,
        mock_add_user_config,
        mock_read_request,
        mock_check_directory,
        mock_plugin_store
    ):
        """Test parse_args_cdds_convert with model_params_dir set."""
        mock_request = Mock()
        mock_request.data.output_mass_suffix = "test"
        mock_request.conversion.model_params_dir = "/path/to/params"
        mock_request.conversion.skip_configure = False
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin_instance = Mock()
        mock_plugin_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_instance

        mock_add_user_config.return_value = ConvertArguments(
            request_path='test_request.cfg',
            streams=[],
            no_submit=False
        )

        with patch('sys.argv', ['cdds_convert', 'test_request.cfg']):
            arguments, request = parse_args_cdds_convert()

        mock_check_directory.assert_called_once_with("/path/to/params")
        mock_plugin.overload_models_parameters.assert_called_once_with("/path/to/params")

    @patch('cdds.convert.configure_workflow.PluginStore')
    @patch('cdds.convert.configure_workflow.read_request')
    @patch('cdds.convert.configure_workflow._DEV', False)
    def test_parse_args_cdds_convert_skip_configure(
        self,
        mock_read_request,
        mock_plugin_store
    ):
        """Test parse_args_cdds_convert with skip_configure set to True."""
        mock_request = Mock()
        mock_request.data.output_mass_suffix = "test"
        mock_request.conversion.model_params_dir = None
        mock_request.conversion.skip_configure = True
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_plugin_instance = Mock()
        mock_plugin_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_instance

        with patch('sys.argv', ['cdds_convert', 'test_request.cfg']):
            arguments, request = parse_args_cdds_convert()

        # When skip_configure is True, add_user_config_data_files should not be called
        assert arguments.request_path == 'test_request.cfg'


class TestStreamJinja2Variables:
    """Tests for stream_jinja2_variables function."""

    @patch('cdds.convert.configure_workflow.CalculateISODatetimes')
    @patch('cdds.convert.configure_workflow.StreamModelParameters')
    def test_stream_jinja2_variables_single_stream(
        self,
        mock_stream_model_params,
        mock_calculate_iso
    ):
        """Test stream_jinja2_variables with a single stream."""
        mock_request = Mock()
        mock_request.data.start_date = '2020-01-01'
        mock_request.data.end_date = '2020-12-31'
        mock_request.metadata.base_date = '1850-01-01'

        mock_components = Mock()
        mock_components.active_streams = ['stream1']

        # Mock StreamModelParameters
        mock_stream_instance = Mock()
        mock_stream_instance.cycling_frequency.return_value = Duration(days=1)
        mock_stream_instance.concatenation_period.return_value = Duration(years=1)
        mock_stream_instance.as_jinja2.return_value = {'model_param': 'value1'}
        mock_stream_model_params.return_value = mock_stream_instance

        # Mock CalculateISODatetimes
        mock_iso_instance = Mock()
        mock_iso_instance.as_jinja2.return_value = {'iso_param': 'value2'}
        mock_calculate_iso.return_value = mock_iso_instance

        result = stream_jinja2_variables(mock_request, mock_components)

        # Verify the result is restructured
        expected = {
            'model_param': {'stream1': 'value1'},
            'iso_param': {'stream1': 'value2'}
        }
        assert result == expected

    @patch('cdds.convert.configure_workflow.CalculateISODatetimes')
    @patch('cdds.convert.configure_workflow.StreamModelParameters')
    def test_stream_jinja2_variables_multiple_streams(
        self,
        mock_stream_model_params,
        mock_calculate_iso
    ):
        """Test stream_jinja2_variables with multiple streams."""
        mock_request = Mock()
        mock_request.data.start_date = '2020-01-01'
        mock_request.data.end_date = '2020-12-31'
        mock_request.metadata.base_date = '1850-01-01'

        mock_components = Mock()
        mock_components.active_streams = ['stream1', 'stream2']

        # Mock StreamModelParameters for different streams
        def stream_model_params_side_effect(request, stream, components):
            mock_instance = Mock()
            mock_instance.cycling_frequency.return_value = Duration(days=1)
            mock_instance.concatenation_period.return_value = Duration(years=1)
            if stream == 'stream1':
                mock_instance.as_jinja2.return_value = {'param': 'value1'}
            else:
                mock_instance.as_jinja2.return_value = {'param': 'value2'}
            return mock_instance

        mock_stream_model_params.side_effect = stream_model_params_side_effect

        # Mock CalculateISODatetimes
        def calculate_iso_side_effect(**kwargs):
            mock_instance = Mock()
            mock_instance.as_jinja2.return_value = {'iso_param': 'iso_value'}
            return mock_instance

        mock_calculate_iso.side_effect = calculate_iso_side_effect

        result = stream_jinja2_variables(mock_request, mock_components)

        # Verify the result is restructured
        expected = {
            'param': {'stream1': 'value1', 'stream2': 'value2'},
            'iso_param': {'stream1': 'iso_value', 'stream2': 'iso_value'}
        }
        assert result == expected

    @patch('cdds.convert.configure_workflow.CalculateISODatetimes')
    @patch('cdds.convert.configure_workflow.StreamModelParameters')
    def test_stream_jinja2_variables_empty_streams(
        self,
        mock_stream_model_params,
        mock_calculate_iso
    ):
        """Test stream_jinja2_variables with no active streams."""
        mock_request = Mock()
        mock_components = Mock()
        mock_components.active_streams = []

        result = stream_jinja2_variables(mock_request, mock_components)

        assert result == {}


class TestRunCddsConvert:
    """Tests for run_cdds_convert function."""

    @patch('cdds.convert.configure_workflow.WorkflowManager')
    @patch('cdds.convert.configure_workflow.ConfigureTemplateVariables')
    @patch('cdds.convert.configure_workflow.stream_jinja2_variables')
    @patch('cdds.convert.configure_workflow.StreamComponents')
    @patch('cdds.convert.configure_workflow.create_user_config_files')
    def test_run_cdds_convert_with_submit(
        self,
        mock_create_config,
        mock_stream_components,
        mock_stream_vars,
        mock_configure_template,
        mock_workflow_manager
    ):
        """Test run_cdds_convert when workflow should be submitted."""
        mock_arguments = Mock()
        mock_arguments.requested_variables_list_file = 'vars.txt'
        mock_arguments.output_cfg_dir = '/output'
        mock_arguments.no_submit = False

        mock_request = Mock()
        mock_request.conversion.skip_configure = False

        # Mock StreamComponents
        mock_stream_comp_instance = Mock()
        mock_stream_components.return_value = mock_stream_comp_instance

        # Mock stream_jinja2_variables
        mock_stream_vars.return_value = {'var1': 'value1'}

        # Mock ConfigureTemplateVariables
        mock_template_instance = Mock()
        mock_configure_template.return_value = mock_template_instance

        # Mock WorkflowManager
        mock_wf_instance = Mock()
        mock_workflow_manager.return_value = mock_wf_instance

        run_cdds_convert(mock_arguments, mock_request)

        # Verify workflow was submitted
        mock_wf_instance.checkout_convert_workflow.assert_called_once()
        mock_wf_instance.update.assert_called_once()
        mock_wf_instance.clean_workflow.assert_called_once()
        mock_wf_instance.run_workflow.assert_called_once()

    @patch('cdds.convert.configure_workflow.WorkflowManager')
    @patch('cdds.convert.configure_workflow.ConfigureTemplateVariables')
    @patch('cdds.convert.configure_workflow.stream_jinja2_variables')
    @patch('cdds.convert.configure_workflow.StreamComponents')
    @patch('cdds.convert.configure_workflow.create_user_config_files')
    def test_run_cdds_convert_no_submit(
        self,
        mock_create_config,
        mock_stream_components,
        mock_stream_vars,
        mock_configure_template,
        mock_workflow_manager
    ):
        """Test run_cdds_convert when workflow should not be submitted."""
        mock_arguments = Mock()
        mock_arguments.requested_variables_list_file = 'vars.txt'
        mock_arguments.output_cfg_dir = '/output'
        mock_arguments.no_submit = True

        mock_request = Mock()
        mock_request.conversion.skip_configure = False

        # Mock StreamComponents
        mock_stream_comp_instance = Mock()
        mock_stream_components.return_value = mock_stream_comp_instance

        # Mock stream_jinja2_variables
        mock_stream_vars.return_value = {'var1': 'value1'}

        # Mock ConfigureTemplateVariables
        mock_template_instance = Mock()
        mock_configure_template.return_value = mock_template_instance

        # Mock WorkflowManager
        mock_wf_instance = Mock()
        mock_workflow_manager.return_value = mock_wf_instance

        run_cdds_convert(mock_arguments, mock_request)

        # Verify workflow was NOT submitted
        mock_wf_instance.checkout_convert_workflow.assert_called_once()
        mock_wf_instance.update.assert_called_once()
        mock_wf_instance.clean_workflow.assert_called_once()
        mock_wf_instance.run_workflow.assert_not_called()

    @patch('cdds.convert.configure_workflow.WorkflowManager')
    @patch('cdds.convert.configure_workflow.ConfigureTemplateVariables')
    @patch('cdds.convert.configure_workflow.stream_jinja2_variables')
    @patch('cdds.convert.configure_workflow.StreamComponents')
    def test_run_cdds_convert_skip_configure(
        self,
        mock_stream_components,
        mock_stream_vars,
        mock_configure_template,
        mock_workflow_manager
    ):
        """Test run_cdds_convert when skip_configure is True."""
        mock_arguments = Mock()
        mock_arguments.requested_variables_list_file = 'vars.txt'
        mock_arguments.output_cfg_dir = '/output'
        mock_arguments.no_submit = False

        mock_request = Mock()
        mock_request.conversion.skip_configure = True

        # Mock StreamComponents
        mock_stream_comp_instance = Mock()
        mock_stream_components.return_value = mock_stream_comp_instance

        # Mock stream_jinja2_variables
        mock_stream_vars.return_value = {'var1': 'value1'}

        # Mock ConfigureTemplateVariables
        mock_template_instance = Mock()
        mock_configure_template.return_value = mock_template_instance

        # Mock WorkflowManager
        mock_wf_instance = Mock()
        mock_workflow_manager.return_value = mock_wf_instance

        run_cdds_convert(mock_arguments, mock_request)

        # create_user_config_files should not be called
        # but workflow steps should still execute
        mock_wf_instance.checkout_convert_workflow.assert_called_once()
        mock_wf_instance.update.assert_called_once()
        mock_wf_instance.clean_workflow.assert_called_once()
        mock_wf_instance.run_workflow.assert_called_once()

    @patch('cdds.convert.configure_workflow.WorkflowManager')
    @patch('cdds.convert.configure_workflow.ConfigureTemplateVariables')
    @patch('cdds.convert.configure_workflow.stream_jinja2_variables')
    @patch('cdds.convert.configure_workflow.StreamComponents')
    @patch('cdds.convert.configure_workflow.create_user_config_files')
    def test_run_cdds_convert_validates_streams(
        self,
        mock_create_config,
        mock_stream_components,
        mock_stream_vars,
        mock_configure_template,
        mock_workflow_manager
    ):
        """Test run_cdds_convert calls stream validation."""
        mock_arguments = Mock()
        mock_arguments.requested_variables_list_file = 'vars.txt'
        mock_arguments.output_cfg_dir = '/output'
        mock_arguments.no_submit = False

        mock_request = Mock()
        mock_request.conversion.skip_configure = False

        # Mock StreamComponents
        mock_stream_comp_instance = Mock()
        mock_stream_components.return_value = mock_stream_comp_instance

        # Mock stream_jinja2_variables
        mock_stream_vars.return_value = {'var1': 'value1'}

        # Mock ConfigureTemplateVariables
        mock_template_instance = Mock()
        mock_configure_template.return_value = mock_template_instance

        # Mock WorkflowManager
        mock_wf_instance = Mock()
        mock_workflow_manager.return_value = mock_wf_instance

        run_cdds_convert(mock_arguments, mock_request)

        # Verify stream components methods were called
        mock_stream_comp_instance.build_stream_components.assert_called_once()
        mock_stream_comp_instance.validate_streams.assert_called_once()


class TestMainCddsConvert:
    """Tests for main_cdds_convert function."""

    @patch('cdds.convert.configure_workflow.configure_logger')
    @patch('cdds.convert.configure_workflow.update_log_dir')
    @patch('cdds.convert.configure_workflow.run_cdds_convert')
    @patch('cdds.convert.configure_workflow.parse_args_cdds_convert')
    def test_main_cdds_convert_success(
        self,
        mock_parse_args,
        mock_run,
        mock_update_log,
        mock_configure_logger
    ):
        """Test main_cdds_convert returns 0 on success."""
        mock_arguments = Mock()
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        mock_parse_args.return_value = (mock_arguments, mock_request)
        mock_update_log.return_value = 'cdds_convert.log'

        exit_code = main_cdds_convert()

        assert exit_code == 0
        mock_run.assert_called_once_with(mock_arguments, mock_request)
        mock_configure_logger.assert_called_once_with('cdds_convert.log', 'INFO', False)

    @patch('cdds.convert.configure_workflow.configure_logger')
    @patch('cdds.convert.configure_workflow.update_log_dir')
    @patch('cdds.convert.configure_workflow.run_cdds_convert')
    @patch('cdds.convert.configure_workflow.parse_args_cdds_convert')
    @patch('cdds.convert.configure_workflow.logging.getLogger')
    def test_main_cdds_convert_exception(
        self,
        mock_get_logger,
        mock_parse_args,
        mock_run,
        mock_update_log,
        mock_configure_logger
    ):
        """Test main_cdds_convert returns 1 on exception."""
        mock_arguments = Mock()
        mock_request = Mock()
        mock_request.common.log_level = 'INFO'

        mock_parse_args.return_value = (mock_arguments, mock_request)
        mock_update_log.return_value = 'cdds_convert.log'
        mock_run.side_effect = Exception("Test exception")

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        exit_code = main_cdds_convert()

        assert exit_code == 1
        mock_run.assert_called_once_with(mock_arguments, mock_request)

    @patch('cdds.convert.configure_workflow.configure_logger')
    @patch('cdds.convert.configure_workflow.update_log_dir')
    @patch('cdds.convert.configure_workflow.run_cdds_convert')
    @patch('cdds.convert.configure_workflow.parse_args_cdds_convert')
    def test_main_cdds_convert_calls_update_log_dir(
        self,
        mock_parse_args,
        mock_run,
        mock_update_log,
        mock_configure_logger
    ):
        """Test main_cdds_convert calls update_log_dir with correct parameters."""
        mock_arguments = Mock()
        mock_request = Mock()
        mock_request.common.log_level = 'DEBUG'

        mock_parse_args.return_value = (mock_arguments, mock_request)
        mock_update_log.return_value = 'custom_log.log'

        main_cdds_convert()

        mock_update_log.assert_called_once_with('cdds_convert', mock_request, 'convert')
        mock_configure_logger.assert_called_once_with('custom_log.log', 'DEBUG', False)
