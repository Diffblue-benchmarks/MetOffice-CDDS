# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import json
import tempfile
import os
from unittest.mock import patch, MagicMock, call
from argparse import Namespace

from cdds.deprecated.auto_deactivation import (
    deactivation_commands,
    apply_deactivation_rules,
    run_auto_deactivate_variables
)


class TestDeactivationCommands:
    """Tests for deactivation_commands function"""

    def test_wildcard_experiment_match(self, tmp_path):
        """Test that wildcard experiment '*' matches any experiment"""
        # Create a rule file with wildcard experiment
        rule_file = tmp_path / "test_rules.json"
        rules = {
            "*": [
                ["var1", "var2", "Always deactivate these variables"]
            ]
        }
        rule_file.write_text(json.dumps(rules))

        # Test with arbitrary experiment_id
        result = deactivation_commands("model-id", "any-experiment", rule_file=str(rule_file))

        assert len(result) == 1
        assert result[0] == ["var1", "var2", "Always deactivate these variables"]

    def test_exact_experiment_match(self, tmp_path):
        """Test exact experiment ID matching"""
        # Create a rule file with specific experiment
        rule_file = tmp_path / "test_rules.json"
        rules = {
            "piControl": [
                ["tas", "tos", "Known issue in piControl"]
            ]
        }
        rule_file.write_text(json.dumps(rules))

        # Test with matching experiment_id
        result = deactivation_commands("model-id", "piControl", rule_file=str(rule_file))

        assert len(result) == 1
        assert result[0] == ["tas", "tos", "Known issue in piControl"]

    def test_exact_experiment_no_match(self, tmp_path):
        """Test that non-matching experiment returns empty list"""
        # Create a rule file with specific experiment
        rule_file = tmp_path / "test_rules.json"
        rules = {
            "piControl": [
                ["tas", "tos", "Known issue in piControl"]
            ]
        }
        rule_file.write_text(json.dumps(rules))

        # Test with non-matching experiment_id
        result = deactivation_commands("model-id", "amip", rule_file=str(rule_file))

        assert len(result) == 0

    def test_pattern_experiment_match(self, tmp_path):
        """Test pattern matching with wildcards in experiment name"""
        # Create a rule file with pattern experiment
        rule_file = tmp_path / "test_rules.json"
        rules = {
            "hist-*": [
                ["pr", "Issue in historical experiments"]
            ]
        }
        rule_file.write_text(json.dumps(rules))

        # Test with matching experiment_id
        result = deactivation_commands("model-id", "hist-1950", rule_file=str(rule_file))

        assert len(result) == 1
        assert result[0] == ["pr", "Issue in historical experiments"]

    def test_pattern_experiment_no_match(self, tmp_path):
        """Test pattern matching when experiment doesn't match"""
        # Create a rule file with pattern experiment
        rule_file = tmp_path / "test_rules.json"
        rules = {
            "hist-*": [
                ["pr", "Issue in historical experiments"]
            ]
        }
        rule_file.write_text(json.dumps(rules))

        # Test with non-matching experiment_id
        result = deactivation_commands("model-id", "piControl", rule_file=str(rule_file))

        assert len(result) == 0

    def test_multiple_rules_same_experiment(self, tmp_path):
        """Test multiple rules for the same experiment"""
        # Create a rule file with multiple rules
        rule_file = tmp_path / "test_rules.json"
        rules = {
            "amip": [
                ["var1", "First issue"],
                ["var2", "var3", "Second issue"]
            ]
        }
        rule_file.write_text(json.dumps(rules))

        result = deactivation_commands("model-id", "amip", rule_file=str(rule_file))

        assert len(result) == 2
        assert result[0] == ["var1", "First issue"]
        assert result[1] == ["var2", "var3", "Second issue"]

    def test_multiple_matching_experiment_ids(self, tmp_path):
        """Test that all matching experiment patterns add their rules"""
        # Create a rule file with multiple matching patterns
        rule_file = tmp_path / "test_rules.json"
        rules = {
            "*": [
                ["var1", "Global rule"]
            ],
            "hist-*": [
                ["var2", "Historical rule"]
            ],
            "hist-1950": [
                ["var3", "Specific rule"]
            ]
        }
        rule_file.write_text(json.dumps(rules))

        result = deactivation_commands("model-id", "hist-1950", rule_file=str(rule_file))

        # All three patterns should match
        assert len(result) == 3
        assert ["var1", "Global rule"] in result
        assert ["var2", "Historical rule"] in result
        assert ["var3", "Specific rule"] in result

    def test_empty_rules_file(self, tmp_path):
        """Test with empty rules file"""
        # Create an empty rule file
        rule_file = tmp_path / "test_rules.json"
        rules = {}
        rule_file.write_text(json.dumps(rules))

        result = deactivation_commands("model-id", "piControl", rule_file=str(rule_file))

        assert len(result) == 0

    def test_pattern_with_multiple_wildcards(self, tmp_path):
        """Test pattern matching with multiple wildcards"""
        # Create a rule file with complex pattern
        rule_file = tmp_path / "test_rules.json"
        rules = {
            "hist-*-ext*": [
                ["var1", "Complex pattern rule"]
            ]
        }
        rule_file.write_text(json.dumps(rules))

        # Test matching
        result = deactivation_commands("model-id", "hist-1950-ext1", rule_file=str(rule_file))
        assert len(result) == 1

        # Test non-matching
        result = deactivation_commands("model-id", "hist-1950", rule_file=str(rule_file))
        assert len(result) == 0

    @patch('cdds.deprecated.auto_deactivation.check_svn_location')
    @patch('cdds.deprecated.auto_deactivation.run_command')
    def test_load_from_svn_success(self, mock_run_command, mock_check_svn):
        """Test loading rules from SVN when rule_file is None"""
        mock_check_svn.return_value = True
        mock_rules = {
            "piControl": [["var1", "SVN rule"]]
        }
        mock_run_command.return_value = json.dumps(mock_rules)

        result = deactivation_commands("HadGEM3-GC31-LL", "piControl", rule_file=None)

        # Verify SVN was checked and called
        mock_check_svn.assert_called_once()
        mock_run_command.assert_called_once()
        assert 'svn' in mock_run_command.call_args[0][0]
        assert 'cat' in mock_run_command.call_args[0][0]

        assert len(result) == 1
        assert result[0] == ["var1", "SVN rule"]

    @patch('cdds.deprecated.auto_deactivation.check_svn_location')
    def test_load_from_svn_not_accessible(self, mock_check_svn):
        """Test RuntimeError when SVN location is not accessible"""
        mock_check_svn.return_value = False

        with pytest.raises(RuntimeError, match='Could not access required rule file'):
            deactivation_commands("HadGEM3-GC31-LL", "piControl", rule_file=None)

    @patch('cdds.deprecated.auto_deactivation.check_svn_location')
    @patch('cdds.deprecated.auto_deactivation.run_command')
    def test_load_from_svn_invalid_json(self, mock_run_command, mock_check_svn):
        """Test that invalid JSON from SVN raises exception"""
        mock_check_svn.return_value = True
        mock_run_command.return_value = "invalid json content"

        with pytest.raises(json.JSONDecodeError):
            deactivation_commands("HadGEM3-GC31-LL", "piControl", rule_file=None)

    def test_load_from_file_invalid_json(self, tmp_path):
        """Test that invalid JSON in file raises exception"""
        rule_file = tmp_path / "invalid.json"
        rule_file.write_text("not valid json")

        with pytest.raises(json.JSONDecodeError):
            deactivation_commands("model-id", "piControl", rule_file=str(rule_file))

    def test_pattern_anchoring(self, tmp_path):
        """Test that patterns are properly anchored with ^ and $"""
        # Create a rule file with pattern
        rule_file = tmp_path / "test_rules.json"
        rules = {
            "hist-*": [
                ["var1", "Pattern rule"]
            ]
        }
        rule_file.write_text(json.dumps(rules))

        # Test that partial match doesn't work (pattern is anchored)
        result = deactivation_commands("model-id", "pre-hist-1950", rule_file=str(rule_file))
        assert len(result) == 0

        result = deactivation_commands("model-id", "hist-1950-post", rule_file=str(rule_file))
        assert len(result) == 1


