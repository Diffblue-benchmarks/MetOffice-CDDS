# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.prepare.alter module.
Tests alter_variable_list, select_variables, and helper functions.
"""
import pytest
import tempfile
import json
import os
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
from argparse import Namespace

from cdds.prepare.alter import (
    alter_variable_list,
    select_variables,
    _construct_change_rules,
    _check_rules,
    _apply_activate_deactivate,
    _get_now_iso_string,
    SUBSET_HISTORY_COMMENT
)
from cdds.prepare.constants import ACTIVATE, DEACTIVATE


class TestGetNowIsoString:
    """Tests for _get_now_iso_string helper function."""

    def test_returns_iso_format_string(self):
        """Test that function returns ISO format datetime string."""
        result = _get_now_iso_string()
        # Should be able to parse as ISO format
        parsed = datetime.fromisoformat(result)
        assert isinstance(parsed, datetime)

    def test_returns_current_time(self):
        """Test that returned time is approximately current."""
        before = datetime.now()
        result = _get_now_iso_string()
        after = datetime.now()

        parsed = datetime.fromisoformat(result)
        assert before <= parsed <= after


class TestConstructChangeRules:
    """Tests for _construct_change_rules function."""

    def test_single_variable(self):
        """Test constructing rules for single variable."""
        variables = ['Amon/tas']
        result = _construct_change_rules(variables)

        assert len(result) == 1
        assert result[0] == {'label': 'tas', 'miptable': 'Amon'}

    def test_multiple_variables(self):
        """Test constructing rules for multiple variables."""
        variables = ['Amon/tas', 'Omon/tos', 'Lmon/gpp']
        result = _construct_change_rules(variables)

        assert len(result) == 3
        assert result[0] == {'label': 'tas', 'miptable': 'Amon'}
        assert result[1] == {'label': 'tos', 'miptable': 'Omon'}
        assert result[2] == {'label': 'gpp', 'miptable': 'Lmon'}

    def test_variable_with_semicolon(self):
        """Test that semicolon and text after it are stripped."""
        variables = ['Amon/tas;comment here']
        result = _construct_change_rules(variables)

        assert len(result) == 1
        assert result[0] == {'label': 'tas', 'miptable': 'Amon'}

    def test_multiple_variables_with_semicolons(self):
        """Test multiple variables with semicolons."""
        variables = ['Amon/tas;comment1', 'Omon/tos;comment2']
        result = _construct_change_rules(variables)

        assert len(result) == 2
        assert result[0] == {'label': 'tas', 'miptable': 'Amon'}
        assert result[1] == {'label': 'tos', 'miptable': 'Omon'}

    def test_empty_list(self):
        """Test with empty variable list."""
        variables = []
        result = _construct_change_rules(variables)

        assert result == []


class TestCheckRules:
    """Tests for _check_rules function."""

    def test_matching_rule(self):
        """Test entry matches a rule."""
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]
        entry = {'label': 'tas', 'miptable': 'Amon', 'active': True}

        change_entry, rule_number = _check_rules(change_rules, entry)

        assert change_entry is True
        assert rule_number == 0

    def test_no_matching_rule(self):
        """Test entry doesn't match any rule."""
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]
        entry = {'label': 'tos', 'miptable': 'Omon', 'active': True}

        change_entry, rule_number = _check_rules(change_rules, entry)

        assert change_entry is False
        assert rule_number is None

    def test_multiple_rules_first_match(self):
        """Test that first matching rule is returned."""
        change_rules = [
            {'label': 'tas', 'miptable': 'Amon'},
            {'label': 'tos', 'miptable': 'Omon'}
        ]
        entry = {'label': 'tas', 'miptable': 'Amon', 'active': True}

        change_entry, rule_number = _check_rules(change_rules, entry)

        assert change_entry is True
        assert rule_number == 0

    def test_multiple_rules_second_match(self):
        """Test matching second rule."""
        change_rules = [
            {'label': 'tas', 'miptable': 'Amon'},
            {'label': 'tos', 'miptable': 'Omon'}
        ]
        entry = {'label': 'tos', 'miptable': 'Omon', 'active': False}

        change_entry, rule_number = _check_rules(change_rules, entry)

        assert change_entry is True
        assert rule_number == 1

    def test_partial_match_not_accepted(self):
        """Test that partial matches don't count."""
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]
        entry = {'label': 'tas', 'miptable': 'Omon', 'active': True}  # Different table

        change_entry, rule_number = _check_rules(change_rules, entry)

        assert change_entry is False
        assert rule_number is None

    def test_empty_rules_list(self):
        """Test with empty rules list."""
        change_rules = []
        entry = {'label': 'tas', 'miptable': 'Amon', 'active': True}

        change_entry, rule_number = _check_rules(change_rules, entry)

        assert change_entry is False
        assert rule_number is None


