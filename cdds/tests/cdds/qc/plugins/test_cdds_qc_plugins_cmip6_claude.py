# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.plugins.cmip6 module (CMIP6Check class).
"""
import pytest
from unittest.mock import Mock, MagicMock, patch, call
import tempfile
import os
from netCDF4 import Dataset

from cdds.qc.plugins.cmip6 import CMIP6Check
from cdds.qc.plugins.base.common import CheckCache
from cdds.qc.plugins.cmip6.validators import Cmip6CVValidator
from cdds.common.mip_tables import MipTables
from compliance_checker.base import Result, BaseCheck


class TestCMIP6CheckInit:
    """Tests for CMIP6Check.__init__ method."""

    def test_init_with_valid_config(self):
        """Test initialization with valid configuration."""
        mock_request = Mock()
        mock_cv_location = "/fake/cv/location"
        mock_mip_tables_dir = "/fake/mip/tables"
        mock_global_attributes_cache = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)

        config = {
            "request": mock_request,
            "cv_location": mock_cv_location,
            "mip_tables_dir": mock_mip_tables_dir,
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        with patch.object(CMIP6Check, 'update_cv_valdiator') as mock_update_cv, \
             patch.object(CMIP6Check, 'update_mip_tables_cache') as mock_update_mip:

            # Clear the cache before test
            CMIP6Check._CMIP6Check__cache.cv_validator = None
            CMIP6Check._CMIP6Check__cache.mip_tables = None
            CMIP6Check._CMIP6Check__cache.global_attributes = None

            # Setup update method to populate cache
            def set_cv_validator(cv_location):
                CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
            mock_update_cv.side_effect = set_cv_validator

            def set_mip_tables(mip_tables_dir):
                CMIP6Check._CMIP6Check__cache.mip_tables = Mock(spec=MipTables)
            mock_update_mip.side_effect = set_mip_tables

            checker = CMIP6Check(config=config)

            # Verify cv_validator and mip_tables were updated (because cache was None)
            mock_update_cv.assert_called_once_with(mock_cv_location)
            mock_update_mip.assert_called_once_with(mock_mip_tables_dir)

            # Verify relaxed_cmor is set
            assert checker.relaxed_cmor is False

    def test_init_with_existing_cache(self):
        """Test initialization when cache already exists."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = None

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": True,
            "global_attributes_cache": mock_global_attributes_cache
        }

        with patch.object(CMIP6Check, 'update_cv_valdiator') as mock_update_cv, \
             patch.object(CMIP6Check, 'update_mip_tables_cache') as mock_update_mip:

            checker = CMIP6Check(config=config)

            # Verify update methods were NOT called (cache already exists)
            mock_update_cv.assert_not_called()
            mock_update_mip.assert_not_called()

            # Verify set_global_attributes_cache was called
            mock_cv_validator.set_global_attributes_cache.assert_called_once_with(mock_global_attributes_cache)

    def test_init_sets_relaxed_cmor_true(self):
        """Test initialization with relaxed_cmor set to True."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache to avoid update calls
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": True,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)
        assert checker.relaxed_cmor is True


class TestCMIP6CheckSetup:
    """Tests for CMIP6Check.setup method."""

    def test_setup_does_nothing(self):
        """Test that setup method exists but does nothing."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)

        # setup should not raise any exceptions
        result = checker.setup("fake_netcdf_file.nc")

        # setup returns None and does nothing
        assert result is None


class TestCMIP6CheckPassed:
    """Tests for CMIP6Check.passed property."""

    def test_passed_when_no_errors(self):
        """Test passed returns True when no error messages."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)

        # Initially no messages, so passed should be True
        assert checker.passed is True

    def test_passed_when_has_errors(self):
        """Test passed returns False when error messages exist."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()
        mock_global_attributes_cache.getncattr = Mock(side_effect=AttributeError("Missing attribute"))

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)

        # Add error messages using the private method
        checker._CMIP6Check__messages.append("Error message 1")

        # passed should now be False
        assert checker.passed is False


class TestCMIP6CheckErrorMessages:
    """Tests for CMIP6Check.error_messages property."""

    def test_error_messages_empty_initially(self):
        """Test error_messages returns empty list initially."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)

        # Initially no messages
        assert checker.error_messages == []

    def test_error_messages_returns_list(self):
        """Test error_messages returns the list of error messages."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)

        # Add some error messages
        checker._CMIP6Check__messages.append("Error 1")
        checker._CMIP6Check__messages.append("Error 2")

        # Verify error_messages returns the list
        assert checker.error_messages == ["Error 1", "Error 2"]


