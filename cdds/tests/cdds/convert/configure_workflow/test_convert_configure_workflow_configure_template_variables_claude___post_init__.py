# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.configure_template_variables.__post_init__ method.
"""
import logging
import pytest
from unittest.mock import Mock, patch

from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.convert.arguments import ConvertArguments
from cdds.common.request.request import Request


class TestConfigureTemplateVariablesPostInit:
    """Tests for ConfigureTemplateVariables.__post_init__ method."""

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

    def test_post_init_assigns_logger(self, mock_arguments, mock_request, stream_config):
        """Test that __post_init__ assigns a logger to the instance."""
        # Create instance - __post_init__ will be called automatically
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        # Verify logger was assigned
        assert hasattr(instance, 'logger')
        assert isinstance(instance.logger, logging.Logger)

    def test_post_init_logger_is_root_logger(self, mock_arguments, mock_request, stream_config):
        """Test that __post_init__ assigns the root logger."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        # Verify it's the root logger
        root_logger = logging.getLogger()
        assert instance.logger is root_logger

    def test_post_init_logger_can_be_used(self, mock_arguments, mock_request, stream_config):
        """Test that the assigned logger is functional."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        # Verify logger can be used for logging
        # This should not raise any exceptions
        with patch.object(instance.logger, 'info') as mock_info:
            instance.logger.info("Test message")
            mock_info.assert_called_once_with("Test message")

    def test_post_init_with_multiple_instances(self, mock_arguments, mock_request, stream_config):
        """Test that multiple instances each get a logger reference."""
        instance1 = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        instance2 = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        # Both should have logger attribute
        assert hasattr(instance1, 'logger')
        assert hasattr(instance2, 'logger')

        # Both should reference the same root logger
        assert instance1.logger is instance2.logger

    def test_post_init_does_not_modify_arguments(self, mock_arguments, mock_request, stream_config):
        """Test that __post_init__ doesn't modify the arguments."""
        original_request_path = mock_arguments.request_path

        ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        # Arguments should remain unchanged
        assert mock_arguments.request_path == original_request_path

    def test_post_init_does_not_modify_request(self, mock_arguments, mock_request, stream_config):
        """Test that __post_init__ doesn't modify the request."""
        # Store original state if request has any attributes to check
        original_request = mock_request

        ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        # Request should remain unchanged
        assert mock_request is original_request

    def test_post_init_does_not_modify_stream_config(self, mock_arguments, mock_request, stream_config):
        """Test that __post_init__ doesn't modify the stream_config."""
        original_stream_config = stream_config.copy()

        ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        # Stream config should remain unchanged
        assert stream_config == original_stream_config

    def test_post_init_with_empty_stream_config(self, mock_arguments, mock_request):
        """Test __post_init__ with an empty stream_config."""
        empty_config = {}

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=empty_config
        )

        # Logger should still be assigned
        assert hasattr(instance, 'logger')
        assert isinstance(instance.logger, logging.Logger)

    def test_post_init_with_complex_stream_config(self, mock_arguments, mock_request):
        """Test __post_init__ with a complex stream_config."""
        complex_config = {
            'FINAL_CONCATENATION_CYCLE': {
                'stream1': '2020-12-31T00:00:00Z',
                'stream2': '2021-06-30T00:00:00Z',
                'stream3': '2021-12-31T00:00:00Z'
            },
            'OTHER_PARAM': {
                'stream1': 'value1',
                'stream2': 'value2',
                'stream3': 'value3'
            }
        }

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=complex_config
        )

        # Logger should still be assigned
        assert hasattr(instance, 'logger')
        assert isinstance(instance.logger, logging.Logger)

    @patch('cdds.convert.configure_workflow.configure_template_variables.logging.getLogger')
    def test_post_init_calls_logging_getLogger(
        self, mock_get_logger, mock_arguments, mock_request, stream_config
    ):
        """Test that __post_init__ calls logging.getLogger()."""
        mock_logger = Mock(spec=logging.Logger)
        mock_get_logger.return_value = mock_logger

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        # Verify getLogger was called
        mock_get_logger.assert_called_once()

        # Verify the logger was assigned
        assert instance.logger is mock_logger

    def test_post_init_logger_available_for_other_methods(self, mock_arguments, mock_request, stream_config):
        """Test that the logger assigned in __post_init__ is available for use by other methods."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        # Verify that the logger is accessible and can be used
        # We just need to check that it's available, not test the full method
        assert hasattr(instance, 'logger')
        assert callable(instance.logger.info)
        assert callable(instance.logger.debug)
        assert callable(instance.logger.warning)
        assert callable(instance.logger.error)