class TestApplyActivateDeactivate:
    """Tests for _apply_activate_deactivate function."""

    @pytest.fixture
    def sample_requested_variables(self):
        """Create sample requested variables structure."""
        return {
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

    def test_deactivate_active_variable(self, sample_requested_variables):
        """Test deactivating an active variable."""
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]
        timestamp = '2025-01-01T00:00:00'

        vars_affected, result = _apply_activate_deactivate(
            sample_requested_variables,
            DEACTIVATE,
            change_rules,
            'Test comment',
            timestamp,
            override=False
        )

        assert 'Amon' in vars_affected
        assert 'tas' in vars_affected['Amon']
        assert result['requested_variables'][0]['active'] is False
        assert len(result['requested_variables'][0]['comments']) == 1

    def test_activate_inactive_variable(self, sample_requested_variables):
        """Test activating an inactive variable."""
        change_rules = [{'label': 'tos', 'miptable': 'Omon'}]
        timestamp = '2025-01-01T00:00:00'

        vars_affected, result = _apply_activate_deactivate(
            sample_requested_variables,
            ACTIVATE,
            change_rules,
            'Test comment',
            timestamp,
            override=False
        )

        assert 'Omon' in vars_affected
        assert 'tos' in vars_affected['Omon']
        assert result['requested_variables'][1]['active'] is True
        assert len(result['requested_variables'][1]['comments']) == 1

    def test_activate_without_mappings_raises_error(self, sample_requested_variables):
        """Test that activating variable without mappings raises error."""
        sample_requested_variables['requested_variables'][1]['in_mappings'] = False
        change_rules = [{'label': 'tos', 'miptable': 'Omon'}]
        timestamp = '2025-01-01T00:00:00'

        with pytest.raises(RuntimeError, match='Cannot activate variable'):
            _apply_activate_deactivate(
                sample_requested_variables,
                ACTIVATE,
                change_rules,
                'Test comment',
                timestamp,
                override=False
            )

    def test_activate_without_mappings_with_override(self, sample_requested_variables):
        """Test activating variable without mappings but with override."""
        sample_requested_variables['requested_variables'][1]['in_mappings'] = False
        change_rules = [{'label': 'tos', 'miptable': 'Omon'}]
        timestamp = '2025-01-01T00:00:00'

        vars_affected, result = _apply_activate_deactivate(
            sample_requested_variables,
            ACTIVATE,
            change_rules,
            'Test comment',
            timestamp,
            override=True
        )

        assert result['requested_variables'][1]['active'] is True
        # Should have override comment
        comments = result['requested_variables'][1]['comments']
        assert any('overridden' in c for c in comments)

    def test_activate_already_active_variable(self, sample_requested_variables):
        """Test attempting to activate an already active variable."""
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]
        timestamp = '2025-01-01T00:00:00'

        # Should not raise error but log info
        vars_affected, result = _apply_activate_deactivate(
            sample_requested_variables,
            ACTIVATE,
            change_rules,
            'Test comment',
            timestamp,
            override=False
        )

        # Variable should still be active
        assert result['requested_variables'][0]['active'] is True

    def test_deactivate_already_inactive_variable(self, sample_requested_variables):
        """Test attempting to deactivate an already inactive variable."""
        change_rules = [{'label': 'tos', 'miptable': 'Omon'}]
        timestamp = '2025-01-01T00:00:00'

        vars_affected, result = _apply_activate_deactivate(
            sample_requested_variables,
            DEACTIVATE,
            change_rules,
            'Test comment',
            timestamp,
            override=False
        )

        # Variable should still be inactive
        assert result['requested_variables'][1]['active'] is False

    def test_comment_format(self, sample_requested_variables):
        """Test that comments are formatted correctly."""
        change_rules = [{'label': 'tas', 'miptable': 'Amon'}]
        timestamp = '2025-01-01T00:00:00'
        user_comment = 'User test comment'

        vars_affected, result = _apply_activate_deactivate(
            sample_requested_variables,
            DEACTIVATE,
            change_rules,
            user_comment,
            timestamp,
            override=False
        )

        comment = result['requested_variables'][0]['comments'][0]
        assert 'deactivated' in comment
        assert timestamp in comment
        assert user_comment in comment


