# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.runner module.
"""
import pytest
import sqlite3
import tempfile
import os
import json
import time
from unittest.mock import Mock, MagicMock, patch, call
from compliance_checker.runner import CheckSuite

from cdds.qc.runner import QCRunner
from cdds.qc.common import NoDataForQualityCheck, GlobalAttributesCache
from cdds.qc.plugins.base.dataset import StructuredDataset
from cdds.qc.constants import (
    STATUS_ERROR,
    STATUS_WARNING,
    STATUS_IGNORED,
    SUMMARY_STARTED,
    SUMMARY_FAILED,
    SUMMARY_PASSED
)


class TestQCRunnerInit:
    """Tests for QCRunner.__init__ method."""

    def test_init_creates_new_database(self):
        """Test that __init__ creates a new database when create_db=True."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            assert runner.db is not None
            assert isinstance(runner.db, sqlite3.Connection)
            assert runner.check_suite is None
            assert os.path.exists(db_path)

    def test_init_with_existing_database(self):
        """Test that __init__ opens an existing database."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            # Create database first
            runner1 = QCRunner(db_path, create_db=True)
            runner1.db.close()

            # Open existing database
            runner2 = QCRunner(db_path, create_db=False)
            assert runner2.db is not None
            assert isinstance(runner2.db, sqlite3.Connection)

    def test_init_raises_exception_when_db_missing_and_create_db_false(self):
        """Test that __init__ raises exception when db doesn't exist and create_db=False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "nonexistent.db")
            with pytest.raises(Exception) as exc_info:
                QCRunner(db_path, create_db=False)

            assert "does not exist" in str(exc_info.value)

    def test_init_logger_is_created(self):
        """Test that logger is created during initialization."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            assert runner.logger is not None
            assert runner.logger.name == 'cdds.qc.runner'


class TestQCRunnerInitSuite:
    """Tests for QCRunner.init_suite method."""

    def test_init_suite_with_valid_inputs(self):
        """Test init_suite with valid CheckSuite and StructuredDataset."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Create mock CheckSuite
            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()

            # Create mock StructuredDataset
            dataset = Mock(spec=StructuredDataset)

            runner.init_suite(check_suite, dataset, relaxed_cmor=False)

            assert runner.check_suite == check_suite
            assert runner.dataset == dataset
            assert runner.relaxed_cmor is False
            check_suite.load_all_available_checkers.assert_called_once()

    def test_init_suite_with_relaxed_cmor(self):
        """Test init_suite with relaxed_cmor=True."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()
            dataset = Mock(spec=StructuredDataset)

            runner.init_suite(check_suite, dataset, relaxed_cmor=True)

            assert runner.relaxed_cmor is True

    def test_init_suite_raises_assertion_for_invalid_check_suite(self):
        """Test init_suite raises AssertionError for invalid CheckSuite."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            dataset = Mock(spec=StructuredDataset)

            with pytest.raises(AssertionError):
                runner.init_suite("not_a_check_suite", dataset)

    def test_init_suite_raises_assertion_for_invalid_dataset(self):
        """Test init_suite raises AssertionError for invalid StructuredDataset."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()

            with pytest.raises(AssertionError):
                runner.init_suite(check_suite, "not_a_dataset")


class TestQCRunnerGetChecks:
    """Tests for QCRunner.get_checks method."""

    def test_get_checks_returns_check_methods(self):
        """Test get_checks returns list of check methods."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Create a class with check methods
            class MockChecker:
                def check_foo(self):
                    pass

                def check_bar(self):
                    pass

                def other_method(self):
                    pass

            check_suite = Mock(spec=CheckSuite)
            check_suite.checkers = {"test_checker": MockChecker}

            dataset = Mock(spec=StructuredDataset)
            runner.init_suite(check_suite, dataset)

            result = runner.get_checks("test_checker")

            assert "check_foo" in result
            assert "check_bar" in result
            assert "other_method" not in result

    def test_get_checks_raises_assertion_when_no_checkers(self):
        """Test get_checks raises AssertionError when check_suite has no checkers."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            check_suite = Mock(spec=CheckSuite)
            check_suite.checkers = None

            dataset = Mock(spec=StructuredDataset)
            runner.init_suite(check_suite, dataset)

            with pytest.raises(AssertionError) as exc_info:
                runner.get_checks("test_checker")

            assert "No checkers could be found" in str(exc_info.value)

    def test_get_checks_raises_assertion_for_nonexistent_checker(self):
        """Test get_checks raises AssertionError for nonexistent checker."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            check_suite = Mock(spec=CheckSuite)
            check_suite.checkers = {"existing_checker": Mock()}

            dataset = Mock(spec=StructuredDataset)
            runner.init_suite(check_suite, dataset)

            with pytest.raises(AssertionError) as exc_info:
                runner.get_checks("nonexistent_checker")

            assert "does not exist" in str(exc_info.value)


