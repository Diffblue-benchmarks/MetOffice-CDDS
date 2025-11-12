# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.data_request module.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from collections import defaultdict

from cdds.deprecated.data_request import (
    list_variables_for_experiment,
    get_data_request_variables,
    check_variable_model_data_request,
    check_data_request_changes,
    positive_is_compatible,
    calculate_priority,
    check_priority,
    calculate_ensemble_size
)
from cdds.data_request_interface.load import ExperimentNotFoundError
from cdds.prepare.constants import PRIORITY_UNSET, ALLOWED_POSITIVE
from cf_units import Unit


class TestListVariablesForExperiment:
    """Tests for list_variables_for_experiment function"""

    def test_list_variables_for_experiment_success(self):
        """Test successfully listing variables for an experiment"""
        # Create mock data request and variables
        mock_data_request = Mock()
        mock_data_request.version = "1.0.0"

        # Create mock variables
        var1 = Mock()
        var1.mip_table = "Amon"
        var1.variable_name = "tas"

        var2 = Mock()
        var2.mip_table = "Amon"
        var2.variable_name = "pr"

        var3 = Mock()
        var3.mip_table = "Omon"
        var3.variable_name = "tos"

        mock_variables = [var1, var2, var3]
        mock_metadata = {"experiment": "test_exp"}

        with patch('cdds.deprecated.data_request.retrieve_data_request_variables',
                   return_value=(mock_variables, mock_metadata)):
            result, metadata = list_variables_for_experiment(
                mock_data_request, "test_exp")

        # Check structure: dict with mip_table keys, each containing variables by name
        assert isinstance(result, dict)
        assert "Amon" in result
        assert "Omon" in result
        assert result["Amon"]["tas"] == var1
        assert result["Amon"]["pr"] == var2
        assert result["Omon"]["tos"] == var3
        assert metadata == mock_metadata

    def test_list_variables_for_experiment_with_fallback(self):
        """Test listing variables when primary experiment not found but fallback exists"""
        mock_data_request = Mock()
        mock_data_request.version = "1.0.0"

        var1 = Mock()
        var1.mip_table = "Amon"
        var1.variable_name = "tas"

        mock_variables = [var1]
        mock_metadata = {"experiment": "fallback_exp"}

        # First call raises ExperimentNotFoundError, second succeeds
        with patch('cdds.deprecated.data_request.retrieve_data_request_variables') as mock_retrieve:
            mock_retrieve.side_effect = [
                ExperimentNotFoundError("Not found"),
                (mock_variables, mock_metadata)
            ]

            result, metadata = list_variables_for_experiment(
                mock_data_request, "test_exp", fallback_experiment_id="fallback_exp")

        assert "Amon" in result
        assert result["Amon"]["tas"] == var1
        assert metadata == mock_metadata
        # Verify both calls were made
        assert mock_retrieve.call_count == 2

    def test_list_variables_for_experiment_no_fallback_raises(self):
        """Test that ExperimentNotFoundError is raised when no fallback provided"""
        mock_data_request = Mock()
        mock_data_request.version = "1.0.0"

        with patch('cdds.deprecated.data_request.retrieve_data_request_variables',
                   side_effect=ExperimentNotFoundError("Not found")):
            with pytest.raises(ExperimentNotFoundError):
                list_variables_for_experiment(mock_data_request, "test_exp")

    def test_list_variables_for_experiment_empty_result(self):
        """Test listing variables when no variables are found"""
        mock_data_request = Mock()
        mock_data_request.version = "1.0.0"

        mock_variables = []
        mock_metadata = {}

        with patch('cdds.deprecated.data_request.retrieve_data_request_variables',
                   return_value=(mock_variables, mock_metadata)):
            result, metadata = list_variables_for_experiment(
                mock_data_request, "test_exp")

        assert result == {}
        assert metadata == {}


