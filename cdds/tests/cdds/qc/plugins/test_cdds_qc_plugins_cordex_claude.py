# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.plugins.cordex module (CordexCheck class).
"""
import pytest
from unittest.mock import Mock, MagicMock, patch, call
from netCDF4 import Dataset

from cdds.qc.plugins.cordex import CordexCheck
from cdds.qc.plugins.base.common import CheckCache
from cdds.qc.plugins.cordex.validators import CordexCVValidator
from cdds.common.mip_tables import MipTables
from compliance_checker.base import Result, BaseCheck


class TestCordexCheckInit:
    """Tests for CordexCheck.__init__ method."""

    def test_init_with_valid_config(self):
        """Test initialization with valid configuration."""
        mock_request = Mock()
        mock_cv_location = "/fake/cv/location"
        mock_mip_tables_dir = "/fake/mip/tables"
        mock_global_attributes_cache = Mock()

        config = {
            "request": mock_request,
            "cv_location": mock_cv_location,
            "mip_tables_dir": mock_mip_tables_dir,
            "global_attributes_cache": mock_global_attributes_cache
        }

        # Clear the cache before test
        CordexCheck._CordexCheck__cache.cv_validator = None
        CordexCheck._CordexCheck__cache.mip_tables = None
        CordexCheck._CordexCheck__cache.global_attributes = None

        with patch.object(CordexCVValidator, '__init__', return_value=None) as mock_cv_init, \
             patch.object(MipTables, '__init__', return_value=None) as mock_mip_init:

            checker = CordexCheck(config=config)

            # Verify cache was populated with request
            assert CordexCheck._CordexCheck__cache.request == mock_request

            # Verify cv_validator was created
            mock_cv_init.assert_called_once_with(mock_cv_location)

            # Verify mip_tables was created
            mock_mip_init.assert_called_once_with(mock_mip_tables_dir)

            # Verify messages list is initialized
            assert checker._CordexCheck__messages == []

    def test_init_with_existing_cache(self):
        """Test initialization when cache already exists."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=CordexCVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache
        CordexCheck._CordexCheck__cache.cv_validator = mock_cv_validator
        CordexCheck._CordexCheck__cache.mip_tables = mock_mip_tables
        CordexCheck._CordexCheck__cache.global_attributes = None

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)

        # Verify cache still has same validator and tables (not recreated)
        assert CordexCheck._CordexCheck__cache.cv_validator == mock_cv_validator
        assert CordexCheck._CordexCheck__cache.mip_tables == mock_mip_tables

        # Verify set_global_attributes_cache was called
        mock_cv_validator.set_global_attributes_cache.assert_called_once_with(mock_global_attributes_cache)