class TestCMIP6CheckUpdateCVValidator:
    """Tests for CMIP6Check.update_cv_valdiator classmethod."""

    def test_update_cv_validator(self):
        """Test update_cv_valdiator updates the cache with new CV validator."""
        cv_location = "/fake/cv/location"

        with patch('cdds.qc.plugins.cmip6.Cmip6CVValidator') as MockCVValidator:
            mock_validator = Mock()
            MockCVValidator.return_value = mock_validator

            CMIP6Check.update_cv_valdiator(cv_location)

            # Verify Cmip6CVValidator was instantiated with correct location
            MockCVValidator.assert_called_once_with(cv_location)

            # Verify the cache was updated
            assert CMIP6Check._CMIP6Check__cache.cv_validator == mock_validator


class TestCMIP6CheckUpdateMIPTablesCache:
    """Tests for CMIP6Check.update_mip_tables_cache classmethod."""

    def test_update_mip_tables_cache(self):
        """Test update_mip_tables_cache updates the cache with new MIP tables."""
        mip_tables_dir = "/fake/mip/tables"

        with patch('cdds.qc.plugins.cmip6.MipTables') as MockMipTables:
            mock_mip_tables = Mock()
            MockMipTables.return_value = mock_mip_tables

            CMIP6Check.update_mip_tables_cache(mip_tables_dir)

            # Verify MipTables was instantiated with correct directory
            MockMipTables.assert_called_once_with(mip_tables_dir)

            # Verify the cache was updated
            assert CMIP6Check._CMIP6Check__cache.mip_tables == mock_mip_tables


class TestCMIP6CheckMakeResult:
    """Tests for CMIP6Check._make_result classmethod."""

    def test_make_result_creates_result_object(self):
        """Test _make_result creates a Result object with correct parameters."""
        level = BaseCheck.HIGH
        score = 5
        out_of = 10
        name = "Test Check"
        messages = ["Message 1", "Message 2"]

        result = CMIP6Check._make_result(level, score, out_of, name, messages)

        # Verify result is a Result instance
        assert isinstance(result, Result)
        assert result.value == (score, out_of)
        assert result.name == name
        assert result.msgs == messages


class TestCMIP6CheckGenerateAttributeDictionary:
    """Tests for CMIP6Check._generate_attribute_dictionary method."""

    def test_generate_attribute_dictionary_success(self):
        """Test _generate_attribute_dictionary with all attributes present."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Mock getncattr to return specific values
        def mock_getncattr(attr_name, netcdf_file):
            attr_values = {
                "forcing_index": "1",
                "realization_index": "2",
                "initialization_index": "3",
                "physics_index": "4",
                "experiment_id": "piControl",
                "sub_experiment_id": "none",
                "variant_label": "r1i1p1f1",
                "mip_era": "CMIP6",
                "source_id": "HadGEM3-GC31-LL",
                "institution_id": "MOHC",
                "table_id": "Amon",
                "variable_id": "tas",
                "further_info_url": "https://example.com"
            }
            return attr_values[attr_name]

        mock_global_attributes_cache.getncattr = Mock(side_effect=mock_getncattr)

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)
        mock_netcdf = Mock()

        attr_dict = checker._generate_attribute_dictionary(mock_netcdf)

        # Verify all attributes are in the dictionary
        assert attr_dict["forcing_index"] == "1"
        assert attr_dict["realization_index"] == "2"
        assert attr_dict["initialization_index"] == "3"
        assert attr_dict["physics_index"] == "4"
        assert attr_dict["experiment_id"] == "piControl"
        assert attr_dict["sub_experiment_id"] == "none"
        assert attr_dict["variant_label"] == "r1i1p1f1"
        assert attr_dict["mip_era"] == "CMIP6"
        assert attr_dict["source_id"] == "HadGEM3-GC31-LL"
        assert attr_dict["institution_id"] == "MOHC"
        assert attr_dict["table_id"] == "Amon"
        assert attr_dict["variable_id"] == "tas"
        assert attr_dict["further_info_url"] == "https://example.com"

    def test_generate_attribute_dictionary_with_missing_attributes(self):
        """Test _generate_attribute_dictionary when some attributes are missing."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Mock getncattr to raise AttributeError for some attributes
        def mock_getncattr(attr_name, netcdf_file):
            if attr_name in ["forcing_index", "realization_index"]:
                raise AttributeError(f"Attribute {attr_name} not found")
            return "value"

        mock_global_attributes_cache.getncattr = Mock(side_effect=mock_getncattr)

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)
        mock_netcdf = Mock()

        attr_dict = checker._generate_attribute_dictionary(mock_netcdf)

        # Verify missing attributes are None
        assert attr_dict["forcing_index"] is None
        assert attr_dict["realization_index"] is None

        # Verify error messages were added
        assert "Cannot retrieve global attribute forcing_index" in checker.error_messages
        assert "Cannot retrieve global attribute realization_index" in checker.error_messages


