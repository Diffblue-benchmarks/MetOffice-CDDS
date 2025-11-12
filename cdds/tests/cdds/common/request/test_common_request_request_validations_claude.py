"""
Tests for cdds.common.request.request_validations module.

This module tests the validation functions for request sections including:
- validate_common_section
- validate_data_section
- validate_inventory_section
- validate_metadata_section
- validate_misc_section
- validate_request
"""

import os
import pytest
import tempfile
from unittest.mock import Mock, patch, MagicMock
from metomi.isodatetime.data import TimePoint

from cdds.common.request.request_validations import (
    validate_common_section,
    validate_data_section,
    validate_inventory_section,
    validate_metadata_section,
    validate_misc_section,
    validate_request
)
from cdds.common.request.common_section import CommonSection
from cdds.common.request.data_section import DataSection
from cdds.common.request.inventory_section import InventorySection
from cdds.common.request.metadata_section import MetadataSection
from cdds.common.request.misc_section import MiscSection
from cdds.common.request.request import Request


class TestValidateCommonSection:
    """Test suite for validate_common_section function."""

    @patch('cdds.common.request.request_validations.CommonSectionValidator')
    def test_validate_common_section_succeeds_with_valid_section(self, mock_validator_class):
        """Test that validate_common_section succeeds when validation passes."""
        mock_validator = Mock()
        mock_validator.validate.return_value = (True, [])
        mock_validator_class.return_value = mock_validator

        mock_section = Mock()

        # Should not raise an exception
        validate_common_section(mock_section)

        mock_validator_class.assert_called_once_with(section=mock_section)
        mock_validator.validate.assert_called_once()

    @patch('cdds.common.request.request_validations.CommonSectionValidator')
    def test_validate_common_section_raises_on_invalid_section(self, mock_validator_class):
        """Test that validate_common_section raises AttributeError when validation fails."""
        mock_validator = Mock()
        mock_validator.validate.return_value = (False, ['Error message 1', 'Error message 2'])
        mock_validator_class.return_value = mock_validator

        mock_section = Mock()

        with pytest.raises(AttributeError, match='Error message 1'):
            validate_common_section(mock_section)

    @patch('cdds.common.request.request_validations.CommonSectionValidator')
    def test_validate_common_section_joins_multiple_messages(self, mock_validator_class):
        """Test that validate_common_section joins multiple error messages."""
        mock_validator = Mock()
        messages = ['First error', 'Second error', 'Third error']
        mock_validator.validate.return_value = (False, messages)
        mock_validator_class.return_value = mock_validator

        mock_section = Mock()

        with pytest.raises(AttributeError) as exc_info:
            validate_common_section(mock_section)

        error_message = str(exc_info.value)
        for msg in messages:
            assert msg in error_message


