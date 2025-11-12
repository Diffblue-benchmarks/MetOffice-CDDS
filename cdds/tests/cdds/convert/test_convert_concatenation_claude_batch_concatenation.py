# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.concatenation.batch_concatenation function.
"""
import os
import pytest
import tempfile
import sqlite3
import logging
from unittest.mock import patch, MagicMock

from cdds.convert.concatenation import batch_concatenation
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
        candidate_file, status
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create table matching the schema from concatenation_setup.py
    create_sql = ('CREATE TABLE concatenation_tasks '
                  '(output_file TEXT UNIQUE, variable TEXT, '
                  'input_files TEXT NOT NULL, candidate_file TEXT NOT NULL, '
                  'start_timestamp REAL, complete_timestamp REAL, '
                  'status TEXT)')
    cursor.execute(create_sql)

    # Insert tasks
    insert_sql = ('INSERT INTO concatenation_tasks '
                  '(output_file, variable, input_files, candidate_file, status) '
                  'VALUES (?, ?, ?, ?, ?)')

    for task in tasks:
        cursor.execute(insert_sql, [
            task['output_file'],
            task['variable'],
            task['input_files'],
            task['candidate_file'],
            task['status']
        ])

    conn.commit()
    conn.close()


class TestBatchConcatenation:
    """Tests for batch_concatenation function."""

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_single_worker_single_task(self, mock_concat_task):
        """Test batch_concatenation with single worker and single task."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            # Create database with one incomplete task
            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc /input/file2.nc',
                'candidate_file': '/tmp/candidate.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            # Mock concatenation_task to return a result
            mock_concat_task.return_value = ['result1']

            result = batch_concatenation(db_path, nworkers=1)

            # Verify concatenation_task was called
            assert mock_concat_task.called
            assert mock_concat_task.call_count == 1

            # Verify the result
            assert result == ['result1']

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_single_worker_multiple_tasks(self, mock_concat_task):
        """Test batch_concatenation with single worker and multiple variables."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            # Create database with multiple variables
            tasks = [
                {
                    'output_file': '/output/var1.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file1.nc',
                    'candidate_file': '/tmp/candidate1.nc',
                    'status': TASK_STATUS_NOT_STARTED
                },
                {
                    'output_file': '/output/var2.nc',
                    'variable': 'table1/var2',
                    'input_files': '/input/file2.nc',
                    'candidate_file': '/tmp/candidate2.nc',
                    'status': TASK_STATUS_NOT_STARTED
                }
            ]
            create_test_database(db_path, tasks)

            # Mock to return different results for each call
            mock_concat_task.side_effect = [['result1'], ['result2']]

            result = batch_concatenation(db_path, nworkers=1)

            # Verify concatenation_task was called twice
            assert mock_concat_task.call_count == 2

            # Verify the results are concatenated
            assert result == ['result1', 'result2']

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_skips_completed_tasks(self, mock_concat_task):
        """Test that batch_concatenation skips tasks with COMPLETE status."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            # Create database with one complete and one incomplete task
            tasks = [
                {
                    'output_file': '/output/var1.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file1.nc',
                    'candidate_file': '/tmp/candidate1.nc',
                    'status': TASK_STATUS_COMPLETE
                },
                {
                    'output_file': '/output/var2.nc',
                    'variable': 'table1/var2',
                    'input_files': '/input/file2.nc',
                    'candidate_file': '/tmp/candidate2.nc',
                    'status': TASK_STATUS_NOT_STARTED
                }
            ]
            create_test_database(db_path, tasks)

            mock_concat_task.return_value = ['result2']

            result = batch_concatenation(db_path, nworkers=1)

            # Verify concatenation_task was called only once (for incomplete task)
            assert mock_concat_task.call_count == 1

            # Verify only the incomplete task was processed
            call_args = mock_concat_task.call_args[0]
            assert call_args[0] == 'table1/var2'

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_processes_started_tasks(self, mock_concat_task):
        """Test that batch_concatenation processes tasks with STARTED status."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            # Create database with started task
            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate1.nc',
                'status': TASK_STATUS_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_concat_task.return_value = ['result1']

            result = batch_concatenation(db_path, nworkers=1)

            # Verify started task was processed
            assert mock_concat_task.call_count == 1
            assert result == ['result1']

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_raises_error_on_exception_in_results(self, mock_concat_task):
        """Test that RuntimeError is raised if results contain an Exception."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate1.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            # Mock to return an Exception in results
            mock_concat_task.return_value = [Exception("Test error")]

            with pytest.raises(RuntimeError) as excinfo:
                batch_concatenation(db_path, nworkers=1)

            assert "Concatenation errors found" in str(excinfo.value)

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_logs_task_info(self, mock_concat_task, caplog):
        """Test that batch_concatenation logs appropriate information."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc /input/file2.nc',
                'candidate_file': '/tmp/candidate1.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_concat_task.return_value = ['result1']

            with caplog.at_level(logging.INFO):
                batch_concatenation(db_path, nworkers=1)

            # Verify appropriate log messages
            assert "Connecting to task database" in caplog.text
            assert "Retrieving list of tasks" in caplog.text
            assert "Found 1 tasks" in caplog.text
            assert "table1/var1" in caplog.text
            assert "Performing concatenation for" in caplog.text
            assert "Concatenations complete" in caplog.text

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_passes_timeout_to_kwargs(self, mock_concat_task):
        """Test that timeout parameter is passed through kwargs."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate1.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_concat_task.return_value = ['result1']

            batch_concatenation(db_path, nworkers=1, timeout=60)

            # Verify timeout was passed to concatenation_task
            call_kwargs = mock_concat_task.call_args[1]
            assert 'timeout' in call_kwargs
            assert call_kwargs['timeout'] == 60

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_passes_additional_kwargs(self, mock_concat_task):
        """Test that additional kwargs are passed to concatenation_task."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate1.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_concat_task.return_value = ['result1']

            batch_concatenation(db_path, nworkers=1, dummy_run=True, delete_source=False)

            # Verify kwargs were passed
            call_kwargs = mock_concat_task.call_args[1]
            assert 'dummy_run' in call_kwargs
            assert call_kwargs['dummy_run'] is True
            assert 'delete_source' in call_kwargs
            assert call_kwargs['delete_source'] is False

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_with_no_tasks(self, mock_concat_task):
        """Test batch_concatenation with database containing no incomplete tasks."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            # Create database with only completed tasks
            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate1.nc',
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            result = batch_concatenation(db_path, nworkers=1)

            # Verify no concatenation_task calls
            assert not mock_concat_task.called

            # Verify empty result
            assert result == []

    @patch('cdds.convert.concatenation.multiprocessing.Pool')
    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_multi_worker_uses_pool(self, mock_concat_task, mock_pool_class):
        """Test that multiprocessing.Pool is used when nworkers > 1."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [
                {
                    'output_file': '/output/var1.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file1.nc',
                    'candidate_file': '/tmp/candidate1.nc',
                    'status': TASK_STATUS_NOT_STARTED
                },
                {
                    'output_file': '/output/var2.nc',
                    'variable': 'table1/var2',
                    'input_files': '/input/file2.nc',
                    'candidate_file': '/tmp/candidate2.nc',
                    'status': TASK_STATUS_NOT_STARTED
                }
            ]
            create_test_database(db_path, tasks)

            # Mock the pool and its methods
            mock_pool = MagicMock()
            mock_pool_class.return_value = mock_pool

            # Mock async result objects
            mock_result1 = MagicMock()
            mock_result1.get.return_value = ['result1']
            mock_result2 = MagicMock()
            mock_result2.get.return_value = ['result2']

            mock_pool.apply_async.side_effect = [mock_result1, mock_result2]

            result = batch_concatenation(db_path, nworkers=2)

            # Verify Pool was created with correct number of workers
            mock_pool_class.assert_called_once_with(processes=2)

            # Verify apply_async was called for each variable
            assert mock_pool.apply_async.call_count == 2

            # Verify results were collected
            assert result == [['result1'], ['result2']]

    @patch('cdds.convert.concatenation.multiprocessing.Pool')
    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_multi_worker_logs_pool_addition(self, mock_concat_task,
                                                                  mock_pool_class, caplog):
        """Test that adding tasks to pool is logged when using multiple workers."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc /input/file2.nc',
                'candidate_file': '/tmp/candidate1.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            # Mock the pool
            mock_pool = MagicMock()
            mock_pool_class.return_value = mock_pool
            mock_result = MagicMock()
            mock_result.get.return_value = ['result1']
            mock_pool.apply_async.return_value = mock_result

            with caplog.at_level(logging.INFO):
                batch_concatenation(db_path, nworkers=2)

            # Verify log message for adding to pool
            assert "Adding concatenation for table1/var1 (1 tasks) to pool" in caplog.text

    @patch('cdds.convert.concatenation.multiprocessing.Pool')
    def test_batch_concatenation_multi_worker_raises_on_exception(self, mock_pool_class):
        """Test that exceptions from worker processes are re-raised."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate1.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            # Mock the pool to raise exception
            mock_pool = MagicMock()
            mock_pool_class.return_value = mock_pool
            mock_result = MagicMock()
            mock_result.get.side_effect = ValueError("Worker error")
            mock_pool.apply_async.return_value = mock_result

            with pytest.raises(ValueError) as excinfo:
                batch_concatenation(db_path, nworkers=2)

            assert "Worker error" in str(excinfo.value)

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_groups_tasks_by_variable(self, mock_concat_task):
        """Test that tasks are grouped by variable correctly."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            # Create multiple tasks for same variable
            tasks = [
                {
                    'output_file': '/output/var1_file1.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file1.nc',
                    'candidate_file': '/tmp/candidate1.nc',
                    'status': TASK_STATUS_NOT_STARTED
                },
                {
                    'output_file': '/output/var1_file2.nc',
                    'variable': 'table1/var1',  # Same variable
                    'input_files': '/input/file2.nc',
                    'candidate_file': '/tmp/candidate2.nc',
                    'status': TASK_STATUS_NOT_STARTED
                }
            ]
            create_test_database(db_path, tasks)

            mock_concat_task.return_value = ['result1', 'result2']

            result = batch_concatenation(db_path, nworkers=1)

            # Should be called once for the variable (not once per task)
            assert mock_concat_task.call_count == 1

            # Verify the variable name
            call_args = mock_concat_task.call_args[0]
            assert call_args[0] == 'table1/var1'

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_logs_task_count_per_variable(self, mock_concat_task, caplog):
        """Test that the task count per variable is logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            # Create multiple tasks for same variable
            tasks = [
                {
                    'output_file': '/output/var1_file1.nc',
                    'variable': 'table1/var1',
                    'input_files': '/input/file1.nc',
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

            mock_concat_task.return_value = ['result1', 'result2']

            with caplog.at_level(logging.INFO):
                batch_concatenation(db_path, nworkers=1)

            # Verify log shows count
            assert "table1/var1 (2)" in caplog.text

    def test_batch_concatenation_raises_error_if_db_not_exists(self):
        """Test that an error is raised if database doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "nonexistent.db")

            with pytest.raises(sqlite3.OperationalError):
                batch_concatenation(db_path, nworkers=1)

    @patch('cdds.convert.concatenation.concatenation_task')
    def test_batch_concatenation_uses_default_timeout(self, mock_concat_task):
        """Test that DEFAULT_SQLITE_TIMEOUT is used when timeout not specified."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            tasks = [{
                'output_file': '/output/var1.nc',
                'variable': 'table1/var1',
                'input_files': '/input/file1.nc',
                'candidate_file': '/tmp/candidate1.nc',
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            mock_concat_task.return_value = ['result1']

            # Call without timeout parameter
            batch_concatenation(db_path, nworkers=1)

            # Verify timeout was set (to default value of 30)
            call_kwargs = mock_concat_task.call_args[1]
            assert 'timeout' in call_kwargs
            assert call_kwargs['timeout'] == 30  # DEFAULT_SQLITE_TIMEOUT
