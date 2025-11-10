# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.convert.concatenation module
"""
import os
import sqlite3
import pytest
from unittest.mock import Mock, patch, MagicMock, call

from cdds.convert.exceptions import ConcatenationError
from cdds.convert.concatenation import (
    prepare_to_concatenate_files, concatenate_files, move_single_file,
    batch_concatenation, concatenation_task, run_single_concatenation_task,
    delete_originals
)


class TestPrepareToConcatenateFiles:
    """Tests for prepare_to_concatenate_files function"""

    @patch('cdds.convert.concatenation.os.path.isdir')
    def test_prepare_no_work_needed(self, mock_isdir):
        """Test when output directory already exists"""
        mock_isdir.return_value = True

        prepare_to_concatenate_files(['/input/file1.nc'], '/output/result.nc', False)

        # Should not raise exception

    @patch('cdds.convert.concatenation.os.makedirs')
    @patch('cdds.convert.concatenation.os.path.isdir')
    def test_prepare_creates_directory(self, mock_isdir, mock_makedirs):
        """Test creating output directory"""
        mock_isdir.return_value = False

        prepare_to_concatenate_files(['/input/file1.nc'], '/output/result.nc', False)

        mock_makedirs.assert_called_once_with('/output')

    def test_prepare_dummy_run(self):
        """Test prepare in dummy run mode"""
        # Should not raise exception or create anything
        prepare_to_concatenate_files(['/input/file1.nc'], '/output/result.nc', True)


class TestConcatenateFiles:
    """Tests for concatenate_files function"""

    @patch('cdds.convert.concatenation.os.rename')
    @patch('cdds.convert.concatenation.run_command')
    def test_concatenate_files_success(self, mock_run_command, mock_rename):
        """Test successful file concatenation"""
        input_files = ['/input/file1.nc', '/input/file2.nc']
        output_file = '/output/result.nc'
        candidate_file = '/output/result_candidate.nc'

        result = concatenate_files(input_files, output_file, candidate_file, dummy_run=False)

        mock_run_command.assert_called_once()
        mock_rename.assert_called_once_with(candidate_file, output_file)
        assert 'ncrcat' in result

    def test_concatenate_files_dummy_run(self):
        """Test concatenate in dummy run mode"""
        input_files = ['/input/file1.nc', '/input/file2.nc']
        output_file = '/output/result.nc'
        candidate_file = '/output/result_candidate.nc'

        result = concatenate_files(input_files, output_file, candidate_file, dummy_run=True)

        assert 'ncrcat' in result

    @patch('cdds.convert.concatenation.run_command')
    def test_concatenate_files_failure(self, mock_run_command):
        """Test concatenation failure"""
        mock_run_command.side_effect = ConcatenationError('ncrcat failed')

        input_files = ['/input/file1.nc', '/input/file2.nc']
        output_file = '/output/result.nc'
        candidate_file = '/output/result_candidate.nc'

        with pytest.raises(ConcatenationError):
            concatenate_files(input_files, output_file, candidate_file, dummy_run=False)

    @patch('cdds.convert.concatenation.os.rename')
    @patch('cdds.convert.concatenation.run_command')
    def test_concatenate_files_includes_all_inputs(self, mock_run_command, mock_rename):
        """Test that all input files are included in command"""
        input_files = ['/input/file1.nc', '/input/file2.nc', '/input/file3.nc']
        output_file = '/output/result.nc'
        candidate_file = '/output/result_candidate.nc'

        concatenate_files(input_files, output_file, candidate_file, dummy_run=False)

        call_args = mock_run_command.call_args[0][0]
        for input_file in input_files:
            assert input_file in call_args


class TestMoveSingleFile:
    """Tests for move_single_file function"""

    @patch('cdds.convert.concatenation.os.rename')
    def test_move_single_file_success(self, mock_rename):
        """Test successful file move"""
        input_file = '/input/file1.nc'
        output_file = '/output/result.nc'

        result = move_single_file(input_file, output_file, dummy_run=False)

        mock_rename.assert_called_once_with(input_file, output_file)
        assert 'Moving' in result

    def test_move_single_file_dummy_run(self):
        """Test move in dummy run mode"""
        input_file = '/input/file1.nc'
        output_file = '/output/result.nc'

        result = move_single_file(input_file, output_file, dummy_run=True)

        assert 'Moving' in result


class TestBatchConcatenation:
    """Tests for batch_concatenation function"""

    @patch('cdds.convert.concatenation.concatenation_task')
    @patch('cdds.convert.concatenation.sqlite3.connect')
    def test_batch_concatenation_single_worker(self, mock_connect, mock_task):
        """Test batch concatenation with single worker"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.return_value = [('Amon/tas', 2)]
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        mock_task.return_value = ['result1', 'result2']

        result = batch_concatenation('test.db', 1)

        mock_task.assert_called_once()
        assert len(result) == 1

    @patch('cdds.convert.concatenation.multiprocessing.Pool')
    @patch('cdds.convert.concatenation.sqlite3.connect')
    def test_batch_concatenation_multiple_workers(self, mock_connect, mock_pool_class):
        """Test batch concatenation with multiple workers"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.return_value = [('Amon/tas', 2), ('Amon/pr', 1)]
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        mock_pool = Mock()
        mock_result1 = Mock()
        mock_result1.get.return_value = ['result1']
        mock_result2 = Mock()
        mock_result2.get.return_value = ['result2']
        mock_pool.apply_async.side_effect = [mock_result1, mock_result2]
        mock_pool_class.return_value = mock_pool

        result = batch_concatenation('test.db', 2)

        assert mock_pool.apply_async.call_count == 2

    @patch('cdds.convert.concatenation.multiprocessing.Pool')
    @patch('cdds.convert.concatenation.sqlite3.connect')
    def test_batch_concatenation_handles_exceptions(self, mock_connect, mock_pool_class):
        """Test that batch concatenation handles exceptions from workers"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.return_value = [('Amon/tas', 1)]
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        mock_pool = Mock()
        mock_result = Mock()
        mock_result.get.side_effect = Exception('Worker failed')
        mock_pool.apply_async.return_value = mock_result
        mock_pool_class.return_value = mock_pool

        with pytest.raises(Exception) as exc_info:
            batch_concatenation('test.db', 2)

        assert 'Worker failed' in str(exc_info.value)

    @patch('cdds.convert.concatenation.concatenation_task')
    @patch('cdds.convert.concatenation.sqlite3.connect')
    def test_batch_concatenation_raises_on_errors(self, mock_connect, mock_task):
        """Test that RuntimeError is raised when concatenation errors occur"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.return_value = [('Amon/tas', 1)]
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        # Return an exception as a result
        mock_task.return_value = [ConcatenationError('Failed')]

        with pytest.raises(RuntimeError) as exc_info:
            batch_concatenation('test.db', 1)

        assert 'Concatenation errors found' in str(exc_info.value)


class TestConcatenationTask:
    """Tests for concatenation_task function"""

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    @patch('cdds.convert.concatenation.sqlite3.connect')
    def test_concatenation_task_processes_all_files(self, mock_connect, mock_run_single):
        """Test that concatenation_task processes all files for a variable"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.return_value = [
            ('/output/file1.nc', '/input/file1a.nc /input/file1b.nc',
             '/tmp/candidate1.nc', 'NOT_STARTED'),
            ('/output/file2.nc', '/input/file2a.nc /input/file2b.nc',
             '/tmp/candidate2.nc', 'NOT_STARTED')
        ]
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        mock_run_single.return_value = 'success'

        result = concatenation_task('Amon/tas', 'test.db')

        assert mock_run_single.call_count == 2

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    @patch('cdds.convert.concatenation.sqlite3.connect')
    def test_concatenation_task_skips_completed(self, mock_connect, mock_run_single):
        """Test that completed tasks are skipped"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.return_value = [
            ('/output/file1.nc', '/input/file1a.nc', '/tmp/candidate1.nc', 'COMPLETE'),
        ]
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        result = concatenation_task('Amon/tas', 'test.db')

        mock_run_single.assert_not_called()

    @patch('cdds.convert.concatenation.run_single_concatenation_task')
    @patch('cdds.convert.concatenation.sqlite3.connect')
    def test_concatenation_task_handles_empty_input_files(self, mock_connect, mock_run_single):
        """Test handling of tasks with no input files"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.return_value = [
            ('/output/file1.nc', '', '/tmp/candidate1.nc', 'NOT_STARTED'),
        ]
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        result = concatenation_task('Amon/tas', 'test.db')

        # Should not call run_single for empty input
        mock_run_single.assert_not_called()


