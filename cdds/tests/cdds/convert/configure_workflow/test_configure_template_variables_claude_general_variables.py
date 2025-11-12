# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.configure_template_variables.general_variables method.
"""
import os
import pytest
from unittest.mock import Mock, patch

from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.convert.arguments import ConvertArguments
from cdds.common.request.request import Request


class TestGeneralVariables:
    """Tests for ConfigureTemplateVariables.general_variables method."""

    @pytest.fixture
    def mock_arguments(self):
        """Provide mock ConvertArguments."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = '/path/to/request.cfg'
        return mock_args

    @pytest.fixture
    def stream_config(self):
        """Provide a basic stream configuration."""
        return {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z'
            }
        }

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request with all required attributes."""
        mock_request = Mock()
        mock_request.data.data_version = 'v20210101'
        mock_request.data.end_date = '2020-12-31'
        mock_request.data.start_date = '2020-01-01'
        mock_request.data.output_mass_root = '/mass/root'
        mock_request.data.output_mass_suffix = 'suffix'
        mock_request.data.model_workflow_id = 'u-ak283'
        mock_request.metadata.calendar = 'gregorian'
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'
        mock_request.metadata.base_date = '1850-01-01'
        mock_request.conversion.jasmin_account = 'jasmin-account'
        return mock_request

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_returns_dict(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables returns a dictionary."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.general_variables()

        assert isinstance(result, dict)

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_has_all_base_keys(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables returns all expected base keys."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}, clear=True):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.general_variables()

        expected_keys = {
            'ARCHIVE_DATA_VERSION',
            'CDDS_CONVERT_PROC_DIR',
            'CDDS_VERSION',
            'CALENDAR',
            'END_DATE',
            'INPUT_DIR',
            'JASMIN_ACCOUNT',
            'OUTPUT_MASS_ROOT',
            'OUTPUT_MASS_SUFFIX',
            'MIP_CONVERT_CONFIG_DIR',
            'MODEL_ID',
            'NTHREADS_CONCATENATE',
            'OUTPUT_DIR',
            'PARALLEL_TASKS',
            'PLATFORM',
            'REF_DATE',
            'REQUEST_CONFIG_PATH',
            'START_DATE',
            'TARGET_SUITE_NAME',
        }

        # At least these keys should be present (CDDS_DIR is optional)
        assert expected_keys.issubset(set(result.keys()))

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_values_from_request(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables correctly retrieves values from request."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.general_variables()

        assert result['ARCHIVE_DATA_VERSION'] == 'v20210101'
        assert result['CALENDAR'] == 'gregorian'
        assert result['END_DATE'] == '2020-12-31'
        assert result['START_DATE'] == '2020-01-01'
        assert result['OUTPUT_MASS_ROOT'] == '/mass/root'
        assert result['OUTPUT_MASS_SUFFIX'] == 'suffix'
        assert result['MODEL_ID'] == 'HadGEM3-GC31-LL'
        assert result['REF_DATE'] == '1850-01-01'
        assert result['JASMIN_ACCOUNT'] == 'jasmin-account'
        assert result['TARGET_SUITE_NAME'] == 'u-ak283'

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_calls_helper_functions(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables calls the directory helper functions."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.general_variables()

        # Verify the functions were called
        assert mock_comp_dir.call_count == 2  # Called for "convert" and "configure"
        mock_input_dir.assert_called_once_with(mock_request)
        mock_output_dir.assert_called_once_with(mock_request)

        # Verify the results are in the dictionary
        assert result['INPUT_DIR'] == '/input/dir'
        assert result['OUTPUT_DIR'] == '/output/dir'

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_component_directory_calls(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that component_directory is called with correct arguments."""
        def comp_dir_side_effect(request, component_type):
            if component_type == "convert":
                return '/convert/dir'
            elif component_type == "configure":
                return '/configure/dir'
            return '/default/dir'

        mock_comp_dir.side_effect = comp_dir_side_effect
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.general_variables()

        assert result['CDDS_CONVERT_PROC_DIR'] == '/convert/dir'
        assert result['MIP_CONVERT_CONFIG_DIR'] == '/configure/dir'

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 12)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 6)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '2.0.0')
    def test_general_variables_uses_module_constants(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables uses module-level constants."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.general_variables()

        assert result['CDDS_VERSION'] == '2.0.0'
        assert result['NTHREADS_CONCATENATE'] == 6
        assert result['PARALLEL_TASKS'] == 12

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_reads_cdds_platform_from_env(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables reads CDDS_PLATFORM from environment."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'my-platform'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.general_variables()

        assert result['PLATFORM'] == 'my-platform'

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_includes_cdds_dir_when_env_var_exists(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables includes CDDS_DIR when environment variable exists."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform', 'CDDS_DIR': '/cdds/installation'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.general_variables()

        assert 'CDDS_DIR' in result
        assert result['CDDS_DIR'] == '/cdds/installation'

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_excludes_cdds_dir_when_env_var_missing(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables excludes CDDS_DIR when environment variable is missing."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}, clear=True):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.general_variables()

        assert 'CDDS_DIR' not in result

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_logs_when_cdds_dir_missing(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables logs a message when CDDS_DIR is missing."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}, clear=True):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            with patch.object(instance.logger, 'info') as mock_log:
                result = instance.general_variables()

            mock_log.assert_called_once()
            assert 'CDDS_DIR' in mock_log.call_args[0][0]

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_uses_request_path_property(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables uses the request_path property."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.general_variables()

        # request_path should return the absolute path
        assert 'REQUEST_CONFIG_PATH' in result
        assert result['REQUEST_CONFIG_PATH'] == '/path/to/request.cfg'

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_converts_dates_to_strings(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables converts dates to strings."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        # Set dates as objects (not strings) to test conversion
        mock_request.data.end_date = '2020-12-31'
        mock_request.data.start_date = '2020-01-01'
        mock_request.metadata.base_date = '1850-01-01'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.general_variables()

        # All dates should be strings
        assert isinstance(result['END_DATE'], str)
        assert isinstance(result['START_DATE'], str)
        assert isinstance(result['REF_DATE'], str)

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_multiple_calls_return_same_values(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that multiple calls to general_variables return consistent values."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result1 = instance.general_variables()
            result2 = instance.general_variables()
            result3 = instance.general_variables()

        assert result1 == result2 == result3

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_creates_new_dict_each_call(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that general_variables creates a new dictionary on each call."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result1 = instance.general_variables()
            result2 = instance.general_variables()

        # Should be different objects
        assert result1 is not result2
        # But with the same content
        assert result1 == result2

    @patch('cdds.convert.configure_workflow.configure_template_variables.output_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.input_data_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.component_directory')
    @patch('cdds.convert.configure_workflow.configure_template_variables.PARALLEL_TASKS', 8)
    @patch('cdds.convert.configure_workflow.configure_template_variables.NTHREADS_CONCATENATE', 4)
    @patch('cdds.convert.configure_workflow.configure_template_variables._NUMERICAL_VERSION', '1.2.3')
    def test_general_variables_does_not_modify_request(
        self, mock_comp_dir, mock_input_dir, mock_output_dir,
        mock_arguments, mock_request, stream_config
    ):
        """Test that calling general_variables doesn't modify the request object."""
        mock_comp_dir.return_value = '/component/dir'
        mock_input_dir.return_value = '/input/dir'
        mock_output_dir.return_value = '/output/dir'

        # Store original values
        original_data_version = mock_request.data.data_version
        original_calendar = mock_request.metadata.calendar

        with patch.dict(os.environ, {'CDDS_PLATFORM': 'test-platform'}):
            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            _ = instance.general_variables()

        # Values should remain unchanged
        assert mock_request.data.data_version == original_data_version
        assert mock_request.metadata.calendar == original_calendar