class TestApplyDeactivationRules:
    """Tests for apply_deactivation_rules function"""

    @patch('cdds.deprecated.auto_deactivation.alter_variable_list')
    def test_apply_single_command(self, mock_alter):
        """Test applying a single deactivation command"""
        commands = [
            ["var1", "Reason for deactivation"]
        ]

        apply_deactivation_rules("/path/to/rvf.json", commands)

        # Verify alter_variable_list was called once
        assert mock_alter.call_count == 1

        # Verify the Namespace object passed
        call_args = mock_alter.call_args[0][0]
        assert isinstance(call_args, Namespace)
        assert call_args.rvfile == "/path/to/rvf.json"
        assert call_args.change_type == "deactivate"
        assert call_args.default_priority == 0
        assert call_args.vars == ["var1"]
        assert call_args.comment == "Reason for deactivation"
        assert call_args.override is False

    @patch('cdds.deprecated.auto_deactivation.alter_variable_list')
    def test_apply_multiple_commands(self, mock_alter):
        """Test applying multiple deactivation commands"""
        commands = [
            ["var1", "var2", "First reason"],
            ["var3", "Second reason"],
            ["var4", "var5", "var6", "Third reason"]
        ]

        apply_deactivation_rules("/path/to/rvf.json", commands)

        # Verify alter_variable_list was called three times
        assert mock_alter.call_count == 3

        # Verify first call
        first_call = mock_alter.call_args_list[0][0][0]
        assert first_call.vars == ["var1", "var2"]
        assert first_call.comment == "First reason"

        # Verify second call
        second_call = mock_alter.call_args_list[1][0][0]
        assert second_call.vars == ["var3"]
        assert second_call.comment == "Second reason"

        # Verify third call
        third_call = mock_alter.call_args_list[2][0][0]
        assert third_call.vars == ["var4", "var5", "var6"]
        assert third_call.comment == "Third reason"

    @patch('cdds.deprecated.auto_deactivation.alter_variable_list')
    def test_apply_empty_command_list(self, mock_alter):
        """Test applying empty command list does nothing"""
        commands = []

        apply_deactivation_rules("/path/to/rvf.json", commands)

        # Verify alter_variable_list was never called
        mock_alter.assert_not_called()

    @patch('cdds.deprecated.auto_deactivation.alter_variable_list')
    def test_apply_command_exception_propagates(self, mock_alter):
        """Test that exceptions from alter_variable_list are propagated"""
        commands = [
            ["var1", "Reason"]
        ]
        mock_alter.side_effect = RuntimeError("Alter failed")

        with pytest.raises(RuntimeError, match="Alter failed"):
            apply_deactivation_rules("/path/to/rvf.json", commands)

    @patch('cdds.deprecated.auto_deactivation.alter_variable_list')
    def test_namespace_fields_correct(self, mock_alter):
        """Test that all Namespace fields are correctly set"""
        commands = [
            ["var1", "var2", "Test comment"]
        ]

        apply_deactivation_rules("/custom/path.json", commands)

        call_args = mock_alter.call_args[0][0]
        assert call_args.rvfile == "/custom/path.json"
        assert call_args.change_type == "deactivate"
        assert call_args.default_priority == 0
        assert call_args.vars == ["var1", "var2"]
        assert call_args.comment == "Test comment"
        assert call_args.override is False

    @patch('cdds.deprecated.auto_deactivation.alter_variable_list')
    def test_commands_applied_in_order(self, mock_alter):
        """Test that commands are applied in the order provided"""
        commands = [
            ["var1", "First"],
            ["var2", "Second"],
            ["var3", "Third"]
        ]

        apply_deactivation_rules("/path/to/rvf.json", commands)

        # Verify order of calls
        assert mock_alter.call_count == 3
        assert mock_alter.call_args_list[0][0][0].vars == ["var1"]
        assert mock_alter.call_args_list[1][0][0].vars == ["var2"]
        assert mock_alter.call_args_list[2][0][0].vars == ["var3"]