class TestGetDataRequestVariables:
    """Tests for get_data_request_variables function"""

    def test_get_data_request_variables_success(self):
        """Test successfully getting data request variables"""
        mock_dr_vars = {"Amon": {"tas": Mock()}}
        mock_metadata = {"experiment": "test_exp"}

        with patch('cdds.deprecated.data_request.DataRequestWrapper') as mock_wrapper:
            with patch('cdds.deprecated.data_request.list_variables_for_experiment',
                       return_value=(mock_dr_vars, mock_metadata)):
                result, metadata = get_data_request_variables(
                    "1.0.0", "test_exp", "/fake/path")

        assert result == mock_dr_vars
        assert metadata == mock_metadata
        mock_wrapper.assert_called_once_with("1.0.0", "/fake/path")

    def test_get_data_request_variables_with_fallback(self):
        """Test getting data request variables with fallback experiment"""
        mock_dr_vars = {"Amon": {"tas": Mock()}}
        mock_metadata = {"experiment": "fallback_exp"}

        with patch('cdds.deprecated.data_request.DataRequestWrapper') as mock_wrapper:
            with patch('cdds.deprecated.data_request.list_variables_for_experiment',
                       return_value=(mock_dr_vars, mock_metadata)) as mock_list:
                result, metadata = get_data_request_variables(
                    "1.0.0", "test_exp", "/fake/path", fallback_experiment_id="fallback_exp")

        assert result == mock_dr_vars
        assert metadata == mock_metadata
        # Check that fallback was passed through
        mock_list.assert_called_once()
        call_args = mock_list.call_args
        assert call_args[0][2] == "fallback_exp"


class TestCheckVariableModelDataRequest:
    """Tests for check_variable_model_data_request function"""

    def test_check_variable_model_data_request_found(self):
        """Test finding a variable in model data request"""
        variable = Mock()
        variable.mip_table = "Amon"
        variable.variable_name = "tas"

        model_var = Mock()
        model_data_request_variables = {
            "Amon": {"tas": model_var}
        }
        comments = []

        result = check_variable_model_data_request(
            variable, model_data_request_variables, comments)

        assert result == model_var
        assert len(comments) == 0

    def test_check_variable_model_data_request_variable_not_found(self):
        """Test when variable not found in model data request"""
        variable = Mock()
        variable.mip_table = "Amon"
        variable.variable_name = "tas"

        model_data_request_variables = {
            "Amon": {"pr": Mock()}  # Different variable
        }
        comments = []

        result = check_variable_model_data_request(
            variable, model_data_request_variables, comments)

        assert result is None
        assert len(comments) == 1
        assert 'Variable "Amon/tas" not found' in comments[0]

    def test_check_variable_model_data_request_table_not_found(self):
        """Test when MIP table not found in model data request"""
        variable = Mock()
        variable.mip_table = "Amon"
        variable.variable_name = "tas"

        model_data_request_variables = {
            "Omon": {"tos": Mock()}  # Different table
        }
        comments = []

        result = check_variable_model_data_request(
            variable, model_data_request_variables, comments)

        assert result is None
        assert len(comments) == 1
        assert 'MIP table "Amon" not found' in comments[0]


class TestCheckDataRequestChanges:
    """Tests for check_data_request_changes function"""

    def test_check_data_request_changes_no_model_variable(self):
        """Test when model_variable is None"""
        variable = Mock()
        comments = []

        result = check_data_request_changes(variable, None, None, comments)

        assert result is False
        assert len(comments) == 0

    def test_check_data_request_changes_no_differences(self):
        """Test when there are no differences between variables"""
        variable = Mock()
        model_variable = Mock()
        mapping = None
        comments = []

        with patch('cdds.deprecated.data_request.describe_differences',
                   return_value={}):
            result = check_data_request_changes(
                variable, model_variable, mapping, comments)

        assert result is False
        assert len(comments) == 0

    def test_check_data_request_changes_critical_field_changed(self):
        """Test when a critical field has changed"""
        variable = Mock()
        variable.mip_table = "Amon"
        variable.variable_name = "tas"
        model_variable = Mock()
        model_variable.data_request = Mock()
        model_variable.data_request.version = "1.0.0"
        variable.data_request = Mock()
        variable.data_request.version = "2.0.0"

        mapping = None
        comments = []

        differences = {
            'cell_methods': ('old_value', 'new_value')
        }

        with patch('cdds.deprecated.data_request.describe_differences',
                   return_value=differences):
            result = check_data_request_changes(
                variable, model_variable, mapping, comments)

        assert result is True
        assert len(comments) == 1
        assert 'cell_methods' in comments[0]
        assert 'has changed' in comments[0]

    def test_check_data_request_changes_with_mapping_dimensions_match(self):
        """Test when mapping exists and dimensions match"""
        variable = Mock()
        variable.dimensions = ['lat', 'lon', 'time']
        variable.positive = 'up'
        variable.units = 'K'
        variable.mip_table = "Amon"
        variable.variable_name = "tas"

        model_variable = Mock()
        model_variable.data_request = Mock()
        model_variable.data_request.version = "1.0.0"
        variable.data_request = Mock()
        variable.data_request.version = "2.0.0"

        mapping = Mock()
        mapping.dimension = ['lat', 'lon', 'time']
        mapping.positive = 'up'
        mapping.units = 'K'

        comments = []

        # Return a difference in a non-critical field (not in CRITICAL_FIELDS)
        differences = {
            'some_other_field': ('old', 'new')
        }

        with patch('cdds.deprecated.data_request.describe_differences',
                   return_value=differences):
            result = check_data_request_changes(
                variable, model_variable, mapping, comments)

        # Should be False since no critical fields changed
        assert result is False
        assert len(comments) == 0

    def test_check_data_request_changes_with_mapping_units_incompatible(self):
        """Test when mapping exists but units are incompatible"""
        variable = Mock()
        variable.dimensions = ['lat', 'lon', 'time']
        variable.positive = 'up'
        variable.units = 'kg'
        variable.mip_table = "Amon"
        variable.variable_name = "tas"

        model_variable = Mock()
        model_variable.data_request = Mock()
        model_variable.data_request.version = "1.0.0"
        variable.data_request = Mock()
        variable.data_request.version = "2.0.0"

        mapping = Mock()
        mapping.dimension = ['lat', 'lon', 'time']
        mapping.positive = 'up'
        mapping.units = 'K'  # Temperature units, incompatible with kg

        comments = []

        differences = {
            'units': ('K', 'kg')
        }

        with patch('cdds.deprecated.data_request.describe_differences',
                   return_value=differences):
            result = check_data_request_changes(
                variable, model_variable, mapping, comments)

        # Should detect the units incompatibility
        assert result is True
        assert len(comments) == 1
        assert 'units' in comments[0]


