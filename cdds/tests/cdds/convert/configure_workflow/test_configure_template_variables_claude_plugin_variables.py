# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.configure_template_variables.plugin_variables method.
"""
import pytest
from unittest.mock import Mock

from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.convert.arguments import ConvertArguments
from cdds.common.request.request import Request


class TestPluginVariables:
    """Tests for ConfigureTemplateVariables.plugin_variables method."""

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
    def mock_request_no_plugins(self):
        """Provide mock Request with no external plugins or overrides."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = None
        mock_request.common.external_plugin_location = None
        mock_request.common.force_plugin = None
        mock_request.conversion.model_params_dir = None
        return mock_request

    @pytest.fixture
    def mock_request_with_external_plugin(self):
        """Provide mock Request with external plugin configured."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = 'custom-plugin'
        mock_request.common.external_plugin_location = '/path/to/plugin'
        mock_request.common.force_plugin = None
        mock_request.conversion.model_params_dir = None
        return mock_request

    def test_plugin_variables_returns_dict(self, mock_arguments, mock_request_no_plugins, stream_config):
        """Test that plugin_variables returns a dictionary."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_no_plugins,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        assert isinstance(result, dict)

    def test_plugin_variables_has_all_expected_keys(self, mock_arguments, mock_request_no_plugins, stream_config):
        """Test that plugin_variables returns all expected keys."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_no_plugins,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        expected_keys = {
            'EXTERNAL_PLUGIN',
            'EXTERNAL_PLUGIN_LOCATION',
            'USE_EXTERNAL_PLUGIN',
            'PLUGIN_ID',
            'MODEL_PARAM_DIR',
        }

        assert set(result.keys()) == expected_keys

    def test_plugin_variables_default_values(self, mock_arguments, mock_request_no_plugins, stream_config):
        """Test plugin_variables with default values (no plugins or overrides)."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_no_plugins,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        assert result['EXTERNAL_PLUGIN'] == ""
        assert result['EXTERNAL_PLUGIN_LOCATION'] == ""
        assert result['USE_EXTERNAL_PLUGIN'] is False
        assert result['PLUGIN_ID'] == 'CMIP6'
        assert result['MODEL_PARAM_DIR'] == ""

    def test_plugin_variables_plugin_id_from_mip_era(self, mock_arguments, stream_config):
        """Test that PLUGIN_ID defaults to mip_era from request."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP5'
        mock_request.common.external_plugin = None
        mock_request.common.force_plugin = None
        mock_request.conversion.model_params_dir = None

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        assert result['PLUGIN_ID'] == 'CMIP5'

    def test_plugin_variables_with_external_plugin(self, mock_arguments, mock_request_with_external_plugin, stream_config):
        """Test plugin_variables when external_plugin is configured."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_with_external_plugin,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        assert result['EXTERNAL_PLUGIN'] == 'custom-plugin'
        assert result['EXTERNAL_PLUGIN_LOCATION'] == '/path/to/plugin'
        assert result['USE_EXTERNAL_PLUGIN'] is True
        assert result['PLUGIN_ID'] == 'CMIP6'  # Not overridden
        assert result['MODEL_PARAM_DIR'] == ""

    def test_plugin_variables_external_plugin_sets_use_flag(self, mock_arguments, stream_config):
        """Test that USE_EXTERNAL_PLUGIN is True when external_plugin is set."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = 'my-plugin'
        mock_request.common.external_plugin_location = '/plugin/location'
        mock_request.common.force_plugin = None
        mock_request.conversion.model_params_dir = None

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        assert result['USE_EXTERNAL_PLUGIN'] is True

    def test_plugin_variables_with_force_plugin(self, mock_arguments, stream_config):
        """Test plugin_variables when force_plugin overrides PLUGIN_ID."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = None
        mock_request.common.force_plugin = 'CustomPlugin'
        mock_request.conversion.model_params_dir = None

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        assert result['PLUGIN_ID'] == 'CustomPlugin'
        assert result['EXTERNAL_PLUGIN'] == ""
        assert result['USE_EXTERNAL_PLUGIN'] is False

    def test_plugin_variables_force_plugin_overrides_mip_era(self, mock_arguments, stream_config):
        """Test that force_plugin overrides the default mip_era value."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = None
        mock_request.common.force_plugin = 'CMIP5'
        mock_request.conversion.model_params_dir = None

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        # force_plugin should override mip_era
        assert result['PLUGIN_ID'] == 'CMIP5'

    def test_plugin_variables_with_model_params_dir(self, mock_arguments, stream_config):
        """Test plugin_variables when model_params_dir is configured."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = None
        mock_request.common.force_plugin = None
        mock_request.conversion.model_params_dir = '/path/to/model/params'

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        assert result['MODEL_PARAM_DIR'] == '/path/to/model/params'
        assert result['EXTERNAL_PLUGIN'] == ""
        assert result['USE_EXTERNAL_PLUGIN'] is False

    def test_plugin_variables_all_options_combined(self, mock_arguments, stream_config):
        """Test plugin_variables with all optional configurations set."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = 'ext-plugin'
        mock_request.common.external_plugin_location = '/ext/plugin/path'
        mock_request.common.force_plugin = 'ForcedPlugin'
        mock_request.conversion.model_params_dir = '/model/params/dir'

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        # All should be set
        assert result['EXTERNAL_PLUGIN'] == 'ext-plugin'
        assert result['EXTERNAL_PLUGIN_LOCATION'] == '/ext/plugin/path'
        assert result['USE_EXTERNAL_PLUGIN'] is True
        assert result['PLUGIN_ID'] == 'ForcedPlugin'  # force_plugin overrides mip_era
        assert result['MODEL_PARAM_DIR'] == '/model/params/dir'

    def test_plugin_variables_external_plugin_empty_string_is_falsy(self, mock_arguments, stream_config):
        """Test that empty string for external_plugin is treated as falsy."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = ""
        mock_request.common.external_plugin_location = ""
        mock_request.common.force_plugin = None
        mock_request.conversion.model_params_dir = None

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        # Empty string is falsy, so external plugin should not be set
        assert result['EXTERNAL_PLUGIN'] == ""
        assert result['EXTERNAL_PLUGIN_LOCATION'] == ""
        assert result['USE_EXTERNAL_PLUGIN'] is False

    def test_plugin_variables_force_plugin_empty_string_is_falsy(self, mock_arguments, stream_config):
        """Test that empty string for force_plugin is treated as falsy."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = None
        mock_request.common.force_plugin = ""
        mock_request.conversion.model_params_dir = None

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        # Empty string is falsy, so PLUGIN_ID should remain as mip_era
        assert result['PLUGIN_ID'] == 'CMIP6'

    def test_plugin_variables_model_params_dir_empty_string_is_falsy(self, mock_arguments, stream_config):
        """Test that empty string for model_params_dir is treated as falsy."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = None
        mock_request.common.force_plugin = None
        mock_request.conversion.model_params_dir = ""

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        # Empty string is falsy, so MODEL_PARAM_DIR should remain empty
        assert result['MODEL_PARAM_DIR'] == ""

    def test_plugin_variables_external_plugin_updates_both_fields(self, mock_arguments, stream_config):
        """Test that external_plugin updates both EXTERNAL_PLUGIN and EXTERNAL_PLUGIN_LOCATION."""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.external_plugin = 'test-plugin'
        mock_request.common.external_plugin_location = '/test/location'
        mock_request.common.force_plugin = None
        mock_request.conversion.model_params_dir = None

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        # Both should be set when external_plugin is truthy
        assert result['EXTERNAL_PLUGIN'] == 'test-plugin'
        assert result['EXTERNAL_PLUGIN_LOCATION'] == '/test/location'

    def test_plugin_variables_multiple_calls_return_same_values(self, mock_arguments, mock_request_no_plugins, stream_config):
        """Test that multiple calls to plugin_variables return consistent values."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_no_plugins,
            stream_config=stream_config
        )

        result1 = instance.plugin_variables()
        result2 = instance.plugin_variables()
        result3 = instance.plugin_variables()

        assert result1 == result2 == result3

    def test_plugin_variables_creates_new_dict_each_call(self, mock_arguments, mock_request_no_plugins, stream_config):
        """Test that plugin_variables creates a new dictionary on each call."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_no_plugins,
            stream_config=stream_config
        )

        result1 = instance.plugin_variables()
        result2 = instance.plugin_variables()

        # Should be different objects
        assert result1 is not result2
        # But with the same content
        assert result1 == result2

    def test_plugin_variables_does_not_modify_request(self, mock_arguments, mock_request_no_plugins, stream_config):
        """Test that calling plugin_variables doesn't modify the request object."""
        # Store original values
        original_mip_era = mock_request_no_plugins.metadata.mip_era
        original_external_plugin = mock_request_no_plugins.common.external_plugin

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_no_plugins,
            stream_config=stream_config
        )

        _ = instance.plugin_variables()

        # Values should remain unchanged
        assert mock_request_no_plugins.metadata.mip_era == original_mip_era
        assert mock_request_no_plugins.common.external_plugin == original_external_plugin

    def test_plugin_variables_with_various_plugin_id_values(self, mock_arguments, stream_config):
        """Test plugin_variables with various PLUGIN_ID values."""
        test_cases = ['CMIP6', 'CMIP5', 'CORDEX', 'custom-era']

        for mip_era in test_cases:
            mock_request = Mock()
            mock_request.metadata.mip_era = mip_era
            mock_request.common.external_plugin = None
            mock_request.common.force_plugin = None
            mock_request.conversion.model_params_dir = None

            instance = ConfigureTemplateVariables(
                _arguments=mock_arguments,
                _request=mock_request,
                stream_config=stream_config
            )

            result = instance.plugin_variables()

            assert result['PLUGIN_ID'] == mip_era, f"PLUGIN_ID should match mip_era: {mip_era}"

    def test_plugin_variables_boolean_type_for_use_external_plugin(self, mock_arguments, mock_request_no_plugins, stream_config):
        """Test that USE_EXTERNAL_PLUGIN is always a boolean."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_no_plugins,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        assert isinstance(result['USE_EXTERNAL_PLUGIN'], bool)

    def test_plugin_variables_string_type_for_string_fields(self, mock_arguments, mock_request_no_plugins, stream_config):
        """Test that string fields are always strings."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_no_plugins,
            stream_config=stream_config
        )

        result = instance.plugin_variables()

        assert isinstance(result['EXTERNAL_PLUGIN'], str)
        assert isinstance(result['EXTERNAL_PLUGIN_LOCATION'], str)
        assert isinstance(result['MODEL_PARAM_DIR'], str)
        # PLUGIN_ID can be string or potentially other types from mip_era
        assert isinstance(result['PLUGIN_ID'], str)
