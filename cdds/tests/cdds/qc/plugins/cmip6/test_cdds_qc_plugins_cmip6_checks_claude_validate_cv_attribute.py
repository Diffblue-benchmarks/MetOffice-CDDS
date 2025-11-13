# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the validate_cv_attribute method in cdds.qc.plugins.cmip6.checks module.
"""
import pytest
from unittest.mock import Mock
from netCDF4 import Dataset

from cdds.qc.plugins.cmip6.checks import CVAttributesCheckTask
from cdds.qc.plugins.base.common import CheckCache
from cdds.qc.plugins.cmip6.validators import Cmip6CVValidator
from cdds.common.validation import ValidationError


class TestCVAttributesCheckTaskValidateCVAttribute:
    """Tests for CVAttributesCheckTask.validate_cv_attribute method."""

    def test_validate_cv_attribute_with_default_nc_name(self):
        """Test validate_cv_attribute when nc_name defaults to collection."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cv_validator.validate_collection.return_value = None
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "mon"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with nc_name=None, should use collection as nc_name
        task.validate_cv_attribute(mock_nc, "frequency")

        # Verify getncattr was called with the collection name
        mock_global_attrs.getncattr.assert_called_once_with("frequency", mock_nc)
        # Verify validate_collection was called
        mock_cv_validator.validate_collection.assert_called_once_with("mon", "frequency")
        # No error messages
        assert len(task.messages) == 0

    def test_validate_cv_attribute_with_custom_nc_name(self):
        """Test validate_cv_attribute with custom nc_name different from collection."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cv_validator.validate_collection.return_value = None
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "test_value"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with custom nc_name
        task.validate_cv_attribute(mock_nc, "collection_name", nc_name="custom_attr")

        # Verify getncattr was called with the custom nc_name
        mock_global_attrs.getncattr.assert_called_once_with("custom_attr", mock_nc)
        # Verify validate_collection was called with collection_name
        mock_cv_validator.validate_collection.assert_called_once_with("test_value", "collection_name")
        assert len(task.messages) == 0

    def test_validate_cv_attribute_with_separator(self):
        """Test validate_cv_attribute with separator for multi-value attributes."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cv_validator.validate_collection.return_value = None
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "atmos ocean"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with separator
        task.validate_cv_attribute(mock_nc, "realm", sep=" ")

        # Verify getncattr was called
        mock_global_attrs.getncattr.assert_called_once_with("realm", mock_nc)
        # Verify validate_collection was called for each value
        assert mock_cv_validator.validate_collection.call_count == 2
        mock_cv_validator.validate_collection.assert_any_call("atmos", "realm")
        mock_cv_validator.validate_collection.assert_any_call("ocean", "realm")
        assert len(task.messages) == 0

    def test_validate_cv_attribute_with_separator_single_value(self):
        """Test validate_cv_attribute with separator but single value."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cv_validator.validate_collection.return_value = None
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "atmos"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with separator but value has no separator
        task.validate_cv_attribute(mock_nc, "realm", sep=" ")

        # Should still validate the single value
        mock_cv_validator.validate_collection.assert_called_once_with("atmos", "realm")
        assert len(task.messages) == 0

    def test_validate_cv_attribute_relaxed_mode(self):
        """Test validate_cv_attribute in relaxed mode (only checks existence)."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "any_value"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with relaxed=True
        task.validate_cv_attribute(mock_nc, "experiment_id", relaxed=True)

        # Verify getncattr was called
        mock_global_attrs.getncattr.assert_called_once_with("experiment_id", mock_nc)
        # Verify validate_collection was NOT called (relaxed mode)
        mock_cv_validator.validate_collection.assert_not_called()
        assert len(task.messages) == 0

    def test_validate_cv_attribute_missing_attribute(self):
        """Test validate_cv_attribute when attribute is missing."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = AttributeError("Attribute not found")
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with missing attribute
        task.validate_cv_attribute(mock_nc, "frequency")

        # Should have error message about missing attribute
        assert len(task.messages) == 1
        assert "Attribute 'frequency' is missing from the netCDF file" in task.messages[0]

    def test_validate_cv_attribute_validation_error(self):
        """Test validate_cv_attribute when CV validation fails."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cv_validator.validate_collection.side_effect = ValidationError(
            "Value not in controlled vocabulary"
        )
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "invalid_value"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with invalid value
        task.validate_cv_attribute(mock_nc, "frequency")

        # Should have error message about validation failure
        assert len(task.messages) == 1
        assert "Attribute 'frequency': Value not in controlled vocabulary" in task.messages[0]

    def test_validate_cv_attribute_validation_error_with_custom_nc_name(self):
        """Test validate_cv_attribute validation error uses custom nc_name in error message."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cv_validator.validate_collection.side_effect = ValidationError("Invalid")
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "value"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with custom nc_name
        task.validate_cv_attribute(mock_nc, "collection", nc_name="custom_name")

        # Error message should use custom_name
        assert len(task.messages) == 1
        assert "Attribute 'custom_name': Invalid" in task.messages[0]

    def test_validate_cv_attribute_multi_value_first_invalid(self):
        """Test validate_cv_attribute with separator where first value is invalid."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        # First call fails, second would succeed but won't be called
        mock_cv_validator.validate_collection.side_effect = [
            ValidationError("Invalid value"),
            None
        ]
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "invalid valid"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with separator - should fail on first value
        task.validate_cv_attribute(mock_nc, "realm", sep=" ")

        # Should have error message
        assert len(task.messages) == 1
        assert "Attribute 'realm': Invalid value" in task.messages[0]
        # Only first value should be validated (code comment says "will fail only once")
        assert mock_cv_validator.validate_collection.call_count == 1

    def test_validate_cv_attribute_with_separator_empty_string(self):
        """Test validate_cv_attribute with separator and empty strings in split."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cv_validator.validate_collection.return_value = None
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        # Multiple spaces result in empty strings after split
        mock_global_attrs.getncattr.return_value = "atmos  ocean"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with separator
        task.validate_cv_attribute(mock_nc, "realm", sep=" ")

        # Should validate all split values including empty string
        assert mock_cv_validator.validate_collection.call_count == 3
        mock_cv_validator.validate_collection.assert_any_call("atmos", "realm")
        mock_cv_validator.validate_collection.assert_any_call("", "realm")
        mock_cv_validator.validate_collection.assert_any_call("ocean", "realm")

    def test_validate_cv_attribute_without_separator(self):
        """Test validate_cv_attribute without separator (single value validation)."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cv_validator.validate_collection.return_value = None
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "historical"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call without separator (sep=None)
        task.validate_cv_attribute(mock_nc, "experiment_id", sep=None)

        # Should validate the whole string as one value
        mock_cv_validator.validate_collection.assert_called_once_with("historical", "experiment_id")
        assert len(task.messages) == 0

    def test_validate_cv_attribute_relaxed_missing_attribute(self):
        """Test validate_cv_attribute in relaxed mode with missing attribute."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = AttributeError("Not found")
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with relaxed=True but missing attribute
        task.validate_cv_attribute(mock_nc, "experiment_id", relaxed=True)

        # Should still have error message (exception happens before relaxed check)
        assert len(task.messages) == 1
        assert "Attribute 'experiment_id' is missing from the netCDF file" in task.messages[0]

    def test_validate_cv_attribute_multiple_calls_accumulate_messages(self):
        """Test that multiple validate_cv_attribute calls accumulate error messages."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cv_validator.validate_collection.side_effect = ValidationError("Invalid")
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "bad_value"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call multiple times
        task.validate_cv_attribute(mock_nc, "frequency")
        task.validate_cv_attribute(mock_nc, "grid_label")
        task.validate_cv_attribute(mock_nc, "institution_id")

        # All error messages should accumulate
        assert len(task.messages) == 3
        assert "Attribute 'frequency': Invalid" in task.messages[0]
        assert "Attribute 'grid_label': Invalid" in task.messages[1]
        assert "Attribute 'institution_id': Invalid" in task.messages[2]

    def test_validate_cv_attribute_with_all_parameters(self):
        """Test validate_cv_attribute with all parameters specified."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_cv_validator.validate_collection.return_value = None
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "value1 value2"
        mock_cache.global_attributes = mock_global_attrs

        task = CVAttributesCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Call with all parameters
        task.validate_cv_attribute(
            mock_nc,
            collection="my_collection",
            nc_name="my_attribute",
            sep=" ",
            relaxed=False
        )

        # Verify correct behavior
        mock_global_attrs.getncattr.assert_called_once_with("my_attribute", mock_nc)
        assert mock_cv_validator.validate_collection.call_count == 2
        mock_cv_validator.validate_collection.assert_any_call("value1", "my_collection")
        mock_cv_validator.validate_collection.assert_any_call("value2", "my_collection")
        assert len(task.messages) == 0