class TestValidateDataSection:
    """Test suite for validate_data_section function."""

    @patch('cdds.common.request.request_validations.SectionValidatorFactory')
    def test_validate_data_section_succeeds_with_valid_file(self, mock_factory):
        """Test that validate_data_section succeeds when variable_list_file is valid."""
        mock_file_validator = Mock(return_value=(True, ''))
        mock_workflow_validator = Mock(return_value=(True, ''))
        mock_factory.file_validator.return_value = mock_file_validator
        mock_factory.workflow_id_validator.return_value = mock_workflow_validator

        mock_section = Mock()
        mock_section.variable_list_file = '/valid/file.txt'
        mock_section.start_date = None
        mock_section.end_date = None
        mock_section.model_workflow_id = 'u-gs135'

        # Should not raise an exception
        validate_data_section(mock_section)

        mock_file_validator.assert_called_once_with('/valid/file.txt', 'variable_list_file')
        mock_workflow_validator.assert_called_once_with('u-gs135', 'model_workflow_id')

    @patch('cdds.common.request.request_validations.SectionValidatorFactory')
    def test_validate_data_section_raises_on_invalid_file(self, mock_factory):
        """Test that validate_data_section raises AttributeError when file is invalid."""
        mock_file_validator = Mock(return_value=(False, 'File does not exist'))
        mock_workflow_validator = Mock(return_value=(True, ''))
        mock_factory.file_validator.return_value = mock_file_validator
        mock_factory.workflow_id_validator.return_value = mock_workflow_validator

        mock_section = Mock()
        mock_section.variable_list_file = '/invalid/file.txt'
        mock_section.start_date = None
        mock_section.end_date = None
        mock_section.model_workflow_id = 'u-gs135'

        with pytest.raises(AttributeError, match='File does not exist'):
            validate_data_section(mock_section)

    @patch('cdds.common.request.request_validations.SectionValidatorFactory')
    def test_validate_data_section_validates_dates_when_both_provided(self, mock_factory):
        """Test that validate_data_section validates start/end dates when both are provided."""
        mock_file_validator = Mock(return_value=(True, ''))
        mock_workflow_validator = Mock(return_value=(True, ''))
        mock_date_validator = Mock(return_value=(True, ''))
        mock_factory.file_validator.return_value = mock_file_validator
        mock_factory.workflow_id_validator.return_value = mock_workflow_validator
        mock_factory.start_before_end_validator.return_value = mock_date_validator

        mock_section = Mock()
        mock_section.variable_list_file = '/valid/file.txt'
        mock_section.start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        mock_section.end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31)
        mock_section.model_workflow_id = 'u-gs135'

        validate_data_section(mock_section)

        mock_date_validator.assert_called_once_with(
            mock_section.start_date,
            mock_section.end_date,
            'start_date',
            'end_date'
        )

    @patch('cdds.common.request.request_validations.SectionValidatorFactory')
    def test_validate_data_section_skips_date_validation_when_only_start_provided(self, mock_factory):
        """Test that validate_data_section skips date validation when only start_date is provided."""
        mock_file_validator = Mock(return_value=(True, ''))
        mock_workflow_validator = Mock(return_value=(True, ''))
        mock_date_validator = Mock(return_value=(True, ''))
        mock_factory.file_validator.return_value = mock_file_validator
        mock_factory.workflow_id_validator.return_value = mock_workflow_validator
        mock_factory.start_before_end_validator.return_value = mock_date_validator

        mock_section = Mock()
        mock_section.variable_list_file = '/valid/file.txt'
        mock_section.start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        mock_section.end_date = None
        mock_section.model_workflow_id = 'u-gs135'

        validate_data_section(mock_section)

        mock_date_validator.assert_not_called()

    @patch('cdds.common.request.request_validations.SectionValidatorFactory')
    def test_validate_data_section_skips_date_validation_when_only_end_provided(self, mock_factory):
        """Test that validate_data_section skips date validation when only end_date is provided."""
        mock_file_validator = Mock(return_value=(True, ''))
        mock_workflow_validator = Mock(return_value=(True, ''))
        mock_date_validator = Mock(return_value=(True, ''))
        mock_factory.file_validator.return_value = mock_file_validator
        mock_factory.workflow_id_validator.return_value = mock_workflow_validator
        mock_factory.start_before_end_validator.return_value = mock_date_validator

        mock_section = Mock()
        mock_section.variable_list_file = '/valid/file.txt'
        mock_section.start_date = None
        mock_section.end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31)
        mock_section.model_workflow_id = 'u-gs135'

        validate_data_section(mock_section)

        mock_date_validator.assert_not_called()

    @patch('cdds.common.request.request_validations.SectionValidatorFactory')
    def test_validate_data_section_raises_on_invalid_date_order(self, mock_factory):
        """Test that validate_data_section raises AttributeError when end_date is before start_date."""
        mock_file_validator = Mock(return_value=(True, ''))
        mock_workflow_validator = Mock(return_value=(True, ''))
        mock_date_validator = Mock(return_value=(False, 'start_date must be before end_date'))
        mock_factory.file_validator.return_value = mock_file_validator
        mock_factory.workflow_id_validator.return_value = mock_workflow_validator
        mock_factory.start_before_end_validator.return_value = mock_date_validator

        mock_section = Mock()
        mock_section.variable_list_file = '/valid/file.txt'
        mock_section.start_date = TimePoint(year=2020, month_of_year=12, day_of_month=31)
        mock_section.end_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        mock_section.model_workflow_id = 'u-gs135'

        with pytest.raises(AttributeError, match='start_date must be before end_date'):
            validate_data_section(mock_section)

    @patch('cdds.common.request.request_validations.SectionValidatorFactory')
    def test_validate_data_section_raises_on_invalid_workflow_id(self, mock_factory):
        """Test that validate_data_section raises AttributeError when workflow_id is invalid."""
        mock_file_validator = Mock(return_value=(True, ''))
        mock_workflow_validator = Mock(return_value=(False, 'Invalid workflow ID format'))
        mock_factory.file_validator.return_value = mock_file_validator
        mock_factory.workflow_id_validator.return_value = mock_workflow_validator

        mock_section = Mock()
        mock_section.variable_list_file = '/valid/file.txt'
        mock_section.start_date = None
        mock_section.end_date = None
        mock_section.model_workflow_id = 'invalid'

        with pytest.raises(AttributeError, match='Invalid workflow ID format'):
            validate_data_section(mock_section)

    @patch('cdds.common.request.request_validations.SectionValidatorFactory')
    def test_validate_data_section_accumulates_multiple_errors(self, mock_factory):
        """Test that validate_data_section accumulates multiple validation errors."""
        mock_file_validator = Mock(return_value=(False, 'File error'))
        mock_workflow_validator = Mock(return_value=(False, 'Workflow error'))
        mock_date_validator = Mock(return_value=(False, 'Date error'))
        mock_factory.file_validator.return_value = mock_file_validator
        mock_factory.workflow_id_validator.return_value = mock_workflow_validator
        mock_factory.start_before_end_validator.return_value = mock_date_validator

        mock_section = Mock()
        mock_section.variable_list_file = '/invalid/file.txt'
        mock_section.start_date = TimePoint(year=2020, month_of_year=12, day_of_month=31)
        mock_section.end_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        mock_section.model_workflow_id = 'invalid'

        with pytest.raises(AttributeError) as exc_info:
            validate_data_section(mock_section)

        error_message = str(exc_info.value)
        assert 'File error' in error_message
        assert 'Workflow error' in error_message
        assert 'Date error' in error_message