class TestCordexCheckSetup:
    """Tests for CordexCheck.setup method."""

    def test_setup_does_nothing(self):
        """Test that setup method is a no-op."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()

        # Setup cache
        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)
        mock_netcdf = Mock(spec=Dataset)

        # Should not raise any exception
        result = checker.setup(mock_netcdf)

        # Should return None
        assert result is None


class TestCordexCheckPassed:
    """Tests for CordexCheck.passed property."""

    def test_passed_with_no_messages(self):
        """Test passed property returns True when no error messages."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)

        assert checker.passed is True

    def test_passed_with_messages(self):
        """Test passed property returns False when error messages exist."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)
        checker._CordexCheck__messages.append("Error message")

        assert checker.passed is False


class TestCordexCheckErrorMessages:
    """Tests for CordexCheck.error_messages property."""

    def test_error_messages_returns_empty_list(self):
        """Test error_messages property returns empty list initially."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)

        assert checker.error_messages == []

    def test_error_messages_returns_messages(self):
        """Test error_messages property returns added messages."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)
        checker._CordexCheck__messages.append("Error 1")
        checker._CordexCheck__messages.append("Error 2")

        assert checker.error_messages == ["Error 1", "Error 2"]


class TestCordexCheckMakeResult:
    """Tests for CordexCheck._make_result method."""

    def test_make_result_creates_result(self):
        """Test _make_result creates a Result object with correct parameters."""
        level = BaseCheck.HIGH
        score = 5
        out_of = 10
        name = "Test Check"
        messages = ["Error 1", "Error 2"]

        result = CordexCheck._make_result(level, score, out_of, name, messages)

        assert isinstance(result, Result)
        assert result.value == (score, out_of)
        assert result.name == name
        assert result.msgs == messages


class TestCordexCheckAddErrorMessage:
    """Tests for CordexCheck._add_error_message method."""

    def test_add_error_message_appends_message(self):
        """Test _add_error_message appends a single message."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)

        checker._add_error_message("Error message")

        assert checker.error_messages == ["Error message"]

    def test_add_error_message_appends_multiple(self):
        """Test _add_error_message can be called multiple times."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)

        checker._add_error_message("Error 1")
        checker._add_error_message("Error 2")
        checker._add_error_message("Error 3")

        assert checker.error_messages == ["Error 1", "Error 2", "Error 3"]


class TestCordexCheckAddErrorMessages:
    """Tests for CordexCheck._add_error_messages method."""

    def test_add_error_messages_extends_with_list(self):
        """Test _add_error_messages extends messages with a list."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)

        new_messages = ["Error 1", "Error 2", "Error 3"]
        checker._add_error_messages(new_messages)

        assert checker.error_messages == new_messages

    def test_add_error_messages_extends_existing(self):
        """Test _add_error_messages extends existing messages."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)
        checker._add_error_message("Existing error")

        new_messages = ["Error 1", "Error 2"]
        checker._add_error_messages(new_messages)

        assert checker.error_messages == ["Existing error", "Error 1", "Error 2"]

    def test_add_error_messages_with_empty_list(self):
        """Test _add_error_messages with empty list does nothing."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)

        checker._add_error_messages([])

        assert checker.error_messages == []