class TestCMIP6CheckAddErrorMessage:
    """Tests for CMIP6Check._add_error_message method."""

    def test_add_error_message_single(self):
        """Test _add_error_message adds a single message."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)

        # Initially no messages
        assert len(checker.error_messages) == 0

        # Add a message
        checker._add_error_message("Error message 1")

        # Verify message was added
        assert len(checker.error_messages) == 1
        assert checker.error_messages[0] == "Error message 1"

    def test_add_error_message_multiple(self):
        """Test _add_error_message can be called multiple times."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)

        # Add multiple messages
        checker._add_error_message("Error message 1")
        checker._add_error_message("Error message 2")
        checker._add_error_message("Error message 3")

        # Verify all messages were added in order
        assert len(checker.error_messages) == 3
        assert checker.error_messages[0] == "Error message 1"
        assert checker.error_messages[1] == "Error message 2"
        assert checker.error_messages[2] == "Error message 3"


class TestCMIP6CheckAddErrorMessages:
    """Tests for CMIP6Check._add_error_messages method."""

    def test_add_error_messages_empty_list(self):
        """Test _add_error_messages with empty list."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)

        # Add empty list
        checker._add_error_messages([])

        # Verify no messages were added
        assert len(checker.error_messages) == 0

    def test_add_error_messages_multiple(self):
        """Test _add_error_messages with multiple messages."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)

        # Add multiple messages at once
        new_messages = ["Error 1", "Error 2", "Error 3"]
        checker._add_error_messages(new_messages)

        # Verify all messages were added
        assert len(checker.error_messages) == 3
        assert checker.error_messages == new_messages

    def test_add_error_messages_extends_existing(self):
        """Test _add_error_messages extends existing messages."""
        mock_request = Mock()
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        checker = CMIP6Check(config=config)

        # Add initial messages
        checker._add_error_message("Initial error")

        # Add more messages
        new_messages = ["Error 1", "Error 2"]
        checker._add_error_messages(new_messages)

        # Verify all messages are present
        assert len(checker.error_messages) == 3
        assert checker.error_messages[0] == "Initial error"
        assert checker.error_messages[1] == "Error 1"
        assert checker.error_messages[2] == "Error 2"


