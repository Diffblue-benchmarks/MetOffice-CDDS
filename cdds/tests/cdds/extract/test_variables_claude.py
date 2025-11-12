# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.variables
"""
import json
import os
import pytest
import tempfile

from cdds.extract.variables import Variables


class TestInit:
    """Test __init__ method."""

    def test_init_with_extract_process_type(self):
        """Test initialization with 'extract' process type."""
        variables = Variables('extract')
        assert variables.process_type == 'extract'
        assert variables.variables == {}
        assert variables.var_list == []
        assert variables.missing_var == []

    def test_init_with_different_process_type(self):
        """Test initialization with different process type."""
        variables = Variables('validate')
        assert variables.process_type == 'validate'
        assert variables.variables == {}
        assert variables.var_list == []
        assert variables.missing_var == []


class TestGetVariables:
    """Test get_variables method."""

    def test_get_variables_with_valid_file(self):
        """Test reading a valid JSON variables file."""
        # Create a temporary JSON file
        test_data = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": True,
                    "comments": []
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump(test_data, f)
            temp_file = f.name

        try:
            variables = Variables('extract')
            result = variables.get_variables(temp_file)

            assert result is not False
            assert result == test_data
            assert variables.variables == test_data
        finally:
            os.unlink(temp_file)

    def test_get_variables_with_empty_file(self):
        """Test reading an empty JSON file returns False."""
        # Create a temporary empty JSON file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump({}, f)
            temp_file = f.name

        try:
            variables = Variables('extract')
            result = variables.get_variables(temp_file)

            assert result is False
        finally:
            os.unlink(temp_file)

    def test_get_variables_with_nonexistent_file(self):
        """Test reading a non-existent file returns False."""
        variables = Variables('extract')
        result = variables.get_variables('/nonexistent/path/to/file.json')

        assert result is False

    def test_get_variables_with_complex_data(self):
        """Test reading a complex JSON variables file."""
        test_data = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": True,
                    "comments": []
                },
                {
                    "label": "pr",
                    "miptable": "day",
                    "stream": "daily",
                    "active": False,
                    "comments": ["not available", "deprecated"]
                }
            ],
            "metadata": {
                "version": "1.0"
            }
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump(test_data, f)
            temp_file = f.name

        try:
            variables = Variables('extract')
            result = variables.get_variables(temp_file)

            assert result == test_data
            assert variables.variables == test_data
        finally:
            os.unlink(temp_file)


class TestCreateVariablesList:
    """Test create_variables_list method."""

    def test_create_variables_list_with_single_active_variable(self):
        """Test creating list with one active variable."""
        variables = Variables('extract')
        file_content = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": True,
                    "comments": []
                }
            ]
        }

        result = variables.create_variables_list(file_content)

        assert len(result) == 1
        assert result[0] == {
            "name": "tas",
            "table": "Amon",
            "stream": "monthly"
        }
        assert variables.var_list == result
        assert len(variables.missing_var) == 0

    def test_create_variables_list_with_multiple_active_variables(self):
        """Test creating list with multiple active variables."""
        variables = Variables('extract')
        file_content = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": True,
                    "comments": []
                },
                {
                    "label": "pr",
                    "miptable": "day",
                    "stream": "daily",
                    "active": True,
                    "comments": []
                },
                {
                    "label": "huss",
                    "miptable": "6hrLev",
                    "stream": "6hourly",
                    "active": True,
                    "comments": []
                }
            ]
        }

        result = variables.create_variables_list(file_content)

        assert len(result) == 3
        assert result[0]["name"] == "tas"
        assert result[1]["name"] == "pr"
        assert result[2]["name"] == "huss"
        assert len(variables.missing_var) == 0

    def test_create_variables_list_with_inactive_variable(self):
        """Test creating list with inactive variable."""
        variables = Variables('extract')
        file_content = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": False,
                    "comments": ["not available"]
                }
            ]
        }

        result = variables.create_variables_list(file_content)

        assert len(result) == 0
        assert len(variables.missing_var) == 1
        assert variables.missing_var[0]["name"] == "tas"
        assert variables.missing_var[0]["table"] == "Amon"
        assert "not active" in variables.missing_var[0]["reason"]
        assert "not available" in variables.missing_var[0]["reason"]

    def test_create_variables_list_with_mixed_active_inactive(self):
        """Test creating list with both active and inactive variables."""
        variables = Variables('extract')
        file_content = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": True,
                    "comments": []
                },
                {
                    "label": "pr",
                    "miptable": "day",
                    "stream": "daily",
                    "active": False,
                    "comments": ["deprecated", "no data"]
                },
                {
                    "label": "huss",
                    "miptable": "6hrLev",
                    "stream": "6hourly",
                    "active": True,
                    "comments": []
                }
            ]
        }

        result = variables.create_variables_list(file_content)

        assert len(result) == 2
        assert result[0]["name"] == "tas"
        assert result[1]["name"] == "huss"

        assert len(variables.missing_var) == 1
        assert variables.missing_var[0]["name"] == "pr"
        assert variables.missing_var[0]["table"] == "day"
        assert "not active" in variables.missing_var[0]["reason"]
        assert "deprecated" in variables.missing_var[0]["reason"]
        assert "no data" in variables.missing_var[0]["reason"]

    def test_create_variables_list_with_multiple_inactive_comments(self):
        """Test creating list with inactive variable having multiple comments."""
        variables = Variables('extract')
        file_content = {
            "requested_variables": [
                {
                    "label": "tos",
                    "miptable": "Omon",
                    "stream": "monthly",
                    "active": False,
                    "comments": ["missing data", "quality issues", "under review"]
                }
            ]
        }

        result = variables.create_variables_list(file_content)

        assert len(result) == 0
        assert len(variables.missing_var) == 1
        reason = variables.missing_var[0]["reason"]
        assert "not active" in reason
        assert "missing data" in reason
        assert "quality issues" in reason
        assert "under review" in reason

    def test_create_variables_list_with_empty_comments(self):
        """Test creating list with inactive variable having no comments."""
        variables = Variables('extract')
        file_content = {
            "requested_variables": [
                {
                    "label": "cl",
                    "miptable": "cfDay",
                    "stream": "daily",
                    "active": False,
                    "comments": []
                }
            ]
        }

        result = variables.create_variables_list(file_content)

        assert len(result) == 0
        assert len(variables.missing_var) == 1
        assert variables.missing_var[0]["name"] == "cl"
        assert variables.missing_var[0]["reason"] == "not active "

    def test_create_variables_list_preserves_existing_lists(self):
        """Test that calling create_variables_list multiple times appends to lists."""
        variables = Variables('extract')

        # First call
        file_content1 = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": True,
                    "comments": []
                }
            ]
        }
        result1 = variables.create_variables_list(file_content1)
        assert len(result1) == 1

        # Second call - should append
        file_content2 = {
            "requested_variables": [
                {
                    "label": "pr",
                    "miptable": "day",
                    "stream": "daily",
                    "active": True,
                    "comments": []
                }
            ]
        }
        result2 = variables.create_variables_list(file_content2)
        assert len(result2) == 2
        assert result2[0]["name"] == "tas"
        assert result2[1]["name"] == "pr"

    def test_create_variables_list_with_numeric_values(self):
        """Test that numeric values are converted to strings."""
        variables = Variables('extract')
        file_content = {
            "requested_variables": [
                {
                    "label": 123,
                    "miptable": 456,
                    "stream": 789,
                    "active": True,
                    "comments": []
                }
            ]
        }

        result = variables.create_variables_list(file_content)

        assert len(result) == 1
        assert result[0]["name"] == "123"
        assert result[0]["table"] == "456"
        assert result[0]["stream"] == "789"


class TestMissingVariablesList:
    """Test missing_variables_list method."""

    def test_missing_variables_list_empty(self):
        """Test missing_variables_list returns empty list initially."""
        variables = Variables('extract')
        result = variables.missing_variables_list()

        assert result == []
        assert isinstance(result, list)

    def test_missing_variables_list_after_processing(self):
        """Test missing_variables_list returns correct data after processing."""
        variables = Variables('extract')
        file_content = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": False,
                    "comments": ["not available"]
                }
            ]
        }

        variables.create_variables_list(file_content)
        result = variables.missing_variables_list()

        assert len(result) == 1
        assert result[0]["name"] == "tas"
        assert result[0]["table"] == "Amon"
        assert "not active" in result[0]["reason"]

    def test_missing_variables_list_with_multiple_missing(self):
        """Test missing_variables_list with multiple missing variables."""
        variables = Variables('extract')
        file_content = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": False,
                    "comments": ["not available"]
                },
                {
                    "label": "pr",
                    "miptable": "day",
                    "stream": "daily",
                    "active": False,
                    "comments": ["deprecated"]
                }
            ]
        }

        variables.create_variables_list(file_content)
        result = variables.missing_variables_list()

        assert len(result) == 2
        assert result[0]["name"] == "tas"
        assert result[1]["name"] == "pr"


class TestIntegration:
    """Integration tests combining multiple methods."""

    def test_full_workflow_with_file(self):
        """Test complete workflow: read file, create list, check missing."""
        test_data = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": True,
                    "comments": []
                },
                {
                    "label": "pr",
                    "miptable": "day",
                    "stream": "daily",
                    "active": False,
                    "comments": ["not available"]
                },
                {
                    "label": "huss",
                    "miptable": "6hrLev",
                    "stream": "6hourly",
                    "active": True,
                    "comments": []
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump(test_data, f)
            temp_file = f.name

        try:
            variables = Variables('extract')

            # Step 1: Read file
            file_content = variables.get_variables(temp_file)
            assert file_content is not False

            # Step 2: Create variables list
            var_list = variables.create_variables_list(file_content)
            assert len(var_list) == 2
            assert var_list[0]["name"] == "tas"
            assert var_list[1]["name"] == "huss"

            # Step 3: Check missing variables
            missing = variables.missing_variables_list()
            assert len(missing) == 1
            assert missing[0]["name"] == "pr"
            assert "not available" in missing[0]["reason"]
        finally:
            os.unlink(temp_file)

    def test_workflow_with_all_active_variables(self):
        """Test workflow where all variables are active."""
        test_data = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": True,
                    "comments": []
                },
                {
                    "label": "pr",
                    "miptable": "day",
                    "stream": "daily",
                    "active": True,
                    "comments": []
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump(test_data, f)
            temp_file = f.name

        try:
            variables = Variables('extract')
            file_content = variables.get_variables(temp_file)
            var_list = variables.create_variables_list(file_content)
            missing = variables.missing_variables_list()

            assert len(var_list) == 2
            assert len(missing) == 0
        finally:
            os.unlink(temp_file)

    def test_workflow_with_all_inactive_variables(self):
        """Test workflow where all variables are inactive."""
        test_data = {
            "requested_variables": [
                {
                    "label": "tas",
                    "miptable": "Amon",
                    "stream": "monthly",
                    "active": False,
                    "comments": ["not available"]
                },
                {
                    "label": "pr",
                    "miptable": "day",
                    "stream": "daily",
                    "active": False,
                    "comments": ["deprecated"]
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump(test_data, f)
            temp_file = f.name

        try:
            variables = Variables('extract')
            file_content = variables.get_variables(temp_file)
            var_list = variables.create_variables_list(file_content)
            missing = variables.missing_variables_list()

            assert len(var_list) == 0
            assert len(missing) == 2
        finally:
            os.unlink(temp_file)