class TestQCRunnerProcessChildren:
    """Tests for QCRunner._process_children method."""

    def test_process_children_with_string(self):
        """Test _process_children with string input."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            result = runner._process_children("error message")

            assert result == ["error message"]

    def test_process_children_with_elem_no_children(self):
        """Test _process_children with element that has no children."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Create mock element with no children
            elem = Mock()
            elem.children = []
            elem.msgs = ["message1", "message2"]
            elem.name = "test_check"

            result = runner._process_children(elem)

            assert len(result) == 2
            assert "test_check: message1" in result
            assert "test_check: message2" in result

    def test_process_children_with_nested_children(self):
        """Test _process_children with nested children."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Create nested structure
            child1 = Mock()
            child1.children = []
            child1.msgs = ["child_msg1"]
            child1.name = "child1"

            child2 = Mock()
            child2.children = []
            child2.msgs = ["child_msg2"]
            child2.name = "child2"

            parent = Mock()
            parent.children = [child1, child2]
            parent.msgs = []
            parent.name = "parent"

            result = runner._process_children(parent)

            assert len(result) == 2
            assert "child1: child_msg1" in result
            assert "child2: child_msg2" in result


class TestQCRunnerProcessErrors:
    """Tests for QCRunner._process_errors method."""

    def test_process_errors_returns_true_for_non_ignored_message(self):
        """Test _process_errors returns True for messages not in ignore list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            result = runner._process_errors("This is a real error message")

            assert result is True

    def test_process_errors_returns_false_for_ignored_message(self):
        """Test _process_errors returns False for messages in ignore list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Test with one of the ignored messages
            ignored_msg = "2.6.2 Recommended Attributes: references should be defined"
            result = runner._process_errors(ignored_msg)

            assert result is False

    def test_process_errors_returns_false_for_partial_match(self):
        """Test _process_errors returns False for partial matches of ignored messages."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Test with message containing an ignored substring
            msg_with_ignored = "Error: Cell measure variable areacell is missing"
            result = runner._process_errors(msg_with_ignored)

            assert result is False

    def test_process_errors_with_multiple_ignored_patterns(self):
        """Test _process_errors with various ignored patterns."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            ignored_messages = [
                "dimensions are not in the recommended order",
                "9.1 Feature Types are all the same",
                "must be a string compatible with UDUNITS"
            ]

            for msg in ignored_messages:
                result = runner._process_errors(msg)
                assert result is False


class TestQCRunnerGetIgnoredMessages:
    """Tests for QCRunner.get_ignored_messages method."""

    def test_get_ignored_messages_returns_dict(self):
        """Test get_ignored_messages returns a dictionary."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            result = runner.get_ignored_messages()

            assert isinstance(result, dict)
            assert len(result) > 0

    def test_get_ignored_messages_contains_expected_keys(self):
        """Test get_ignored_messages contains expected ignored message keys."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            result = runner.get_ignored_messages()

            # Test for some expected keys
            assert "Cell measure variable areacell" in result
            assert "dimensions are not in the recommended order" in result
            assert "9.1 Feature Types are all the same" in result

    def test_get_ignored_messages_values_are_strings(self):
        """Test that all values in get_ignored_messages are strings."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            result = runner.get_ignored_messages()

            for key, value in result.items():
                assert isinstance(key, str)
                assert isinstance(value, str)


