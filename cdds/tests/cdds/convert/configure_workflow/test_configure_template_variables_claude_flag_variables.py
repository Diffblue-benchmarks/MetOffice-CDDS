# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.configure_template_variables.flag_variables method.
"""
import pytest
from unittest.mock import Mock, patch

from cdds.convert.configure_workflow.configure_template_variables import ConfigureTemplateVariables
from cdds.convert.arguments import ConvertArguments
from cdds.common.request.request import Request


class TestFlagVariables:
    """Tests for ConfigureTemplateVariables.flag_variables method."""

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
    def mock_request_all_false(self):
        """Provide mock Request with all skip/no flags set to False."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)
        return mock_request

    @pytest.fixture
    def mock_request_all_true(self):
        """Provide mock Request with all skip/no flags set to True."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = True
        mock_request.conversion.skip_extract = True
        mock_request.conversion.skip_extract_validation = True
        mock_request.conversion.skip_qc = True
        mock_request.conversion.skip_archive = True
        mock_request.conversion.continue_if_mip_convert_failed = True
        mock_request.common.is_relaxed_cmor = Mock(return_value=True)
        return mock_request

    def test_flag_variables_returns_dict(self, mock_arguments, mock_request_all_false, stream_config):
        """Test that flag_variables returns a dictionary."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_all_false,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert isinstance(result, dict)

    def test_flag_variables_has_all_expected_keys(self, mock_arguments, mock_request_all_false, stream_config):
        """Test that flag_variables returns all expected keys."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_all_false,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        expected_keys = {
            'DEV_MODE',
            'EMAIL_NOTIFICATIONS',
            'RUN_EXTRACT',
            'RUN_EXTRACT_VALIDATION',
            'RUN_QC',
            'RUN_TRANSFER',
            'RELAXED_CMOR',
            'CONTINUE_IF_MIP_CONVERT_FAILED',
        }

        assert set(result.keys()) == expected_keys

    def test_flag_variables_all_boolean_values(self, mock_arguments, mock_request_all_false, stream_config):
        """Test that all flag values are booleans."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_all_false,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        for key, value in result.items():
            assert isinstance(value, bool), f"Value for {key} should be boolean, got {type(value)}"

    @patch('cdds.convert.configure_workflow.configure_template_variables._DEV', False)
    def test_flag_variables_dev_mode_false(self, mock_arguments, mock_request_all_false, stream_config):
        """Test DEV_MODE flag when _DEV is False."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_all_false,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['DEV_MODE'] is False

    @patch('cdds.convert.configure_workflow.configure_template_variables._DEV', True)
    def test_flag_variables_dev_mode_true(self, mock_arguments, mock_request_all_false, stream_config):
        """Test DEV_MODE flag when _DEV is True."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_all_false,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['DEV_MODE'] is True

    def test_flag_variables_email_notifications_when_no_email_false(self, mock_arguments, stream_config):
        """Test EMAIL_NOTIFICATIONS is True when no_email_notifications is False."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['EMAIL_NOTIFICATIONS'] is True

    def test_flag_variables_email_notifications_when_no_email_true(self, mock_arguments, stream_config):
        """Test EMAIL_NOTIFICATIONS is False when no_email_notifications is True."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = True
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['EMAIL_NOTIFICATIONS'] is False

    def test_flag_variables_run_extract_when_skip_false(self, mock_arguments, stream_config):
        """Test RUN_EXTRACT is True when skip_extract is False."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['RUN_EXTRACT'] is True

    def test_flag_variables_run_extract_when_skip_true(self, mock_arguments, stream_config):
        """Test RUN_EXTRACT is False when skip_extract is True."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = True
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['RUN_EXTRACT'] is False

    def test_flag_variables_run_extract_validation_when_skip_false(self, mock_arguments, stream_config):
        """Test RUN_EXTRACT_VALIDATION is True when skip_extract_validation is False."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['RUN_EXTRACT_VALIDATION'] is True

    def test_flag_variables_run_extract_validation_when_skip_true(self, mock_arguments, stream_config):
        """Test RUN_EXTRACT_VALIDATION is False when skip_extract_validation is True."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = True
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['RUN_EXTRACT_VALIDATION'] is False

    def test_flag_variables_run_qc_when_skip_false(self, mock_arguments, stream_config):
        """Test RUN_QC is True when skip_qc is False."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['RUN_QC'] is True

    def test_flag_variables_run_qc_when_skip_true(self, mock_arguments, stream_config):
        """Test RUN_QC is False when skip_qc is True."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = True
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['RUN_QC'] is False

    def test_flag_variables_run_transfer_when_skip_archive_false(self, mock_arguments, stream_config):
        """Test RUN_TRANSFER is True when skip_archive is False."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['RUN_TRANSFER'] is True

    def test_flag_variables_run_transfer_when_skip_archive_true(self, mock_arguments, stream_config):
        """Test RUN_TRANSFER is False when skip_archive is True."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = True
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['RUN_TRANSFER'] is False

    def test_flag_variables_relaxed_cmor_false(self, mock_arguments, stream_config):
        """Test RELAXED_CMOR when is_relaxed_cmor returns False."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['RELAXED_CMOR'] is False
        mock_request.common.is_relaxed_cmor.assert_called_once()

    def test_flag_variables_relaxed_cmor_true(self, mock_arguments, stream_config):
        """Test RELAXED_CMOR when is_relaxed_cmor returns True."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=True)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['RELAXED_CMOR'] is True
        mock_request.common.is_relaxed_cmor.assert_called_once()

    def test_flag_variables_continue_if_mip_convert_failed_false(self, mock_arguments, stream_config):
        """Test CONTINUE_IF_MIP_CONVERT_FAILED when flag is False."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = False
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['CONTINUE_IF_MIP_CONVERT_FAILED'] is False

    def test_flag_variables_continue_if_mip_convert_failed_true(self, mock_arguments, stream_config):
        """Test CONTINUE_IF_MIP_CONVERT_FAILED when flag is True."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False
        mock_request.conversion.skip_extract = False
        mock_request.conversion.skip_extract_validation = False
        mock_request.conversion.skip_qc = False
        mock_request.conversion.skip_archive = False
        mock_request.conversion.continue_if_mip_convert_failed = True
        mock_request.common.is_relaxed_cmor = Mock(return_value=False)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['CONTINUE_IF_MIP_CONVERT_FAILED'] is True

    def test_flag_variables_mixed_flags_scenario_1(self, mock_arguments, stream_config):
        """Test flag_variables with a realistic mixed scenario."""
        mock_request = Mock()
        mock_request.conversion.no_email_notifications = False  # emails on
        mock_request.conversion.skip_extract = False  # run extract
        mock_request.conversion.skip_extract_validation = True  # skip validation
        mock_request.conversion.skip_qc = False  # run qc
        mock_request.conversion.skip_archive = True  # skip archive
        mock_request.conversion.continue_if_mip_convert_failed = True
        mock_request.common.is_relaxed_cmor = Mock(return_value=True)

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request,
            stream_config=stream_config
        )

        result = instance.flag_variables()

        assert result['EMAIL_NOTIFICATIONS'] is True
        assert result['RUN_EXTRACT'] is True
        assert result['RUN_EXTRACT_VALIDATION'] is False
        assert result['RUN_QC'] is True
        assert result['RUN_TRANSFER'] is False
        assert result['CONTINUE_IF_MIP_CONVERT_FAILED'] is True
        assert result['RELAXED_CMOR'] is True

    def test_flag_variables_multiple_calls_return_same_values(self, mock_arguments, mock_request_all_false, stream_config):
        """Test that multiple calls to flag_variables return consistent values."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_all_false,
            stream_config=stream_config
        )

        result1 = instance.flag_variables()
        result2 = instance.flag_variables()
        result3 = instance.flag_variables()

        assert result1 == result2 == result3

    def test_flag_variables_does_not_modify_request(self, mock_arguments, mock_request_all_false, stream_config):
        """Test that calling flag_variables doesn't modify the request object."""
        # Store original values
        original_no_email = mock_request_all_false.conversion.no_email_notifications
        original_skip_extract = mock_request_all_false.conversion.skip_extract

        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_all_false,
            stream_config=stream_config
        )

        _ = instance.flag_variables()

        # Values should remain unchanged
        assert mock_request_all_false.conversion.no_email_notifications == original_no_email
        assert mock_request_all_false.conversion.skip_extract == original_skip_extract

    def test_flag_variables_creates_new_dict_each_call(self, mock_arguments, mock_request_all_false, stream_config):
        """Test that flag_variables creates a new dictionary on each call."""
        instance = ConfigureTemplateVariables(
            _arguments=mock_arguments,
            _request=mock_request_all_false,
            stream_config=stream_config
        )

        result1 = instance.flag_variables()
        result2 = instance.flag_variables()

        # Should be different objects
        assert result1 is not result2
        # But with the same content
        assert result1 == result2
