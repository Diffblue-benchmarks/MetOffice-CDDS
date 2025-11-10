# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive test suite for cdds.common.request validation modules
Tests request_validations.py and related validation functionality
"""
import os
import tempfile
import pytest
from configparser import ConfigParser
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
from cdds.common.request.validations.pre_validations import (
    do_pre_validations,
    validate_time_point,
    validate_bool,
    validate_number,
    validate_float
)
from cdds.common.request.common_section import CommonSection
from cdds.common.request.data_section import DataSection
from cdds.common.request.inventory_section import InventorySection
from cdds.common.request.metadata_section import MetadataSection
from cdds.common.request.misc_section import MiscSection


class TestPreValidations:
    """Tests for pre_validations module functions"""

    def test_validate_time_point_valid(self):
        """Test validate_time_point with valid time point string"""
        # Should not raise any exception
        validate_time_point('2020-01-01T00:00:00', 'start_date', 'data')
        validate_time_point('2020-12-31T23:59:59', 'end_date', 'data')

    def test_validate_time_point_invalid_format(self):
        """Test validate_time_point with invalid format raises ValueError"""
        with pytest.raises(ValueError) as exc_info:
            validate_time_point('2020-01-01', 'start_date', 'data')

        assert 'must be a date with the format' in str(exc_info.value)
        assert 'yyyy-mm-ddTHH:MM:SSZ' in str(exc_info.value)

    def test_validate_time_point_invalid_string(self):
        """Test validate_time_point with invalid string raises ValueError"""
        with pytest.raises(ValueError) as exc_info:
            validate_time_point('not-a-date', 'start_date', 'data')

        assert 'start_date' in str(exc_info.value)
        assert 'data' in str(exc_info.value)

    def test_validate_bool_valid_true(self):
        """Test validate_bool with valid true values"""
        # Should not raise exceptions
        validate_bool('true', 'flag', 'common')
        validate_bool('True', 'flag', 'common')
        validate_bool('TRUE', 'flag', 'common')

    def test_validate_bool_valid_false(self):
        """Test validate_bool with valid false values"""
        # Should not raise exceptions
        validate_bool('false', 'flag', 'common')
        validate_bool('False', 'flag', 'common')
        validate_bool('FALSE', 'flag', 'common')

    def test_validate_bool_invalid(self):
        """Test validate_bool with invalid values raises ValueError"""
        with pytest.raises(ValueError) as exc_info:
            validate_bool('yes', 'flag', 'common')

        assert 'must be False or True' in str(exc_info.value)

        with pytest.raises(ValueError):
            validate_bool('1', 'flag', 'common')

        with pytest.raises(ValueError):
            validate_bool('0', 'flag', 'common')

    def test_validate_number_valid(self):
        """Test validate_number with valid numeric strings"""
        # Should not raise exceptions
        validate_number('123', 'count', 'misc')
        validate_number('0', 'count', 'misc')
        validate_number('999999', 'count', 'misc')

    def test_validate_number_invalid(self):
        """Test validate_number with invalid values raises ValueError"""
        with pytest.raises(ValueError) as exc_info:
            validate_number('123.45', 'count', 'misc')

        assert 'must be a number' in str(exc_info.value)

        with pytest.raises(ValueError):
            validate_number('abc', 'count', 'misc')

        with pytest.raises(ValueError):
            validate_number('12a3', 'count', 'misc')

    def test_validate_float_valid(self):
        """Test validate_float with valid float strings"""
        # Should not raise exceptions
        validate_float('123.45', 'value', 'conversion')
        validate_float('123', 'value', 'conversion')
        validate_float('0.5', 'value', 'conversion')
        validate_float('-10.5', 'value', 'conversion')

    def test_validate_float_invalid(self):
        """Test validate_float with invalid values raises ValueError"""
        with pytest.raises(ValueError) as exc_info:
            validate_float('abc', 'value', 'conversion')

        assert 'must be a number' in str(exc_info.value)

        with pytest.raises(ValueError):
            validate_float('12.34.56', 'value', 'conversion')

    def test_validate_float_empty_string(self):
        """Test validate_float with empty string raises ValueError"""
        with pytest.raises(ValueError) as exc_info:
            validate_float('', 'value', 'conversion')

        assert 'must be a number' in str(exc_info.value)

    def test_do_pre_validations_valid_config(self):
        """Test do_pre_validations with valid configuration"""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'model_workflow_id', 'u-ab123')
        config.set('data', 'start_date', '2020-01-01T00:00:00')
        config.set('data', 'max_file_size', '20000000000.0')

        # Should not raise any exception
        do_pre_validations(config, DataSection)

    def test_do_pre_validations_unrecognized_entry(self):
        """Test do_pre_validations with unrecognized entry raises ValueError"""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'unknown_field', 'value')

        with pytest.raises(ValueError) as exc_info:
            do_pre_validations(config, DataSection)

        assert 'unrecognised entry' in str(exc_info.value)
        assert 'unknown_field' in str(exc_info.value)

    def test_do_pre_validations_invalid_type(self):
        """Test do_pre_validations with invalid type raises ValueError"""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'max_file_size', 'not_a_number')

        with pytest.raises(ValueError) as exc_info:
            do_pre_validations(config, DataSection)

        assert 'must be a number' in str(exc_info.value)

    def test_do_pre_validations_invalid_bool(self):
        """Test do_pre_validations with invalid bool raises ValueError"""
        config = ConfigParser()
        config.add_section('misc')
        config.set('misc', 'use_proc_dir', 'yes')

        with pytest.raises(ValueError) as exc_info:
            do_pre_validations(config, MiscSection)

        assert 'must be False or True' in str(exc_info.value)

    def test_do_pre_validations_invalid_date(self):
        """Test do_pre_validations with invalid date raises ValueError"""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'start_date', '2020-01-01')  # Missing time component

        with pytest.raises(ValueError) as exc_info:
            do_pre_validations(config, DataSection)

        assert 'must be a date with the format' in str(exc_info.value)

    def test_do_pre_validations_empty_values_skipped(self):
        """Test do_pre_validations skips empty values"""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'model_workflow_id', 'u-ab123')
        config.set('data', 'start_date', '')  # Empty value

        # Should not raise exception for empty date
        do_pre_validations(config, DataSection)


class TestValidateCommonSection:
    """Tests for validate_common_section function"""

    @patch('cdds.common.request.request_validations.CommonSectionValidator')
    def test_validate_common_section_valid(self, mock_validator_class):
        """Test validate_common_section with valid section"""
        mock_validator = MagicMock()
        mock_validator.validate.return_value = (True, [])
        mock_validator_class.return_value = mock_validator

        with patch('cdds.common.request.common_section.validate_common_section'):
            section = CommonSection(mode='strict')

        # Should not raise exception
        validate_common_section(section)
        mock_validator.validate.assert_called_once()

    @patch('cdds.common.request.request_validations.CommonSectionValidator')
    def test_validate_common_section_invalid(self, mock_validator_class):
        """Test validate_common_section with invalid section raises AttributeError"""
        mock_validator = MagicMock()
        mock_validator.validate.return_value = (False, ['Error 1', 'Error 2'])
        mock_validator_class.return_value = mock_validator

        with patch('cdds.common.request.common_section.validate_common_section'):
            section = CommonSection(mode='invalid')

        with pytest.raises(AttributeError) as exc_info:
            validate_common_section(section)

        assert 'Error 1' in str(exc_info.value)
        assert 'Error 2' in str(exc_info.value)


class TestValidateDataSection:
    """Tests for validate_data_section function"""

    def test_validate_data_section_with_valid_file(self):
        """Test validate_data_section with valid variable_list_file"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write('var1\nvar2\n')
            file_path = f.name

        try:
            with patch('cdds.common.request.data_section.validate_data_section'):
                section = DataSection(
                    model_workflow_id='u-ab123',
                    variable_list_file=file_path
                )

            # Call the actual validation (not the patched __post_init__ one)
            # Since we're testing the validation function directly, we need to import it
            validate_data_section(section)
            # Should not raise exception
        finally:
            os.unlink(file_path)

    def test_validate_data_section_with_missing_file(self):
        """Test validate_data_section with missing variable_list_file raises AttributeError"""
        with patch('cdds.common.request.data_section.validate_data_section'):
            section = DataSection(
                model_workflow_id='u-ab123',
                variable_list_file='/nonexistent/file.txt'
            )

        with pytest.raises(AttributeError) as exc_info:
            validate_data_section(section)

        assert 'variable_list_file' in str(exc_info.value)

    def test_validate_data_section_with_dates(self):
        """Test validate_data_section validates start_date before end_date"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write('var1\n')
            file_path = f.name

        try:
            with patch('cdds.common.request.data_section.validate_data_section'):
                # Valid: start before end
                section = DataSection(
                    model_workflow_id='u-ab123',
                    variable_list_file=file_path,
                    start_date=TimePoint(year=2020, month_of_year=1, day_of_month=1),
                    end_date=TimePoint(year=2020, month_of_year=12, day_of_month=31)
                )

            validate_data_section(section)
            # Should not raise exception
        finally:
            os.unlink(file_path)

    def test_validate_data_section_end_before_start(self):
        """Test validate_data_section with end_date before start_date raises AttributeError"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write('var1\n')
            file_path = f.name

        try:
            with patch('cdds.common.request.data_section.validate_data_section'):
                section = DataSection(
                    model_workflow_id='u-ab123',
                    variable_list_file=file_path,
                    start_date=TimePoint(year=2020, month_of_year=12, day_of_month=31),
                    end_date=TimePoint(year=2020, month_of_year=1, day_of_month=1)
                )

            with pytest.raises(AttributeError) as exc_info:
                validate_data_section(section)

            error_msg = str(exc_info.value)
            assert 'start_date' in error_msg or 'end_date' in error_msg
        finally:
            os.unlink(file_path)

    def test_validate_data_section_invalid_workflow_id(self):
        """Test validate_data_section with invalid workflow ID"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            f.write('var1\n')
            file_path = f.name

        try:
            with patch('cdds.common.request.data_section.validate_data_section'):
                # Invalid workflow ID format (not matching expected pattern)
                section = DataSection(
                    model_workflow_id='invalid_id',
                    variable_list_file=file_path
                )

            with pytest.raises(AttributeError) as exc_info:
                validate_data_section(section)

            assert 'model_workflow_id' in str(exc_info.value)
        finally:
            os.unlink(file_path)


class TestValidateInventorySection:
    """Tests for validate_inventory_section function"""

    def test_validate_inventory_section_check_disabled(self):
        """Test validate_inventory_section with inventory_check=False"""
        with patch('cdds.common.request.inventory_section.validate_inventory_section'):
            section = InventorySection(inventory_check=False)

        # Should not raise exception even without database location
        validate_inventory_section(section)

    def test_validate_inventory_section_check_enabled_with_valid_file(self):
        """Test validate_inventory_section with inventory_check=True and valid file"""
        with tempfile.NamedTemporaryFile(delete=False) as f:
            db_path = f.name

        try:
            with patch('cdds.common.request.inventory_section.validate_inventory_section'):
                section = InventorySection(
                    inventory_check=True,
                    inventory_database_location=db_path
                )

            validate_inventory_section(section)
            # Should not raise exception
        finally:
            os.unlink(db_path)

    def test_validate_inventory_section_check_enabled_missing_file(self):
        """Test validate_inventory_section with inventory_check=True and missing file"""
        with patch('cdds.common.request.inventory_section.validate_inventory_section'):
            section = InventorySection(
                inventory_check=True,
                inventory_database_location='/nonexistent/inventory.db'
            )

        with pytest.raises(AttributeError) as exc_info:
            validate_inventory_section(section)

        assert 'inventory_database_location' in str(exc_info.value)


class TestValidateMetadataSection:
    """Tests for validate_metadata_section function"""

    @patch('cdds.common.request.request_validations.MetadataSectionValidator')
    def test_validate_metadata_section_valid(self, mock_validator_class):
        """Test validate_metadata_section with valid section"""
        mock_validator = MagicMock()
        mock_validator.validate.return_value = (True, [])
        mock_validator_class.return_value = mock_validator

        with patch('cdds.common.request.metadata_section.validate_metadata_section'):
            section = MetadataSection(
                model_id='TestModel',
                mip_era='CMIP6',
                calendar='gregorian',
                branch_method='no parent'
            )

        validate_metadata_section(section)
        mock_validator.validate.assert_called_once()

    @patch('cdds.common.request.request_validations.MetadataSectionValidator')
    def test_validate_metadata_section_invalid(self, mock_validator_class):
        """Test validate_metadata_section with invalid section raises AttributeError"""
        mock_validator = MagicMock()
        mock_validator.validate.return_value = (False, ['Invalid calendar', 'Missing field'])
        mock_validator_class.return_value = mock_validator

        with patch('cdds.common.request.metadata_section.validate_metadata_section'):
            section = MetadataSection(
                model_id='TestModel',
                mip_era='CMIP6',
                calendar='invalid_calendar',
                branch_method='invalid_method'
            )

        with pytest.raises(AttributeError) as exc_info:
            validate_metadata_section(section)

        error_msg = str(exc_info.value)
        assert 'Invalid calendar' in error_msg
        assert 'Missing field' in error_msg


class TestValidateMiscSection:
    """Tests for validate_misc_section function"""

    @patch('cdds.common.request.request_validations.MiscSectionValidator')
    def test_validate_misc_section_valid(self, mock_validator_class):
        """Test validate_misc_section with valid section"""
        mock_validator = MagicMock()
        mock_validator.validate.return_value = (True, [])
        mock_validator_class.return_value = mock_validator

        with patch('cdds.common.request.misc_section.validate_misc_section'):
            section = MiscSection(atmos_timestep=1200)

        validate_misc_section(section)
        mock_validator.validate.assert_called_once()

    @patch('cdds.common.request.request_validations.MiscSectionValidator')
    def test_validate_misc_section_invalid(self, mock_validator_class):
        """Test validate_misc_section with invalid section raises AttributeError"""
        mock_validator = MagicMock()
        mock_validator.validate.return_value = (False, ['Invalid timestep'])
        mock_validator_class.return_value = mock_validator

        with patch('cdds.common.request.misc_section.validate_misc_section'):
            section = MiscSection(atmos_timestep=-100)

        with pytest.raises(AttributeError) as exc_info:
            validate_misc_section(section)

        assert 'Invalid timestep' in str(exc_info.value)


class TestValidateRequest:
    """Tests for validate_request function"""

    @pytest.mark.skip(reason="Requires CV files and full plugin infrastructure")
    def test_validate_request_full_integration(self):
        """Full integration test for validate_request

        Skipped: This test requires:
        - Valid CV (Controlled Vocabulary) JSON files
        - Complete plugin infrastructure
        - Valid request object with all required fields
        """
        pass

    @patch('cdds.common.request.request_validations.CVConfig')
    @patch('cdds.common.request.request_validations.CVValidatorFactory')
    @patch('cdds.common.request.request_validations.PluginStore')
    def test_validate_request_calls_cv_validators(self, mock_plugin_store,
                                                   mock_cv_factory, mock_cv_config):
        """Test that validate_request calls appropriate CV validators"""
        # Setup mocks
        mock_plugin = MagicMock()
        mock_plugin.mip_table_dir.return_value = '/fake/tables'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        # Mock validators
        mock_path_validator = MagicMock()
        mock_institution_validator = MagicMock()
        mock_model_validator = MagicMock()
        mock_experiment_validator = MagicMock()
        mock_model_types_validator = MagicMock()

        mock_cv_factory.path_validator.return_value = mock_path_validator
        mock_cv_factory.institution_validator.return_value = mock_institution_validator
        mock_cv_factory.model_validator.return_value = mock_model_validator
        mock_cv_factory.experiment_validator.return_value = mock_experiment_validator
        mock_cv_factory.model_types_validator.return_value = mock_model_types_validator

        # Create mock request
        mock_request = MagicMock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.metadata.branch_method = 'no parent'
        mock_request.common.mip_table_dir = None

        # Call validation
        validate_request(mock_request)

        # Verify CV validators were called
        mock_institution_validator.assert_called_once()
        mock_model_validator.assert_called_once()
        mock_experiment_validator.assert_called_once()
        mock_model_types_validator.assert_called_once()

    @patch('cdds.common.request.request_validations.CVConfig')
    @patch('cdds.common.request.request_validations.CVValidatorFactory')
    @patch('cdds.common.request.request_validations.PluginStore')
    def test_validate_request_with_parent(self, mock_plugin_store,
                                          mock_cv_factory, mock_cv_config):
        """Test validate_request includes parent validator when branch_method != 'no parent'"""
        # Setup mocks
        mock_plugin = MagicMock()
        mock_plugin.mip_table_dir.return_value = '/fake/tables'
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        # Mock validators
        mock_path_validator = MagicMock()
        mock_institution_validator = MagicMock()
        mock_model_validator = MagicMock()
        mock_experiment_validator = MagicMock()
        mock_model_types_validator = MagicMock()
        mock_parent_validator = MagicMock()

        mock_cv_factory.path_validator.return_value = mock_path_validator
        mock_cv_factory.institution_validator.return_value = mock_institution_validator
        mock_cv_factory.model_validator.return_value = mock_model_validator
        mock_cv_factory.experiment_validator.return_value = mock_experiment_validator
        mock_cv_factory.model_types_validator.return_value = mock_model_types_validator
        mock_cv_factory.parent_validator.return_value = mock_parent_validator

        # Create mock request with parent
        mock_request = MagicMock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.metadata.branch_method = 'standard'
        mock_request.common.mip_table_dir = None

        # Call validation
        validate_request(mock_request)

        # Verify parent validator was also called
        mock_parent_validator.assert_called_once()

    @patch('cdds.common.request.request_validations.CVConfig')
    @patch('cdds.common.request.request_validations.CVValidatorFactory')
    def test_validate_request_uses_custom_mip_table_dir(self, mock_cv_factory, mock_cv_config):
        """Test validate_request uses mip_table_dir from request if specified"""
        # Mock validators
        mock_path_validator = MagicMock()
        mock_cv_factory.path_validator.return_value = mock_path_validator
        mock_cv_factory.institution_validator.return_value = MagicMock()
        mock_cv_factory.model_validator.return_value = MagicMock()
        mock_cv_factory.experiment_validator.return_value = MagicMock()
        mock_cv_factory.model_types_validator.return_value = MagicMock()

        # Create mock request with custom mip_table_dir
        mock_request = MagicMock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.metadata.branch_method = 'no parent'
        mock_request.common.mip_table_dir = '/custom/mip/tables'

        # Call validation
        validate_request(mock_request)

        # Verify path validator was called with custom path
        expected_cv_path = '/custom/mip/tables/CMIP6_CV.json'
        mock_path_validator.assert_called_once_with(expected_cv_path)


class TestValidationIntegration:
    """Integration tests for validation workflow"""

    def test_section_validation_in_post_init(self):
        """Test that section validation is called during __post_init__"""
        # Creating an invalid section should raise error during initialization
        with pytest.raises(AttributeError):
            CommonSection(mode='invalid_mode')

        # Creating a section with missing required validation should fail
        with pytest.raises(AttributeError):
            DataSection(
                model_workflow_id='invalid',
                variable_list_file='/nonexistent/file.txt'
            )

    def test_validation_error_messages_are_descriptive(self):
        """Test that validation errors provide helpful messages"""
        try:
            validate_bool('invalid', 'test_field', 'test_section')
            pytest.fail("Should have raised ValueError")
        except ValueError as e:
            error_msg = str(e)
            assert 'test_field' in error_msg
            assert 'test_section' in error_msg
            assert 'True' in error_msg or 'False' in error_msg

        try:
            validate_time_point('invalid-date', 'date_field', 'test_section')
            pytest.fail("Should have raised ValueError")
        except ValueError as e:
            error_msg = str(e)
            assert 'date_field' in error_msg
            assert 'format' in error_msg.lower()