class TestPositiveIsCompatible:
    """Tests for positive_is_compatible function"""

    def test_positive_is_compatible_both_none(self):
        """Test when both positive values are None"""
        assert positive_is_compatible(None, None) is True

    def test_positive_is_compatible_both_up(self):
        """Test when both positive values are 'up'"""
        assert positive_is_compatible('up', 'up') is True

    def test_positive_is_compatible_both_down(self):
        """Test when both positive values are 'down'"""
        assert positive_is_compatible('down', 'down') is True

    def test_positive_is_compatible_one_none(self):
        """Test when only one positive value is None"""
        assert positive_is_compatible(None, 'up') is False
        assert positive_is_compatible('down', None) is False

    def test_positive_is_compatible_different_valid_values(self):
        """Test when both have different valid values"""
        assert positive_is_compatible('up', 'down') is True

    def test_positive_is_compatible_invalid_value(self):
        """Test that invalid positive values raise RuntimeError"""
        with pytest.raises(RuntimeError, match='Invalid positive value'):
            positive_is_compatible('invalid', 'up')

        with pytest.raises(RuntimeError, match='Invalid positive value'):
            positive_is_compatible('up', 'invalid')

        with pytest.raises(RuntimeError, match='Invalid positive value'):
            positive_is_compatible('invalid', 'also_invalid')


class TestCalculatePriority:
    """Tests for calculate_priority function"""

    def test_calculate_priority_single_mip(self):
        """Test calculating priority with a single MIP"""
        data_request_variable = Mock()
        data_request_variable.priorities = {
            'CMIP': 1,
            'AerChemMIP': 2,
            'DCPP': 3
        }

        mips = ['CMIP']

        result = calculate_priority(mips, data_request_variable)

        assert result == 1

    def test_calculate_priority_multiple_mips(self):
        """Test calculating priority with multiple MIPs - should return minimum"""
        data_request_variable = Mock()
        data_request_variable.priorities = {
            'CMIP': 3,
            'AerChemMIP': 1,
            'DCPP': 2
        }

        mips = ['CMIP', 'AerChemMIP', 'DCPP']

        result = calculate_priority(mips, data_request_variable)

        # Should return the minimum priority (1 is highest priority)
        assert result == 1

    def test_calculate_priority_no_matching_mips(self):
        """Test calculating priority when no MIPs match"""
        data_request_variable = Mock()
        data_request_variable.priorities = {
            'CMIP': 1,
            'AerChemMIP': 2
        }

        mips = ['SomethingElse', 'AnotherMIP']

        result = calculate_priority(mips, data_request_variable)

        # Should return PRIORITY_UNSET when no matching MIPs
        assert result == PRIORITY_UNSET

    def test_calculate_priority_empty_mips_list(self):
        """Test calculating priority with empty MIPs list"""
        data_request_variable = Mock()
        data_request_variable.priorities = {
            'CMIP': 1
        }

        mips = []

        result = calculate_priority(mips, data_request_variable)

        assert result == PRIORITY_UNSET

    def test_calculate_priority_partial_match(self):
        """Test calculating priority when only some MIPs match"""
        data_request_variable = Mock()
        data_request_variable.priorities = {
            'CMIP': 2,
            'AerChemMIP': 1
        }

        mips = ['CMIP', 'NonExistentMIP']

        result = calculate_priority(mips, data_request_variable)

        # Should return priority of the matching MIP
        assert result == 2


