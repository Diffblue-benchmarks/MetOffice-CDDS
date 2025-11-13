# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.models module.
"""
import pytest
import sqlite3
import tempfile
import os

from cdds.qc.models import (
    setup_db,
    get_qc_runs,
    get_qc_files,
    get_error_counts,
    get_errors_by_variable,
    get_aggregated_errors,
    get_validated_variables
)
from cdds.qc.constants import (
    STATUS_WARNING,
    STATUS_ERROR,
    STATUS_IGNORED,
    SUMMARY_STARTED,
    SUMMARY_FAILED,
    SUMMARY_PASSED
)


class TestSetupDb:
    """Tests for setup_db function."""

    def test_setup_db_creates_new_database_with_tables(self):
        """Test that setup_db creates a new database with all required tables."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            conn = setup_db(db_path)

            assert conn is not None
            assert isinstance(conn, sqlite3.Connection)

            # Verify tables were created
            cursor = conn.cursor()
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            )
            tables = [row[0] for row in cursor.fetchall()]

            assert 'qc_run' in tables
            assert 'qc_dataset' in tables
            assert 'qc_message' in tables

            conn.close()

    def test_setup_db_auto_appends_db_extension(self):
        """Test that setup_db auto-appends .db extension if missing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test")
            conn = setup_db(db_path)

            # Verify the file was created with .db extension
            expected_path = db_path + ".db"
            assert os.path.exists(expected_path)

            conn.close()

    def test_setup_db_does_not_duplicate_extension(self):
        """Test that setup_db doesn't add .db if already present."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            conn = setup_db(db_path)

            # Verify no duplicate extension
            assert os.path.exists(db_path)
            assert not os.path.exists(db_path + ".db")

            conn.close()

    def test_setup_db_opens_existing_database(self):
        """Test that setup_db opens an existing database without recreating."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            # Create database and insert data
            conn1 = setup_db(db_path)
            cursor1 = conn1.cursor()
            cursor1.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            conn1.commit()
            conn1.close()

            # Open existing database
            conn2 = setup_db(db_path)
            cursor2 = conn2.cursor()
            cursor2.execute("SELECT run_id FROM qc_run")
            result = cursor2.fetchone()

            assert result[0] == 123
            conn2.close()

    def test_setup_db_enables_foreign_keys(self):
        """Test that setup_db enables foreign key constraints."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            conn = setup_db(db_path)

            cursor = conn.cursor()
            cursor.execute("PRAGMA foreign_keys")
            result = cursor.fetchone()

            assert result[0] == 1
            conn.close()

    def test_setup_db_in_memory(self):
        """Test that setup_db works with in-memory database."""
        conn = setup_db(":memory:")

        assert conn is not None
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        tables = [row[0] for row in cursor.fetchall()]

        assert 'qc_run' in tables
        assert 'qc_dataset' in tables
        assert 'qc_message' in tables

        conn.close()

    def test_setup_db_table_structure_qc_run(self):
        """Test that qc_run table has correct structure."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        # Check columns exist by inserting data
        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id, mip_table) VALUES (?, ?, ?)",
            ("/test", 1, "Amon")
        )
        conn.commit()

        cursor.execute("SELECT * FROM qc_run")
        columns = [description[0] for description in cursor.description]

        assert 'id' in columns
        assert 'started' in columns
        assert 'finished' in columns
        assert 'basepath' in columns
        assert 'run_id' in columns
        assert 'mip_table' in columns

        conn.close()

    def test_setup_db_table_structure_qc_dataset(self):
        """Test that qc_dataset table has correct structure."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        # Need to create qc_run first due to foreign key
        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Insert into qc_dataset
        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var/dir", "r1i1p1f1", "model1", "exp1",
             "Amon", "v1", "tas", "tas", "gn", SUMMARY_PASSED, qc_run_id)
        )
        conn.commit()

        cursor.execute("SELECT * FROM qc_dataset")
        columns = [description[0] for description in cursor.description]

        assert 'id' in columns
        assert 'filename' in columns
        assert 'variable' in columns
        assert 'qc_run_id' in columns

        conn.close()

    def test_setup_db_table_structure_qc_message(self):
        """Test that qc_message table has correct structure."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        # Create required parent records
        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var/dir", "r1i1p1f1", "model1", "exp1",
             "Amon", "v1", "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        # Insert into qc_message
        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Test error", STATUS_ERROR, "test_checker", qc_dataset_id)
        )
        conn.commit()

        cursor.execute("SELECT * FROM qc_message")
        columns = [description[0] for description in cursor.description]

        assert 'id' in columns
        assert 'message' in columns
        assert 'status' in columns
        assert 'checker' in columns
        assert 'qc_dataset_id' in columns

        conn.close()

    def test_setup_db_foreign_key_constraint_enforced(self):
        """Test that foreign key constraints are actually enforced."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        # Try to insert into qc_dataset with invalid qc_run_id
        with pytest.raises(sqlite3.IntegrityError):
            cursor.execute(
                """INSERT INTO qc_dataset
                (filename, variable_directory, realization_index, model, experiment,
                 mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                ("test.nc", "/var/dir", "r1i1p1f1", "model1", "exp1",
                 "Amon", "v1", "tas", "tas", "gn", SUMMARY_PASSED, 999999)
            )

        conn.close()


class TestGetQcRuns:
    """Tests for get_qc_runs function."""

    def test_get_qc_runs_returns_matching_runs(self):
        """Test that get_qc_runs returns runs matching the run_id."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        # Insert test data
        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id, mip_table) VALUES (?, ?, ?)",
            ("/test/path1", 123, "Amon")
        )
        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id, mip_table) VALUES (?, ?, ?)",
            ("/test/path2", 456, "Lmon")
        )
        conn.commit()

        # Query for run_id 123
        result_cursor = get_qc_runs(cursor, 123)
        results = result_cursor.fetchall()

        assert len(results) == 1
        assert results[0][1] == "Amon"

        conn.close()

    def test_get_qc_runs_returns_empty_for_nonexistent_run(self):
        """Test that get_qc_runs returns empty result for non-existent run_id."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        result_cursor = get_qc_runs(cursor, 999)
        results = result_cursor.fetchall()

        assert len(results) == 0

        conn.close()

    def test_get_qc_runs_returns_multiple_matching_runs(self):
        """Test that get_qc_runs returns all runs with the same run_id."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        # Insert multiple runs with same run_id but different mip_tables
        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id, mip_table) VALUES (?, ?, ?)",
            ("/test/path1", 123, "Amon")
        )
        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id, mip_table) VALUES (?, ?, ?)",
            ("/test/path2", 123, "Lmon")
        )
        conn.commit()

        result_cursor = get_qc_runs(cursor, 123)
        results = result_cursor.fetchall()

        assert len(results) == 2
        mip_tables = [row[1] for row in results]
        assert "Amon" in mip_tables
        assert "Lmon" in mip_tables

        conn.close()

    def test_get_qc_runs_returns_id_and_mip_table(self):
        """Test that get_qc_runs returns id and mip_table columns."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id, mip_table) VALUES (?, ?, ?)",
            ("/test/path", 123, "Amon")
        )
        conn.commit()

        result_cursor = get_qc_runs(cursor, 123)
        results = result_cursor.fetchall()

        assert len(results[0]) == 2  # Should have 2 columns
        assert isinstance(results[0][0], int)  # id
        assert results[0][1] == "Amon"  # mip_table

        conn.close()


class TestGetQcFiles:
    """Tests for get_qc_files function."""

    def test_get_qc_files_returns_files_with_errors(self):
        """Test that get_qc_files returns files with errors or warnings."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        # Create qc_run
        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Create qc_dataset
        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        # Create qc_message
        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Error message", STATUS_ERROR, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_qc_files(cursor, qc_run_id)
        results = result_cursor.fetchall()

        assert len(results) == 1
        assert results[0][0] == "exp1"  # experiment
        assert results[0][1] == "Amon"  # mip_table
        assert results[0][2] == "tas"   # variable
        assert results[0][3] == "test.nc"  # filename
        assert results[0][4] == "Error message"  # message

        conn.close()

    def test_get_qc_files_excludes_ignored_by_default(self):
        """Test that get_qc_files excludes ignored messages by default."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        # Create ignored message
        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Ignored message", STATUS_IGNORED, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_qc_files(cursor, qc_run_id, all_errors=False)
        results = result_cursor.fetchall()

        assert len(results) == 0

        conn.close()

    def test_get_qc_files_includes_ignored_when_requested(self):
        """Test that get_qc_files includes ignored messages when all_errors=True."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Ignored message", STATUS_IGNORED, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_qc_files(cursor, qc_run_id, all_errors=True)
        results = result_cursor.fetchall()

        assert len(results) == 1
        assert results[0][4] == "Ignored message"

        conn.close()

    def test_get_qc_files_orders_by_filename(self):
        """Test that get_qc_files orders results by filename."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Insert datasets in non-alphabetical order
        for filename in ["zebra.nc", "apple.nc", "banana.nc"]:
            cursor.execute(
                """INSERT INTO qc_dataset
                (filename, variable_directory, realization_index, model, experiment,
                 mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (filename, "/var", "r1", "model1", "exp1", "Amon", "v1",
                 "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
            )
            qc_dataset_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
                (f"Error in {filename}", STATUS_ERROR, "checker1", qc_dataset_id)
            )
        conn.commit()

        result_cursor = get_qc_files(cursor, qc_run_id)
        results = result_cursor.fetchall()

        assert len(results) == 3
        assert results[0][3] == "apple.nc"
        assert results[1][3] == "banana.nc"
        assert results[2][3] == "zebra.nc"

        conn.close()

    def test_get_qc_files_empty_for_nonexistent_run(self):
        """Test that get_qc_files returns empty for non-existent qc_run_id."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        result_cursor = get_qc_files(cursor, 999)
        results = result_cursor.fetchall()

        assert len(results) == 0

        conn.close()


class TestGetErrorCounts:
    """Tests for get_error_counts function."""

    def test_get_error_counts_returns_count_per_file(self):
        """Test that get_error_counts returns error count per file."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        # Add multiple errors for the same file
        for i in range(3):
            cursor.execute(
                "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
                (f"Error {i}", STATUS_ERROR, "checker1", qc_dataset_id)
            )
        conn.commit()

        result_cursor = get_error_counts(cursor, 1)
        results = result_cursor.fetchall()

        assert len(results) == 1
        assert results[0][0] == "Amon"  # mip_table
        assert results[0][1] == "tas"   # variable
        assert results[0][2] == "test.nc"  # filename
        assert results[0][3] == 3  # count

        conn.close()

    def test_get_error_counts_orders_by_count_desc(self):
        """Test that get_error_counts orders by count descending."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Create files with different error counts
        for filename, error_count in [("file1.nc", 5), ("file2.nc", 2), ("file3.nc", 10)]:
            cursor.execute(
                """INSERT INTO qc_dataset
                (filename, variable_directory, realization_index, model, experiment,
                 mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (filename, "/var", "r1", "model1", "exp1", "Amon", "v1",
                 "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
            )
            qc_dataset_id = cursor.lastrowid

            for i in range(error_count):
                cursor.execute(
                    "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
                    (f"Error {i}", STATUS_ERROR, "checker1", qc_dataset_id)
                )
        conn.commit()

        result_cursor = get_error_counts(cursor, 1)
        results = result_cursor.fetchall()

        assert len(results) == 3
        assert results[0][3] == 10  # file3.nc
        assert results[1][3] == 5   # file1.nc
        assert results[2][3] == 2   # file2.nc

        conn.close()

    def test_get_error_counts_excludes_ignored_by_default(self):
        """Test that get_error_counts excludes ignored messages by default."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Ignored", STATUS_IGNORED, "checker1", qc_dataset_id)
        )
        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Error", STATUS_ERROR, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_error_counts(cursor, 1, all_errors=False)
        results = result_cursor.fetchall()

        assert len(results) == 1
        assert results[0][3] == 1  # Only the error, not the ignored message

        conn.close()

    def test_get_error_counts_includes_ignored_when_requested(self):
        """Test that get_error_counts includes ignored when all_errors=True."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Ignored", STATUS_IGNORED, "checker1", qc_dataset_id)
        )
        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Error", STATUS_ERROR, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_error_counts(cursor, 1, all_errors=True)
        results = result_cursor.fetchall()

        assert len(results) == 1
        assert results[0][3] == 2  # Both the error and the ignored message

        conn.close()


