# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.concatenation.delete_originals function.
"""
import os
import pytest
import tempfile
import sqlite3
import logging

from cdds.convert.concatenation import delete_originals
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


class TestDeleteOriginals:
    """Tests for delete_originals function."""

    def test_delete_originals_deletes_multiple_files(self):
        """Test that multiple input files are deleted successfully."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            # Create actual input files
            input1 = os.path.join(tmpdir, "input1.nc")
            input2 = os.path.join(tmpdir, "input2.nc")
            input3 = os.path.join(tmpdir, "input3.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            for f in [input1, input2, input3, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': f'{input1} {input2} {input3}',
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            # Verify files exist before deletion
            assert os.path.exists(input1)
            assert os.path.exists(input2)
            assert os.path.exists(input3)

            delete_originals(db_conn, output_file)

            # Verify files were deleted
            assert not os.path.exists(input1)
            assert not os.path.exists(input2)
            assert not os.path.exists(input3)

            # Verify output file still exists
            assert os.path.exists(output_file)

            db_conn.close()

    def test_delete_originals_deletes_single_file(self):
        """Test that a single input file is deleted successfully."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            for f in [input1, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            assert os.path.exists(input1)

            delete_originals(db_conn, output_file)

            assert not os.path.exists(input1)
            assert os.path.exists(output_file)

            db_conn.close()

    def test_delete_originals_raises_error_if_status_not_complete(self):
        """Test that ConcatenationError is raised if status is not COMPLETE."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            for f in [input1, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_NOT_STARTED  # Not complete
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with pytest.raises(ConcatenationError) as excinfo:
                delete_originals(db_conn, output_file)

            assert "must be" in str(excinfo.value)
            assert "COMPLETE" in str(excinfo.value)

            # Verify files were NOT deleted
            assert os.path.exists(input1)

            db_conn.close()

    def test_delete_originals_raises_error_if_status_started(self):
        """Test that ConcatenationError is raised if status is STARTED."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            for f in [input1, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_STARTED
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with pytest.raises(ConcatenationError) as excinfo:
                delete_originals(db_conn, output_file)

            assert "STARTED" in str(excinfo.value)
            assert os.path.exists(input1)

            db_conn.close()

    def test_delete_originals_raises_error_if_status_failed(self):
        """Test that ConcatenationError is raised if status is FAILED."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            for f in [input1, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_FAILED
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with pytest.raises(ConcatenationError) as excinfo:
                delete_originals(db_conn, output_file)

            assert "FAILED" in str(excinfo.value)
            assert os.path.exists(input1)

            db_conn.close()

    def test_delete_originals_raises_error_if_output_file_not_exists(self):
        """Test that ConcatenationError is raised if output file doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Create input but NOT output file
            with open(input1, 'w') as file:
                file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with pytest.raises(ConcatenationError) as excinfo:
                delete_originals(db_conn, output_file)

            assert "output_file not found" in str(excinfo.value)

            # Verify input file was NOT deleted
            assert os.path.exists(input1)

            db_conn.close()

    def test_delete_originals_raises_error_if_input_file_not_exists(self):
        """Test that OSError is raised if input file doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Create output but NOT input file
            with open(output_file, 'w') as file:
                file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,  # File doesn't exist
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with pytest.raises(OSError):
                delete_originals(db_conn, output_file)

            db_conn.close()

    def test_delete_originals_logs_confirmation(self, caplog):
        """Test that confirmation logging occurs."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            for f in [input1, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with caplog.at_level(logging.INFO):
                delete_originals(db_conn, output_file)

            assert f'Confirming completion for "{output_file}"' in caplog.text

            db_conn.close()

    def test_delete_originals_logs_file_count(self, caplog):
        """Test that the number of files for deletion is logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            input2 = os.path.join(tmpdir, "input2.nc")
            input3 = os.path.join(tmpdir, "input3.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            for f in [input1, input2, input3, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': f'{input1} {input2} {input3}',
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with caplog.at_level(logging.INFO):
                delete_originals(db_conn, output_file)

            assert "Found 3 files for deletion" in caplog.text
            assert input1 in caplog.text
            assert input2 in caplog.text
            assert input3 in caplog.text

            db_conn.close()

    def test_delete_originals_logs_completion(self, caplog):
        """Test that completion is logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            for f in [input1, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with caplog.at_level(logging.INFO):
                delete_originals(db_conn, output_file)

            assert "Deletions complete." in caplog.text

            db_conn.close()

    def test_delete_originals_logs_error_for_status(self, caplog):
        """Test that status error is logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            for f in [input1, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_NOT_STARTED
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with caplog.at_level(logging.ERROR):
                with pytest.raises(ConcatenationError):
                    delete_originals(db_conn, output_file)

            assert "Status for output_file" in caplog.text
            assert "must be" in caplog.text

            db_conn.close()

    def test_delete_originals_logs_error_for_missing_output(self, caplog):
        """Test that missing output file error is logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Only create input file
            with open(input1, 'w') as file:
                file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with caplog.at_level(logging.ERROR):
                with pytest.raises(ConcatenationError):
                    delete_originals(db_conn, output_file)

            assert "Cannot delete input_files" in caplog.text
            assert "output_file not found" in caplog.text

            db_conn.close()

    def test_delete_originals_logs_error_for_deletion_failure(self, caplog):
        """Test that deletion failure is logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Only create output (input doesn't exist)
            with open(output_file, 'w') as file:
                file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with caplog.at_level(logging.ERROR):
                with pytest.raises(OSError):
                    delete_originals(db_conn, output_file)

            assert "Deletion of" in caplog.text
            assert "failed. Error:" in caplog.text

            db_conn.close()

    def test_delete_originals_with_paths_without_spaces(self):
        """Test deletion with file paths without spaces (simple case)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input_dir = os.path.join(tmpdir, "inputdir")
            os.makedirs(input_dir)
            input1 = os.path.join(input_dir, "inputfile1.nc")
            input2 = os.path.join(input_dir, "inputfile2.nc")
            output_file = os.path.join(tmpdir, "outputfile.nc")

            for f in [input1, input2, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': f'{input1} {input2}',
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            delete_originals(db_conn, output_file)

            # Verify files were deleted
            assert not os.path.exists(input1)
            assert not os.path.exists(input2)
            assert os.path.exists(output_file)

            db_conn.close()

    def test_delete_originals_stops_on_first_deletion_error(self):
        """Test that deletion stops on first error (some files may remain)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            input2 = os.path.join(tmpdir, "input2_nonexistent.nc")
            input3 = os.path.join(tmpdir, "input3.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            # Create input1, input3, and output, but NOT input2
            for f in [input1, input3, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': f'{input1} {input2} {input3}',
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            with pytest.raises(OSError):
                delete_originals(db_conn, output_file)

            # input1 should be deleted (processed first)
            assert not os.path.exists(input1)
            # input2 doesn't exist (causes error)
            # input3 may or may not be deleted depending on order

            db_conn.close()

    def test_delete_originals_with_many_files(self):
        """Test deletion with many input files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            # Create 20 input files
            input_files = []
            for i in range(20):
                input_file = os.path.join(tmpdir, f"input{i}.nc")
                with open(input_file, 'w') as f:
                    f.write("test data")
                input_files.append(input_file)

            output_file = os.path.join(tmpdir, "output.nc")
            with open(output_file, 'w') as f:
                f.write("output data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': ' '.join(input_files),
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            delete_originals(db_conn, output_file)

            # Verify all input files were deleted
            for input_file in input_files:
                assert not os.path.exists(input_file)

            # Verify output file still exists
            assert os.path.exists(output_file)

            db_conn.close()

    def test_delete_originals_with_absolute_paths(self):
        """Test deletion with absolute file paths."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.abspath(os.path.join(tmpdir, "input1.nc"))
            output_file = os.path.abspath(os.path.join(tmpdir, "output.nc"))

            for f in [input1, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            delete_originals(db_conn, output_file)

            assert not os.path.exists(input1)
            assert os.path.exists(output_file)

            db_conn.close()

    def test_delete_originals_preserves_other_files_in_directory(self):
        """Test that only specified input files are deleted, not other files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")

            input1 = os.path.join(tmpdir, "input1.nc")
            other_file = os.path.join(tmpdir, "other_file.nc")
            output_file = os.path.join(tmpdir, "output.nc")

            for f in [input1, other_file, output_file]:
                with open(f, 'w') as file:
                    file.write("test data")

            tasks = [{
                'output_file': output_file,
                'variable': 'table1/var1',
                'input_files': input1,  # Only input1 in list
                'candidate_file': os.path.join(tmpdir, 'candidate.nc'),
                'status': TASK_STATUS_COMPLETE
            }]
            create_test_database(db_path, tasks)

            db_conn = sqlite3.connect(db_path)

            delete_originals(db_conn, output_file)

            # Only input1 should be deleted
            assert not os.path.exists(input1)
            # Other files should remain
            assert os.path.exists(other_file)
            assert os.path.exists(output_file)

            db_conn.close()
