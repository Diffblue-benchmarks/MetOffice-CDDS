# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.concatenation.run_single_concatenation_task function.
"""
import os
import pytest
import tempfile
import sqlite3
import logging
from unittest.mock import patch, MagicMock

from cdds.convert.concatenation import run_single_concatenation_task
from cdds.convert.constants import (TASK_STATUS_NOT_STARTED, TASK_STATUS_COMPLETE,
                                    TASK_STATUS_STARTED, TASK_STATUS_FAILED)
from cdds.convert.exceptions import ConcatenationError


def create_test_database(db_path, tasks):
    """
    Helper function to create a test database with concatenation tasks.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    create_sql = ('CREATE TABLE concatenation_tasks '
                  '(output_file TEXT UNIQUE, variable TEXT, '
                  'input_files TEXT NOT NULL, candidate_file TEXT NOT NULL, '
                  'start_timestamp REAL, complete_timestamp REAL, '
                  'status TEXT)')
    cursor.execute(create_sql)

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


class TestRunSingleConcatenationTask:
    """Tests for run_single_concatenation_task function."""

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_multiple_files(self, mock_prepare, mock_concat):
        """Test run_single_concatenation_task with multiple input files."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'concat_command'

            result = run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc', '/input/file2.nc'],
                '/tmp/candidate.nc',
                dummy_run=False,
                delete_source=False
            )

            # Verify concatenate_files was called (not move_single_file)
            assert mock_concat.called
            assert result == 'concat_command'

            # Verify database was updated to COMPLETE
            cursor = db_conn.cursor()
            cursor.execute('SELECT status FROM concatenation_tasks WHERE output_file = ?',
                          ['/output/var1.nc'])
            status = cursor.fetchone()[0]
            assert status == TASK_STATUS_COMPLETE

            db_conn.close()

    @patch('cdds.convert.concatenation.move_single_file')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_single_file(self, mock_prepare, mock_move):
        """Test run_single_concatenation_task with single input file."""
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

            db_conn = sqlite3.connect(db_path)
            mock_move.return_value = 'move_command'

            result = run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc'],
                '/tmp/candidate.nc',
                dummy_run=False,
                delete_source=False
            )

            # Verify move_single_file was called (not concatenate_files)
            assert mock_move.called
            assert result == 'move_command'

            # Verify database was updated to COMPLETE
            cursor = db_conn.cursor()
            cursor.execute('SELECT status FROM concatenation_tasks WHERE output_file = ?',
                          ['/output/var1.nc'])
            status = cursor.fetchone()[0]
            assert status == TASK_STATUS_COMPLETE

            db_conn.close()

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_updates_status_to_started(self, mock_prepare,
                                                                      mock_concat):
        """Test that status is updated to STARTED before processing."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc', '/input/file2.nc'],
                '/tmp/candidate.nc',
                dummy_run=False,
                delete_source=False
            )

            # Verify status was updated (check final status is COMPLETE)
            cursor = db_conn.cursor()
            cursor.execute('SELECT status, start_timestamp FROM concatenation_tasks '
                          'WHERE output_file = ?', ['/output/var1.nc'])
            row = cursor.fetchone()
            status = row[0]
            start_timestamp = row[1]

            assert status == TASK_STATUS_COMPLETE
            assert start_timestamp is not None

            db_conn.close()

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_dummy_run_skips_db_updates(self, mock_prepare,
                                                                       mock_concat):
        """Test that dummy_run skips database updates."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc', '/input/file2.nc'],
                '/tmp/candidate.nc',
                dummy_run=True,
                delete_source=False
            )

            # Verify status was NOT updated
            cursor = db_conn.cursor()
            cursor.execute('SELECT status, start_timestamp, complete_timestamp '
                          'FROM concatenation_tasks WHERE output_file = ?',
                          ['/output/var1.nc'])
            row = cursor.fetchone()
            status = row[0]
            start_timestamp = row[1]
            complete_timestamp = row[2]

            assert status == TASK_STATUS_NOT_STARTED
            assert start_timestamp is None
            assert complete_timestamp is None

            db_conn.close()

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_handles_concatenation_error(self, mock_prepare,
                                                                        mock_concat):
        """Test that ConcatenationError sets status to FAILED."""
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

            db_conn = sqlite3.connect(db_path)

            # Mock to raise ConcatenationError
            error = ConcatenationError("Test error")
            mock_concat.side_effect = error

            result = run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc', '/input/file2.nc'],
                '/tmp/candidate.nc',
                dummy_run=False,
                delete_source=False
            )

            # Verify result is the exception
            assert result is error

            # Verify status was updated to FAILED
            cursor = db_conn.cursor()
            cursor.execute('SELECT status FROM concatenation_tasks WHERE output_file = ?',
                          ['/output/var1.nc'])
            status = cursor.fetchone()[0]
            assert status == TASK_STATUS_FAILED

            db_conn.close()

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_logs_error(self, mock_prepare, mock_concat, caplog):
        """Test that errors are logged."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.side_effect = ConcatenationError("Test error")

            with caplog.at_level(logging.CRITICAL):
                run_single_concatenation_task(
                    db_conn, '/output/var1.nc',
                    ['/input/file1.nc', '/input/file2.nc'],
                    '/tmp/candidate.nc',
                    dummy_run=False,
                    delete_source=False
                )

            # Verify error was logged
            assert "Concatenation of" in caplog.text
            assert "failed with error" in caplog.text
            assert "Test error" in caplog.text

            db_conn.close()

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_calls_prepare(self, mock_prepare, mock_concat):
        """Test that prepare_to_concatenate_files is called."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc', '/input/file2.nc'],
                '/tmp/candidate.nc',
                dummy_run=False,
                delete_source=False
            )

            # Verify prepare was called with correct arguments
            assert mock_prepare.called
            call_args = mock_prepare.call_args[0]
            assert call_args[0] == ['/input/file1.nc', '/input/file2.nc']
            assert call_args[1] == '/output/var1.nc'

            db_conn.close()

    @patch('cdds.convert.concatenation.delete_originals')
    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_deletes_source_when_enabled(self, mock_prepare,
                                                                        mock_concat,
                                                                        mock_delete):
        """Test that source files are deleted when delete_source=True."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc', '/input/file2.nc'],
                '/tmp/candidate.nc',
                dummy_run=False,
                delete_source=True
            )

            # Verify delete_originals was called
            assert mock_delete.called
            call_args = mock_delete.call_args[0]
            assert call_args[1] == '/output/var1.nc'

            db_conn.close()

    @patch('cdds.convert.concatenation.delete_originals')
    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_skips_delete_when_disabled(self, mock_prepare,
                                                                       mock_concat,
                                                                       mock_delete):
        """Test that source files are NOT deleted when delete_source=False."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc', '/input/file2.nc'],
                '/tmp/candidate.nc',
                dummy_run=False,
                delete_source=False
            )

            # Verify delete_originals was NOT called
            assert not mock_delete.called

            db_conn.close()

    @patch('cdds.convert.concatenation.delete_originals')
    @patch('cdds.convert.concatenation.move_single_file')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_skips_delete_for_single_file(self, mock_prepare,
                                                                         mock_move,
                                                                         mock_delete):
        """Test that delete_originals is NOT called for single file (move operation)."""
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

            db_conn = sqlite3.connect(db_path)
            mock_move.return_value = 'result'

            run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc'],
                '/tmp/candidate.nc',
                dummy_run=False,
                delete_source=True  # Even with delete_source=True
            )

            # Verify delete_originals was NOT called (single file uses move)
            assert not mock_delete.called

            db_conn.close()

    @patch('cdds.convert.concatenation.delete_originals')
    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_skips_delete_on_failure(self, mock_prepare,
                                                                    mock_concat,
                                                                    mock_delete):
        """Test that delete_originals is NOT called when concatenation fails."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.side_effect = ConcatenationError("Test error")

            run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc', '/input/file2.nc'],
                '/tmp/candidate.nc',
                dummy_run=False,
                delete_source=True
            )

            # Verify delete_originals was NOT called (failed)
            assert not mock_delete.called

            db_conn.close()

    @patch('cdds.convert.concatenation.delete_originals')
    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_skips_delete_on_dummy_run(self, mock_prepare,
                                                                      mock_concat,
                                                                      mock_delete):
        """Test that delete_originals is NOT called during dummy_run."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc', '/input/file2.nc'],
                '/tmp/candidate.nc',
                dummy_run=True,
                delete_source=True
            )

            # Verify delete_originals was NOT called (dummy run)
            assert not mock_delete.called

            db_conn.close()

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_logs_status(self, mock_prepare, mock_concat, caplog):
        """Test that final status is logged."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            with caplog.at_level(logging.INFO):
                run_single_concatenation_task(
                    db_conn, '/output/var1.nc',
                    ['/input/file1.nc', '/input/file2.nc'],
                    '/tmp/candidate.nc',
                    dummy_run=False,
                    delete_source=False
                )

            # Verify status logging
            assert "Reported status = COMPLETE" in caplog.text
            assert '"/output/var1.nc"' in caplog.text

            db_conn.close()

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_logs_execution(self, mock_prepare, mock_concat,
                                                          caplog):
        """Test that concatenation execution is logged."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            with caplog.at_level(logging.INFO):
                run_single_concatenation_task(
                    db_conn, '/output/var1.nc',
                    ['/input/file1.nc', '/input/file2.nc'],
                    '/tmp/candidate.nc',
                    dummy_run=False,
                    delete_source=False
                )

            # Verify execution logging
            assert "executing concatenation for file /output/var1.nc" in caplog.text

            db_conn.close()

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_logs_dummy_run_skip(self, mock_prepare, mock_concat,
                                                                caplog):
        """Test that dummy_run database skip is logged."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            with caplog.at_level(logging.INFO):
                run_single_concatenation_task(
                    db_conn, '/output/var1.nc',
                    ['/input/file1.nc', '/input/file2.nc'],
                    '/tmp/candidate.nc',
                    dummy_run=True,
                    delete_source=False
                )

            # Verify dummy run logging
            assert "skipping update for task start" in caplog.text
            assert "Skipped updating database as this is a dummy run" in caplog.text

            db_conn.close()

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_passes_dummy_run_to_subfunctions(self, mock_prepare,
                                                                             mock_concat):
        """Test that dummy_run is passed to prepare and concatenate functions."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc', '/input/file2.nc'],
                '/tmp/candidate.nc',
                dummy_run=True,
                delete_source=False
            )

            # Verify dummy_run was passed to prepare
            prepare_kwargs = mock_prepare.call_args[1]
            assert 'dummy_run' in prepare_kwargs
            assert prepare_kwargs['dummy_run'] is True

            # Verify dummy_run was passed to concatenate
            concat_kwargs = mock_concat.call_args[1]
            assert 'dummy_run' in concat_kwargs
            assert concat_kwargs['dummy_run'] is True

            db_conn.close()

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_updates_complete_timestamp(self, mock_prepare,
                                                                       mock_concat):
        """Test that complete_timestamp is set in database."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            run_single_concatenation_task(
                db_conn, '/output/var1.nc',
                ['/input/file1.nc', '/input/file2.nc'],
                '/tmp/candidate.nc',
                dummy_run=False,
                delete_source=False
            )

            # Verify complete_timestamp was set
            cursor = db_conn.cursor()
            cursor.execute('SELECT complete_timestamp FROM concatenation_tasks '
                          'WHERE output_file = ?', ['/output/var1.nc'])
            complete_timestamp = cursor.fetchone()[0]
            assert complete_timestamp is not None

            db_conn.close()

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_asserts_on_update_failure(self, mock_prepare,
                                                                      mock_concat):
        """Test that assertion error is raised if update fails."""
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

            db_conn = sqlite3.connect(db_path)
            mock_concat.return_value = 'result'

            # Try to update a non-existent output_file
            with pytest.raises(AssertionError) as excinfo:
                run_single_concatenation_task(
                    db_conn, '/output/nonexistent.nc',  # Wrong output file
                    ['/input/file1.nc', '/input/file2.nc'],
                    '/tmp/candidate.nc',
                    dummy_run=False,
                    delete_source=False
                )

            assert "update of concatenation_tasks list failed" in str(excinfo.value)

            db_conn.close()
