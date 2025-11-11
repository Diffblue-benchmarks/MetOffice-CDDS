# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.concatenation.concatenation_task function.
"""
import os
import pytest
import tempfile
import sqlite3
import logging
from unittest.mock import patch

from cdds.convert.concatenation import concatenation_task
from cdds.convert.constants import (TASK_STATUS_NOT_STARTED, TASK_STATUS_COMPLETE,
                                    TASK_STATUS_STARTED, TASK_STATUS_FAILED)


def create_test_database(db_path, tasks):
    """
    Helper function to create a test database with concatenation tasks.

    Parameters
    ----------
    db_path : str
        Path to the database file
    tasks : list of dict
        List of task dictionaries with keys: output_file, variable, input_files,
        candidate_file, status, start_timestamp (optional)
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create table matching the schema
    create_sql = ('CREATE TABLE concatenation_tasks '
                  '(output_file TEXT UNIQUE, variable TEXT, '
                  'input_files TEXT NOT NULL, candidate_file TEXT NOT NULL, '
                  'start_timestamp REAL, complete_timestamp REAL, '
                  'status TEXT)')
    cursor.execute(create_sql)

    # Insert tasks
    insert_sql = ('INSERT INTO concatenation_tasks '
                  '(output_file, variable, input_files, candidate_file, '
                  'start_timestamp, status) VALUES (?, ?, ?, ?, ?, ?)')

    for task in tasks:
        cursor.execute(insert_sql, [
            task['output_file'],
            task['variable'],
            task['input_files'],
            task['candidate_file'],
            task.get('start_timestamp', None),
            task['status']
        ])

    conn.commit()
    conn.close()