class TestValidateInventorySection:
    """Test suite for validate_inventory_section function."""

    @patch('cdds.common.request.request_validations.SectionValidatorFactory')
    def test_validate_inventory_section_skips_validation_when_check_disabled(self, mock_factory):
        """Test that validate_inventory_section skips validation when inventory_check is False."""
        mock_file_validator = Mock(return_value=(True, ''))
        mock_factory.file_validator.return_value = mock_file_validator

        mock_section = Mock()
        mock_section.inventory_check = False
        mock_section.inventory_database_location = '/some/path'

        # Should not raise an exception
        validate_inventory_section(mock_section)

        # Validator should not be called
        mock_file_validator.assert_not_called()

    @patch('cdds.common.request.request_validations.SectionValidatorFactory')
    def test_validate_inventory_section_succeeds_with_valid_file(self, mock_factory):
        """Test that validate_inventory_section succeeds when database location is valid."""
        mock_file_validator = Mock(return_value=(True, ''))
        mock_factory.file_validator.return_value = mock_file_validator

        mock_section = Mock()
        mock_section.inventory_check = True
        mock_section.inventory_database_location = '/valid/database.db'

        # Should not raise an exception
        validate_inventory_section(mock_section)

        mock_file_validator.assert_called_once_with('/valid/database.db', 'inventory_database_location')

    @patch('cdds.common.request.request_validations.SectionValidatorFactory')
    def test_validate_inventory_section_raises_on_invalid_file(self, mock_factory):
        """Test that validate_inventory_section raises AttributeError when file is invalid."""
        mock_file_validator = Mock(return_value=(False, 'Database file does not exist'))
        mock_factory.file_validator.return_value = mock_file_validator

        mock_section = Mock()
        mock_section.inventory_check = True
        mock_section.inventory_database_location = '/invalid/database.db'

        with pytest.raises(AttributeError, match='Database file does not exist'):
            validate_inventory_section(mock_section)