class TestCMIP6CheckGlobalAttributes:
    """Tests for CMIP6Check.check_global_attributes method."""

    def test_check_global_attributes_success(self):
        """Test check_global_attributes with all valid attributes."""
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Mock getncattr to return valid values
        def mock_getncattr(attr_name, netcdf_file):
            attr_values = {
                "forcing_index": "1",
                "realization_index": "2",
                "initialization_index": "3",
                "physics_index": "4",
                "experiment_id": "piControl",
                "sub_experiment_id": "none",
                "variant_label": "r1i1p1f1",
                "mip_era": "CMIP6",
                "source_id": "HadGEM3-GC31-LL",
                "institution_id": "MOHC",
                "table_id": "Amon",
                "variable_id": "tas",
                "further_info_url": "https://example.com"
            }
            return attr_values.get(attr_name, "default")

        mock_global_attributes_cache.getncattr = Mock(side_effect=mock_getncattr)

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache
        CMIP6Check._CMIP6Check__cache.request = mock_request

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        # Mock all check tasks to return empty messages
        with patch('cdds.qc.plugins.cmip6.CVAttributesCheckTask') as MockCVTask, \
             patch('cdds.qc.plugins.cmip6.RunIndexAttributesCheckTask') as MockRunTask, \
             patch('cdds.qc.plugins.cmip6.MandatoryTextAttributesCheckTask') as MockMandTask, \
             patch('cdds.qc.plugins.cmip6.OptionalTextAttributesCheckTask') as MockOptTask, \
             patch('cdds.qc.plugins.cmip6.StringAttributesCheckTask') as MockStrTask, \
             patch('cdds.qc.plugins.cmip6.VariableAttributesCheckTask') as MockVarTask, \
             patch('cdds.qc.plugins.cmip6.ComplexAttributesCheckTask') as MockComplexTask, \
             patch('cdds.qc.plugins.cmip6.OrphanAttributesCheckTask') as MockOrphanTask, \
             patch('cdds.qc.plugins.cmip6.UserParentAttributesCheckTask') as MockParentTask, \
             patch('cdds.qc.plugins.cmip6.ParentConsistencyCheckTask') as MockConsistTask:

            # Create mock instances with empty messages
            for MockTask in [MockCVTask, MockRunTask, MockMandTask, MockOptTask, MockStrTask,
                             MockVarTask, MockComplexTask, MockOrphanTask, MockParentTask, MockConsistTask]:
                mock_instance = Mock()
                mock_instance.messages = []
                mock_instance.relax_cmor.return_value = mock_instance
                MockTask.return_value = mock_instance

            checker = CMIP6Check(config=config)
            mock_netcdf = Mock()

            result = checker.check_global_attributes(mock_netcdf)

            # Verify result is correct
            assert isinstance(result, Result)
            assert result.value == (1, 1)  # score 1 out of 1
            assert result.name == "Global attributes check"
            assert result.msgs == []

    def test_check_global_attributes_with_errors(self):
        """Test check_global_attributes with validation errors."""
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Mock getncattr to return valid values
        def mock_getncattr(attr_name, netcdf_file):
            return "value"

        mock_global_attributes_cache.getncattr = Mock(side_effect=mock_getncattr)

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache
        CMIP6Check._CMIP6Check__cache.request = mock_request

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        # Mock check tasks with some error messages
        with patch('cdds.qc.plugins.cmip6.CVAttributesCheckTask') as MockCVTask, \
             patch('cdds.qc.plugins.cmip6.RunIndexAttributesCheckTask') as MockRunTask, \
             patch('cdds.qc.plugins.cmip6.MandatoryTextAttributesCheckTask') as MockMandTask, \
             patch('cdds.qc.plugins.cmip6.OptionalTextAttributesCheckTask') as MockOptTask, \
             patch('cdds.qc.plugins.cmip6.StringAttributesCheckTask') as MockStrTask, \
             patch('cdds.qc.plugins.cmip6.VariableAttributesCheckTask') as MockVarTask, \
             patch('cdds.qc.plugins.cmip6.ComplexAttributesCheckTask') as MockComplexTask, \
             patch('cdds.qc.plugins.cmip6.OrphanAttributesCheckTask') as MockOrphanTask, \
             patch('cdds.qc.plugins.cmip6.UserParentAttributesCheckTask') as MockParentTask, \
             patch('cdds.qc.plugins.cmip6.ParentConsistencyCheckTask') as MockConsistTask:

            # Create mock instances with some error messages
            for i, MockTask in enumerate([MockCVTask, MockRunTask, MockMandTask, MockOptTask, MockStrTask,
                                          MockVarTask, MockComplexTask, MockOrphanTask, MockParentTask, MockConsistTask]):
                mock_instance = Mock()
                if i == 0:  # First task has errors
                    mock_instance.messages = ["CV validation error"]
                else:
                    mock_instance.messages = []
                mock_instance.relax_cmor.return_value = mock_instance
                MockTask.return_value = mock_instance

            checker = CMIP6Check(config=config)
            mock_netcdf = Mock()

            result = checker.check_global_attributes(mock_netcdf)

            # Verify result shows failure
            assert isinstance(result, Result)
            assert result.value == (0, 1)  # score 0 out of 1
            assert result.name == "Global attributes check"
            assert "CV validation error" in result.msgs

    def test_check_global_attributes_relaxed_cmor(self):
        """Test check_global_attributes with relaxed_cmor=True skips ParentConsistencyCheckTask."""
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = True
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Mock getncattr
        mock_global_attributes_cache.getncattr = Mock(return_value="value")

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache
        CMIP6Check._CMIP6Check__cache.request = mock_request

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": True,
            "global_attributes_cache": mock_global_attributes_cache
        }

        with patch('cdds.qc.plugins.cmip6.CVAttributesCheckTask') as MockCVTask, \
             patch('cdds.qc.plugins.cmip6.RunIndexAttributesCheckTask') as MockRunTask, \
             patch('cdds.qc.plugins.cmip6.MandatoryTextAttributesCheckTask') as MockMandTask, \
             patch('cdds.qc.plugins.cmip6.OptionalTextAttributesCheckTask') as MockOptTask, \
             patch('cdds.qc.plugins.cmip6.StringAttributesCheckTask') as MockStrTask, \
             patch('cdds.qc.plugins.cmip6.VariableAttributesCheckTask') as MockVarTask, \
             patch('cdds.qc.plugins.cmip6.ComplexAttributesCheckTask') as MockComplexTask, \
             patch('cdds.qc.plugins.cmip6.OrphanAttributesCheckTask') as MockOrphanTask, \
             patch('cdds.qc.plugins.cmip6.UserParentAttributesCheckTask') as MockParentTask, \
             patch('cdds.qc.plugins.cmip6.ParentConsistencyCheckTask') as MockConsistTask:

            # Create mock instances
            for MockTask in [MockCVTask, MockRunTask, MockMandTask, MockOptTask, MockStrTask,
                             MockVarTask, MockComplexTask, MockOrphanTask, MockParentTask]:
                mock_instance = Mock()
                mock_instance.messages = []
                mock_instance.relax_cmor.return_value = mock_instance
                MockTask.return_value = mock_instance

            # ParentConsistencyCheckTask should not be instantiated
            mock_consist_instance = Mock()
            mock_consist_instance.messages = []
            MockConsistTask.return_value = mock_consist_instance

            checker = CMIP6Check(config=config)
            mock_netcdf = Mock()

            result = checker.check_global_attributes(mock_netcdf)

            # ParentConsistencyCheckTask should not be called when relaxed_cmor is True
            MockConsistTask.assert_not_called()

    def test_check_global_attributes_resets_messages(self):
        """Test that check_global_attributes resets messages on each call."""
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cv_validator = Mock(spec=Cmip6CVValidator)
        mock_mip_tables = Mock(spec=MipTables)
        mock_global_attributes_cache = Mock()

        # Mock getncattr
        mock_global_attributes_cache.getncattr = Mock(return_value="value")

        # Pre-populate cache
        CMIP6Check._CMIP6Check__cache.cv_validator = mock_cv_validator
        CMIP6Check._CMIP6Check__cache.mip_tables = mock_mip_tables
        CMIP6Check._CMIP6Check__cache.global_attributes = mock_global_attributes_cache
        CMIP6Check._CMIP6Check__cache.request = mock_request

        config = {
            "request": mock_request,
            "cv_location": "/fake/cv/location",
            "mip_tables_dir": "/fake/mip/tables",
            "relaxed_cmor": False,
            "global_attributes_cache": mock_global_attributes_cache
        }

        with patch('cdds.qc.plugins.cmip6.CVAttributesCheckTask') as MockCVTask, \
             patch('cdds.qc.plugins.cmip6.RunIndexAttributesCheckTask') as MockRunTask, \
             patch('cdds.qc.plugins.cmip6.MandatoryTextAttributesCheckTask') as MockMandTask, \
             patch('cdds.qc.plugins.cmip6.OptionalTextAttributesCheckTask') as MockOptTask, \
             patch('cdds.qc.plugins.cmip6.StringAttributesCheckTask') as MockStrTask, \
             patch('cdds.qc.plugins.cmip6.VariableAttributesCheckTask') as MockVarTask, \
             patch('cdds.qc.plugins.cmip6.ComplexAttributesCheckTask') as MockComplexTask, \
             patch('cdds.qc.plugins.cmip6.OrphanAttributesCheckTask') as MockOrphanTask, \
             patch('cdds.qc.plugins.cmip6.UserParentAttributesCheckTask') as MockParentTask, \
             patch('cdds.qc.plugins.cmip6.ParentConsistencyCheckTask') as MockConsistTask:

            # Create mock instances with empty messages
            for MockTask in [MockCVTask, MockRunTask, MockMandTask, MockOptTask, MockStrTask,
                             MockVarTask, MockComplexTask, MockOrphanTask, MockParentTask, MockConsistTask]:
                mock_instance = Mock()
                mock_instance.messages = []
                mock_instance.relax_cmor.return_value = mock_instance
                MockTask.return_value = mock_instance

            checker = CMIP6Check(config=config)

            # Add some messages manually
            checker._CMIP6Check__messages.append("Old message")
            assert len(checker.error_messages) == 1

            mock_netcdf = Mock()

            # Call check_global_attributes
            result = checker.check_global_attributes(mock_netcdf)

            # Messages should be reset (empty because no tasks added messages)
            assert len(checker.error_messages) == 0