class TestConcatenationTask:
    """Tests for concatenation_task function."""

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_single_task(self, mock_run_single):
        """Test concatenation_task with single task for a variable."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc /input/file2.nc',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            # Mock the single task processor
            mock_run_single.return_value = 'result1'

            result = concatenation_task('table1/var1', db_path)

            # Verify run_single_concatenation_task was called
            assert mock_run_single.called
            assert mock_run_single.call_count == 1

            # Verify result
            assert result == ['result1']

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_multiple_tasks_same_variable(self, mock_run_single):
        """Test concatenation_task with multiple tasks for same variable."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [
                {
                    'output_file': '/output/var1_file1.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file1.nc /input/file2.nc',
                    'candidate_file': '/tmp/candidate1.nc',
                    'status': TASK_STATUS_NOT_STARTED
                },
                {
                    'output_file': '/output/var1_file2.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file3.nc /input/file4.nc',
                    'candidate_file': '/tmp/candidate2.nc',
                    'status': TASK_STATUS_NOT_STARTED
                }
            ]
            create_test_database(db_path, tasks)

            mock_run_single.side_effect = ['result1', 'result2']

            result = concatenation_task('table1/var1', db_path)

            # Verify called twice
            assert mock_run_single.call_count == 2

            # Verify results
            assert result == ['result1', 'result2']

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_skips_completed_tasks(self, mock_run_single):
        """Test that tasks with COMPLETE status are skipped."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [
                {
                    'output_file': '/output/var1_file1.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file1.nc',
                    'candidate_file': '/tmp/candidate1.nc',
                    'status': TASK_STATUS_COMPLETE
                },
                {
                    'output_file': '/output/var1_file2.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file2.nc',
                    'candidate_file': '/tmp/candidate2.nc',
                    'status': TASK_STATUS_NOT_STARTED
                }
            ]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result2'

            result = concatenation_task('table1/var1', db_path)

            # Should only be called once (for non-complete task)
            assert mock_run_single.call_count == 1

            # Verify only incomplete task was processed
            call_args = mock_run_single.call_args[0]
            assert call_args[1] == '/output/var1_file2.nc'

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_skips_empty_input_files(self, mock_run_single):
        """Test that tasks with empty input_files are skipped."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [
                {
                    'output_file': '/output/var1_file1.nc',
                    'variable': 'table1/var1',
                    'input_files': '',  # Empty input files
                    'candidate_file': '/tmp/candidate1.nc',
                    'status': TASK_STATUS_NOT_STARTED
                },
                {
                    'output_file': '/output/var1_file2.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file2.nc',
                    'candidate_file': '/tmp/candidate2.nc',
                    'status': TASK_STATUS_NOT_STARTED
                }
            ]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result2'

            result = concatenation_task('table1/var1', db_path)

            # Should only be called once (skipping empty input_files)
            assert mock_run_single.call_count == 1

            # Verify only task with input files was processed
            call_args = mock_run_single.call_args[0]
            assert call_args[1] == '/output/var1_file2.nc'

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_processes_started_tasks(self, mock_run_single):
        """Test that tasks with STARTED status are processed."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate.nc',
                'start_timestamp': 1234567890.0,
                'status': TASK_STATUS_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result1'

            result = concatenation_task('table1/var1', db_path)

            # Should be called even though status is STARTED
            assert mock_run_single.call_count == 1
            assert result == ['result1']

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_processes_failed_tasks(self, mock_run_single):
        """Test that tasks with FAILED status are processed."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_FAILED
            }]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result1'

            result = concatenation_task('table1/var1', db_path)

            # Should be called for failed tasks (retry)
            assert mock_run_single.call_count == 1
            assert result == ['result1']

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_splits_input_files_correctly(self, mock_run_single):
        """Test that input_files string is split into list correctly."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc /input/file2.nc /input/file3.nc',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result1'

            concatenation_task('table1/var1', db_path)

            # Check that input_files was split into a list
            call_args = mock_run_single.call_args[0]
            input_files = call_args[2]
            assert isinstance(input_files, list)
            assert input_files == ['/input/file1.nc', '/input/file2.nc', '/input/file3.nc']

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_passes_db_connection(self, mock_run_single):
        """Test that database connection is passed to run_single_concatenation_task."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result1'

            concatenation_task('table1/var1', db_path)

            # Check that first argument is a database connection
            call_args = mock_run_single.call_args[0]
            db_conn = call_args[0]
            assert isinstance(db_conn, sqlite3.Connection)

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_passes_kwargs(self, mock_run_single):
        """Test that kwargs are passed to run_single_concatenation_task."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result1'

            concatenation_task('table1/var1', db_path, dummy_run=True, delete_source=False)

            # Check that kwargs were passed
            call_kwargs = mock_run_single.call_args[1]
            assert 'dummy_run' in call_kwargs
            assert call_kwargs['dummy_run'] is True
            assert 'delete_source' in call_kwargs
            assert call_kwargs['delete_source'] is False

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_logs_processing_info(self, mock_run_single, caplog):
        """Test that appropriate logging occurs during processing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result1'

            with caplog.at_level(logging.INFO):
                concatenation_task('table1/var1', db_path)

            # Verify logging
            assert "task running for table1/var1 under pid" in caplog.text
            assert "0 - Processing task for output /output/var1.nc" in caplog.text
            assert "Calling processing function for output /output/var1.nc" in caplog.text

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_logs_completed_task_skip(self, mock_run_single, caplog):
        """Test that skipping completed tasks is logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            with caplog.at_level(logging.INFO):
                concatenation_task('table1/var1', db_path)

            # Verify completed task skip is logged
            assert "TASKS COMPLETE: Skipping completed task" in caplog.text
            assert "/output/var1.nc" in caplog.text

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_logs_empty_input_files_skip(self, mock_run_single, caplog):
        """Test that skipping tasks with empty input files is logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            with caplog.at_level(logging.INFO):
                concatenation_task('table1/var1', db_path)

            # Verify empty input files skip is logged
            assert "No input files to process for /output/var1.nc" in caplog.text

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_logs_started_status(self, mock_run_single, caplog):
        """Test that STARTED status with timestamp is logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate.nc',
                'start_timestamp': 1234567890.0,
                'status': TASK_STATUS_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result1'

            with caplog.at_level(logging.INFO):
                concatenation_task('table1/var1', db_path)

            # Verify STARTED status is logged
            assert 'Output file "/output/var1.nc" has status="STARTED"' in caplog.text

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_logs_other_status(self, mock_run_single, caplog):
        """Test that other statuses are logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_FAILED
            }]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result1'

            with caplog.at_level(logging.INFO):
                concatenation_task('table1/var1', db_path)

            # Verify status is logged
            assert "Task for output file /output/var1.nc has status FAILED" in caplog.text

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_returns_empty_list_for_no_tasks(self, mock_run_single):
        """Test that empty list is returned when no tasks match variable."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            # Create tasks for different variable
            tasks = [{
                'output_file': '/output/var2.nc',
                'variable': 'table1/var2',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            result = concatenation_task('table1/var1', db_path)

            # Should return empty list
            assert result == []
            assert not mock_run_single.called

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_returns_empty_list_for_all_skipped(self, mock_run_single):
        """Test that empty list is returned when all tasks are skipped."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [
                {
                    'output_file': '/output/var1_file1.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file1.nc',
                    'candidate_file': '/tmp/candidate1.nc',
                    'status': TASK_STATUS_COMPLETE
                },
                {
                    'output_file': '/output/var1_file2.nc',
                    'variable': 'table1/var1',
                    'input_files': '',  # Empty
                    'candidate_file': '/tmp/candidate2.nc',
                    'status': TASK_STATUS_NOT_STARTED
                }
            ]
            create_test_database(db_path, tasks)

            result = concatenation_task('table1/var1', db_path)

            # Should return empty list (all skipped)
            assert result == []
            assert not mock_run_single.called

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_with_custom_timeout(self, mock_run_single):
        """Test that custom timeout is used for database connection."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result1'

            # Call with custom timeout (function should accept it)
            result = concatenation_task('table1/var1', db_path, timeout=60)

            # Should work without error
            assert result == ['result1']

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_with_single_input_file(self, mock_run_single):
        """Test with single input file (no space in input_files string)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',  # Single file
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_run_single.return_value = 'result1'

            concatenation_task('table1/var1', db_path)

            # Check that input_files is a list with one element
            call_args = mock_run_single.call_args[0]
            input_files = call_args[2]
            assert isinstance(input_files, list)
            assert input_files == ['/input/file1.nc']

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    def test_concatenation_task_preserves_task_order(self, mock_run_single):
        """Test that tasks are processed in the order returned from database."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [
                {
                    'output_file': '/output/var1_a.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file1.nc',
                    'candidate_file': '/tmp/candidate1.nc',
                    'status': TASK_STATUS_NOT_STARTED
                },
                {
                    'output_file': '/output/var1_b.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file2.nc',
                    'candidate_file': '/tmp/candidate2.nc',
                    'status': TASK_STATUS_NOT_STARTED
                },
                {
                    'output_file': '/output/var1_c.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file3.nc',
                    'candidate_file': '/tmp/candidate3.nc',
                    'status': TASK_STATUS_NOT_STARTED
                }
            ]
            create_test_database(db_path, tasks)

            mock_run_single.side_effect = ['result_a', 'result_b', 'result_c']

            result = concatenation_task('table1/var1', db_path)

            # Verify order is preserved
            assert result == ['result_a', 'result_b', 'result_c']

            # Verify calls were made in order
            calls = mock_run_single.call_args_list
            assert calls[0][0][1] == '/output/var1_a.nc'
            assert calls[1][0][1] == '/output/var1_b.nc'
            assert calls[2][0][1] == '/output/var1_c.nc'

    def test_concatenation_task_raises_error_if_db_not_exists(self):
        """Test that an error is raised if database doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "nonexistent.db")

            with pytest.raises(sqlite3.OperationalError):
                concatenation_task('table1/var1', db_path)