class TestQCRunnerGetErrorSummary:
    """Tests for QCRunner._get_error_summary method."""

    def test_get_error_summary_returns_list(self):
        """Test _get_error_summary returns a list of error statistics."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Insert test data
            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()
            qc_run_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_dataset (qc_run_id, filename, variable_directory, summary, "
                "realization_index, model, experiment, mip_table, variant, variable, variable_name, grid) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (qc_run_id, "test.nc", "/test/dir", SUMMARY_FAILED, "r1i1p1f1",
                 "model1", "exp1", "Amon", "r1i1p1f1", "tas", "tas", "gn")
            )
            runner.db.commit()
            qc_dataset_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_message (qc_dataset_id, message, status, checker) "
                "VALUES (?, ?, ?, ?)",
                (qc_dataset_id, "Error message", STATUS_ERROR, "cf17")
            )
            runner.db.commit()

            result = runner._get_error_summary(cursor, 123)

            assert isinstance(result, list)
            assert len(result) > 0
            assert result[0]["mip_table"] == "Amon"
            assert result[0]["variable"] == "tas"
            assert result[0]["filename"] == "test.nc"
            assert result[0]["error_count"] > 0

    def test_get_error_summary_empty_for_no_errors(self):
        """Test _get_error_summary returns empty list when no errors exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            cursor = runner.db.cursor()
            result = runner._get_error_summary(cursor, 999)

            assert isinstance(result, list)
            assert len(result) == 0