class TestCheckPriority:
    """Tests for check_priority function"""

    def test_check_priority_within_limit(self):
        """Test when priority is within the maximum limit"""
        comments = []
        result = check_priority(1, 3, comments)

        assert result is True
        assert len(comments) == 0

    def test_check_priority_at_limit(self):
        """Test when priority equals the maximum limit"""
        comments = []
        result = check_priority(3, 3, comments)

        assert result is True
        assert len(comments) == 0

    def test_check_priority_exceeds_limit(self):
        """Test when priority exceeds the maximum limit"""
        comments = []
        result = check_priority(4, 3, comments)

        assert result is False
        assert len(comments) == 1
        assert 'Priority=4 > MAX_PRIORITY=3' in comments[0]

    def test_check_priority_unset(self):
        """Test when priority is PRIORITY_UNSET"""
        comments = []
        result = check_priority(PRIORITY_UNSET, 3, comments)

        assert result is False
        assert len(comments) == 2
        assert 'Priority=99 > MAX_PRIORITY=3' in comments[0]
        assert 'No active MIPs' in comments[1]

    def test_check_priority_high_priority_value_1(self):
        """Test that priority 1 (high priority) passes with max_priority 1"""
        comments = []
        result = check_priority(1, 1, comments)

        assert result is True
        assert len(comments) == 0


class TestCalculateEnsembleSize:
    """Tests for calculate_ensemble_size function"""

    def test_calculate_ensemble_size_single_mip(self):
        """Test calculating ensemble size with a single MIP"""
        data_request_variable = Mock()
        data_request_variable.ensemble_sizes = {
            'CMIP': 5,
            'AerChemMIP': 3,
            'DCPP': 10
        }

        mips = ['CMIP']

        result = calculate_ensemble_size(mips, data_request_variable)

        assert result == 5

    def test_calculate_ensemble_size_multiple_mips(self):
        """Test calculating ensemble size with multiple MIPs - should return maximum"""
        data_request_variable = Mock()
        data_request_variable.ensemble_sizes = {
            'CMIP': 5,
            'AerChemMIP': 3,
            'DCPP': 10
        }

        mips = ['CMIP', 'AerChemMIP', 'DCPP']

        result = calculate_ensemble_size(mips, data_request_variable)

        # Should return the maximum ensemble size
        assert result == 10

    def test_calculate_ensemble_size_no_matching_mips(self):
        """Test calculating ensemble size when no MIPs match"""
        data_request_variable = Mock()
        data_request_variable.ensemble_sizes = {
            'CMIP': 5,
            'AerChemMIP': 3
        }

        mips = ['SomethingElse', 'AnotherMIP']

        result = calculate_ensemble_size(mips, data_request_variable)

        # Should return 0 when no matching MIPs
        assert result == 0

    def test_calculate_ensemble_size_empty_mips_list(self):
        """Test calculating ensemble size with empty MIPs list"""
        data_request_variable = Mock()
        data_request_variable.ensemble_sizes = {
            'CMIP': 5
        }

        mips = []

        result = calculate_ensemble_size(mips, data_request_variable)

        assert result == 0

    def test_calculate_ensemble_size_partial_match(self):
        """Test calculating ensemble size when only some MIPs match"""
        data_request_variable = Mock()
        data_request_variable.ensemble_sizes = {
            'CMIP': 3,
            'AerChemMIP': 7
        }

        mips = ['AerChemMIP', 'NonExistentMIP']

        result = calculate_ensemble_size(mips, data_request_variable)

        # Should return the maximum of matching MIPs
        assert result == 7

    def test_calculate_ensemble_size_zero_values(self):
        """Test calculating ensemble size when some ensemble sizes are 0"""
        data_request_variable = Mock()
        data_request_variable.ensemble_sizes = {
            'CMIP': 0,
            'AerChemMIP': 5
        }

        mips = ['CMIP', 'AerChemMIP']

        result = calculate_ensemble_size(mips, data_request_variable)

        # Should return the maximum, which is 5
        assert result == 5