class TestGetErrorsByVariable:
    """Tests for get_errors_by_variable function."""

    def test_get_errors_by_variable_groups_by_variable_and_message(self):
        """Test that get_errors_by_variable groups by mip_table, variable, checker, and message."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Create two datasets with the same error
        for i in range(2):
            cursor.execute(
                """INSERT INTO qc_dataset
                (filename, variable_directory, realization_index, model, experiment,
                 mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (f"test{i}.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
                 "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
            )
            qc_dataset_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
                ("Same error", STATUS_ERROR, "checker1", qc_dataset_id)
            )
        conn.commit()

        result_cursor = get_errors_by_variable(cursor, 1)
        results = result_cursor.fetchall()

        assert len(results) == 1
        assert results[0][0] == "Amon"  # mip_table
        assert results[0][1] == "tas"   # variable
        assert results[0][2] == "checker1"  # checker
        assert results[0][3] == "Same error"  # message
        assert results[0][4] == 2  # file count

        conn.close()

    def test_get_errors_by_variable_different_variables_separate_groups(self):
        """Test that different variables create separate groups."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Create datasets for different variables with same error
        for var in ["tas", "pr"]:
            cursor.execute(
                """INSERT INTO qc_dataset
                (filename, variable_directory, realization_index, model, experiment,
                 mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (f"{var}.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
                 var, var, "gn", SUMMARY_FAILED, qc_run_id)
            )
            qc_dataset_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
                ("Same error", STATUS_ERROR, "checker1", qc_dataset_id)
            )
        conn.commit()

        result_cursor = get_errors_by_variable(cursor, 1)
        results = result_cursor.fetchall()

        assert len(results) == 2
        variables = [row[1] for row in results]
        assert "tas" in variables
        assert "pr" in variables

        conn.close()

    def test_get_errors_by_variable_orders_by_mip_table_and_variable(self):
        """Test that results are ordered by mip_table and variable."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Create datasets with different mip_tables and variables
        test_data = [
            ("Lmon", "mrso"),
            ("Amon", "tas"),
            ("Amon", "pr"),
            ("Lmon", "gpp")
        ]

        for mip_table, variable in test_data:
            cursor.execute(
                """INSERT INTO qc_dataset
                (filename, variable_directory, realization_index, model, experiment,
                 mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (f"{variable}.nc", "/var", "r1", "model1", "exp1", mip_table, "v1",
                 variable, variable, "gn", SUMMARY_FAILED, qc_run_id)
            )
            qc_dataset_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
                ("Error", STATUS_ERROR, "checker1", qc_dataset_id)
            )
        conn.commit()

        result_cursor = get_errors_by_variable(cursor, 1)
        results = result_cursor.fetchall()

        # Should be ordered by mip_table, then variable
        assert results[0][0] == "Amon"
        assert results[1][0] == "Amon"
        assert results[2][0] == "Lmon"
        assert results[3][0] == "Lmon"

        conn.close()

    def test_get_errors_by_variable_excludes_ignored_by_default(self):
        """Test that get_errors_by_variable excludes ignored messages by default."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Ignored", STATUS_IGNORED, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_errors_by_variable(cursor, 1, all_errors=False)
        results = result_cursor.fetchall()

        assert len(results) == 0

        conn.close()

    def test_get_errors_by_variable_includes_ignored_when_requested(self):
        """Test that get_errors_by_variable includes ignored when all_errors=True."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Ignored", STATUS_IGNORED, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_errors_by_variable(cursor, 1, all_errors=True)
        results = result_cursor.fetchall()

        assert len(results) == 1
        assert results[0][3] == "Ignored"

        conn.close()


