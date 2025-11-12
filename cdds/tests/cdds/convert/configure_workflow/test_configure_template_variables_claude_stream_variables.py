# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.configure_template_variables.stream_variables method.
"""
import pytest
from unittest.mock import Mock

from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.convert.arguments import ConvertArguments
from cdds.common.request.request import Request


class TestStreamVariables:
    """Tests for ConfigureTemplateVariables.stream_variables method."""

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

    def test_stream_variables_returns_dict(self, mock_arguments, mock_request):
        """Test that stream_variables returns a dictionary."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert isinstance(result, dict)

    def test_stream_variables_excludes_final_cycle_point(self, mock_arguments, mock_request):
        """Test that stream_variables excludes FINAL_CYCLE_POINT key."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z'
            },
            'FINAL_CYCLE_POINT': '2020-12-31T00:00:00Z',
            'OTHER_KEY': 'value'
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert 'FINAL_CYCLE_POINT' not in result
        assert 'FINAL_CONCATENATION_CYCLE' in result
        assert 'OTHER_KEY' in result

    def test_stream_variables_includes_all_other_keys(self, mock_arguments, mock_request):
        """Test that stream_variables includes all keys except FINAL_CYCLE_POINT."""
        stream_config = {
            'KEY1': 'value1',
            'KEY2': 'value2',
            'KEY3': 'value3',
            'FINAL_CYCLE_POINT': 'excluded',
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert result == {'KEY1': 'value1', 'KEY2': 'value2', 'KEY3': 'value3'}
        assert 'FINAL_CYCLE_POINT' not in result

    def test_stream_variables_with_empty_stream_config(self, mock_arguments, mock_request):
        """Test stream_variables with empty stream_config."""
        stream_config = {}

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert result == {}

    def test_stream_variables_with_only_final_cycle_point(self, mock_arguments, mock_request):
        """Test stream_variables when stream_config contains only FINAL_CYCLE_POINT."""
        stream_config = {
            'FINAL_CYCLE_POINT': '2020-12-31T00:00:00Z'
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert result == {}

    def test_stream_variables_without_final_cycle_point(self, mock_arguments, mock_request):
        """Test stream_variables when FINAL_CYCLE_POINT is not in stream_config."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z'
            },
            'STREAM_DATA': 'data'
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert result == stream_config
        assert 'FINAL_CONCATENATION_CYCLE' in result
        assert 'STREAM_DATA' in result

    def test_stream_variables_preserves_value_types(self, mock_arguments, mock_request):
        """Test that stream_variables preserves various value types."""
        stream_config = {
            'STRING_VAL': 'text',
            'INT_VAL': 42,
            'LIST_VAL': [1, 2, 3],
            'DICT_VAL': {'nested': 'value'},
            'BOOL_VAL': True,
            'NONE_VAL': None,
            'FINAL_CYCLE_POINT': 'excluded'
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert result['STRING_VAL'] == 'text'
        assert result['INT_VAL'] == 42
        assert result['LIST_VAL'] == [1, 2, 3]
        assert result['DICT_VAL'] == {'nested': 'value'}
        assert result['BOOL_VAL'] is True
        assert result['NONE_VAL'] is None
        assert 'FINAL_CYCLE_POINT' not in result

    def test_stream_variables_with_nested_structures(self, mock_arguments, mock_request):
        """Test stream_variables with complex nested data structures."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z',
                'stream2': '2021-06-30T00:00:00Z'
            },
            'NESTED_CONFIG': {
                'level1': {
                    'level2': ['a', 'b', 'c']
                }
            },
            'FINAL_CYCLE_POINT': 'excluded'
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert 'FINAL_CONCATENATION_CYCLE' in result
        assert 'NESTED_CONFIG' in result
        assert result['NESTED_CONFIG']['level1']['level2'] == ['a', 'b', 'c']
        assert 'FINAL_CYCLE_POINT' not in result

    def test_stream_variables_creates_new_dict(self, mock_arguments, mock_request):
        """Test that stream_variables creates a new dictionary."""
        stream_config = {
            'KEY1': 'value1',
            'FINAL_CYCLE_POINT': 'excluded'
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        # Should be a different object
        assert result is not stream_config

    def test_stream_variables_does_not_modify_original(self, mock_arguments, mock_request):
        """Test that stream_variables doesn't modify the original stream_config."""
        stream_config = {
            'KEY1': 'value1',
            'FINAL_CYCLE_POINT': 'excluded'
        }
        original_keys = set(stream_config.keys())

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()
        # Modify the result
        result['NEW_KEY'] = 'new_value'

        # Original should be unchanged
        assert set(stream_config.keys()) == original_keys
        assert 'NEW_KEY' not in stream_config

    def test_stream_variables_multiple_calls_return_same_values(self, mock_arguments, mock_request):
        """Test that multiple calls to stream_variables return consistent values."""
        stream_config = {
            'KEY1': 'value1',
            'KEY2': 'value2',
            'FINAL_CYCLE_POINT': 'excluded'
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result1 = instance.stream_variables()
        result2 = instance.stream_variables()
        result3 = instance.stream_variables()

        assert result1 == result2 == result3

    def test_stream_variables_creates_new_dict_each_call(self, mock_arguments, mock_request):
        """Test that stream_variables creates a new dictionary on each call."""
        stream_config = {
            'KEY1': 'value1',
            'FINAL_CYCLE_POINT': 'excluded'
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result1 = instance.stream_variables()
        result2 = instance.stream_variables()

        # Should be different objects
        assert result1 is not result2
        # But with the same content
        assert result1 == result2

    def test_stream_variables_with_final_concatenation_cycle(self, mock_arguments, mock_request):
        """Test stream_variables with FINAL_CONCATENATION_CYCLE (typical use case)."""
        stream_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z',
                'stream2': '2021-06-30T00:00:00Z'
            },
            'CYCLING_FREQUENCY': {
                'stream1': 'P1D',
                'stream2': 'P1M'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert 'FINAL_CONCATENATION_CYCLE' in result
        assert 'CYCLING_FREQUENCY' in result
        assert 'FINAL_CYCLE_POINT' not in result

    def test_stream_variables_case_sensitive_key_filtering(self, mock_arguments, mock_request):
        """Test that FINAL_CYCLE_POINT filtering is case-sensitive."""
        stream_config = {
            'FINAL_CYCLE_POINT': 'excluded',
            'final_cycle_point': 'included',  # lowercase should be included
            'Final_Cycle_Point': 'included',  # mixed case should be included
            'OTHER_KEY': 'value'
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert 'FINAL_CYCLE_POINT' not in result
        assert 'final_cycle_point' in result
        assert 'Final_Cycle_Point' in result
        assert 'OTHER_KEY' in result

    def test_stream_variables_with_many_keys(self, mock_arguments, mock_request):
        """Test stream_variables with many keys."""
        stream_config = {f'KEY_{i}': f'value_{i}' for i in range(100)}
        stream_config['FINAL_CYCLE_POINT'] = 'excluded'

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert len(result) == 100  # Should have all keys except FINAL_CYCLE_POINT
        assert 'FINAL_CYCLE_POINT' not in result
        for i in range(100):
            assert f'KEY_{i}' in result

    def test_stream_variables_with_special_characters_in_keys(self, mock_arguments, mock_request):
        """Test stream_variables with special characters in keys."""
        stream_config = {
            'KEY-WITH-DASHES': 'value1',
            'KEY_WITH_UNDERSCORES': 'value2',
            'KEY.WITH.DOTS': 'value3',
            'FINAL_CYCLE_POINT': 'excluded'
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert 'KEY-WITH-DASHES' in result
        assert 'KEY_WITH_UNDERSCORES' in result
        assert 'KEY.WITH.DOTS' in result
        assert 'FINAL_CYCLE_POINT' not in result

    def test_stream_variables_with_numeric_keys(self, mock_arguments, mock_request):
        """Test stream_variables with numeric keys (if dict allows)."""
        stream_config = {
            'STRING_KEY': 'value',
            123: 'numeric_key_value',  # Numeric key
            'FINAL_CYCLE_POINT': 'excluded'
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.stream_variables()

        assert 'STRING_KEY' in result
        assert 123 in result
        assert 'FINAL_CYCLE_POINT' not in result