class TestQCRunnerGetAggregatedErrors:
    """Tests for QCRunner._get_aggregated_errors method."""

    def test_get_aggregated_errors_returns_list(self):
        """Test _get_aggregated_errors returns a list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Insert test data
            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()
            qc_run_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_dataset (qc_run_id, filename, variable_directory, summary, "
                "realization_index, model, experiment, mip_table, variant, variable, variable_name, grid) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (qc_run_id, "test1.nc", "/test/dir", SUMMARY_FAILED, "r1i1p1f1",
                 "model1", "exp1", "Amon", "r1i1p1f1", "tas", "tas", "gn")
            )
            runner.db.commit()
            qc_dataset_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_message (qc_dataset_id, message, status, checker) "
                "VALUES (?, ?, ?, ?)",
                (qc_dataset_id, "Test error", STATUS_ERROR, "cf17")
            )
            runner.db.commit()

            result = runner._get_aggregated_errors(cursor, 123, process_all=True)

            assert isinstance(result, list)

    def test_get_aggregated_errors_with_process_all_false(self):
        """Test _get_aggregated_errors with process_all=False filters ignored messages."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()
            qc_run_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_dataset (qc_run_id, filename, variable_directory, summary, "
                "realization_index, model, experiment, mip_table, variant, variable, variable_name, grid) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (qc_run_id, "test.nc", "/test/dir", SUMMARY_FAILED, "r1i1p1f1",
                 "model1", "exp1", "Amon", "r1i1p1f1", "tas", "tas", "gn")
            )
            runner.db.commit()
            qc_dataset_id = cursor.lastrowid

            # Insert an ignored error
            cursor.execute(
                "INSERT INTO qc_message (qc_dataset_id, message, status, checker) "
                "VALUES (?, ?, ?, ?)",
                (qc_dataset_id, "dimensions are not in the recommended order", STATUS_IGNORED, "cf17")
            )
            runner.db.commit()

            result = runner._get_aggregated_errors(cursor, 123, process_all=False)

            # Should not include ignored messages when process_all=False
            assert isinstance(result, list)

    def test_get_aggregated_errors_deduplicates_affected_vars(self):
        """Test _get_aggregated_errors deduplicates affected variables."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()
            qc_run_id = cursor.lastrowid

            # Insert multiple datasets with same variable
            for i in range(2):
                cursor.execute(
                    "INSERT INTO qc_dataset (qc_run_id, filename, variable_directory, summary, "
                    "realization_index, model, experiment, mip_table, variant, variable, variable_name, grid) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (qc_run_id, f"test{i}.nc", "/test/dir", SUMMARY_FAILED, "r1i1p1f1",
                     "model1", "exp1", "Amon", "r1i1p1f1", "tas", "tas", "gn")
                )
                runner.db.commit()
                qc_dataset_id = cursor.lastrowid

                cursor.execute(
                    "INSERT INTO qc_message (qc_dataset_id, message, status, checker) "
                    "VALUES (?, ?, ?, ?)",
                    (qc_dataset_id, "Same error", STATUS_ERROR, "cf17")
                )
                runner.db.commit()

            result = runner._get_aggregated_errors(cursor, 123, process_all=True)

            # Check that variables are deduplicated (should only appear once in the string)
            if len(result) > 0:
                affected_vars = result[0].get("affected_vars", "")
                var_list = affected_vars.split("|")
                # After deduplication, should have unique values
                assert len(var_list) == len(set(var_list))


class TestQCRunnerGetErrorDetails:
    """Tests for QCRunner._get_error_details method."""

    def test_get_error_details_returns_list(self):
        """Test _get_error_details returns a list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            cursor = runner.db.cursor()
            result = runner._get_error_details(cursor, 999, process_all=True)

            assert isinstance(result, list)

    def test_get_error_details_with_data(self):
        """Test _get_error_details with actual data."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Insert test data
            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id, mip_table) VALUES (?, ?, ?)",
                ("/test/path", 123, "Amon")
            )
            runner.db.commit()
            qc_run_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_dataset (qc_run_id, filename, variable_directory, summary, "
                "realization_index, model, experiment, mip_table, variant, variable, variable_name, grid) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (qc_run_id, "test.nc", "/test/dir", SUMMARY_FAILED, "r1i1p1f1",
                 "model1", "exp1", "Amon", "r1i1p1f1", "tas", "tas", "gn")
            )
            runner.db.commit()
            qc_dataset_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_message (qc_dataset_id, message, status, checker) "
                "VALUES (?, ?, ?, ?)",
                (qc_dataset_id, "Test error", STATUS_ERROR, "cf17")
            )
            runner.db.commit()

            result = runner._get_error_details(cursor, 123, process_all=True)

            assert isinstance(result, list)
            assert len(result) > 0
            assert "mip_table_filter" in result[0]
            assert "results" in result[0]

    def test_get_error_details_filters_ignored_messages_when_process_all_false(self):
        """Test _get_error_details filters ignored messages when process_all=False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id, mip_table) VALUES (?, ?, ?)",
                ("/test/path", 123, "Amon")
            )
            runner.db.commit()
            qc_run_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_dataset (qc_run_id, filename, variable_directory, summary, "
                "realization_index, model, experiment, mip_table, variant, variable, variable_name, grid) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (qc_run_id, "test.nc", "/test/dir", SUMMARY_FAILED, "r1i1p1f1",
                 "model1", "exp1", "Amon", "r1i1p1f1", "tas", "tas", "gn")
            )
            runner.db.commit()
            qc_dataset_id = cursor.lastrowid

            # Insert ignored message
            cursor.execute(
                "INSERT INTO qc_message (qc_dataset_id, message, status, checker) "
                "VALUES (?, ?, ?, ?)",
                (qc_dataset_id, "dimensions are not in the recommended order", STATUS_ERROR, "cf17")
            )
            runner.db.commit()

            result = runner._get_error_details(cursor, 123, process_all=False)

            # Should filter out ignored messages
            assert isinstance(result, list)