class TestCordexCheckGenerateAttributeDictionary:
    """Tests for CordexCheck._generate_attribute_dictionary method."""

    def test_generate_attribute_dictionary_with_all_attributes(self):
        """Test _generate_attribute_dictionary retrieves all attributes successfully."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()
        mock_netcdf = Mock(spec=Dataset)

        # Setup the cache to return attribute values
        def getncattr_side_effect(attr, ds):
            attrs = {
                "driving_experiment_id": "test_exp",
                "driving_variant_label": "r1i1p1f1",
                "version_realization": "v1",
                "driving_source_id": "TEST-MODEL",
                "variant_label": "r1i1p1f1",
                "mip_era": "CORDEX",
                "source_id": "TEST-RCM",
                "institution_id": "TEST-INST",
                "table_id": "day",
                "variable_id": "tas",
                "further_info_url": "http://test.url"
            }
            return attrs.get(attr)

        mock_global_attributes_cache.getncattr.side_effect = getncattr_side_effect

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()
        CordexCheck._CordexCheck__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)

        result = checker._generate_attribute_dictionary(mock_netcdf)

        assert result["driving_experiment_id"] == "test_exp"
        assert result["driving_variant_label"] == "r1i1p1f1"
        assert result["version_realization"] == "v1"
        assert result["driving_source_id"] == "TEST-MODEL"
        assert result["variant_label"] == "r1i1p1f1"
        assert result["mip_era"] == "CORDEX"
        assert result["source_id"] == "TEST-RCM"
        assert result["institution_id"] == "TEST-INST"
        assert result["table_id"] == "day"
        assert result["variable_id"] == "tas"
        assert result["further_info_url"] == "http://test.url"

    def test_generate_attribute_dictionary_with_missing_attributes(self):
        """Test _generate_attribute_dictionary handles missing attributes."""
        mock_request = Mock()
        mock_global_attributes_cache = Mock()
        mock_netcdf = Mock(spec=Dataset)

        # Setup the cache to raise AttributeError for some attributes
        def getncattr_side_effect(attr, ds):
            if attr in ["driving_experiment_id", "table_id"]:
                raise AttributeError(f"Attribute {attr} not found")
            return "value"

        mock_global_attributes_cache.getncattr.side_effect = getncattr_side_effect

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()
        CordexCheck._CordexCheck__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CordexCheck(config=config)

        result = checker._generate_attribute_dictionary(mock_netcdf)

        # Missing attributes should have None values
        assert result["driving_experiment_id"] is None
        assert result["table_id"] is None

        # Other attributes should have values
        assert result["driving_variant_label"] == "value"

        # Error messages should be added
        assert len(checker.error_messages) == 2
        assert "Cannot retrieve global attribute driving_experiment_id" in checker.error_messages
        assert "Cannot retrieve global attribute table_id" in checker.error_messages


class TestCordexCheckGlobalAttributes:
    """Tests for CordexCheck.check_global_attributes method."""

    def test_check_global_attributes_with_valid_attributes(self):
        """Test check_global_attributes with all valid attributes."""
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_global_attributes_cache = Mock()
        mock_netcdf = Mock(spec=Dataset)

        # Setup the cache to return attribute values
        def getncattr_side_effect(attr, ds):
            attrs = {
                "driving_experiment_id": "test_exp",
                "driving_variant_label": "r1i1p1f1",
                "version_realization": "v1",
                "driving_source_id": "TEST-MODEL",
                "variant_label": "r1i1p1f1",
                "mip_era": "CORDEX",
                "source_id": "TEST-RCM",
                "institution_id": "TEST-INST",
                "table_id": "day",
                "variable_id": "tas",
                "further_info_url": "http://test.url"
            }
            return attrs.get(attr)

        mock_global_attributes_cache.getncattr.side_effect = getncattr_side_effect

        # Create mock check tasks
        mock_check_tasks = []
        for _ in range(6):
            mock_task = Mock()
            mock_task.messages = []
            mock_check_tasks.append(mock_task)

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()
        CordexCheck._CordexCheck__cache.global_attributes = mock_global_attributes_cache
        CordexCheck._CordexCheck__cache.request = mock_request

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        with patch('cdds.qc.plugins.cordex.MandatoryTextAttributesCheckTask', return_value=mock_check_tasks[0]), \
             patch('cdds.qc.plugins.cordex.OptionalTextAttributesCheckTask', return_value=mock_check_tasks[1]), \
             patch('cdds.qc.plugins.cordex.StringAttributesCheckTask', return_value=mock_check_tasks[2]), \
             patch('cdds.qc.plugins.cordex.VariableAttributesCheckTask', return_value=mock_check_tasks[3]), \
             patch('cdds.qc.plugins.cordex.ComplexAttributesCheckTask', return_value=mock_check_tasks[4]), \
             patch('cdds.qc.plugins.cordex.CordexAttributesCheckTask', return_value=mock_check_tasks[5]):

            checker = CordexCheck(config=config)
            result = checker.check_global_attributes(mock_netcdf)

        # Verify result
        assert isinstance(result, Result)
        assert result.value == (1, 1)  # score, out_of
        assert result.name == "Cordex validator"
        assert result.msgs == []

        # Verify all check tasks were executed
        for mock_task in mock_check_tasks:
            mock_task.execute.assert_called_once()

    def test_check_global_attributes_with_errors(self):
        """Test check_global_attributes with validation errors."""
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_global_attributes_cache = Mock()
        mock_netcdf = Mock(spec=Dataset)

        # Setup the cache to return attribute values
        def getncattr_side_effect(attr, ds):
            attrs = {
                "driving_experiment_id": "test_exp",
                "driving_variant_label": "r1i1p1f1",
                "version_realization": "v1",
                "driving_source_id": "TEST-MODEL",
                "variant_label": "r1i1p1f1",
                "mip_era": "CORDEX",
                "source_id": "TEST-RCM",
                "institution_id": "TEST-INST",
                "table_id": "day",
                "variable_id": "tas",
                "further_info_url": "http://test.url"
            }
            return attrs.get(attr)

        mock_global_attributes_cache.getncattr.side_effect = getncattr_side_effect

        # Create mock check tasks with some errors
        mock_check_tasks = []
        for i in range(6):
            mock_task = Mock()
            if i == 2:
                mock_task.messages = ["String validation error"]
            elif i == 5:
                mock_task.messages = ["Cordex validation error"]
            else:
                mock_task.messages = []
            mock_check_tasks.append(mock_task)

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()
        CordexCheck._CordexCheck__cache.global_attributes = mock_global_attributes_cache
        CordexCheck._CordexCheck__cache.request = mock_request

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        with patch('cdds.qc.plugins.cordex.MandatoryTextAttributesCheckTask', return_value=mock_check_tasks[0]), \
             patch('cdds.qc.plugins.cordex.OptionalTextAttributesCheckTask', return_value=mock_check_tasks[1]), \
             patch('cdds.qc.plugins.cordex.StringAttributesCheckTask', return_value=mock_check_tasks[2]), \
             patch('cdds.qc.plugins.cordex.VariableAttributesCheckTask', return_value=mock_check_tasks[3]), \
             patch('cdds.qc.plugins.cordex.ComplexAttributesCheckTask', return_value=mock_check_tasks[4]), \
             patch('cdds.qc.plugins.cordex.CordexAttributesCheckTask', return_value=mock_check_tasks[5]):

            checker = CordexCheck(config=config)
            result = checker.check_global_attributes(mock_netcdf)

        # Verify result
        assert isinstance(result, Result)
        assert result.value == (0, 1)  # score = 0 because there are errors
        assert result.name == "Cordex validator"
        assert len(result.msgs) == 2
        assert "String validation error" in result.msgs
        assert "Cordex validation error" in result.msgs

    def test_check_global_attributes_resets_messages(self):
        """Test check_global_attributes resets messages on each call."""
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_global_attributes_cache = Mock()
        mock_netcdf = Mock(spec=Dataset)

        # Setup the cache to return attribute values
        def getncattr_side_effect(attr, ds):
            attrs = {
                "driving_experiment_id": "test_exp",
                "driving_variant_label": "r1i1p1f1",
                "version_realization": "v1",
                "driving_source_id": "TEST-MODEL",
                "variant_label": "r1i1p1f1",
                "mip_era": "CORDEX",
                "source_id": "TEST-RCM",
                "institution_id": "TEST-INST",
                "table_id": "day",
                "variable_id": "tas",
                "further_info_url": "http://test.url"
            }
            return attrs.get(attr)

        mock_global_attributes_cache.getncattr.side_effect = getncattr_side_effect

        # Create mock check tasks
        mock_check_tasks = []
        for _ in range(6):
            mock_task = Mock()
            mock_task.messages = []
            mock_check_tasks.append(mock_task)

        CordexCheck._CordexCheck__cache.cv_validator = Mock()
        CordexCheck._CordexCheck__cache.mip_tables = Mock()
        CordexCheck._CordexCheck__cache.global_attributes = mock_global_attributes_cache
        CordexCheck._CordexCheck__cache.request = mock_request

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv",
            "mip_tables_dir": "/fake/mip",
            "global_attributes_cache": mock_global_attributes_cache
        }

        with patch('cdds.qc.plugins.cordex.MandatoryTextAttributesCheckTask', return_value=mock_check_tasks[0]), \
             patch('cdds.qc.plugins.cordex.OptionalTextAttributesCheckTask', return_value=mock_check_tasks[1]), \
             patch('cdds.qc.plugins.cordex.StringAttributesCheckTask', return_value=mock_check_tasks[2]), \
             patch('cdds.qc.plugins.cordex.VariableAttributesCheckTask', return_value=mock_check_tasks[3]), \
             patch('cdds.qc.plugins.cordex.ComplexAttributesCheckTask', return_value=mock_check_tasks[4]), \
             patch('cdds.qc.plugins.cordex.CordexAttributesCheckTask', return_value=mock_check_tasks[5]):

            checker = CordexCheck(config=config)

            # Add some messages manually
            checker._add_error_message("Old message")
            assert len(checker.error_messages) == 1

            # Call check_global_attributes
            result = checker.check_global_attributes(mock_netcdf)

        # Messages should be reset (empty because no validation errors)
        assert len(result.msgs) == 0