class TestSelectVariables:
    """Tests for select_variables function."""

    @pytest.fixture
    def temp_rv_file(self):
        """Create temporary requested variables file."""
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
                    'label': 'pr',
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

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump(rv_data, f)
            temp_path = f.name

        yield temp_path
        os.unlink(temp_path)

    def test_select_single_variable(self, temp_rv_file):
        """Test selecting a single variable."""
        variables_to_keep = ['Amon/tas']

        select_variables(temp_rv_file, variables_to_keep)

        # Read result
        with open(temp_rv_file, 'r') as f:
            result = json.load(f)

        # tas should still be active
        tas_var = [v for v in result['requested_variables'] if v['label'] == 'tas'][0]
        assert tas_var['active'] is True

        # pr and tos should be inactive
        pr_var = [v for v in result['requested_variables'] if v['label'] == 'pr'][0]
        assert pr_var['active'] is False

        tos_var = [v for v in result['requested_variables'] if v['label'] == 'tos'][0]
        assert tos_var['active'] is False

    def test_select_multiple_variables(self, temp_rv_file):
        """Test selecting multiple variables."""
        variables_to_keep = ['Amon/tas', 'Omon/tos']

        select_variables(temp_rv_file, variables_to_keep)

        with open(temp_rv_file, 'r') as f:
            result = json.load(f)

        # tas and tos should be active
        tas_var = [v for v in result['requested_variables'] if v['label'] == 'tas'][0]
        assert tas_var['active'] is True

        tos_var = [v for v in result['requested_variables'] if v['label'] == 'tos'][0]
        assert tos_var['active'] is True

        # pr should be inactive
        pr_var = [v for v in result['requested_variables'] if v['label'] == 'pr'][0]
        assert pr_var['active'] is False

    def test_select_adds_history(self, temp_rv_file):
        """Test that selection adds history entry."""
        variables_to_keep = ['Amon/tas']

        select_variables(temp_rv_file, variables_to_keep)

        with open(temp_rv_file, 'r') as f:
            result = json.load(f)

        assert 'history' in result
        assert len(result['history']) > 0
        assert result['history'][-1]['type'] == DEACTIVATE
        assert SUBSET_HISTORY_COMMENT in result['history'][-1]['comment']

    def test_select_adds_checksum(self, temp_rv_file):
        """Test that selection updates checksum."""
        select_variables(temp_rv_file, ['Amon/tas'])

        with open(temp_rv_file, 'r') as f:
            result = json.load(f)

        assert 'checksum' in result


class TestAlterVariableList:
    """Tests for alter_variable_list function."""

    @pytest.fixture
    def temp_rv_file_alter(self):
        """Create temporary requested variables file for alter tests."""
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
            ],
            'history': []
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump(rv_data, f)
            temp_path = f.name

        yield temp_path
        os.unlink(temp_path)

    def test_alter_deactivate(self, temp_rv_file_alter):
        """Test deactivating a variable."""
        params = Namespace(
            rvfile=temp_rv_file_alter,
            vars=['Amon/tas'],
            change_type=DEACTIVATE,
            comment='Test deactivation',
            override=False
        )

        alter_variable_list(params)

        with open(temp_rv_file_alter, 'r') as f:
            result = json.load(f)

        assert result['requested_variables'][0]['active'] is False
        assert len(result['history']) == 1

    def test_alter_activate(self):
        """Test activating an inactive variable."""
        rv_data = {
            'requested_variables': [
                {
                    'label': 'tos',
                    'miptable': 'Omon',
                    'active': False,
                    'in_mappings': True,
                    'in_model': True,
                    'comments': []
                }
            ],
            'history': []
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump(rv_data, f)
            temp_path = f.name

        try:
            params = Namespace(
                rvfile=temp_path,
                vars=['Omon/tos'],
                change_type=ACTIVATE,
                comment='Test activation',
                override=False
            )

            alter_variable_list(params)

            with open(temp_path, 'r') as f:
                result = json.load(f)

            assert result['requested_variables'][0]['active'] is True
        finally:
            os.unlink(temp_path)

    def test_alter_adds_history_entry(self, temp_rv_file_alter):
        """Test that alter adds proper history entry."""
        params = Namespace(
            rvfile=temp_rv_file_alter,
            vars=['Amon/tas'],
            change_type=DEACTIVATE,
            comment='Test history comment',
            override=False
        )

        alter_variable_list(params)

        with open(temp_rv_file_alter, 'r') as f:
            result = json.load(f)

        history = result['history'][-1]
        assert history['type'] == DEACTIVATE
        assert history['comment'] == 'Test history comment'
        assert history['override'] is False
        assert 'variables_affected' in history

    def test_alter_updates_checksum(self, temp_rv_file_alter):
        """Test that alter updates the checksum."""
        params = Namespace(
            rvfile=temp_rv_file_alter,
            vars=['Amon/tas'],
            change_type=DEACTIVATE,
            comment='Test checksum',
            override=False
        )

        alter_variable_list(params)

        with open(temp_rv_file_alter, 'r') as f:
            result = json.load(f)

        assert 'checksum' in result