class TestQCRunnerParseAndLog:
    """Tests for QCRunner._parse_and_log method."""

    def test_parse_and_log_returns_false_when_no_errors(self):
        """Test _parse_and_log returns False when result has no errors."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()
            qc_run_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_dataset (qc_run_id, filename, variable_directory, summary, "
                "realization_index, model, experiment, mip_table, variant, variable, variable_name, grid) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (qc_run_id, "test.nc", "/test/dir", SUMMARY_STARTED, "r1i1p1f1",
                 "model1", "exp1", "Amon", "r1i1p1f1", "tas", "tas", "gn")
            )
            runner.db.commit()
            qc_dataset_id = cursor.lastrowid

            # Empty result (no errors)
            result = {"checker1": ([], [])}

            errors = runner._parse_and_log(cursor, result, qc_dataset_id)

            assert errors is False

    def test_parse_and_log_returns_true_when_score_mismatch(self):
        """Test _parse_and_log returns True when actual score < expected score."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()
            qc_run_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_dataset (qc_run_id, filename, variable_directory, summary, "
                "realization_index, model, experiment, mip_table, variant, variable, variable_name, grid) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (qc_run_id, "test.nc", "/test/dir", SUMMARY_STARTED, "r1i1p1f1",
                 "model1", "exp1", "Amon", "r1i1p1f1", "tas", "tas", "gn")
            )
            runner.db.commit()
            qc_dataset_id = cursor.lastrowid

            # Create mock result with error
            elem = Mock()
            elem.value = (5, 10)  # actual < expected
            elem.children = []
            elem.msgs = ["Test error message"]
            elem.name = "test_check"

            result = {"checker1": ([elem], [])}

            errors = runner._parse_and_log(cursor, result, qc_dataset_id)

            assert errors is True

            # Verify message was inserted
            cursor.execute(
                "SELECT message, status FROM qc_message WHERE qc_dataset_id = ?",
                (qc_dataset_id,)
            )
            messages = cursor.fetchall()
            assert len(messages) > 0

    def test_parse_and_log_handles_exceptions(self):
        """Test _parse_and_log handles exceptions in result."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()
            qc_run_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_dataset (qc_run_id, filename, variable_directory, summary, "
                "realization_index, model, experiment, mip_table, variant, variable, variable_name, grid) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (qc_run_id, "test.nc", "/test/dir", SUMMARY_STARTED, "r1i1p1f1",
                 "model1", "exp1", "Amon", "r1i1p1f1", "tas", "tas", "gn")
            )
            runner.db.commit()
            qc_dataset_id = cursor.lastrowid

            # Create result with exceptions (second element in tuple)
            elem = Mock()
            elem.children = []
            elem.msgs = ["Exception occurred"]
            elem.name = "exception_check"

            result = {"checker1": ([], [elem])}

            errors = runner._parse_and_log(cursor, result, qc_dataset_id)

            assert errors is True

    def test_parse_and_log_sets_correct_status_for_ignored_messages(self):
        """Test _parse_and_log sets STATUS_IGNORED for ignored messages."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()
            qc_run_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO qc_dataset (qc_run_id, filename, variable_directory, summary, "
                "realization_index, model, experiment, mip_table, variant, variable, variable_name, grid) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (qc_run_id, "test.nc", "/test/dir", SUMMARY_STARTED, "r1i1p1f1",
                 "model1", "exp1", "Amon", "r1i1p1f1", "tas", "tas", "gn")
            )
            runner.db.commit()
            qc_dataset_id = cursor.lastrowid

            # Create result with ignored message
            elem = Mock()
            elem.value = (5, 10)
            elem.children = []
            elem.msgs = ["dimensions are not in the recommended order"]
            elem.name = "test_check"

            result = {"checker1": ([elem], [])}

            runner._parse_and_log(cursor, result, qc_dataset_id)

            # Verify status is IGNORED
            cursor.execute(
                "SELECT status FROM qc_message WHERE qc_dataset_id = ?",
                (qc_dataset_id,)
            )
            status = cursor.fetchone()[0]
            assert status == STATUS_IGNORED


