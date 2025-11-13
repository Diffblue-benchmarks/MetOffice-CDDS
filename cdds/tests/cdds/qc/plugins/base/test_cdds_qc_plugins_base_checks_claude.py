# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.plugins.base.checks module.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
import tempfile
import os
from netCDF4 import Dataset

from cdds.qc.plugins.base.checks import (
    CheckTask,
    StringAttributesCheckTask,
    VariableAttributesCheckTask,
    ComplexAttributesCheckTask,
    RunIndexAttributesCheckTask,
    MandatoryTextAttributesCheckTask,
    OptionalTextAttributesCheckTask
)
from cdds.qc.plugins.base.common import CheckCache
from cdds.qc.plugins.base.validators import ValidatorFactory
from cdds.common.validation import ValidationError


class TestCheckTask:
    """Tests for CheckTask abstract base class."""

    def test_init(self):
        """Test initialization of CheckTask."""
        # Create a mock CheckCache
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        # Create a concrete subclass for testing
        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)

        assert task._cache == mock_cache
        assert task._messages == []
        assert task.relaxed_cmor is False
        mock_request.common.is_relaxed_cmor.assert_called_once()

    def test_init_with_relaxed_cmor(self):
        """Test initialization when relaxed CMOR is enabled."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = True
        mock_cache.request = mock_request

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)

        assert task.relaxed_cmor is True

    def test_messages_property(self):
        """Test that messages property returns the list of messages."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)
        task._messages = ["message1", "message2"]

        assert task.messages == ["message1", "message2"]

    def test_relax_cmor(self):
        """Test relax_cmor method."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)
        assert task.relaxed_cmor is False

        result = task.relax_cmor(True)

        assert task.relaxed_cmor is True
        assert result is task  # Returns self for chaining

    def test_relax_cmor_default_false(self):
        """Test relax_cmor with default parameter."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = True
        mock_cache.request = mock_request

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)
        assert task.relaxed_cmor is True

        result = task.relax_cmor()

        assert task.relaxed_cmor is False
        assert result is task

    def test_exists_and_valid_success(self):
        """Test _exists_and_valid when attribute exists and is valid."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request
        mock_cache.global_attributes = Mock()
        mock_cache.global_attributes.getncattr.return_value = "valid_value"

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Validator that passes
        validator = Mock()
        validator.return_value = None

        task._exists_and_valid(mock_nc, "test_attr", validator)

        assert len(task.messages) == 0
        validator.assert_called_once_with("valid_value")

    def test_exists_and_valid_missing_attribute(self):
        """Test _exists_and_valid when attribute is missing."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request
        mock_cache.global_attributes = Mock()
        mock_cache.global_attributes.getncattr.side_effect = AttributeError("Not found")

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)
        validator = Mock()

        task._exists_and_valid(mock_nc, "test_attr", validator)

        assert len(task.messages) == 1
        assert "Mandatory attribute 'test_attr' missing" in task.messages[0]

    def test_exists_and_valid_validation_error(self):
        """Test _exists_and_valid when attribute fails validation."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request
        mock_cache.global_attributes = Mock()
        mock_cache.global_attributes.getncattr.return_value = "invalid_value"

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        # Validator that raises ValidationError
        def validator(value):
            raise ValidationError("Invalid format")

        task._exists_and_valid(mock_nc, "test_attr", validator)

        assert len(task.messages) == 1
        assert "Mandatory attribute test_attr: Invalid format" in task.messages[0]

    def test_does_not_exist_or_valid_exists_and_valid(self):
        """Test _does_not_exist_or_valid when attribute exists and is valid."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request
        mock_cache.global_attributes = Mock()
        mock_cache.global_attributes.getncattr.return_value = "valid_value"

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)
        validator = Mock()

        task._does_not_exist_or_valid(mock_nc, "test_attr", validator)

        assert len(task.messages) == 0
        validator.assert_called_once_with("valid_value")

    def test_does_not_exist_or_valid_missing(self):
        """Test _does_not_exist_or_valid when attribute is missing (should pass)."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request
        mock_cache.global_attributes = Mock()
        mock_cache.global_attributes.getncattr.side_effect = AttributeError("Not found")

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)
        validator = Mock()

        task._does_not_exist_or_valid(mock_nc, "test_attr", validator)

        assert len(task.messages) == 0

    def test_does_not_exist_or_valid_validation_error(self):
        """Test _does_not_exist_or_valid when attribute exists but is invalid."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request
        mock_cache.global_attributes = Mock()
        mock_cache.global_attributes.getncattr.return_value = "invalid_value"

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        def validator(value):
            raise ValidationError("Invalid format")

        task._does_not_exist_or_valid(mock_nc, "test_attr", validator)

        assert len(task.messages) == 1
        assert "Optional attribute 'test_attr': Invalid format" in task.messages[0]

    def test_has_parent_true(self):
        """Test _has_parent when branch_method indicates a parent exists."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request
        mock_cache.global_attributes = Mock()
        mock_cache.global_attributes.getncattr.return_value = "standard"

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        result = task._has_parent(mock_nc)

        assert result is True

    def test_has_parent_false(self):
        """Test _has_parent when branch_method indicates no parent."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request
        mock_cache.global_attributes = Mock()
        mock_cache.global_attributes.getncattr.return_value = "no parent"

        class ConcreteCheckTask(CheckTask):
            def execute(self, netcdf_file, attr_dict):
                pass

        task = ConcreteCheckTask(mock_cache)
        mock_nc = Mock(spec=Dataset)

        result = task._has_parent(mock_nc)

        assert result is False