class TestRunSingleConcatenationTask:
    """Tests for run_single_concatenation_task function"""

    @patch('cdds.convert.concatenation.delete_originals')
    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_multiple_files(self, mock_prepare,
                                                          mock_concatenate,
                                                          mock_delete):
        """Test running single concatenation task with multiple files"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.return_value = Mock(rowcount=1)
        mock_conn.cursor.return_value = mock_cursor

        mock_concatenate.return_value = 'ncrcat command'

        input_files = ['/input/file1.nc', '/input/file2.nc']
        output_file = '/output/result.nc'
        candidate_file = '/tmp/candidate.nc'

        result = run_single_concatenation_task(
            mock_conn, output_file, input_files, candidate_file,
            dummy_run=False, delete_source=True
        )

        mock_prepare.assert_called_once()
        mock_concatenate.assert_called_once()
        mock_delete.assert_called_once()
        assert result == 'ncrcat command'

    @patch('cdds.convert.concatenation.move_single_file')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_single_file(self, mock_prepare, mock_move):
        """Test running single concatenation task with single file (move only)"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.return_value = Mock(rowcount=1)
        mock_conn.cursor.return_value = mock_cursor

        mock_move.return_value = 'move command'

        input_files = ['/input/file1.nc']
        output_file = '/output/result.nc'
        candidate_file = '/tmp/candidate.nc'

        result = run_single_concatenation_task(
            mock_conn, output_file, input_files, candidate_file,
            dummy_run=False, delete_source=True
        )

        mock_prepare.assert_called_once()
        mock_move.assert_called_once()
        assert result == 'move command'

    @patch('cdds.convert.concatenation.concatenate_files')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_handles_failure(self, mock_prepare, mock_concatenate):
        """Test handling of concatenation failure"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.return_value = Mock(rowcount=1)
        mock_conn.cursor.return_value = mock_cursor

        mock_concatenate.side_effect = ConcatenationError('ncrcat failed')

        input_files = ['/input/file1.nc', '/input/file2.nc']
        output_file = '/output/result.nc'
        candidate_file = '/tmp/candidate.nc'

        result = run_single_concatenation_task(
            mock_conn, output_file, input_files, candidate_file,
            dummy_run=False, delete_source=True
        )

        # Result should be the exception
        assert isinstance(result, ConcatenationError)

    def test_run_single_concatenation_task_dummy_run(self):
        """Test running task in dummy run mode"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor

        with patch('cdds.convert.concatenation.prepare_to_concatenate_files'):
            with patch('cdds.convert.concatenation.concatenate_files') as mock_concatenate:
                mock_concatenate.return_value = 'command'

                input_files = ['/input/file1.nc', '/input/file2.nc']
                output_file = '/output/result.nc'
                candidate_file = '/tmp/candidate.nc'

                result = run_single_concatenation_task(
                    mock_conn, output_file, input_files, candidate_file,
                    dummy_run=True, delete_source=True
                )

                # Database should not be updated in dummy run
                assert mock_cursor.execute.call_count == 0

    @patch('cdds.convert.concatenation.delete_originals')
    @patch('cdds.convert.concatenation.move_single_file')
    @patch('cdds.convert.concatenation.prepare_to_concatenate_files')
    def test_run_single_concatenation_task_no_delete_single_file(self, mock_prepare,
                                                                  mock_move, mock_delete):
        """Test that single file move doesn't trigger delete"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.return_value = Mock(rowcount=1)
        mock_conn.cursor.return_value = mock_cursor

        mock_move.return_value = 'move command'

        input_files = ['/input/file1.nc']
        output_file = '/output/result.nc'
        candidate_file = '/tmp/candidate.nc'

        result = run_single_concatenation_task(
            mock_conn, output_file, input_files, candidate_file,
            dummy_run=False, delete_source=True
        )

        # Should not delete when moving single file
        mock_delete.assert_not_called()


class TestDeleteOriginals:
    """Tests for delete_originals function"""

    @patch('cdds.convert.concatenation.os.unlink')
    @patch('cdds.convert.concatenation.os.path.exists')
    def test_delete_originals_success(self, mock_exists, mock_unlink):
        """Test successful deletion of original files"""
        mock_exists.return_value = True

        mock_conn = Mock()
        mock_cursor = Mock()

        # Mock status check
        status_result = Mock()
        status_result.fetchone.return_value = ('COMPLETE',)

        # Mock input files retrieval
        files_result = Mock()
        files_result.fetchone.return_value = ('/input/file1.nc /input/file2.nc',)

        mock_cursor.execute.side_effect = [status_result, files_result]
        mock_conn.cursor.return_value = mock_cursor

        delete_originals(mock_conn, '/output/result.nc')

        assert mock_unlink.call_count == 2

    @patch('cdds.convert.concatenation.os.path.exists')
    def test_delete_originals_checks_status(self, mock_exists):
        """Test that delete checks task completion status"""
        mock_exists.return_value = True

        mock_conn = Mock()
        mock_cursor = Mock()

        # Mock status check - not complete
        status_result = Mock()
        status_result.fetchone.return_value = ('STARTED',)

        mock_cursor.execute.return_value = status_result
        mock_conn.cursor.return_value = mock_cursor

        with pytest.raises(ConcatenationError) as exc_info:
            delete_originals(mock_conn, '/output/result.nc')

        assert 'must be "COMPLETE"' in str(exc_info.value)

    @patch('cdds.convert.concatenation.os.path.exists')
    def test_delete_originals_checks_output_exists(self, mock_exists):
        """Test that delete checks output file exists"""
        def exists_side_effect(path):
            # Output file doesn't exist
            if 'output' in path:
                return False
            return True

        mock_exists.side_effect = exists_side_effect

        mock_conn = Mock()
        mock_cursor = Mock()

        # Mock status check - complete
        status_result = Mock()
        status_result.fetchone.return_value = ('COMPLETE',)

        mock_cursor.execute.return_value = status_result
        mock_conn.cursor.return_value = mock_cursor

        with pytest.raises(ConcatenationError) as exc_info:
            delete_originals(mock_conn, '/output/result.nc')

        assert 'output_file not found' in str(exc_info.value)

    @patch('cdds.convert.concatenation.os.unlink')
    @patch('cdds.convert.concatenation.os.path.exists')
    def test_delete_originals_handles_deletion_error(self, mock_exists, mock_unlink):
        """Test handling of deletion errors"""
        mock_exists.return_value = True
        mock_unlink.side_effect = OSError('Permission denied')

        mock_conn = Mock()
        mock_cursor = Mock()

        status_result = Mock()
        status_result.fetchone.return_value = ('COMPLETE',)

        files_result = Mock()
        files_result.fetchone.return_value = ('/input/file1.nc',)

        mock_cursor.execute.side_effect = [status_result, files_result]
        mock_conn.cursor.return_value = mock_cursor

        with pytest.raises(OSError):
            delete_originals(mock_conn, '/output/result.nc')