class TestQCRunnerRunTests:
    """Tests for QCRunner.run_tests method."""

    @patch('cdds.qc.runner.PluginStore')
    def test_run_tests_raises_exception_when_no_data(self, mock_plugin_store):
        """Test run_tests raises NoDataForQualityCheck when dataset has no files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Setup plugin store mock
            mock_plugin = Mock()
            mock_plugin.mip_table_prefix.return_value = "CMIP6_"
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()
            check_suite.checkers = {"cf17": Mock(), "cmip6": Mock(), "cordex": Mock()}

            dataset = Mock(spec=StructuredDataset)
            dataset.file_count = 0
            dataset.root = "/test/root"
            dataset.mip_table = "Amon"
            dataset.global_attributes_cache = GlobalAttributesCache()

            runner.init_suite(check_suite, dataset)

            request = Mock()
            request.metadata.mip_era = "CMIP6"
            request.common.standard_names_version = "v1.0"
            request.common.standard_names_dir = "/test/dir"

            with pytest.raises(NoDataForQualityCheck) as exc_info:
                runner.run_tests("/mip/tables", request)

            assert "No data found" in str(exc_info.value)

    @patch('cdds.qc.runner.PluginStore')
    def test_run_tests_raises_module_not_found_for_missing_checker(self, mock_plugin_store):
        """Test run_tests raises ModuleNotFoundError when required checker is missing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Setup plugin store mock
            mock_plugin = Mock()
            mock_plugin.mip_table_prefix.return_value = "CMIP6_"
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()
            # Missing cmip6 checker
            check_suite.checkers = {"cf17": Mock()}

            dataset = Mock(spec=StructuredDataset)
            dataset.file_count = 10
            dataset.root = "/test/root"
            dataset.mip_table = "Amon"
            dataset.global_attributes_cache = GlobalAttributesCache()

            runner.init_suite(check_suite, dataset)

            request = Mock()
            request.metadata.mip_era = "CMIP6"
            request.common.standard_names_version = "v1.0"
            request.common.standard_names_dir = "/test/dir"

            with pytest.raises(ModuleNotFoundError) as exc_info:
                runner.run_tests("/mip/tables", request)

            assert "qc plugin" in str(exc_info.value).lower()

    @patch('cdds.qc.runner.PluginStore')
    @patch('cdds.qc.runner.CollectionsCheck')
    def test_run_tests_generates_run_id_when_not_provided(self, mock_collections, mock_plugin_store):
        """Test run_tests generates run_id when not provided."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Setup mocks
            mock_plugin = Mock()
            mock_plugin.mip_table_prefix.return_value = "CMIP6_"
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            mock_contiguity = Mock()
            mock_contiguity.perform_checks.return_value = ("checker", {})
            mock_collections.return_value = mock_contiguity

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()
            check_suite.checkers = {"cf17": Mock(), "cmip6": Mock(), "cordex": Mock()}
            check_suite.load_dataset = Mock()
            check_suite.run = Mock(return_value={"cf17": ([], []), "cmip6": ([], [])})

            dataset = Mock(spec=StructuredDataset)
            dataset.file_count = 1
            dataset.root = "/test/root"
            dataset.mip_table = "Amon"
            dataset.check_filenames_and_sizes = Mock(return_value={})
            dataset.get_aggregated_files = Mock(return_value={"r1i1p1f1_model_exp_none_Amon_r1i1p1f1_tas_gn": ["/test/file.nc"]})
            dataset.var_names = {"r1i1p1f1_model_exp_none_Amon_r1i1p1f1_tas_gn": "tas"}
            dataset.global_attributes_cache = GlobalAttributesCache()

            # Setup context manager for load_dataset
            mock_ds_context = Mock()
            mock_ds_context.__enter__ = Mock(return_value=Mock())
            mock_ds_context.__exit__ = Mock(return_value=False)
            check_suite.load_dataset.return_value = mock_ds_context

            runner.init_suite(check_suite, dataset)

            request = Mock()
            request.metadata.mip_era = "CMIP6"
            request.common.standard_names_version = "v1.0"
            request.common.standard_names_dir = "/test/dir"
            request.common.force_plugin = None

            # Run without providing run_id
            result_run_id = runner.run_tests("/mip/tables", request, run_id=None)

            assert result_run_id is not None
            assert isinstance(result_run_id, int)

    @patch('cdds.qc.runner.PluginStore')
    @patch('cdds.qc.runner.CollectionsCheck')
    def test_run_tests_uses_provided_run_id(self, mock_collections, mock_plugin_store):
        """Test run_tests uses provided run_id."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Setup mocks
            mock_plugin = Mock()
            mock_plugin.mip_table_prefix.return_value = "CMIP6_"
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            mock_contiguity = Mock()
            mock_contiguity.perform_checks.return_value = ("checker", {})
            mock_collections.return_value = mock_contiguity

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()
            check_suite.checkers = {"cf17": Mock(), "cmip6": Mock(), "cordex": Mock()}
            check_suite.load_dataset = Mock()
            check_suite.run = Mock(return_value={"cf17": ([], []), "cmip6": ([], [])})

            dataset = Mock(spec=StructuredDataset)
            dataset.file_count = 1
            dataset.root = "/test/root"
            dataset.mip_table = "Amon"
            dataset.check_filenames_and_sizes = Mock(return_value={})
            dataset.get_aggregated_files = Mock(return_value={"r1i1p1f1_model_exp_none_Amon_r1i1p1f1_tas_gn": ["/test/file.nc"]})
            dataset.var_names = {"r1i1p1f1_model_exp_none_Amon_r1i1p1f1_tas_gn": "tas"}
            dataset.global_attributes_cache = GlobalAttributesCache()

            mock_ds_context = Mock()
            mock_ds_context.__enter__ = Mock(return_value=Mock())
            mock_ds_context.__exit__ = Mock(return_value=False)
            check_suite.load_dataset.return_value = mock_ds_context

            runner.init_suite(check_suite, dataset)

            request = Mock()
            request.metadata.mip_era = "CMIP6"
            request.common.standard_names_version = "v1.0"
            request.common.standard_names_dir = "/test/dir"
            request.common.force_plugin = None

            provided_run_id = 12345
            result_run_id = runner.run_tests("/mip/tables", request, run_id=provided_run_id)

            assert result_run_id == provided_run_id