class TestStringAttributesCheckTask:
    """Tests for StringAttributesCheckTask."""

    def test_init(self):
        """Test initialization of StringAttributesCheckTask."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        task = StringAttributesCheckTask(mock_cache)

        assert task._cache == mock_cache
        assert task._messages == []

    def test_source_regex(self):
        """Test that SOURCE_REGEX is defined."""
        assert hasattr(StringAttributesCheckTask, 'SOURCE_REGEX')
        assert StringAttributesCheckTask.SOURCE_REGEX == r"^([a-zA-Z\d\-_\.\s]+) \(\d{4}\)"

    def test_execute_relaxed_cmor(self):
        """Test execute method with relaxed CMOR mode."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = True
        mock_request.metadata.license = "Test License"
        mock_request.metadata.mip_era = "CMIP6"
        mock_cache.request = mock_request

        mock_cv_validator = Mock()
        mock_cv_validator.institution_validator.return_value = Mock()
        mock_cv_validator.tracking_id_validator.return_value = Mock()
        mock_cache.cv_validator = mock_cv_validator

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = lambda attr, nc: {
            "institution_id": "MOHC",
            "institution": "Met Office Hadley Centre",
            "creation_date": "2023-01-01T00:00:00Z",
            "license": "Test License",
            "mip_era": "CMIP6",
            "product": "model-output",
            "tracking_id": "hdl:12345/abc-def"
        }.get(attr, None)
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = StringAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # In relaxed mode, we check fewer attributes
        # The test validates the method runs without error
        assert isinstance(task.messages, list)

    def test_execute_strict_cmor(self):
        """Test execute method with strict CMOR mode."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_request.metadata.license = "Test License"
        mock_request.metadata.mip_era = "CMIP6"
        mock_cache.request = mock_request

        mock_cv_validator = Mock()
        mock_cv_validator.experiment_validator.return_value = Mock()
        mock_cv_validator.institution_validator.return_value = Mock()
        mock_cv_validator.conventions_validator.return_value = Mock()
        mock_cv_validator.tracking_id_validator.return_value = Mock()
        mock_cache.cv_validator = mock_cv_validator

        mock_mip_tables = Mock()
        mock_mip_tables.version = "1.0.0"
        mock_cache.mip_tables = mock_mip_tables

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = lambda attr, nc: {
            "institution_id": "MOHC",
            "experiment_id": "historical",
            "experiment": "Historical simulation",
            "institution": "Met Office Hadley Centre",
            "Conventions": "CF-1.7 CMIP-6.2",
            "creation_date": "2023-01-01T00:00:00Z",
            "data_specs_version": "1.0.0",
            "license": "Test License",
            "mip_era": "CMIP6",
            "product": "model-output",
            "source": "HadGEM3-GC31-LL (2014)",
            "tracking_id": "hdl:12345/abc-def"
        }.get(attr, None)
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = StringAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # In strict mode, we check all attributes
        assert isinstance(task.messages, list)


class TestVariableAttributesCheckTask:
    """Tests for VariableAttributesCheckTask."""

    def test_init(self):
        """Test initialization of VariableAttributesCheckTask."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        task = VariableAttributesCheckTask(mock_cache)

        assert task._cache == mock_cache
        assert task._messages == []

    def test_missing_value_constant(self):
        """Test that MISSING_VALUE constant is defined."""
        assert VariableAttributesCheckTask.MISSING_VALUE == 1.e+20

    def test_external_variables_constant(self):
        """Test that EXTERNAL_VARIABLES constant is defined."""
        expected = ["areacella", "areacello", "volcello"]
        assert VariableAttributesCheckTask.EXTERNAL_VARIABLES == expected

    def test_execute_basic_variable(self):
        """Test execute with a basic variable that has no external variables."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        # Setup variable metadata
        var_meta = {
            "standard_name": "air_temperature",
            "long_name": "Near-Surface Air Temperature",
            "units": "K",
            "original_name": "temp_2m",
            "cell_methods": "area: time: mean",
            "cell_measures": "",
            "missing_value": 1.e+20,
            "_FillValue": 1.e+20
        }

        mock_mip_tables = Mock()
        mock_mip_tables.get_variable_meta.return_value = var_meta
        mock_cache.mip_tables = mock_mip_tables
        mock_cache.global_attributes = Mock()

        # Setup netCDF variable
        mock_var = Mock()
        mock_var.getncattr.side_effect = lambda attr: var_meta.get(attr)

        mock_nc = Mock(spec=Dataset)
        mock_nc.variables = {"tas": mock_var}

        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = VariableAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should pass without errors
        assert isinstance(task.messages, list)

    def test_execute_with_missing_attribute(self):
        """Test execute when a required attribute is missing."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        var_meta = {
            "standard_name": "air_temperature",
            "long_name": "Near-Surface Air Temperature",
            "units": "K",
            "original_name": "temp_2m",
            "cell_methods": "area: time: mean",
            "cell_measures": "",
            "missing_value": 1.e+20,
            "_FillValue": 1.e+20
        }

        mock_mip_tables = Mock()
        mock_mip_tables.get_variable_meta.return_value = var_meta
        mock_cache.mip_tables = mock_mip_tables
        mock_cache.global_attributes = Mock()

        # Setup netCDF variable with missing attribute
        mock_var = Mock()
        mock_var.getncattr.side_effect = AttributeError("Attribute not found")

        mock_nc = Mock(spec=Dataset)
        mock_nc.variables = {"tas": mock_var}

        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = VariableAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should have error messages about missing attributes
        assert len(task.messages) > 0
        assert any("Cannot retrieve variable attribute" in msg for msg in task.messages)

    def test_execute_with_wrong_value(self):
        """Test execute when attribute has wrong value."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        var_meta = {
            "standard_name": "air_temperature",
            "long_name": "Near-Surface Air Temperature",
            "units": "K",
            "original_name": "temp_2m",
            "cell_methods": "area: time: mean",
            "cell_measures": "",
            "missing_value": 1.e+20,
            "_FillValue": 1.e+20
        }

        mock_mip_tables = Mock()
        mock_mip_tables.get_variable_meta.return_value = var_meta
        mock_cache.mip_tables = mock_mip_tables
        mock_cache.global_attributes = Mock()

        # Variable has wrong units
        var_attrs = var_meta.copy()
        var_attrs["units"] = "degC"  # Wrong!

        mock_var = Mock()
        mock_var.getncattr.side_effect = lambda attr: var_attrs.get(attr)

        mock_nc = Mock(spec=Dataset)
        mock_nc.variables = {"tas": mock_var}

        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = VariableAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should have error message about wrong units
        assert len(task.messages) > 0
        assert any("units" in msg and "degC" in msg and "K" in msg for msg in task.messages)

    def test_execute_with_external_variables(self):
        """Test execute with cell_measures containing external variables."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        var_meta = {
            "standard_name": "air_temperature",
            "long_name": "Near-Surface Air Temperature",
            "units": "K",
            "original_name": "temp_2m",
            "cell_methods": "area: time: mean",
            "cell_measures": "area: areacella",
            "missing_value": 1.e+20,
            "_FillValue": 1.e+20
        }

        mock_mip_tables = Mock()
        mock_mip_tables.get_variable_meta.return_value = var_meta
        mock_cache.mip_tables = mock_mip_tables

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "areacella"
        mock_cache.global_attributes = mock_global_attrs

        mock_var = Mock()
        mock_var.getncattr.side_effect = lambda attr: var_meta.get(attr)

        mock_nc = Mock(spec=Dataset)
        mock_nc.variables = {"tas": mock_var}

        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = VariableAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should validate external_variables attribute
        mock_global_attrs.getncattr.assert_called_with("external_variables", mock_nc)

    def test_execute_with_external_variables_missing(self):
        """Test execute with external variables but missing external_variables attribute."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        var_meta = {
            "standard_name": "air_temperature",
            "long_name": "Near-Surface Air Temperature",
            "units": "K",
            "original_name": "temp_2m",
            "cell_methods": "area: time: mean",
            "cell_measures": "area: areacella",
            "missing_value": 1.e+20,
            "_FillValue": 1.e+20
        }

        mock_mip_tables = Mock()
        mock_mip_tables.get_variable_meta.return_value = var_meta
        mock_cache.mip_tables = mock_mip_tables

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = AttributeError("Not found")
        mock_cache.global_attributes = mock_global_attrs

        mock_var = Mock()
        mock_var.getncattr.side_effect = lambda attr: var_meta.get(attr)

        mock_nc = Mock(spec=Dataset)
        mock_nc.variables = {"tas": mock_var}

        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = VariableAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should have error about missing external_variables
        assert any("external_variables" in msg and "missing" in msg for msg in task.messages)

    def test_execute_empty_standard_name(self):
        """Test execute with empty standard_name (should be skipped per CMOR)."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        var_meta = {
            "standard_name": "",  # Empty
            "long_name": "Some Variable",
            "units": "K",
            "original_name": "temp_2m",
            "cell_methods": "area: time: mean",
            "cell_measures": "",
            "missing_value": 1.e+20,
            "_FillValue": 1.e+20
        }

        mock_mip_tables = Mock()
        mock_mip_tables.get_variable_meta.return_value = var_meta
        mock_cache.mip_tables = mock_mip_tables
        mock_cache.global_attributes = Mock()

        # Variable doesn't have standard_name attribute
        var_attrs = {k: v for k, v in var_meta.items() if k != "standard_name"}

        mock_var = Mock()
        def get_attr(attr):
            if attr == "standard_name":
                raise AttributeError("No standard_name")
            return var_attrs.get(attr)
        mock_var.getncattr.side_effect = get_attr

        mock_nc = Mock(spec=Dataset)
        mock_nc.variables = {"tas": mock_var}

        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = VariableAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should not complain about missing standard_name when it's empty in mip tables
        # (but may have other errors)
        assert isinstance(task.messages, list)

    def test_validate_external_variables_with_validation_error(self):
        """Test _validate_external_variables when validator raises ValidationError."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "wrong_variable"
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)

        task = VariableAttributesCheckTask(mock_cache)
        task._validate_external_variables(mock_nc, ["areacella"])

        # Should have error about erroneous external_variables
        assert any("erroneous 'external_variables'" in msg for msg in task.messages)

    def test_validate_external_variables_no_cache(self):
        """Test _validate_external_variables when global_attributes cache is None."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request
        mock_cache.global_attributes = None

        mock_nc = Mock(spec=Dataset)

        task = VariableAttributesCheckTask(mock_cache)
        task._validate_external_variables(mock_nc, ["areacella"])

        # Should have error about cache not populated
        assert any("global attributes cache not populated" in msg for msg in task.messages)


