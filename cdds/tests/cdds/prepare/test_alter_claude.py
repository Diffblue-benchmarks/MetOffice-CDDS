# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import json
import tempfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from unittest.mock import patch, MagicMock

from cdds.prepare.alter import (
    alter_variable_list,
    select_variables,
    _get_now_iso_string,
    _construct_change_rules,
    _check_rules,
    _apply_activate_deactivate,
    SUBSET_HISTORY_COMMENT
)
from cdds.prepare.constants import ACTIVATE, DEACTIVATE


class TestGetNowIsoString:
    """Tests for _get_now_iso_string function"""

    def test_returns_iso_formatted_string(self):
        """Test that the function returns an ISO formatted datetime string"""
        result = _get_now_iso_string()

        # Verify it can be parsed back to a datetime
        parsed = datetime.fromisoformat(result)
        assert isinstance(parsed, datetime)

    def test_returns_current_time(self):
        """Test that the function returns approximately the current time"""
        before = datetime.now()
        result = _get_now_iso_string()
        after = datetime.now()

        parsed = datetime.fromisoformat(result)
        assert before <= parsed <= after


class TestConstructChangeRules:
    """Tests for _construct_change_rules function"""

    def test_single_variable_without_semicolon(self):
        """Test constructing change rules for a single variable"""
        variables = ['Amon/tas']
        result = _construct_change_rules(variables)

        assert len(result) == 1
        assert result[0] == {'label': 'tas', 'miptable': 'Amon'}

    def test_multiple_variables(self):
        """Test constructing change rules for multiple variables"""
        variables = ['Amon/tas', 'Omon/tos', 'Lmon/mrso']
        result = _construct_change_rules(variables)

        assert len(result) == 3
        assert result[0] == {'label': 'tas', 'miptable': 'Amon'}
        assert result[1] == {'label': 'tos', 'miptable': 'Omon'}
        assert result[2] == {'label': 'mrso', 'miptable': 'Lmon'}

    def test_variable_with_semicolon(self):
        """Test that semicolon and text after it are ignored"""
        variables = ['Amon/tas;extra_info']
        result = _construct_change_rules(variables)

        assert len(result) == 1
        assert result[0] == {'label': 'tas', 'miptable': 'Amon'}

    def test_empty_list(self):
        """Test constructing change rules for an empty list"""
        variables = []
        result = _construct_change_rules(variables)

        assert result == []


class TestCheckRules:
    """Tests for _check_rules function"""

    def test_matching_single_rule(self):
        """Test when entry matches a single rule"""
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]
        entry = {'label': 'tas', 'miptable': 'Amon', 'active': True}

        change_entry, change_rule_number = _check_rules(change_rules, entry)

        assert change_entry is True
        assert change_rule_number == 0

    def test_no_matching_rule(self):
        """Test when entry doesn't match any rule"""
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]
        entry = {'label': 'tos', 'miptable': 'Omon', 'active': True}

        change_entry, change_rule_number = _check_rules(change_rules, entry)

        assert change_entry is False
        assert change_rule_number is None

    def test_matching_second_rule(self):
        """Test when entry matches the second rule in the list"""
        change_rules = [
            {'label': 'tas', 'miptable': 'Amon'},
            {'label': 'tos', 'miptable': 'Omon'}
        ]
        entry = {'label': 'tos', 'miptable': 'Omon', 'active': False}

        change_entry, change_rule_number = _check_rules(change_rules, entry)

        assert change_entry is True
        assert change_rule_number == 1

    def test_partial_match_not_sufficient(self):
        """Test that partial match (only label or only miptable) doesn't trigger rule"""
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]
        entry = {'label': 'tas', 'miptable': 'Omon', 'active': True}

        change_entry, change_rule_number = _check_rules(change_rules, entry)

        assert change_entry is False
        assert change_rule_number is None

    def test_empty_rules_list(self):
        """Test with empty change rules list"""
        change_rules = []
        entry = {'label': 'tas', 'miptable': 'Amon', 'active': True}

        change_entry, change_rule_number = _check_rules(change_rules, entry)

        assert change_entry is False
        assert change_rule_number is None


