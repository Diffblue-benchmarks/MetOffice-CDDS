# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the CordexAttributesCheckTask class in cdds.qc.plugins.cordex.checks module.
"""
import pytest
from unittest.mock import Mock
from netCDF4 import Dataset

from cdds.qc.plugins.cordex.checks import CordexAttributesCheckTask
from cdds.qc.plugins.base.common import CheckCache
from cdds.qc.plugins.cordex.validators import CordexCVValidator
from cdds.common.validation import ValidationError


class TestCordexAttributesCheckTaskInit:
    """Tests for CordexAttributesCheckTask.__init__ method."""

    def test_init_creates_instance_with_check_cache(self):
        """Test that __init__ properly initializes with a CheckCache."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        task = CordexAttributesCheckTask(mock_cache)

        assert task._cache == mock_cache
        assert task.relaxed_cmor is False
        assert isinstance(task.messages, list)
        assert len(task.messages) == 0

    def test_init_sets_relaxed_cmor_true(self):
        """Test that __init__ properly sets relaxed_cmor from request."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = True
        mock_cache.request = mock_request

        task = CordexAttributesCheckTask(mock_cache)

        assert task.relaxed_cmor is True

    def test_init_has_correct_driving_source_regex(self):
        """Test that the DRIVING_SOURCE_REGEX class attribute is defined correctly."""
        assert hasattr(CordexAttributesCheckTask, 'DRIVING_SOURCE_REGEX')
        # The regex should match patterns like "ModelName (YYYY)"
        assert CordexAttributesCheckTask.DRIVING_SOURCE_REGEX == r"^([a-zA-Z\d\-_\.\s]+) \(\d{4}\)"


class TestCordexAttributesCheckTaskExecute:
    """Tests for CordexAttributesCheckTask.execute method."""

    def test_execute_valid_driving_experiment_id(self):
        """Test execute with valid driving_experiment_id attribute."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        # Mock the CV validator
        mock_cv_validator = Mock(spec=CordexCVValidator)
        mock_validator_func = Mock()
        # The validator function should accept the attribute value and validate it
        mock_validator_func.return_value = None
        mock_cv_validator.driving_experiment_id.return_value = mock_validator_func
        mock_cache.cv_validator = mock_cv_validator

        # Mock global attributes
        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "historical"
        mock_cache.global_attributes = mock_global_attrs

        # Mock NetCDF file with driving_experiment_id attribute
        mock_nc = Mock(spec=Dataset)
        mock_nc.driving_experiment_id = "historical"

        attr_dict = {"experiment_id": "EUR-11"}

        task = CordexAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Verify validator was called with the experiment_id
        mock_cv_validator.driving_experiment_id.assert_called_once_with("historical")
        # Should pass with no errors
        assert len(task.messages) == 0

    def test_execute_invalid_driving_experiment_id(self):
        """Test execute with invalid driving_experiment_id that fails validation."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        # Mock the CV validator to raise ValidationError
        mock_cv_validator = Mock(spec=CordexCVValidator)
        mock_validator_func = Mock()
        mock_validator_func.side_effect = ValidationError("Invalid driving experiment ID")
        mock_cv_validator.driving_experiment_id.return_value = mock_validator_func
        mock_cache.cv_validator = mock_cv_validator

        # Mock global attributes
        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "invalid_value"
        mock_cache.global_attributes = mock_global_attrs

        # Mock NetCDF file
        mock_nc = Mock(spec=Dataset)
        mock_nc.driving_experiment_id = "invalid_value"

        attr_dict = {"experiment_id": "EUR-11"}

        task = CordexAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should have error message from ValidationError
        assert len(task.messages) == 1
        assert "driving_experiment_id" in task.messages[0]
        assert "Invalid driving experiment ID" in task.messages[0]

    def test_execute_missing_driving_experiment_id_on_netcdf_file(self):
        """Test execute when driving_experiment_id attribute is missing from netcdf_file.

        Note: This tests the case where getattr(netcdf_file, 'driving_experiment_id')
        raises AttributeError, which is NOT caught by the execute method and will propagate.
        """
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        # Mock the CV validator
        mock_cv_validator = Mock(spec=CordexCVValidator)
        mock_cache.cv_validator = mock_cv_validator

        # Mock NetCDF file without driving_experiment_id attribute
        mock_nc = Mock(spec=Dataset)
        # Remove the attribute so getattr raises AttributeError
        del mock_nc.driving_experiment_id

        attr_dict = {"experiment_id": "EUR-11"}

        task = CordexAttributesCheckTask(mock_cache)

        # Should raise AttributeError since it's not caught in execute
        with pytest.raises(AttributeError):
            task.execute(mock_nc, attr_dict)

    def test_execute_missing_driving_experiment_id_in_global_attrs(self):
        """Test execute when driving_experiment_id exists on netcdf_file but not in global_attributes."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        # Mock the CV validator
        mock_cv_validator = Mock(spec=CordexCVValidator)
        mock_validator_func = Mock()
        mock_cv_validator.driving_experiment_id.return_value = mock_validator_func
        mock_cache.cv_validator = mock_cv_validator

        # Mock global attributes to raise AttributeError when getncattr is called
        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = AttributeError("Attribute not found")
        mock_cache.global_attributes = mock_global_attrs

        # Mock NetCDF file WITH driving_experiment_id attribute
        mock_nc = Mock(spec=Dataset)
        mock_nc.driving_experiment_id = "historical"

        attr_dict = {"experiment_id": "EUR-11"}

        task = CordexAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should have error message about missing attribute
        assert len(task.messages) == 1
        assert "Mandatory attribute 'driving_experiment_id' missing" in task.messages[0]

    def test_execute_with_relaxed_cmor(self):
        """Test execute with relaxed CMOR mode enabled."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = True
        mock_cache.request = mock_request

        # Mock the CV validator
        mock_cv_validator = Mock(spec=CordexCVValidator)
        mock_validator_func = Mock()
        mock_cv_validator.driving_experiment_id.return_value = mock_validator_func
        mock_cache.cv_validator = mock_cv_validator

        # Mock global attributes
        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "historical"
        mock_cache.global_attributes = mock_global_attrs

        # Mock NetCDF file
        mock_nc = Mock(spec=Dataset)
        mock_nc.driving_experiment_id = "historical"

        attr_dict = {"experiment_id": "EUR-11"}

        task = CordexAttributesCheckTask(mock_cache)
        # Relaxed mode is set during initialization but the execute logic is the same
        task.execute(mock_nc, attr_dict)

        # Should still validate even in relaxed mode
        assert len(task.messages) == 0

    def test_execute_validator_returns_callable(self):
        """Test that driving_experiment_id returns a callable validator."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        # Mock the CV validator
        mock_cv_validator = Mock(spec=CordexCVValidator)
        mock_validator_func = Mock(return_value=None)
        mock_cv_validator.driving_experiment_id.return_value = mock_validator_func
        mock_cache.cv_validator = mock_cv_validator

        # Mock global attributes
        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "rcp85"
        mock_cache.global_attributes = mock_global_attrs

        # Mock NetCDF file
        mock_nc = Mock(spec=Dataset)
        mock_nc.driving_experiment_id = "rcp85"

        attr_dict = {"experiment_id": "EUR-11"}

        task = CordexAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Verify the validator function was called with the attribute value
        mock_validator_func.assert_called_once_with("rcp85")
        assert len(task.messages) == 0

    def test_execute_with_different_experiment_ids(self):
        """Test execute with various valid experiment IDs."""
        for experiment_id in ["historical", "rcp26", "rcp45", "rcp85", "evaluation"]:
            mock_cache = Mock(spec=CheckCache)
            mock_request = Mock()
            mock_request.common.is_relaxed_cmor.return_value = False
            mock_cache.request = mock_request

            # Mock the CV validator
            mock_cv_validator = Mock(spec=CordexCVValidator)
            mock_validator_func = Mock()
            mock_cv_validator.driving_experiment_id.return_value = mock_validator_func
            mock_cache.cv_validator = mock_cv_validator

            # Mock global attributes
            mock_global_attrs = Mock()
            mock_global_attrs.getncattr.return_value = experiment_id
            mock_cache.global_attributes = mock_global_attrs

            # Mock NetCDF file
            mock_nc = Mock(spec=Dataset)
            setattr(mock_nc, 'driving_experiment_id', experiment_id)

            attr_dict = {"experiment_id": "EUR-11"}

            task = CordexAttributesCheckTask(mock_cache)
            task.execute(mock_nc, attr_dict)

            # Verify validator was called with the correct experiment_id
            mock_cv_validator.driving_experiment_id.assert_called_with(experiment_id)
            assert len(task.messages) == 0

    def test_execute_validation_error_with_custom_message(self):
        """Test execute when ValidationError has a specific custom message."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        # Mock the CV validator to raise ValidationError with custom message
        mock_cv_validator = Mock(spec=CordexCVValidator)
        mock_validator_func = Mock()
        custom_error_msg = "Value 'xyz' not found in controlled vocabulary for driving_experiment_id"
        mock_validator_func.side_effect = ValidationError(custom_error_msg)
        mock_cv_validator.driving_experiment_id.return_value = mock_validator_func
        mock_cache.cv_validator = mock_cv_validator

        # Mock global attributes
        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "xyz"
        mock_cache.global_attributes = mock_global_attrs

        # Mock NetCDF file
        mock_nc = Mock(spec=Dataset)
        mock_nc.driving_experiment_id = "xyz"

        attr_dict = {"experiment_id": "EUR-11"}

        task = CordexAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should have error message with custom ValidationError message
        assert len(task.messages) == 1
        assert custom_error_msg in task.messages[0]
        assert "driving_experiment_id" in task.messages[0]

    def test_execute_empty_attr_dict(self):
        """Test execute with empty attr_dict (edge case)."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        # Mock the CV validator
        mock_cv_validator = Mock(spec=CordexCVValidator)
        mock_validator_func = Mock()
        mock_cv_validator.driving_experiment_id.return_value = mock_validator_func
        mock_cache.cv_validator = mock_cv_validator

        # Mock global attributes
        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "historical"
        mock_cache.global_attributes = mock_global_attrs

        # Mock NetCDF file
        mock_nc = Mock(spec=Dataset)
        mock_nc.driving_experiment_id = "historical"

        # Empty attr_dict - the execute method doesn't use it for this check
        attr_dict = {}

        task = CordexAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should still work fine as attr_dict is not used in the method
        assert len(task.messages) == 0

    def test_execute_multiple_calls_accumulate_messages(self):
        """Test that multiple execute calls with errors accumulate messages."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        task = CordexAttributesCheckTask(mock_cache)

        # First call - validation error
        mock_cv_validator1 = Mock(spec=CordexCVValidator)
        mock_validator_func1 = Mock()
        mock_validator_func1.side_effect = ValidationError("First error")
        mock_cv_validator1.driving_experiment_id.return_value = mock_validator_func1
        mock_cache.cv_validator = mock_cv_validator1

        mock_global_attrs1 = Mock()
        mock_global_attrs1.getncattr.return_value = "bad_value1"
        mock_cache.global_attributes = mock_global_attrs1

        mock_nc1 = Mock(spec=Dataset)
        mock_nc1.driving_experiment_id = "bad_value1"

        task.execute(mock_nc1, {})
        assert len(task.messages) == 1

        # Second call - another validation error
        mock_cv_validator2 = Mock(spec=CordexCVValidator)
        mock_validator_func2 = Mock()
        mock_validator_func2.side_effect = ValidationError("Second error")
        mock_cv_validator2.driving_experiment_id.return_value = mock_validator_func2
        mock_cache.cv_validator = mock_cv_validator2

        mock_global_attrs2 = Mock()
        mock_global_attrs2.getncattr.return_value = "bad_value2"
        mock_cache.global_attributes = mock_global_attrs2

        mock_nc2 = Mock(spec=Dataset)
        mock_nc2.driving_experiment_id = "bad_value2"

        task.execute(mock_nc2, {})

        # Messages should accumulate
        assert len(task.messages) == 2
        assert "First error" in task.messages[0]
        assert "Second error" in task.messages[1]