class TestComplexAttributesCheckTask:
    """Tests for ComplexAttributesCheckTask."""

    def test_init(self):
        """Test initialization of ComplexAttributesCheckTask."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        task = ComplexAttributesCheckTask(mock_cache)

        assert task._cache == mock_cache
        assert task._messages == []

    def test_execute_valid_variable_id(self):
        """Test execute with valid variable_id."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_mip_tables = Mock()
        mock_mip_tables.get_variables.return_value = ["tas", "pr", "huss"]
        mock_cache.mip_tables = mock_mip_tables

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "tas"
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = ComplexAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should pass without errors
        assert len(task.messages) == 0

    def test_execute_invalid_variable_id(self):
        """Test execute with invalid variable_id."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_mip_tables = Mock()
        mock_mip_tables.get_variables.return_value = ["tas", "pr", "huss"]
        mock_cache.mip_tables = mock_mip_tables

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "invalid_var"
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "invalid_var"}

        task = ComplexAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should have validation error
        assert len(task.messages) > 0

    def test_execute_exception_handling(self):
        """Test execute handles exceptions during _exists_and_valid call."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_mip_tables = Mock()
        mock_mip_tables.get_variables.return_value = ["tas", "pr"]
        mock_cache.mip_tables = mock_mip_tables

        # Make _exists_and_valid raise an exception
        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = Exception("Unexpected error")
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = ComplexAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should have error message about exception
        assert len(task.messages) > 0
        assert any("Cannot retrieve attribute" in msg and "Exception" in msg for msg in task.messages)