class TestApplyActivateDeactivate:
    """Tests for _apply_activate_deactivate function"""

    def test_activate_inactive_variable_with_mappings(self):
        """Test activating an inactive variable that is in mappings and model"""
        requested_variables = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]

        variables_affected, result = _apply_activate_deactivate(
            requested_variables, ACTIVATE, change_rules,
            'test comment', '2024-01-01T00:00:00', override=False
        )

        assert result['requested_variables'][0]['active'] is True
        assert len(result['requested_variables'][0]['comments']) == 1
        assert 'activate' in result['requested_variables'][0]['comments'][0]
        assert variables_affected['Amon'] == ['tas']

    def test_deactivate_active_variable(self):
        """Test deactivating an active variable"""
        requested_variables = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]

        variables_affected, result = _apply_activate_deactivate(
            requested_variables, DEACTIVATE, change_rules,
            'test comment', '2024-01-01T00:00:00', override=False
        )

        assert result['requested_variables'][0]['active'] is False
        assert len(result['requested_variables'][0]['comments']) == 1
        assert 'deactivate' in result['requested_variables'][0]['comments'][0]
        assert variables_affected['Amon'] == ['tas']

    def test_activate_without_mappings_raises_error(self):
        """Test that activating a variable not in mappings raises RuntimeError"""
        requested_variables = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': False,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]

        with pytest.raises(RuntimeError) as exc_info:
            _apply_activate_deactivate(
                requested_variables, ACTIVATE, change_rules,
                'test comment', '2024-01-01T00:00:00', override=False
            )

        assert 'Cannot activate variable' in str(exc_info.value)
        assert 'tas' in str(exc_info.value)

    def test_activate_without_model_raises_error(self):
        """Test that activating a variable not in model raises RuntimeError"""
        requested_variables = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': False,
                    'comments': []
                }
            ]
        }
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]

        with pytest.raises(RuntimeError) as exc_info:
            _apply_activate_deactivate(
                requested_variables, ACTIVATE, change_rules,
                'test comment', '2024-01-01T00:00:00', override=False
            )

        assert 'Cannot activate variable' in str(exc_info.value)

    def test_activate_with_override(self):
        """Test activating with override ignores in_mappings and in_model"""
        requested_variables = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': False,
                    'in_model': False,
                    'comments': []
                }
            ]
        }
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]
        timestamp = '2024-01-01T00:00:00'

        variables_affected, result = _apply_activate_deactivate(
            requested_variables, ACTIVATE, change_rules,
            'test comment', timestamp, override=True
        )

        assert result['requested_variables'][0]['active'] is True
        assert len(result['requested_variables'][0]['comments']) == 2
        assert 'overridden' in result['requested_variables'][0]['comments'][0]
        assert timestamp in result['requested_variables'][0]['comments'][0]
        assert variables_affected['Amon'] == ['tas']

    def test_activate_already_active_logs_info(self):
        """Test activating an already active variable logs info (doesn't error)"""
        requested_variables = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]

        # Should log info but still update the variable
        variables_affected, result = _apply_activate_deactivate(
            requested_variables, ACTIVATE, change_rules,
            'test comment', '2024-01-01T00:00:00', override=False
        )

        # The variable should still be marked as affected
        assert variables_affected['Amon'] == ['tas']
        assert result['requested_variables'][0]['active'] is True

    def test_deactivate_already_inactive_logs_info(self):
        """Test deactivating an already inactive variable logs info"""
        requested_variables = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]

        variables_affected, result = _apply_activate_deactivate(
            requested_variables, DEACTIVATE, change_rules,
            'test comment', '2024-01-01T00:00:00', override=False
        )

        assert variables_affected['Amon'] == ['tas']
        assert result['requested_variables'][0]['active'] is False

    def test_multiple_variables_different_tables(self):
        """Test activating multiple variables from different mip tables"""
        requested_variables = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                },
                {
                    'label': 'tos',
                    'miptable': 'Omon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        change_rules = [
            {'label': 'tas', 'miptable': 'Amon'},
            {'label': 'tos', 'miptable': 'Omon'}
        ]

        variables_affected, result = _apply_activate_deactivate(
            requested_variables, ACTIVATE, change_rules,
            'test comment', '2024-01-01T00:00:00', override=False
        )

        assert result['requested_variables'][0]['active'] is True
        assert result['requested_variables'][1]['active'] is True
        assert variables_affected['Amon'] == ['tas']
        assert variables_affected['Omon'] == ['tos']

    def test_no_matching_variables(self):
        """Test when no variables match the rules"""
        requested_variables = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        change_rules = [{'label': 'tos', 'miptable': 'Omon'}]

        variables_affected, result = _apply_activate_deactivate(
            requested_variables, ACTIVATE, change_rules,
            'test comment', '2024-01-01T00:00:00', override=False
        )

        assert result['requested_variables'][0]['active'] is False
        assert len(variables_affected) == 0


