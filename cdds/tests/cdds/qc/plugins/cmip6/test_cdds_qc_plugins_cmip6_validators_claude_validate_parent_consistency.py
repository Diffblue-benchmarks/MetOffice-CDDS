# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the validate_parent_consistency method in cdds.qc.plugins.cmip6.validators module.

Note: Testing this method without mocking is challenging because it requires:
1. External CVConfig from mip_convert library with proper CV repository setup
2. Real netCDF4.Dataset objects with proper global attributes
3. Complex integration setup that goes beyond unit testing scope

These tests focus on the method's behavior with minimal necessary mocking, following
the project's existing pattern where this method is typically mocked in higher-level tests.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from netCDF4 import Dataset

from cdds.qc.plugins.cmip6.validators import Cmip6CVValidator
from cdds.common.validation import ValidationError


class TestValidateParentConsistency:
    """Tests for Cmip6CVValidator.validate_parent_consistency method."""

    def test_validate_parent_consistency_orphan_true_calls_does_not_exist_or_valid(self):
        """Test that orphan=True calls _does_not_exist_or_valid."""
        # Create a validator instance with mocked CV
        validator = Cmip6CVValidator.__new__(Cmip6CVValidator)
        validator._cv = Mock()
        validator._global_attribute_cache = None

        # Mock the parent_experiment_id method to return a value
        validator._cv.parent_experiment_id = Mock(return_value=["piControl"])

        # Mock the _does_not_exist_or_valid method
        validator._does_not_exist_or_valid = Mock()

        # Create a mock netCDF dataset
        mock_dataset = Mock(spec=Dataset)

        # Call the method with orphan=True
        validator.validate_parent_consistency(mock_dataset, "historical", orphan=True)

        # Verify parent_experiment_id was called with correct experiment_id
        validator._cv.parent_experiment_id.assert_called_once_with("historical")

        # Verify _does_not_exist_or_valid was called (orphan=True path)
        validator._does_not_exist_or_valid.assert_called_once_with(
            ["piControl"], "parent_experiment_id", mock_dataset
        )

    def test_validate_parent_consistency_orphan_false_calls_exists_and_valid(self):
        """Test that orphan=False calls _exists_and_valid."""
        # Create a validator instance with mocked CV
        validator = Cmip6CVValidator.__new__(Cmip6CVValidator)
        validator._cv = Mock()
        validator._global_attribute_cache = None

        # Mock the parent_experiment_id method to return a value
        validator._cv.parent_experiment_id = Mock(return_value=["piControl"])

        # Mock the _exists_and_valid method
        validator._exists_and_valid = Mock()

        # Create a mock netCDF dataset
        mock_dataset = Mock(spec=Dataset)

        # Call the method with orphan=False (default)
        validator.validate_parent_consistency(mock_dataset, "historical", orphan=False)

        # Verify parent_experiment_id was called with correct experiment_id
        validator._cv.parent_experiment_id.assert_called_once_with("historical")

        # Verify _exists_and_valid was called (orphan=False path)
        validator._exists_and_valid.assert_called_once_with(
            ["piControl"], "parent_experiment_id", mock_dataset
        )

    def test_validate_parent_consistency_default_orphan_is_false(self):
        """Test that default orphan parameter is False."""
        # Create a validator instance with mocked CV
        validator = Cmip6CVValidator.__new__(Cmip6CVValidator)
        validator._cv = Mock()
        validator._global_attribute_cache = None

        # Mock the parent_experiment_id method to return a value
        validator._cv.parent_experiment_id = Mock(return_value=["piControl"])

        # Mock the _exists_and_valid method
        validator._exists_and_valid = Mock()

        # Create a mock netCDF dataset
        mock_dataset = Mock(spec=Dataset)

        # Call the method without orphan parameter
        validator.validate_parent_consistency(mock_dataset, "historical")

        # Verify _exists_and_valid was called (default orphan=False)
        validator._exists_and_valid.assert_called_once()

    def test_validate_parent_consistency_raises_on_name_error(self):
        """Test that NameError is caught and re-raised as ValidationError."""
        # Create a validator instance with mocked CV
        validator = Cmip6CVValidator.__new__(Cmip6CVValidator)
        validator._cv = Mock()
        validator._global_attribute_cache = None

        # Mock parent_experiment_id to raise NameError
        validator._cv.parent_experiment_id = Mock(side_effect=NameError("Variable not defined"))

        # Create a mock netCDF dataset
        mock_dataset = Mock(spec=Dataset)

        # Call should raise ValidationError
        with pytest.raises(ValidationError) as exc_info:
            validator.validate_parent_consistency(mock_dataset, "historical", orphan=False)

        assert "Unable to check consistency with the parent, please check CVs" in str(exc_info.value)

    def test_validate_parent_consistency_raises_on_key_error(self):
        """Test that KeyError is caught and re-raised as ValidationError."""
        # Create a validator instance with mocked CV
        validator = Cmip6CVValidator.__new__(Cmip6CVValidator)
        validator._cv = Mock()
        validator._global_attribute_cache = None

        # Mock parent_experiment_id to raise KeyError
        validator._cv.parent_experiment_id = Mock(side_effect=KeyError("experiment_id"))

        # Create a mock netCDF dataset
        mock_dataset = Mock(spec=Dataset)

        # Call should raise ValidationError
        with pytest.raises(ValidationError) as exc_info:
            validator.validate_parent_consistency(mock_dataset, "unknown_experiment", orphan=False)

        assert "Unable to check consistency with the parent, please check CVs" in str(exc_info.value)

    def test_validate_parent_consistency_propagates_validation_error_from_exists_and_valid(self):
        """Test that ValidationError from _exists_and_valid is propagated."""
        # Create a validator instance with mocked CV
        validator = Cmip6CVValidator.__new__(Cmip6CVValidator)
        validator._cv = Mock()
        validator._global_attribute_cache = None

        # Mock the parent_experiment_id method to return a value
        validator._cv.parent_experiment_id = Mock(return_value=["piControl"])

        # Mock _exists_and_valid to raise ValidationError
        validator._exists_and_valid = Mock(
            side_effect=ValidationError("Mandatory attribute parent_experiment_id: wrong value")
        )

        # Create a mock netCDF dataset
        mock_dataset = Mock(spec=Dataset)

        # Call should propagate the ValidationError
        with pytest.raises(ValidationError) as exc_info:
            validator.validate_parent_consistency(mock_dataset, "historical", orphan=False)

        # The error message should be from _exists_and_valid, not the generic CV check message
        assert "wrong value" in str(exc_info.value)
        assert "Unable to check consistency with the parent" not in str(exc_info.value)

    def test_validate_parent_consistency_propagates_validation_error_from_does_not_exist_or_valid(self):
        """Test that ValidationError from _does_not_exist_or_valid is propagated."""
        # Create a validator instance with mocked CV
        validator = Cmip6CVValidator.__new__(Cmip6CVValidator)
        validator._cv = Mock()
        validator._global_attribute_cache = None

        # Mock the parent_experiment_id method to return a value
        validator._cv.parent_experiment_id = Mock(return_value=["no parent"])

        # Mock _does_not_exist_or_valid to raise ValidationError
        validator._does_not_exist_or_valid = Mock(
            side_effect=ValidationError("Optional attribute 'parent_experiment_id': invalid value")
        )

        # Create a mock netCDF dataset
        mock_dataset = Mock(spec=Dataset)

        # Call should propagate the ValidationError
        with pytest.raises(ValidationError) as exc_info:
            validator.validate_parent_consistency(mock_dataset, "piControl", orphan=True)

        # The error message should be from _does_not_exist_or_valid, not the generic CV check message
        assert "invalid value" in str(exc_info.value)
        assert "Unable to check consistency with the parent" not in str(exc_info.value)

    def test_validate_parent_consistency_propagates_attribute_error(self):
        """Test that AttributeError from _exists_and_valid is propagated."""
        # Create a validator instance with mocked CV
        validator = Cmip6CVValidator.__new__(Cmip6CVValidator)
        validator._cv = Mock()
        validator._global_attribute_cache = None

        # Mock the parent_experiment_id method to return a value
        validator._cv.parent_experiment_id = Mock(return_value=["piControl"])

        # Mock _exists_and_valid to raise AttributeError
        validator._exists_and_valid = Mock(
            side_effect=AttributeError("Mandatory attribute 'parent_experiment_id' missing")
        )

        # Create a mock netCDF dataset
        mock_dataset = Mock(spec=Dataset)

        # Call should propagate the AttributeError
        with pytest.raises(AttributeError) as exc_info:
            validator.validate_parent_consistency(mock_dataset, "historical", orphan=False)

        assert "parent_experiment_id" in str(exc_info.value)

    def test_validate_parent_consistency_with_different_experiment_ids(self):
        """Test method works with different experiment IDs."""
        # Create a validator instance with mocked CV
        validator = Cmip6CVValidator.__new__(Cmip6CVValidator)
        validator._cv = Mock()
        validator._global_attribute_cache = None

        # Mock parent_experiment_id to return different values based on experiment_id
        def mock_parent_experiment_id(exp_id):
            mapping = {
                "historical": ["piControl"],
                "ssp585": ["historical"],
                "piControl": ["no parent"]
            }
            return mapping.get(exp_id, [])

        validator._cv.parent_experiment_id = Mock(side_effect=mock_parent_experiment_id)
        validator._exists_and_valid = Mock()

        # Create a mock netCDF dataset
        mock_dataset = Mock(spec=Dataset)

        # Test with different experiment IDs
        validator.validate_parent_consistency(mock_dataset, "historical", orphan=False)
        validator._exists_and_valid.assert_called_with(["piControl"], "parent_experiment_id", mock_dataset)

        validator._exists_and_valid.reset_mock()
        validator.validate_parent_consistency(mock_dataset, "ssp585", orphan=False)
        validator._exists_and_valid.assert_called_with(["historical"], "parent_experiment_id", mock_dataset)

        validator._exists_and_valid.reset_mock()
        validator.validate_parent_consistency(mock_dataset, "piControl", orphan=False)
        validator._exists_and_valid.assert_called_with(["no parent"], "parent_experiment_id", mock_dataset)

    def test_validate_parent_consistency_iterates_over_parent_experiment_dict(self):
        """Test that method iterates over the parent_experiment_dict items."""
        # This test verifies that the for loop works correctly
        # Currently the dict only has one item, but this tests the loop structure
        validator = Cmip6CVValidator.__new__(Cmip6CVValidator)
        validator._cv = Mock()
        validator._global_attribute_cache = None

        validator._cv.parent_experiment_id = Mock(return_value=["piControl"])
        validator._exists_and_valid = Mock()

        mock_dataset = Mock(spec=Dataset)

        validator.validate_parent_consistency(mock_dataset, "historical", orphan=False)

        # Verify the method was called once (one item in dict)
        assert validator._exists_and_valid.call_count == 1