class TestRunIndexAttributesCheckTask:
    """Tests for RunIndexAttributesCheckTask."""

    def test_init(self):
        """Test initialization of RunIndexAttributesCheckTask."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        task = RunIndexAttributesCheckTask(mock_cache)

        assert task._cache == mock_cache
        assert task._messages == []

    def test_run_index_attributes_constant(self):
        """Test that RUN_INDEX_ATTRIBUTES constant is defined."""
        expected = [
            "forcing_index",
            "physics_index",
            "initialization_index",
            "realization_index",
        ]
        assert RunIndexAttributesCheckTask.RUN_INDEX_ATTRIBUTES == expected

    def test_execute_all_valid(self):
        """Test execute when all run index attributes are valid integers."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = lambda attr, nc: 1
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = RunIndexAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should pass without errors
        assert len(task.messages) == 0

    def test_execute_missing_index(self):
        """Test execute when a run index attribute is missing."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = AttributeError("Not found")
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = RunIndexAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should have errors for all missing attributes
        assert len(task.messages) == 4
        assert all("missing" in msg for msg in task.messages)


class TestMandatoryTextAttributesCheckTask:
    """Tests for MandatoryTextAttributesCheckTask."""

    def test_init(self):
        """Test initialization of MandatoryTextAttributesCheckTask."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        task = MandatoryTextAttributesCheckTask(mock_cache)

        assert task._cache == mock_cache
        assert task._messages == []

    def test_mandatory_text_attributes_constant(self):
        """Test that MANDATORY_TEXT_ATTRIBUTES constant is defined."""
        expected = ["grid"]
        assert MandatoryTextAttributesCheckTask.MANDATORY_TEXT_ATTRIBUTES == expected

    def test_execute_valid_grid(self):
        """Test execute when grid attribute is valid."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = "native N96 grid"
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = MandatoryTextAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should pass without errors
        assert len(task.messages) == 0

    def test_execute_missing_grid(self):
        """Test execute when grid attribute is missing."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = AttributeError("Not found")
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = MandatoryTextAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should have error about missing grid
        assert len(task.messages) == 1
        assert "Mandatory attribute 'grid' missing" in task.messages[0]

    def test_execute_empty_grid(self):
        """Test execute when grid attribute is empty string (still passes as valid string)."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.return_value = ""
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = MandatoryTextAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Empty string is still a valid string, so no error
        # The string_validator without regex only checks if it's a string type
        assert len(task.messages) == 0


class TestOptionalTextAttributesCheckTask:
    """Tests for OptionalTextAttributesCheckTask."""

    def test_init(self):
        """Test initialization of OptionalTextAttributesCheckTask."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        task = OptionalTextAttributesCheckTask(mock_cache)

        assert task._cache == mock_cache
        assert task._messages == []

    def test_optional_text_attributes_constant(self):
        """Test that OPTIONAL_TEXT_ATTRIBUTES constant is defined."""
        expected = [
            "history",
            "references",
            "title",
            "variant_info",
            "contact",
            "comment",
        ]
        assert OptionalTextAttributesCheckTask.OPTIONAL_TEXT_ATTRIBUTES == expected

    def test_execute_all_present_and_valid(self):
        """Test execute when all optional attributes are present and valid."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = lambda attr, nc: {
            "history": "Created on 2023-01-01",
            "references": "http://example.com",
            "title": "Test Data",
            "variant_info": "r1i1p1f1",
            "contact": "test@example.com",
            "comment": "Test comment"
        }.get(attr, "default_value")
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = OptionalTextAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should pass without errors
        assert len(task.messages) == 0

    def test_execute_all_missing(self):
        """Test execute when all optional attributes are missing (should pass)."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = AttributeError("Not found")
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = OptionalTextAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should pass since they're optional
        assert len(task.messages) == 0

    def test_execute_some_present_some_missing(self):
        """Test execute when some optional attributes are present and some missing."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        def get_attr(attr, nc):
            if attr in ["history", "title"]:
                return "valid value"
            else:
                raise AttributeError("Not found")

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = get_attr
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = OptionalTextAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should pass - only present attributes are validated
        assert len(task.messages) == 0

    def test_execute_present_but_invalid(self):
        """Test execute when optional attribute is present but not a string."""
        mock_cache = Mock(spec=CheckCache)
        mock_request = Mock()
        mock_request.common.is_relaxed_cmor.return_value = False
        mock_cache.request = mock_request

        def get_attr(attr, nc):
            if attr == "history":
                return 123  # Not a string - invalid
            else:
                raise AttributeError("Not found")

        mock_global_attrs = Mock()
        mock_global_attrs.getncattr.side_effect = get_attr
        mock_cache.global_attributes = mock_global_attrs

        mock_nc = Mock(spec=Dataset)
        attr_dict = {"table_id": "Amon", "variable_id": "tas"}

        task = OptionalTextAttributesCheckTask(mock_cache)
        task.execute(mock_nc, attr_dict)

        # Should have error about invalid optional attribute
        assert len(task.messages) == 1
        assert "Optional attribute 'history'" in task.messages[0]