class TestSelectVariables:
    """Tests for select_variables function"""

    def test_select_single_variable(self, tmp_path):
        """Test selecting a single variable and deactivating others"""
        rv_file = tmp_path / "requested_variables.json"
        rv_data = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                },
                {
                    'label': 'tos',
                    'miptable': 'Omon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        rv_file.write_text(json.dumps(rv_data))

        select_variables(str(rv_file), ['Amon/tas'])

        # Read the updated file
        result = json.loads(rv_file.read_text())

        # tas should still be active
        assert result['requested_variables'][0]['active'] is True
        # tos should be deactivated
        assert result['requested_variables'][1]['active'] is False
        # History should be added
        assert 'history' in result
        assert len(result['history']) == 1
        assert result['history'][0]['type'] == DEACTIVATE
        assert result['history'][0]['comment'] == SUBSET_HISTORY_COMMENT

    def test_select_multiple_variables(self, tmp_path):
        """Test selecting multiple variables"""
        rv_file = tmp_path / "requested_variables.json"
        rv_data = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                },
                {
                    'label': 'tos',
                    'miptable': 'Omon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                },
                {
                    'label': 'mrso',
                    'miptable': 'Lmon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        rv_file.write_text(json.dumps(rv_data))

        select_variables(str(rv_file), ['Amon/tas', 'Omon/tos'])

        result = json.loads(rv_file.read_text())

        assert result['requested_variables'][0]['active'] is True
        assert result['requested_variables'][1]['active'] is True
        assert result['requested_variables'][2]['active'] is False

    def test_select_with_already_inactive_variables(self, tmp_path):
        """Test selecting when some variables are already inactive"""
        rv_file = tmp_path / "requested_variables.json"
        rv_data = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                },
                {
                    'label': 'tos',
                    'miptable': 'Omon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        rv_file.write_text(json.dumps(rv_data))

        select_variables(str(rv_file), ['Amon/tas'])

        result = json.loads(rv_file.read_text())

        # tas should remain active
        assert result['requested_variables'][0]['active'] is True
        # tos should remain inactive (not in vars_to_deactivate since already inactive)
        assert result['requested_variables'][1]['active'] is False

    def test_select_all_variables(self, tmp_path):
        """Test selecting all variables (none should be deactivated)"""
        rv_file = tmp_path / "requested_variables.json"
        rv_data = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                },
                {
                    'label': 'tos',
                    'miptable': 'Omon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        rv_file.write_text(json.dumps(rv_data))

        select_variables(str(rv_file), ['Amon/tas', 'Omon/tos'])

        result = json.loads(rv_file.read_text())

        assert result['requested_variables'][0]['active'] is True
        assert result['requested_variables'][1]['active'] is True

    def test_checksum_is_added(self, tmp_path):
        """Test that checksum is added to the result"""
        rv_file = tmp_path / "requested_variables.json"
        rv_data = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        rv_file.write_text(json.dumps(rv_data))

        select_variables(str(rv_file), ['Amon/tas'])

        result = json.loads(rv_file.read_text())

        assert 'checksum' in result


class TestAlterVariableList:
    """Tests for alter_variable_list function"""

    def test_activate_single_variable(self, tmp_path):
        """Test activating a single variable"""
        rv_file = tmp_path / "requested_variables.json"
        rv_data = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        rv_file.write_text(json.dumps(rv_data))

        # Create mock parameters
        parameters = MagicMock()
        parameters.rvfile = str(rv_file)
        parameters.vars = ['Amon/tas']
        parameters.change_type = ACTIVATE
        parameters.comment = 'Test activation'
        parameters.override = False

        alter_variable_list(parameters)

        result = json.loads(rv_file.read_text())

        assert result['requested_variables'][0]['active'] is True
        assert 'history' in result
        assert len(result['history']) == 1
        assert result['history'][0]['type'] == ACTIVATE
        assert result['history'][0]['comment'] == 'Test activation'

    def test_deactivate_single_variable(self, tmp_path):
        """Test deactivating a single variable"""
        rv_file = tmp_path / "requested_variables.json"
        rv_data = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        rv_file.write_text(json.dumps(rv_data))

        parameters = MagicMock()
        parameters.rvfile = str(rv_file)
        parameters.vars = ['Amon/tas']
        parameters.change_type = DEACTIVATE
        parameters.comment = 'Test deactivation'
        parameters.override = False

        alter_variable_list(parameters)

        result = json.loads(rv_file.read_text())

        assert result['requested_variables'][0]['active'] is False
        assert result['history'][0]['type'] == DEACTIVATE

    def test_activate_with_override(self, tmp_path):
        """Test activating with override flag"""
        rv_file = tmp_path / "requested_variables.json"
        rv_data = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': False,
                    'in_model': False,
                    'comments': []
                }
            ]
        }
        rv_file.write_text(json.dumps(rv_data))

        parameters = MagicMock()
        parameters.rvfile = str(rv_file)
        parameters.vars = ['Amon/tas']
        parameters.change_type = ACTIVATE
        parameters.comment = 'Test override'
        parameters.override = True

        alter_variable_list(parameters)

        result = json.loads(rv_file.read_text())

        assert result['requested_variables'][0]['active'] is True
        assert result['history'][0]['override'] is True

    def test_history_preserved(self, tmp_path):
        """Test that existing history is preserved"""
        rv_file = tmp_path / "requested_variables.json"
        rv_data = {
            'history': [
                {
                    'time': '2023-01-01T00:00:00',
                    'type': ACTIVATE,
                    'comment': 'Previous change',
                    'override': False,
                    'variables_affected': {}
                }
            ],
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        rv_file.write_text(json.dumps(rv_data))

        parameters = MagicMock()
        parameters.rvfile = str(rv_file)
        parameters.vars = ['Amon/tas']
        parameters.change_type = DEACTIVATE
        parameters.comment = 'New change'
        parameters.override = False

        alter_variable_list(parameters)

        result = json.loads(rv_file.read_text())

        assert len(result['history']) == 2
        assert result['history'][0]['comment'] == 'Previous change'
        assert result['history'][1]['comment'] == 'New change'

    def test_variables_affected_recorded(self, tmp_path):
        """Test that variables_affected is properly recorded in history"""
        rv_file = tmp_path / "requested_variables.json"
        rv_data = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                },
                {
                    'label': 'pr',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        rv_file.write_text(json.dumps(rv_data))

        parameters = MagicMock()
        parameters.rvfile = str(rv_file)
        parameters.vars = ['Amon/tas', 'Amon/pr']
        parameters.change_type = ACTIVATE
        parameters.comment = 'Activate multiple'
        parameters.override = False

        alter_variable_list(parameters)

        result = json.loads(rv_file.read_text())

        assert 'variables_affected' in result['history'][0]
        assert 'Amon' in result['history'][0]['variables_affected']
        assert set(result['history'][0]['variables_affected']['Amon']) == {'tas', 'pr'}

    def test_checksum_added(self, tmp_path):
        """Test that checksum is added to the output"""
        rv_file = tmp_path / "requested_variables.json"
        rv_data = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ]
        }
        rv_file.write_text(json.dumps(rv_data))

        parameters = MagicMock()
        parameters.rvfile = str(rv_file)
        parameters.vars = ['Amon/tas']
        parameters.change_type = ACTIVATE
        parameters.comment = 'Test'
        parameters.override = False

        alter_variable_list(parameters)

        result = json.loads(rv_file.read_text())

        assert 'checksum' in result