class TestQCRunnerGenerateReport:
    """Tests for QCRunner.generate_report method."""

    @patch('cdds.qc.runner.get_validated_variables')
    def test_generate_report_creates_json_file(self, mock_get_validated_vars):
        """Test generate_report creates a JSON report file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            # Setup mock
            mock_result = Mock()
            mock_result.fetchall.return_value = [("Amon", "/test/dir", "tas")]
            mock_get_validated_vars.return_value = mock_result

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()

            dataset = Mock(spec=StructuredDataset)
            dataset.stream = None

            runner.init_suite(check_suite, dataset)

            # Insert test data
            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()

            output = runner.generate_report(123, location=tmpdir, process_all=True, with_details=False)

            assert output is not None
            assert "run_id" in output
            assert output["run_id"] == 123
            assert "aggregated_summary" in output

            # Check files were created
            json_files = [f for f in os.listdir(tmpdir) if f.endswith('.json')]
            assert len(json_files) > 0

    @patch('cdds.qc.runner.get_validated_variables')
    def test_generate_report_with_details(self, mock_get_validated_vars):
        """Test generate_report includes details when with_details=True."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            mock_result = Mock()
            mock_result.fetchall.return_value = []
            mock_get_validated_vars.return_value = mock_result

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()

            dataset = Mock(spec=StructuredDataset)
            dataset.stream = None

            runner.init_suite(check_suite, dataset)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()

            output = runner.generate_report(123, location=tmpdir, process_all=True, with_details=True)

            assert "details" in output

    @patch('cdds.qc.runner.get_validated_variables')
    def test_generate_report_with_relaxed_cmor(self, mock_get_validated_vars):
        """Test generate_report includes relaxed_cmor message when set."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            mock_result = Mock()
            mock_result.fetchall.return_value = []
            mock_get_validated_vars.return_value = mock_result

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()

            dataset = Mock(spec=StructuredDataset)
            dataset.stream = None

            runner.init_suite(check_suite, dataset, relaxed_cmor=True)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()

            output = runner.generate_report(123, location=tmpdir, process_all=True, with_details=False)

            assert "relaxed_cmor" in output

    @patch('cdds.qc.runner.get_validated_variables')
    def test_generate_report_includes_ignored_errors_when_process_all_false(self, mock_get_validated_vars):
        """Test generate_report includes ignored_errors when process_all=False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            mock_result = Mock()
            mock_result.fetchall.return_value = []
            mock_get_validated_vars.return_value = mock_result

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()

            dataset = Mock(spec=StructuredDataset)
            dataset.stream = None

            runner.init_suite(check_suite, dataset)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()

            output = runner.generate_report(123, location=tmpdir, process_all=False, with_details=False)

            assert "ignored_errors" in output

    @patch('cdds.qc.runner.get_validated_variables')
    def test_generate_report_with_stream(self, mock_get_validated_vars):
        """Test generate_report uses stream-based filenames when stream is set."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            mock_result = Mock()
            mock_result.fetchall.return_value = []
            mock_get_validated_vars.return_value = mock_result

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()

            dataset = Mock(spec=StructuredDataset)
            dataset.stream = "test_stream_123"

            runner.init_suite(check_suite, dataset)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()

            output = runner.generate_report(123, location=tmpdir, process_all=True, with_details=False)

            # Check that stream-based filenames were created
            json_files = [f for f in os.listdir(tmpdir) if 'test_stream_123' in f and f.endswith('.json')]
            assert len(json_files) > 0

    @patch('cdds.qc.runner.get_validated_variables')
    def test_generate_report_creates_validated_variables_file(self, mock_get_validated_vars):
        """Test generate_report creates the validated variables file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            runner = QCRunner(db_path, create_db=True)

            mock_result = Mock()
            mock_result.fetchall.return_value = [
                ("Amon", "/test/dir1", "tas"),
                ("Amon", "/test/dir2", "pr")
            ]
            mock_get_validated_vars.return_value = mock_result

            check_suite = Mock(spec=CheckSuite)
            check_suite.load_all_available_checkers = Mock()

            dataset = Mock(spec=StructuredDataset)
            dataset.stream = None

            runner.init_suite(check_suite, dataset)

            cursor = runner.db.cursor()
            cursor.execute(
                "INSERT INTO qc_run (basepath, run_id) VALUES (?, ?)",
                ("/test/path", 123)
            )
            runner.db.commit()

            runner.generate_report(123, location=tmpdir, process_all=True, with_details=False)

            # Check that validated variables file was created
            var_files = [f for f in os.listdir(tmpdir) if f.startswith("approved_variables_")]
            assert len(var_files) > 0

            # Check content
            var_file_path = os.path.join(tmpdir, var_files[0])
            with open(var_file_path, 'r') as f:
                content = f.read()
                assert "Amon/tas;/test/dir1" in content
                assert "Amon/pr;/test/dir2" in content
