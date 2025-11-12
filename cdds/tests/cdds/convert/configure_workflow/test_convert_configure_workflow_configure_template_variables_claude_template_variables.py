# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.configure_template_variables.template_variables property.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock

from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.convert.arguments import ConvertArguments
from cdds.common.request.request import Request


class TestTemplateVariables:
    """Tests for ConfigureTemplateVariables.template_variables property."""

    @pytest.fixture
    def mock_arguments(self):
        """Provide mock ConvertArguments."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.request_path = '/path/to/request.cfg'
        return mock_args

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        return Mock(spec=Request)

    @pytest.fixture
    def stream_config(self):
        """Provide a basic stream configuration."""
        return {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z'
            }
        }

    @pytest.fixture
    def instance(self, mock_arguments, mock_request, stream_config):
        """Create a ConfigureTemplateVariables instance."""
        return ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

    def test_template_variables_returns_dict(self, instance):
        """Test that template_variables returns a dictionary."""
        with patch.object(instance, 'flag_variables', return_value={}):
            with patch.object(instance, 'stream_variables', return_value={}):
                with patch.object(instance, 'plugin_variables', return_value={}):
                    with patch.object(instance, 'general_variables', return_value={}):
                        with patch.object(instance, 'final_cycle_point_variable', return_value={}):
                            result = instance.template_variables

        assert isinstance(result, dict)

    def test_template_variables_calls_all_methods(self, instance):
        """Test that template_variables calls all the required methods."""
        with patch.object(instance, 'flag_variables', return_value={}) as mock_flags:
            with patch.object(instance, 'stream_variables', return_value={}) as mock_streams:
                with patch.object(instance, 'plugin_variables', return_value={}) as mock_plugins:
                    with patch.object(instance, 'general_variables', return_value={}) as mock_general:
                        with patch.object(instance, 'final_cycle_point_variable', return_value={}) as mock_final:
                            _ = instance.template_variables

        mock_flags.assert_called_once()
        mock_streams.assert_called_once()
        mock_plugins.assert_called_once()
        mock_general.assert_called_once()
        mock_final.assert_called_once()

    def test_template_variables_combines_all_dictionaries(self, instance):
        """Test that template_variables combines all dictionaries."""
        with patch.object(instance, 'flag_variables', return_value={'flag1': True}):
            with patch.object(instance, 'stream_variables', return_value={'stream1': 'value1'}):
                with patch.object(instance, 'plugin_variables', return_value={'plugin1': 'plugin_val'}):
                    with patch.object(instance, 'general_variables', return_value={'general1': 'gen_val'}):
                        with patch.object(instance, 'final_cycle_point_variable', return_value={'FINAL_CYCLE_POINT': '2020'}):
                            result = instance.template_variables

        # All keys should be present
        assert 'flag1' in result
        assert 'stream1' in result
        assert 'plugin1' in result
        assert 'general1' in result
        assert 'FINAL_CYCLE_POINT' in result

        # Values should match
        assert result['flag1'] is True
        assert result['stream1'] == 'value1'
        assert result['plugin1'] == 'plugin_val'
        assert result['general1'] == 'gen_val'
        assert result['FINAL_CYCLE_POINT'] == '2020'

    def test_template_variables_with_multiple_keys_per_method(self, instance):
        """Test template_variables with multiple keys from each method."""
        with patch.object(instance, 'flag_variables', return_value={'flag1': True, 'flag2': False}):
            with patch.object(instance, 'stream_variables', return_value={'stream1': 'val1', 'stream2': 'val2'}):
                with patch.object(instance, 'plugin_variables', return_value={'plugin1': 'p1', 'plugin2': 'p2'}):
                    with patch.object(instance, 'general_variables', return_value={'gen1': 'g1', 'gen2': 'g2'}):
                        with patch.object(instance, 'final_cycle_point_variable', return_value={'FINAL_CYCLE_POINT': '2020'}):
                            result = instance.template_variables

        # Should have all 9 keys
        assert len(result) == 9
        assert result['flag1'] is True
        assert result['flag2'] is False
        assert result['stream1'] == 'val1'
        assert result['stream2'] == 'val2'

    def test_template_variables_later_methods_override_earlier(self, instance):
        """Test that later methods override keys from earlier methods."""
        # If multiple methods return the same key, the last one should win
        with patch.object(instance, 'flag_variables', return_value={'shared_key': 'flag_value'}):
            with patch.object(instance, 'stream_variables', return_value={}):
                with patch.object(instance, 'plugin_variables', return_value={}):
                    with patch.object(instance, 'general_variables', return_value={'shared_key': 'general_value'}):
                        with patch.object(instance, 'final_cycle_point_variable', return_value={}):
                            result = instance.template_variables

        # general_variables is called after flag_variables, so it should override
        assert result['shared_key'] == 'general_value'

    def test_template_variables_with_empty_dictionaries(self, instance):
        """Test template_variables when all methods return empty dictionaries."""
        with patch.object(instance, 'flag_variables', return_value={}):
            with patch.object(instance, 'stream_variables', return_value={}):
                with patch.object(instance, 'plugin_variables', return_value={}):
                    with patch.object(instance, 'general_variables', return_value={}):
                        with patch.object(instance, 'final_cycle_point_variable', return_value={}):
                            result = instance.template_variables

        assert result == {}

    def test_template_variables_preserves_value_types(self, instance):
        """Test that template_variables preserves various value types."""
        with patch.object(instance, 'flag_variables', return_value={'bool_val': True, 'str_val': 'text'}):
            with patch.object(instance, 'stream_variables', return_value={'int_val': 42}):
                with patch.object(instance, 'plugin_variables', return_value={'list_val': [1, 2, 3]}):
                    with patch.object(instance, 'general_variables', return_value={'dict_val': {'nested': 'value'}}):
                        with patch.object(instance, 'final_cycle_point_variable', return_value={'none_val': None}):
                            result = instance.template_variables

        assert result['bool_val'] is True
        assert result['str_val'] == 'text'
        assert result['int_val'] == 42
        assert result['list_val'] == [1, 2, 3]
        assert result['dict_val'] == {'nested': 'value'}
        assert result['none_val'] is None

    def test_template_variables_is_property(self, instance):
        """Test that template_variables is accessed as a property (no parentheses)."""
        with patch.object(instance, 'flag_variables', return_value={}):
            with patch.object(instance, 'stream_variables', return_value={}):
                with patch.object(instance, 'plugin_variables', return_value={}):
                    with patch.object(instance, 'general_variables', return_value={}):
                        with patch.object(instance, 'final_cycle_point_variable', return_value={}):
                            # Should be accessed without parentheses
                            result = instance.template_variables

        assert isinstance(result, dict)

    def test_template_variables_order_of_updates(self, instance):
        """Test that the order of updates is: flags, streams, plugins, general, final_cycle."""
        call_order = []

        def flag_mock():
            call_order.append('flag')
            return {'key': 'flag'}

        def stream_mock():
            call_order.append('stream')
            return {'key': 'stream'}

        def plugin_mock():
            call_order.append('plugin')
            return {'key': 'plugin'}

        def general_mock():
            call_order.append('general')
            return {'key': 'general'}

        def final_mock():
            call_order.append('final')
            return {'key': 'final'}

        with patch.object(instance, 'flag_variables', side_effect=flag_mock):
            with patch.object(instance, 'stream_variables', side_effect=stream_mock):
                with patch.object(instance, 'plugin_variables', side_effect=plugin_mock):
                    with patch.object(instance, 'general_variables', side_effect=general_mock):
                        with patch.object(instance, 'final_cycle_point_variable', side_effect=final_mock):
                            result = instance.template_variables

        # Check the order
        assert call_order == ['flag', 'stream', 'plugin', 'general', 'final']
        # The final value should be from final_cycle_point_variable
        assert result['key'] == 'final'

    def test_template_variables_creates_new_dict(self, instance):
        """Test that template_variables creates a new dictionary each time."""
        with patch.object(instance, 'flag_variables', return_value={'key1': 'value1'}):
            with patch.object(instance, 'stream_variables', return_value={}):
                with patch.object(instance, 'plugin_variables', return_value={}):
                    with patch.object(instance, 'general_variables', return_value={}):
                        with patch.object(instance, 'final_cycle_point_variable', return_value={}):
                            result1 = instance.template_variables
                            result2 = instance.template_variables

        # Should be different objects
        assert result1 is not result2
        # But with the same content
        assert result1 == result2

    def test_template_variables_with_complex_nested_structures(self, instance):
        """Test template_variables with complex nested data structures."""
        complex_dict = {
            'nested': {
                'level1': {
                    'level2': ['a', 'b', 'c']
                }
            }
        }
        with patch.object(instance, 'flag_variables', return_value={'complex': complex_dict}):
            with patch.object(instance, 'stream_variables', return_value={}):
                with patch.object(instance, 'plugin_variables', return_value={}):
                    with patch.object(instance, 'general_variables', return_value={}):
                        with patch.object(instance, 'final_cycle_point_variable', return_value={}):
                            result = instance.template_variables

        assert result['complex'] == complex_dict
        assert result['complex']['nested']['level1']['level2'] == ['a', 'b', 'c']

    def test_template_variables_does_not_modify_source_dicts(self, instance):
        """Test that template_variables doesn't modify the dictionaries returned by methods."""
        flag_dict = {'flag_key': 'flag_value'}
        stream_dict = {'stream_key': 'stream_value'}

        with patch.object(instance, 'flag_variables', return_value=flag_dict):
            with patch.object(instance, 'stream_variables', return_value=stream_dict):
                with patch.object(instance, 'plugin_variables', return_value={}):
                    with patch.object(instance, 'general_variables', return_value={}):
                        with patch.object(instance, 'final_cycle_point_variable', return_value={}):
                            result = instance.template_variables
                            # Modify the result
                            result['new_key'] = 'new_value'

        # Original dicts should not be modified
        assert 'new_key' not in flag_dict
        assert 'new_key' not in stream_dict

    def test_template_variables_multiple_calls_invoke_methods_each_time(self, instance):
        """Test that each access to template_variables invokes all methods."""
        mock_flags = Mock(return_value={})
        mock_streams = Mock(return_value={})
        mock_plugins = Mock(return_value={})
        mock_general = Mock(return_value={})
        mock_final = Mock(return_value={})

        with patch.object(instance, 'flag_variables', mock_flags):
            with patch.object(instance, 'stream_variables', mock_streams):
                with patch.object(instance, 'plugin_variables', mock_plugins):
                    with patch.object(instance, 'general_variables', mock_general):
                        with patch.object(instance, 'final_cycle_point_variable', mock_final):
                            _ = instance.template_variables
                            _ = instance.template_variables
                            _ = instance.template_variables

        # Each method should be called 3 times
        assert mock_flags.call_count == 3
        assert mock_streams.call_count == 3
        assert mock_plugins.call_count == 3
        assert mock_general.call_count == 3
        assert mock_final.call_count == 3