class TestRunAutoDeactivateVariables:
    """Tests for run_auto_deactivate_variables function"""

    @patch('cdds.deprecated.auto_deactivation.apply_deactivation_rules')
    @patch('cdds.deprecated.auto_deactivation.deactivation_commands')
    def test_full_workflow_with_file(self, mock_deactivation_commands, mock_apply):
        """Test the complete workflow with a rules file"""
        mock_commands = [
            ["var1", "var2", "Test rule"]
        ]
        mock_deactivation_commands.return_value = mock_commands

        run_auto_deactivate_variables(
            "/path/to/rules.json",
            "/path/to/output.json",
            "UKESM1-0-LL",
            "piControl"
        )

        # Verify deactivation_commands was called correctly
        mock_deactivation_commands.assert_called_once_with(
            "UKESM1-0-LL",
            "piControl",
            rule_file="/path/to/rules.json"
        )

        # Verify apply_deactivation_rules was called correctly
        mock_apply.assert_called_once_with("/path/to/output.json", mock_commands)

    @patch('cdds.deprecated.auto_deactivation.apply_deactivation_rules')
    @patch('cdds.deprecated.auto_deactivation.deactivation_commands')
    def test_full_workflow_without_file(self, mock_deactivation_commands, mock_apply):
        """Test the complete workflow without a rules file (SVN mode)"""
        mock_commands = [
            ["var1", "SVN rule"]
        ]
        mock_deactivation_commands.return_value = mock_commands

        run_auto_deactivate_variables(
            None,
            "/path/to/output.json",
            "HadGEM3-GC31-LL",
            "amip"
        )

        # Verify deactivation_commands was called with None for rule_file
        mock_deactivation_commands.assert_called_once_with(
            "HadGEM3-GC31-LL",
            "amip",
            rule_file=None
        )

        # Verify apply_deactivation_rules was called
        mock_apply.assert_called_once_with("/path/to/output.json", mock_commands)

    @patch('cdds.deprecated.auto_deactivation.apply_deactivation_rules')
    @patch('cdds.deprecated.auto_deactivation.deactivation_commands')
    def test_exception_in_deactivation_commands_propagates(self, mock_deactivation_commands, mock_apply):
        """Test that exceptions from deactivation_commands are propagated"""
        mock_deactivation_commands.side_effect = RuntimeError("Failed to load rules")

        with pytest.raises(RuntimeError, match="Failed to load rules"):
            run_auto_deactivate_variables(
                "/path/to/rules.json",
                "/path/to/output.json",
                "model-id",
                "experiment-id"
            )

        # Verify apply was never called
        mock_apply.assert_not_called()

    @patch('cdds.deprecated.auto_deactivation.apply_deactivation_rules')
    @patch('cdds.deprecated.auto_deactivation.deactivation_commands')
    def test_exception_in_apply_rules_propagates(self, mock_deactivation_commands, mock_apply):
        """Test that exceptions from apply_deactivation_rules are propagated"""
        mock_deactivation_commands.return_value = [["var1", "reason"]]
        mock_apply.side_effect = RuntimeError("Failed to apply rules")

        with pytest.raises(RuntimeError, match="Failed to apply rules"):
            run_auto_deactivate_variables(
                "/path/to/rules.json",
                "/path/to/output.json",
                "model-id",
                "experiment-id"
            )

    @patch('cdds.deprecated.auto_deactivation.apply_deactivation_rules')
    @patch('cdds.deprecated.auto_deactivation.deactivation_commands')
    def test_empty_commands_list(self, mock_deactivation_commands, mock_apply):
        """Test workflow with no matching commands"""
        mock_deactivation_commands.return_value = []

        run_auto_deactivate_variables(
            "/path/to/rules.json",
            "/path/to/output.json",
            "model-id",
            "experiment-id"
        )

        # Verify both functions were called
        mock_deactivation_commands.assert_called_once()
        mock_apply.assert_called_once_with("/path/to/output.json", [])