class TestValidateMetadataSection:
    """Test suite for validate_metadata_section function."""

    @patch('cdds.common.request.request_validations.MetadataSectionValidator')
    def test_validate_metadata_section_succeeds_with_valid_section(self, mock_validator_class):
        """Test that validate_metadata_section succeeds when validation passes."""
        mock_validator = Mock()
        mock_validator.validate.return_value = (True, [])
        mock_validator_class.return_value = mock_validator

        mock_section = Mock()

        # Should not raise an exception
        validate_metadata_section(mock_section)

        mock_validator_class.assert_called_once_with(section=mock_section)
        mock_validator.validate.assert_called_once()

    @patch('cdds.common.request.request_validations.MetadataSectionValidator')
    def test_validate_metadata_section_raises_on_invalid_section(self, mock_validator_class):
        """Test that validate_metadata_section raises AttributeError when validation fails."""
        mock_validator = Mock()
        mock_validator.validate.return_value = (False, ['Invalid branch method', 'Invalid calendar'])
        mock_validator_class.return_value = mock_validator

        mock_section = Mock()

        with pytest.raises(AttributeError, match='Invalid branch method'):
            validate_metadata_section(mock_section)

    @patch('cdds.common.request.request_validations.MetadataSectionValidator')
    def test_validate_metadata_section_joins_multiple_messages(self, mock_validator_class):
        """Test that validate_metadata_section joins multiple error messages."""
        mock_validator = Mock()
        messages = ['Error 1', 'Error 2']
        mock_validator.validate.return_value = (False, messages)
        mock_validator_class.return_value = mock_validator

        mock_section = Mock()

        with pytest.raises(AttributeError) as exc_info:
            validate_metadata_section(mock_section)

        error_message = str(exc_info.value)
        for msg in messages:
            assert msg in error_message


class TestValidateMiscSection:
    """Test suite for validate_misc_section function."""

    @patch('cdds.common.request.request_validations.MiscSectionValidator')
    def test_validate_misc_section_succeeds_with_valid_section(self, mock_validator_class):
        """Test that validate_misc_section succeeds when validation passes."""
        mock_validator = Mock()
        mock_validator.validate.return_value = (True, [])
        mock_validator_class.return_value = mock_validator

        mock_section = Mock()

        # Should not raise an exception
        validate_misc_section(mock_section)

        mock_validator_class.assert_called_once_with(section=mock_section)
        mock_validator.validate.assert_called_once()

    @patch('cdds.common.request.request_validations.MiscSectionValidator')
    def test_validate_misc_section_raises_on_invalid_section(self, mock_validator_class):
        """Test that validate_misc_section raises AttributeError when validation fails."""
        mock_validator = Mock()
        mock_validator.validate.return_value = (False, ['Validation error'])
        mock_validator_class.return_value = mock_validator

        mock_section = Mock()

        with pytest.raises(AttributeError, match='Validation error'):
            validate_misc_section(mock_section)

    @patch('cdds.common.request.request_validations.MiscSectionValidator')
    def test_validate_misc_section_joins_multiple_messages(self, mock_validator_class):
        """Test that validate_misc_section joins multiple error messages."""
        mock_validator = Mock()
        messages = ['First validation error', 'Second validation error']
        mock_validator.validate.return_value = (False, messages)
        mock_validator_class.return_value = mock_validator

        mock_section = Mock()

        with pytest.raises(AttributeError) as exc_info:
            validate_misc_section(mock_section)

        error_message = str(exc_info.value)
        for msg in messages:
            assert msg in error_message


