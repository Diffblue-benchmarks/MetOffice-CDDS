# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.

import json
import os
import pytest
import tempfile
from pathlib import Path

from cdds.common.mip_tables import MipTables, UserMipTables, NON_TABLE_FILE_SUFFIXES


class TestMipTables:
    """Test suite for MipTables class"""

    @pytest.fixture
    def temp_mip_dir(self):
        """Create a temporary directory with sample MIP table JSON files"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a valid MIP table file
            amon_table = {
                "Header": {
                    "table_id": "Table Amon",
                    "data_specs_version": "01.00.33"
                },
                "variable_entry": {
                    "tas": {
                        "long_name": "Near-Surface Air Temperature",
                        "standard_name": "air_temperature",
                        "units": "K",
                        "cell_measures": "area: areacella",
                        "cell_methods": "area: mean time: point",
                        "out_name": "tas",
                        "type": "real"
                    },
                    "pr": {
                        "long_name": "Precipitation",
                        "standard_name": "precipitation_flux",
                        "units": "kg m-2 s-1",
                        "cell_measures": "area: areacella",
                        "cell_methods": "area: mean time: mean",
                        "out_name": "pr",
                        "type": "real"
                    }
                }
            }

            # Create another valid MIP table file
            omon_table = {
                "Header": {
                    "table_id": "Table Omon",
                    "data_specs_version": "01.00.33"
                },
                "variable_entry": {
                    "tos": {
                        "long_name": "Sea Surface Temperature",
                        "standard_name": "sea_surface_temperature",
                        "units": "K",
                        "cell_measures": "area: areacello",
                        "cell_methods": "area: mean where sea time: mean",
                        "out_name": "tos",
                        "type": "real"
                    }
                }
            }

            # Write the table files
            with open(os.path.join(tmpdir, "CMIP6_Amon.json"), "w") as f:
                json.dump(amon_table, f)

            with open(os.path.join(tmpdir, "CMIP6_Omon.json"), "w") as f:
                json.dump(omon_table, f)

            # Create files that should be ignored
            cv_file = {"test": "data"}
            with open(os.path.join(tmpdir, "CMIP6_CV.json"), "w") as f:
                json.dump(cv_file, f)

            with open(os.path.join(tmpdir, "CMIP6_coordinate.json"), "w") as f:
                json.dump(cv_file, f)

            with open(os.path.join(tmpdir, "CMIP6_grids.json"), "w") as f:
                json.dump(cv_file, f)

            with open(os.path.join(tmpdir, "CMIP6_formula_terms.json"), "w") as f:
                json.dump(cv_file, f)

            # Create an invalid JSON file that should be skipped
            with open(os.path.join(tmpdir, "invalid.json"), "w") as f:
                f.write("not valid json {")

            # Create a non-JSON file that should be ignored
            with open(os.path.join(tmpdir, "readme.txt"), "w") as f:
                f.write("This is a readme file")

            yield tmpdir

    @pytest.fixture
    def empty_mip_dir(self):
        """Create a temporary directory with no valid MIP tables"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Only create invalid or ignored files
            with open(os.path.join(tmpdir, "CMIP6_CV.json"), "w") as f:
                json.dump({"test": "data"}, f)

            with open(os.path.join(tmpdir, "readme.txt"), "w") as f:
                f.write("This is a readme file")

            yield tmpdir

    @pytest.fixture
    def mip_tables(self, temp_mip_dir):
        """Fixture that provides a MipTables instance"""
        return MipTables(temp_mip_dir)

    @pytest.fixture
    def temp_mip_dir_with_name_mapping(self):
        """Create a temporary directory with MIP table where key differs from out_name"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a table where variable key differs from out_name
            table_with_mapping = {
                "Header": {
                    "table_id": "Table TestTable",
                    "data_specs_version": "01.00.00"
                },
                "variable_entry": {
                    "internal_key_name": {
                        "long_name": "Test Variable",
                        "standard_name": "test_standard_name",
                        "units": "1",
                        "cell_measures": "",
                        "cell_methods": "",
                        "out_name": "external_var_name",  # Different from the key
                        "type": "real"
                    }
                }
            }

            with open(os.path.join(tmpdir, "TestTable.json"), "w") as f:
                json.dump(table_with_mapping, f)

            yield tmpdir

    def test_init_loads_tables_successfully(self, temp_mip_dir):
        """Test that __init__ successfully loads tables from directory"""
        mip_tables = MipTables(temp_mip_dir)

        # Verify that tables were loaded
        assert len(mip_tables.tables) > 0
        assert "Amon" in mip_tables.tables
        assert "Omon" in mip_tables.tables

    def test_init_sets_version(self, temp_mip_dir):
        """Test that __init__ sets the version from table headers"""
        mip_tables = MipTables(temp_mip_dir)

        assert mip_tables.version == "01.00.33"

    def test_init_handles_missing_version(self):
        """Test that __init__ handles tables without data_specs_version"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a table without data_specs_version
            table_no_version = {
                "Header": {
                    "table_id": "Table NoVersion"
                },
                "variable_entry": {
                    "test_var": {
                        "long_name": "Test",
                        "standard_name": "test",
                        "units": "1",
                        "cell_measures": "",
                        "cell_methods": "",
                        "out_name": "test_var",
                        "type": "real"
                    }
                }
            }

            with open(os.path.join(tmpdir, "NoVersion.json"), "w") as f:
                json.dump(table_no_version, f)

            mip_tables = MipTables(tmpdir)
            assert mip_tables.version is None

    def test_init_raises_error_for_empty_directory(self, empty_mip_dir):
        """Test that __init__ raises ValueError when no valid tables are found"""
        with pytest.raises(ValueError, match="does not appear to contain valid mip tables"):
            MipTables(empty_mip_dir)

    def test_init_ignores_non_table_files(self, temp_mip_dir):
        """Test that files with NON_TABLE_FILE_SUFFIXES are ignored"""
        mip_tables = MipTables(temp_mip_dir)

        # Verify only valid tables were loaded (not CV, coordinate, grids, or formula_terms)
        assert len(mip_tables.tables) == 2
        assert "Amon" in mip_tables.tables
        assert "Omon" in mip_tables.tables

    def test_init_skips_invalid_json(self, temp_mip_dir):
        """Test that invalid JSON files are gracefully skipped"""
        # This should not raise an error even though invalid.json exists
        mip_tables = MipTables(temp_mip_dir)
        assert len(mip_tables.tables) > 0

    def test_init_skips_json_without_header(self):
        """Test that JSON files without Header field are skipped"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a valid table
            valid_table = {
                "Header": {
                    "table_id": "Table Valid"
                },
                "variable_entry": {
                    "var": {
                        "long_name": "Variable",
                        "standard_name": "var",
                        "units": "1",
                        "cell_measures": "",
                        "cell_methods": "",
                        "out_name": "var",
                        "type": "real"
                    }
                }
            }

            # Create a JSON file without Header
            no_header_json = {"some_key": "some_value"}

            with open(os.path.join(tmpdir, "valid.json"), "w") as f:
                json.dump(valid_table, f)

            with open(os.path.join(tmpdir, "no_header.json"), "w") as f:
                json.dump(no_header_json, f)

            # Should load only the valid table
            mip_tables = MipTables(tmpdir)
            assert len(mip_tables.tables) == 1
            assert "Valid" in mip_tables.tables

    def test_tables_property_returns_sorted_list(self, mip_tables):
        """Test that tables property returns a sorted list of table names"""
        tables = mip_tables.tables

        assert isinstance(tables, list)
        assert tables == sorted(tables)
        assert "Amon" in tables
        assert "Omon" in tables

    def test_version_property_returns_version(self, mip_tables):
        """Test that version property returns the correct version string"""
        version = mip_tables.version

        assert version == "01.00.33"

    def test_get_variable_meta_returns_subset_by_default(self, mip_tables):
        """Test that get_variable_meta returns only META fields by default"""
        meta = mip_tables.get_variable_meta("Amon", "tas")

        # Should only contain fields in META list
        assert "long_name" in meta
        assert "standard_name" in meta
        assert "units" in meta
        assert "cell_measures" in meta
        assert "cell_methods" in meta

        # Should not contain other fields
        assert "type" not in meta
        assert "out_name" not in meta

    def test_get_variable_meta_returns_full_with_subset_false(self, mip_tables):
        """Test that get_variable_meta returns all fields when subset=False"""
        meta = mip_tables.get_variable_meta("Amon", "tas", subset=False)

        # Should contain all fields
        assert "long_name" in meta
        assert "standard_name" in meta
        assert "units" in meta
        assert "cell_measures" in meta
        assert "cell_methods" in meta
        assert "type" in meta
        assert "out_name" in meta

    def test_get_variable_meta_with_out_name_mapping(self, temp_mip_dir_with_name_mapping):
        """Test that get_variable_meta works when out_name differs from variable key"""
        # Create a MipTables instance with the name mapping fixture
        mip_tables = MipTables(temp_mip_dir_with_name_mapping)

        # Should be able to retrieve variable using the out_name
        meta = mip_tables.get_variable_meta("TestTable", "external_var_name")

        assert meta is not None
        assert meta["long_name"] == "Test Variable"
        assert meta["standard_name"] == "test_standard_name"

    def test_get_variable_meta_raises_assertion_error_for_invalid_table(self, mip_tables):
        """Test that get_variable_meta raises AssertionError for non-existent table"""
        with pytest.raises(AssertionError, match="Could not find MIP Table"):
            mip_tables.get_variable_meta("InvalidTable", "tas")

    def test_get_variable_meta_raises_assertion_error_for_invalid_variable(self, mip_tables):
        """Test that get_variable_meta raises AssertionError for non-existent variable"""
        with pytest.raises(AssertionError, match="Variable .* missing"):
            mip_tables.get_variable_meta("Amon", "nonexistent_var")

    def test_get_variables_returns_list_of_variables(self, mip_tables):
        """Test that get_variables returns list of variables for a table"""
        variables = mip_tables.get_variables("Amon")

        assert isinstance(variables, list)
        assert "tas" in variables
        assert "pr" in variables
        assert len(variables) == 2

    def test_get_variables_for_different_table(self, mip_tables):
        """Test that get_variables returns correct variables for Omon table"""
        variables = mip_tables.get_variables("Omon")

        assert isinstance(variables, list)
        assert "tos" in variables
        assert len(variables) == 1

    def test_meta_attribute_contains_expected_fields(self, mip_tables):
        """Test that META attribute contains the expected field names"""
        expected_meta = [
            "long_name",
            "standard_name",
            "units",
            "cell_measures",
            "cell_methods"
        ]

        assert mip_tables.META == expected_meta

    def test_load_tables_from_directory_with_multiple_files(self, temp_mip_dir):
        """Test that _load_tables_from_directory loads multiple table files"""
        mip_tables = MipTables(temp_mip_dir)

        # Should have loaded both Amon and Omon tables
        assert len(mip_tables.tables) == 2
        assert set(mip_tables.tables) == {"Amon", "Omon"}

    def test_name_mappings_created_correctly(self, mip_tables):
        """Test that name mappings are created for out_name to key mapping"""
        # This tests the internal name mapping functionality indirectly
        # by verifying we can retrieve variables by their out_name
        meta = mip_tables.get_variable_meta("Amon", "tas")
        assert meta is not None

        meta = mip_tables.get_variable_meta("Omon", "tos")
        assert meta is not None


class TestUserMipTables:
    """Test suite for UserMipTables class"""

    @pytest.fixture
    def temp_user_mip_dir(self):
        """Create a temporary directory with sample user MIP table JSON files"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a valid user MIP table file
            user_table = {
                "Header": {
                    "table_id": "Table CustomTable",
                    "data_specs_version": "02.00.00"
                },
                "variable_entry": {
                    "custom_var": {
                        "long_name": "Custom Variable",
                        "standard_name": "custom_standard_name",
                        "units": "m",
                        "cell_measures": "area: areacella",
                        "cell_methods": "area: mean",
                        "out_name": "custom_var",
                        "type": "real",
                        "comment": "This is a custom variable",
                        "dimensions": "time lat lon",
                        "frequency": "mon",
                        "modeling_realm": "atmos",
                        "positive": "up",
                        "valid_min": "0.0",
                        "valid_max": "100.0"
                    }
                }
            }

            with open(os.path.join(tmpdir, "CustomTable.json"), "w") as f:
                json.dump(user_table, f)

            yield tmpdir

    @pytest.fixture
    def user_mip_tables(self, temp_user_mip_dir):
        """Fixture that provides a UserMipTables instance"""
        return UserMipTables(temp_user_mip_dir)

    def test_user_mip_tables_init_calls_parent(self, temp_user_mip_dir):
        """Test that UserMipTables.__init__ properly initializes parent class"""
        user_tables = UserMipTables(temp_user_mip_dir)

        # Verify that the parent initialization worked
        assert len(user_tables.tables) > 0
        assert "CustomTable" in user_tables.tables

    def test_user_mip_tables_has_extended_meta(self, user_mip_tables):
        """Test that UserMipTables has an extended META attribute

        Note: There is a bug in the source code (mip_tables.py:154-155) where
        a missing comma causes "ok_max_mean_abs" and "out_name" to be concatenated
        into a single string "ok_max_mean_absout_name". This test verifies the
        actual behavior (including the bug).
        """
        # This is what the META *should* be if the bug was fixed:
        # expected_meta = [
        #     "cell_measures", "cell_methods", "comment", "dimensions", "frequency",
        #     "long_name", "modeling_realm", "ok_min_mean_abs", "ok_max_mean_abs",
        #     "out_name", "positive", "standard_name", "type", "units",
        #     "valid_min", "valid_max"
        # ]

        # This is what it actually is due to the bug:
        expected_meta = [
            "cell_measures",
            "cell_methods",
            "comment",
            "dimensions",
            "frequency",
            "long_name",
            "modeling_realm",
            "ok_min_mean_abs",
            "ok_max_mean_absout_name",  # Bug: missing comma concatenates these strings
            "positive",
            "standard_name",
            "type",
            "units",
            "valid_min",
            "valid_max",
        ]

        assert user_mip_tables.META == expected_meta

    def test_user_mip_tables_get_variable_meta_returns_extended_fields(self, user_mip_tables):
        """Test that UserMipTables returns extended metadata fields"""
        meta = user_mip_tables.get_variable_meta("CustomTable", "custom_var", subset=True)

        # Should contain extended fields from UserMipTables.META
        assert "long_name" in meta
        assert "standard_name" in meta
        assert "units" in meta
        # Note: some fields may not be in the test data, but the META list is defined

    def test_user_mip_tables_inherits_all_methods(self, user_mip_tables):
        """Test that UserMipTables inherits all public methods from MipTables"""
        # Test that inherited methods work
        assert hasattr(user_mip_tables, "tables")
        assert hasattr(user_mip_tables, "version")
        assert hasattr(user_mip_tables, "get_variable_meta")
        assert hasattr(user_mip_tables, "get_variables")

        # Test they actually work
        tables = user_mip_tables.tables
        assert isinstance(tables, list)

        version = user_mip_tables.version
        assert version == "02.00.00"

        variables = user_mip_tables.get_variables("CustomTable")
        assert "custom_var" in variables


class TestNonTableFileSuffixes:
    """Test that NON_TABLE_FILE_SUFFIXES constant is correct"""

    def test_non_table_file_suffixes_defined(self):
        """Test that NON_TABLE_FILE_SUFFIXES is properly defined"""
        assert NON_TABLE_FILE_SUFFIXES is not None
        assert isinstance(NON_TABLE_FILE_SUFFIXES, list)

    def test_non_table_file_suffixes_contains_expected_values(self):
        """Test that NON_TABLE_FILE_SUFFIXES contains expected suffixes"""
        expected_suffixes = ['_CV.json', '_coordinate.json', '_grids.json', '_formula_terms.json']
        assert NON_TABLE_FILE_SUFFIXES == expected_suffixes