class TestGetAggregatedErrors:
    """Tests for get_aggregated_errors function."""

    def test_get_aggregated_errors_groups_across_variables(self):
        """Test that get_aggregated_errors groups errors across different variables."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Create datasets for different variables with same error
        for var in ["tas", "pr", "ua"]:
            cursor.execute(
                """INSERT INTO qc_dataset
                (filename, variable_directory, realization_index, model, experiment,
                 mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (f"{var}.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
                 var, var, "gn", SUMMARY_FAILED, qc_run_id)
            )
            qc_dataset_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
                ("Common error", STATUS_ERROR, "checker1", qc_dataset_id)
            )
        conn.commit()

        result_cursor = get_aggregated_errors(cursor, 1)
        results = result_cursor.fetchall()

        assert len(results) == 1
        assert results[0][0] == "Amon"  # mip_table
        assert results[0][1] == "checker1"  # checker
        assert results[0][2] == "Common error"  # message
        assert results[0][3] == 3  # file count
        # Variables are pipe-separated
        variables = results[0][4].split("|")
        assert len(variables) == 3
        assert "tas" in variables
        assert "pr" in variables
        assert "ua" in variables

        conn.close()

    def test_get_aggregated_errors_orders_by_count_desc(self):
        """Test that get_aggregated_errors orders by file count descending."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Create errors with different frequencies
        error_configs = [
            ("Error A", 2),
            ("Error B", 5),
            ("Error C", 1)
        ]

        for error_msg, count in error_configs:
            for i in range(count):
                cursor.execute(
                    """INSERT INTO qc_dataset
                    (filename, variable_directory, realization_index, model, experiment,
                     mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (f"file_{error_msg}_{i}.nc", "/var", "r1", "model1", "exp1",
                     "Amon", "v1", "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
                )
                qc_dataset_id = cursor.lastrowid
                cursor.execute(
                    "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
                    (error_msg, STATUS_ERROR, "checker1", qc_dataset_id)
                )
        conn.commit()

        result_cursor = get_aggregated_errors(cursor, 1)
        results = result_cursor.fetchall()

        assert len(results) == 3
        assert results[0][3] == 5  # Error B
        assert results[1][3] == 2  # Error A
        assert results[2][3] == 1  # Error C

        conn.close()

    def test_get_aggregated_errors_separates_by_mip_table(self):
        """Test that get_aggregated_errors groups separately by mip_table."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Create same error in different mip_tables
        for mip_table in ["Amon", "Lmon"]:
            cursor.execute(
                """INSERT INTO qc_dataset
                (filename, variable_directory, realization_index, model, experiment,
                 mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (f"{mip_table}.nc", "/var", "r1", "model1", "exp1",
                 mip_table, "v1", "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
            )
            qc_dataset_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
                ("Same error", STATUS_ERROR, "checker1", qc_dataset_id)
            )
        conn.commit()

        result_cursor = get_aggregated_errors(cursor, 1)
        results = result_cursor.fetchall()

        # Should be 2 separate groups
        assert len(results) == 2
        mip_tables = [row[0] for row in results]
        assert "Amon" in mip_tables
        assert "Lmon" in mip_tables

        conn.close()

    def test_get_aggregated_errors_excludes_ignored_by_default(self):
        """Test that get_aggregated_errors excludes ignored messages by default."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Ignored", STATUS_IGNORED, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_aggregated_errors(cursor, 1, all_errors=False)
        results = result_cursor.fetchall()

        assert len(results) == 0

        conn.close()

    def test_get_aggregated_errors_includes_ignored_when_requested(self):
        """Test that get_aggregated_errors includes ignored when all_errors=True."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Ignored", STATUS_IGNORED, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_aggregated_errors(cursor, 1, all_errors=True)
        results = result_cursor.fetchall()

        assert len(results) == 1
        assert results[0][2] == "Ignored"

        conn.close()


class TestGetValidatedVariables:
    """Tests for get_validated_variables function."""

    def test_get_validated_variables_returns_variables_without_errors(self):
        """Test that get_validated_variables returns only variables without errors."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Create dataset without errors (PASSED)
        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("good.nc", "/var/tas", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_PASSED, qc_run_id)
        )

        # Create dataset with errors
        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("bad.nc", "/var/pr", "r1", "model1", "exp1", "Amon", "v1",
             "pr", "pr", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid
        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Error", STATUS_ERROR, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_validated_variables(cursor, 1)
        results = result_cursor.fetchall()

        assert len(results) == 1
        assert results[0][0] == "Amon"  # mip_table
        assert results[0][1] == "/var/tas"  # variable_directory
        assert results[0][2] == "tas"  # variable_name

        conn.close()

    def test_get_validated_variables_excludes_variables_with_ignored_by_default(self):
        """Test that variables with ignored messages are excluded by default."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var/tas", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_PASSED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        # Add ignored message
        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Ignored", STATUS_IGNORED, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_validated_variables(cursor, 1, all_errors=False)
        results = result_cursor.fetchall()

        # Should still return the variable since ignored messages are filtered
        assert len(results) == 1
        assert results[0][2] == "tas"

        conn.close()

    def test_get_validated_variables_includes_variables_with_only_ignored_when_requested(self):
        """Test that variables with only ignored messages are included when all_errors=True."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var/tas", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_PASSED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Ignored", STATUS_IGNORED, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_validated_variables(cursor, 1, all_errors=True)
        results = result_cursor.fetchall()

        # With all_errors=True, ignored messages count as errors, so this variable should be excluded
        assert len(results) == 0

        conn.close()

    def test_get_validated_variables_orders_by_mip_table_and_variable(self):
        """Test that results are ordered by mip_table, variable_directory, and variable_name."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Create datasets in non-sorted order
        test_data = [
            ("Lmon", "/var/mrso", "mrso"),
            ("Amon", "/var/tas", "tas"),
            ("Amon", "/var/pr", "pr"),
            ("Amon", "/var/ua", "ua")
        ]

        for mip_table, var_dir, var_name in test_data:
            cursor.execute(
                """INSERT INTO qc_dataset
                (filename, variable_directory, realization_index, model, experiment,
                 mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (f"{var_name}.nc", var_dir, "r1", "model1", "exp1",
                 mip_table, "v1", var_name, var_name, "gn", SUMMARY_PASSED, qc_run_id)
            )
        conn.commit()

        result_cursor = get_validated_variables(cursor, 1)
        results = result_cursor.fetchall()

        assert len(results) == 4
        # Should be ordered by mip_table, then variable_directory, then variable_name
        assert results[0][0] == "Amon"
        assert results[1][0] == "Amon"
        assert results[2][0] == "Amon"
        assert results[3][0] == "Lmon"

        conn.close()

    def test_get_validated_variables_empty_for_all_failed(self):
        """Test that get_validated_variables returns empty when all variables failed."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        cursor.execute(
            """INSERT INTO qc_dataset
            (filename, variable_directory, realization_index, model, experiment,
             mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("test.nc", "/var/tas", "r1", "model1", "exp1", "Amon", "v1",
             "tas", "tas", "gn", SUMMARY_FAILED, qc_run_id)
        )
        qc_dataset_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO qc_message (message, status, checker, qc_dataset_id) VALUES (?, ?, ?, ?)",
            ("Error", STATUS_ERROR, "checker1", qc_dataset_id)
        )
        conn.commit()

        result_cursor = get_validated_variables(cursor, 1)
        results = result_cursor.fetchall()

        assert len(results) == 0

        conn.close()

    def test_get_validated_variables_groups_by_unique_combination(self):
        """Test that variables are grouped by unique mip_table, variable_directory, variable_name."""
        conn = setup_db(":memory:")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
            ("/test", 1)
        )
        qc_run_id = cursor.lastrowid

        # Create multiple files for the same variable (should appear once)
        for i in range(3):
            cursor.execute(
                """INSERT INTO qc_dataset
                (filename, variable_directory, realization_index, model, experiment,
                 mip_table, variant, variable, variable_name, grid, summary, qc_run_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (f"tas_{i}.nc", "/var/tas", "r1", "model1", "exp1", "Amon", "v1",
                 "tas", "tas", "gn", SUMMARY_PASSED, qc_run_id)
            )
        conn.commit()

        result_cursor = get_validated_variables(cursor, 1)
        results = result_cursor.fetchall()

        # Should return only one row for the variable
        assert len(results) == 1
        assert results[0][2] == "tas"

        conn.close()