class TestValidateRequest:
    """Test suite for validate_request function."""

    @patch('cdds.common.request.request_validations.CVConfig')
    @patch('cdds.common.request.request_validations.CVValidatorFactory')
    @patch('cdds.common.request.request_validations.PluginStore')
    def test_validate_request_uses_mip_table_dir_from_common_section(self, mock_plugin_store, mock_cv_factory, mock_cv_config_class):
        """Test that validate_request uses mip_table_dir from common section when available."""
        # Setup mocks
        mock_cv_config = Mock()
        mock_cv_config_class.return_value = mock_cv_config

        mock_path_validator = Mock()
        mock_institution_validator = Mock()
        mock_model_validator = Mock()
        mock_experiment_validator = Mock()
        mock_model_types_validator = Mock()

        mock_cv_factory.path_validator.return_value = mock_path_validator
        mock_cv_factory.institution_validator.return_value = mock_institution_validator
        mock_cv_factory.model_validator.return_value = mock_model_validator
        mock_cv_factory.experiment_validator.return_value = mock_experiment_validator
        mock_cv_factory.model_types_validator.return_value = mock_model_types_validator

        # Create mock request
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.metadata.branch_method = 'no parent'
        mock_request.common.mip_table_dir = '/custom/mip/tables'

        validate_request(mock_request)

        expected_cv_path = '/custom/mip/tables/CMIP6_CV.json'
        mock_path_validator.assert_called_once_with(expected_cv_path)
        mock_cv_config_class.assert_called_once_with(expected_cv_path)

    @patch('cdds.common.request.request_validations.CVConfig')
    @patch('cdds.common.request.request_validations.CVValidatorFactory')
    @patch('cdds.common.request.request_validations.PluginStore')
    def test_validate_request_uses_plugin_mip_table_dir_when_not_in_common(self, mock_plugin_store, mock_cv_factory, mock_cv_config_class):
        """Test that validate_request uses plugin mip_table_dir when not in common section."""
        # Setup mocks
        mock_cv_config = Mock()
        mock_cv_config_class.return_value = mock_cv_config

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/plugin/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_path_validator = Mock()
        mock_institution_validator = Mock()
        mock_model_validator = Mock()
        mock_experiment_validator = Mock()
        mock_model_types_validator = Mock()

        mock_cv_factory.path_validator.return_value = mock_path_validator
        mock_cv_factory.institution_validator.return_value = mock_institution_validator
        mock_cv_factory.model_validator.return_value = mock_model_validator
        mock_cv_factory.experiment_validator.return_value = mock_experiment_validator
        mock_cv_factory.model_types_validator.return_value = mock_model_types_validator

        # Create mock request
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.metadata.branch_method = 'no parent'
        mock_request.common.mip_table_dir = None

        validate_request(mock_request)

        expected_cv_path = '/plugin/mip/tables/CMIP6_CV.json'
        mock_path_validator.assert_called_once_with(expected_cv_path)
        mock_cv_config_class.assert_called_once_with(expected_cv_path)

    @patch('cdds.common.request.request_validations.CVConfig')
    @patch('cdds.common.request.request_validations.CVValidatorFactory')
    @patch('cdds.common.request.request_validations.PluginStore')
    def test_validate_request_calls_all_validators_for_no_parent(self, mock_plugin_store, mock_cv_factory, mock_cv_config_class):
        """Test that validate_request calls all appropriate validators for 'no parent' branch method."""
        # Setup mocks
        mock_cv_config = Mock()
        mock_cv_config_class.return_value = mock_cv_config

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/plugin/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_path_validator = Mock()
        mock_institution_validator = Mock()
        mock_model_validator = Mock()
        mock_experiment_validator = Mock()
        mock_model_types_validator = Mock()
        mock_parent_validator = Mock()

        mock_cv_factory.path_validator.return_value = mock_path_validator
        mock_cv_factory.institution_validator.return_value = mock_institution_validator
        mock_cv_factory.model_validator.return_value = mock_model_validator
        mock_cv_factory.experiment_validator.return_value = mock_experiment_validator
        mock_cv_factory.model_types_validator.return_value = mock_model_types_validator
        mock_cv_factory.parent_validator.return_value = mock_parent_validator

        # Create mock request
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.metadata.branch_method = 'no parent'
        mock_request.common.mip_table_dir = '/custom/mip/tables'

        validate_request(mock_request)

        # Verify standard validators were called
        mock_institution_validator.assert_called_once_with(mock_cv_config, mock_request)
        mock_model_validator.assert_called_once_with(mock_cv_config, mock_request)
        mock_experiment_validator.assert_called_once_with(mock_cv_config, mock_request)
        mock_model_types_validator.assert_called_once_with(mock_cv_config, mock_request)

        # Parent validator should NOT be called for 'no parent' branch method
        mock_parent_validator.assert_not_called()

    @patch('cdds.common.request.request_validations.CVConfig')
    @patch('cdds.common.request.request_validations.CVValidatorFactory')
    @patch('cdds.common.request.request_validations.PluginStore')
    def test_validate_request_calls_parent_validator_for_standard_branch_method(self, mock_plugin_store, mock_cv_factory, mock_cv_config_class):
        """Test that validate_request calls parent validator for 'standard' branch method."""
        # Setup mocks
        mock_cv_config = Mock()
        mock_cv_config_class.return_value = mock_cv_config

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/plugin/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_path_validator = Mock()
        mock_institution_validator = Mock()
        mock_model_validator = Mock()
        mock_experiment_validator = Mock()
        mock_model_types_validator = Mock()
        mock_parent_validator = Mock()

        mock_cv_factory.path_validator.return_value = mock_path_validator
        mock_cv_factory.institution_validator.return_value = mock_institution_validator
        mock_cv_factory.model_validator.return_value = mock_model_validator
        mock_cv_factory.experiment_validator.return_value = mock_experiment_validator
        mock_cv_factory.model_types_validator.return_value = mock_model_types_validator
        mock_cv_factory.parent_validator.return_value = mock_parent_validator

        # Create mock request
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.metadata.branch_method = 'standard'
        mock_request.common.mip_table_dir = '/custom/mip/tables'

        validate_request(mock_request)

        # Verify all validators including parent were called
        mock_institution_validator.assert_called_once_with(mock_cv_config, mock_request)
        mock_model_validator.assert_called_once_with(mock_cv_config, mock_request)
        mock_experiment_validator.assert_called_once_with(mock_cv_config, mock_request)
        mock_model_types_validator.assert_called_once_with(mock_cv_config, mock_request)
        mock_parent_validator.assert_called_once_with(mock_cv_config, mock_request)

    @patch('cdds.common.request.request_validations.CVConfig')
    @patch('cdds.common.request.request_validations.CVValidatorFactory')
    @patch('cdds.common.request.request_validations.PluginStore')
    def test_validate_request_formats_cv_path_with_mip_era(self, mock_plugin_store, mock_cv_factory, mock_cv_config_class):
        """Test that validate_request correctly formats CV path with different mip_era values."""
        # Setup mocks
        mock_cv_config = Mock()
        mock_cv_config_class.return_value = mock_cv_config

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/plugin/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_path_validator = Mock()
        mock_institution_validator = Mock()
        mock_model_validator = Mock()
        mock_experiment_validator = Mock()
        mock_model_types_validator = Mock()

        mock_cv_factory.path_validator.return_value = mock_path_validator
        mock_cv_factory.institution_validator.return_value = mock_institution_validator
        mock_cv_factory.model_validator.return_value = mock_model_validator
        mock_cv_factory.experiment_validator.return_value = mock_experiment_validator
        mock_cv_factory.model_types_validator.return_value = mock_model_types_validator

        # Create mock request with different mip_era
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP5'
        mock_request.metadata.branch_method = 'no parent'
        mock_request.common.mip_table_dir = '/custom/mip/tables'

        validate_request(mock_request)

        expected_cv_path = '/custom/mip/tables/CMIP5_CV.json'
        mock_path_validator.assert_called_once_with(expected_cv_path)
        mock_cv_config_class.assert_called_once_with(expected_cv_path)
