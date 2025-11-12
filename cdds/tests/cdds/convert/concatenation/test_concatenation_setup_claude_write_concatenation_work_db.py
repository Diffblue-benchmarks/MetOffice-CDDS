# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db
"""
import os
import sqlite3
import tempfile
import pytest
from datetime import datetime
from unittest.mock import patch

from cdds.convert.concatenation.concatenation_setup import write_concatenation_work_db
from cdds.convert.constants import TASK_STATUS_NOT_STARTED
from cdds.common.constants import LOG_TIMESTAMP_FORMAT


class TestWriteConcatenationWorkDb:
    """Tests for the write_concatenation_work_db function."""

    def setup_method(self):
        """Set up test fixtures with temporary directory."""
        self.temp_dir = tempfile.mkdtemp()

    def teardown_method(self):
        """Clean up temporary files and directories."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_write_concatenation_work_db_creates_database(self):
        """Test that write_concatenation_work_db creates a SQLite database."""
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20041231.nc',
                '/input/var_20050101-20091231.nc'
            ]
        }
        output_file = os.path.join(self.temp_dir, 'test.db')

        write_concatenation_work_db(concatenation_work, output_file)

        # Check database was created
        assert os.path.exists(output_file)
        assert os.path.isfile(output_file)

    def test_write_concatenation_work_db_with_memory_database(self):
        """Test that write_concatenation_work_db works with in-memory database."""
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20041231.nc'
            ]
        }

        # Use :memory: to create in-memory database
        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        assert conn is not None
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM concatenation_tasks')
        count = cursor.fetchone()[0]
        assert count == 1
        conn.close()

    def test_write_concatenation_work_db_schema(self):
        """Test that the database has the correct schema."""
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20041231.nc'
            ]
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(concatenation_tasks)")
        columns = {row[1]: row[2] for row in cursor.fetchall()}

        assert 'output_file' in columns
        assert 'variable' in columns
        assert 'input_files' in columns
        assert 'candidate_file' in columns
        assert 'start_timestamp' in columns
        assert 'complete_timestamp' in columns
        assert 'status' in columns
        conn.close()

    def test_write_concatenation_work_db_single_task(self):
        """Test writing a single concatenation task to database."""
        concatenation_work = {
            '/output/Amon/tas/tas_Amon_model_exp_r1_20000101-20091231.nc': [
                '/input/Amon/tas/tas_Amon_model_exp_r1_20000101-20041231.nc',
                '/input/Amon/tas/tas_Amon_model_exp_r1_20050101-20091231.nc'
            ]
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute('SELECT output_file, variable, input_files, candidate_file, status FROM concatenation_tasks')
        row = cursor.fetchone()

        assert row[0] == '/output/Amon/tas/tas_Amon_model_exp_r1_20000101-20091231.nc'
        assert row[1] == 'Amon/tas'
        assert row[2] == '/input/Amon/tas/tas_Amon_model_exp_r1_20000101-20041231.nc /input/Amon/tas/tas_Amon_model_exp_r1_20050101-20091231.nc'
        assert row[3] == '/input/Amon/tas/tas_Amon_model_exp_r1_20000101-20091231_candidate.nc'
        assert row[4] == TASK_STATUS_NOT_STARTED
        conn.close()

    def test_write_concatenation_work_db_multiple_tasks(self):
        """Test writing multiple concatenation tasks to database."""
        concatenation_work = {
            '/output/Amon/tas/tas_Amon_model_exp_r1_20000101-20091231.nc': [
                '/input/Amon/tas/tas_Amon_model_exp_r1_20000101-20041231.nc',
                '/input/Amon/tas/tas_Amon_model_exp_r1_20050101-20091231.nc'
            ],
            '/output/Omon/tos/tos_Omon_model_exp_r1_20000101-20091231.nc': [
                '/input/Omon/tos/tos_Omon_model_exp_r1_20000101-20041231.nc',
                '/input/Omon/tos/tos_Omon_model_exp_r1_20050101-20091231.nc'
            ]
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM concatenation_tasks')
        count = cursor.fetchone()[0]
        assert count == 2

        cursor.execute('SELECT output_file FROM concatenation_tasks ORDER BY output_file')
        rows = cursor.fetchall()
        assert 'tas' in rows[0][0]
        assert 'tos' in rows[1][0]
        conn.close()

    def test_write_concatenation_work_db_candidate_file_generation(self):
        """Test that candidate file path is generated correctly."""
        concatenation_work = {
            '/output/table/var/var_table_model_exp_r1_20000101-20091231.nc': [
                '/input/table/var/var_table_model_exp_r1_20000101-20041231.nc'
            ]
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute('SELECT candidate_file FROM concatenation_tasks')
        candidate_file = cursor.fetchone()[0]

        # Candidate file should be in same dir as input, with _candidate.nc suffix
        assert candidate_file == '/input/table/var/var_table_model_exp_r1_20000101-20091231_candidate.nc'
        conn.close()

    def test_write_concatenation_work_db_variable_extraction(self):
        """Test that variable name is extracted correctly from output filename."""
        concatenation_work = {
            '/output/Amon/tas/tas_Amon_model_exp_r1_20000101-20091231.nc': [
                '/input/tas_Amon_model_exp_r1_20000101-20041231.nc'
            ],
            '/output/day/pr/pr_day_model_exp_r1_20000101-20091231.nc': [
                '/input/pr_day_model_exp_r1_20000101-20041231.nc'
            ]
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute('SELECT variable FROM concatenation_tasks ORDER BY variable')
        variables = [row[0] for row in cursor.fetchall()]

        # Variable should be 'table/var' (reversed first two components)
        assert 'Amon/tas' in variables
        assert 'day/pr' in variables
        conn.close()

    def test_write_concatenation_work_db_adds_db_extension(self):
        """Test that .db extension is added if not present."""
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20041231.nc'
            ]
        }
        output_file = os.path.join(self.temp_dir, 'test')

        write_concatenation_work_db(concatenation_work, output_file)

        # Should add .db extension
        assert os.path.exists(output_file + '.db')
        assert not os.path.exists(output_file)

    def test_write_concatenation_work_db_keeps_db_extension(self):
        """Test that .db extension is not duplicated if already present."""
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20041231.nc'
            ]
        }
        output_file = os.path.join(self.temp_dir, 'test.db')

        write_concatenation_work_db(concatenation_work, output_file)

        # Should not add another .db
        assert os.path.exists(output_file)
        assert not os.path.exists(output_file + '.db')

    def test_write_concatenation_work_db_close_db_false_returns_connection(self):
        """Test that close_db=False returns the database connection."""
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20041231.nc'
            ]
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        assert conn is not None
        assert isinstance(conn, sqlite3.Connection)
        # Connection should be open
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM concatenation_tasks')
        assert cursor.fetchone()[0] == 1
        conn.close()

    def test_write_concatenation_work_db_close_db_true_returns_none(self):
        """Test that close_db=True returns None."""
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20041231.nc'
            ]
        }
        output_file = os.path.join(self.temp_dir, 'test.db')

        result = write_concatenation_work_db(concatenation_work, output_file, close_db=True)

        assert result is None

    def test_write_concatenation_work_db_renames_existing_file(self):
        """Test that existing database file is renamed with timestamp."""
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20041231.nc'
            ]
        }
        output_file = os.path.join(self.temp_dir, 'test.db')

        # Create existing database
        conn1 = sqlite3.connect(output_file)
        conn1.execute('CREATE TABLE test (id INTEGER)')
        conn1.commit()
        conn1.close()

        # Mock datetime to control timestamp
        mock_timestamp = '2025-01-15T1230Z'
        with patch('cdds.convert.concatenation.concatenation_setup.datetime') as mock_datetime:
            mock_datetime.utcnow.return_value.strftime.return_value = mock_timestamp

            write_concatenation_work_db(concatenation_work, output_file)

        # Original file should exist with new data
        assert os.path.exists(output_file)
        # Renamed file should exist
        renamed_file = output_file + '.' + mock_timestamp
        assert os.path.exists(renamed_file)

        # Verify renamed file has old structure
        conn = sqlite3.connect(renamed_file)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        assert 'test' in tables
        assert 'concatenation_tasks' not in tables
        conn.close()

        # Verify new file has correct structure
        conn = sqlite3.connect(output_file)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        assert 'concatenation_tasks' in tables
        conn.close()

    def test_write_concatenation_work_db_sorted_output(self):
        """Test that tasks are written in sorted order by output filename."""
        concatenation_work = {
            '/output/z_file.nc': ['/input/z_file.nc'],
            '/output/a_file.nc': ['/input/a_file.nc'],
            '/output/m_file.nc': ['/input/m_file.nc']
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute('SELECT output_file FROM concatenation_tasks')
        files = [row[0] for row in cursor.fetchall()]

        # Should be in alphabetical order
        assert files == ['/output/a_file.nc', '/output/m_file.nc', '/output/z_file.nc']
        conn.close()

    def test_write_concatenation_work_db_empty_work(self):
        """Test writing an empty concatenation work dictionary."""
        concatenation_work = {}

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM concatenation_tasks')
        count = cursor.fetchone()[0]
        assert count == 0
        conn.close()

    def test_write_concatenation_work_db_single_input_file(self):
        """Test task with a single input file."""
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20091231.nc'
            ]
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute('SELECT input_files FROM concatenation_tasks')
        input_files = cursor.fetchone()[0]

        assert input_files == '/input/var_20000101-20091231.nc'
        conn.close()

    def test_write_concatenation_work_db_many_input_files(self):
        """Test task with many input files."""
        input_files = [f'/input/var_200{i}0101-200{i}1231.nc' for i in range(10)]
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': input_files
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute('SELECT input_files FROM concatenation_tasks')
        stored_files = cursor.fetchone()[0]

        # Should be space-separated
        assert stored_files == ' '.join(input_files)
        conn.close()

    def test_write_concatenation_work_db_timestamps_initially_null(self):
        """Test that start_timestamp and complete_timestamp are initially NULL."""
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20041231.nc'
            ]
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute('SELECT start_timestamp, complete_timestamp FROM concatenation_tasks')
        row = cursor.fetchone()

        assert row[0] is None
        assert row[1] is None
        conn.close()

    def test_write_concatenation_work_db_output_file_unique_constraint(self):
        """Test that output_file has UNIQUE constraint."""
        # Create database with one task
        concatenation_work1 = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20041231.nc'
            ]
        }
        conn = write_concatenation_work_db(concatenation_work1, ':memory:', close_db=False)

        # Try to insert duplicate output_file
        cursor = conn.cursor()
        insert_sql = ('INSERT INTO concatenation_tasks '
                      '(output_file, variable, input_files, candidate_file, status) '
                      'VALUES (?, ?, ?, ?, ?)')
        values = [
            '/output/table/var/output_20000101-20091231.nc',
            'table/var',
            '/input/other.nc',
            '/input/candidate.nc',
            TASK_STATUS_NOT_STARTED
        ]

        # Should raise an error due to UNIQUE constraint
        with pytest.raises(sqlite3.IntegrityError):
            cursor.execute(insert_sql, values)

        conn.close()

    def test_write_concatenation_work_db_with_climatology_files(self):
        """Test writing tasks with climatology files (-clim.nc extension)."""
        concatenation_work = {
            '/output/table/var/var_table_model_exp_r1_20000101-20091231-clim.nc': [
                '/input/var_table_model_exp_r1_20000101-20041231-clim.nc',
                '/input/var_table_model_exp_r1_20050101-20091231-clim.nc'
            ]
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute('SELECT output_file, candidate_file FROM concatenation_tasks')
        row = cursor.fetchone()

        assert '-clim.nc' in row[0]
        # Candidate file should use base name without -clim.nc, then add _candidate.nc
        assert row[1] == '/input/var_table_model_exp_r1_20000101-20091231-clim_candidate.nc'
        conn.close()

    def test_write_concatenation_work_db_rename_failure_raises_exception(self):
        """Test that OSError during rename is raised."""
        concatenation_work = {
            '/output/table/var/output_20000101-20091231.nc': [
                '/input/var_20000101-20041231.nc'
            ]
        }
        output_file = os.path.join(self.temp_dir, 'test.db')

        # Create existing database
        conn1 = sqlite3.connect(output_file)
        conn1.close()

        # Mock os.rename to raise OSError
        with patch('cdds.convert.concatenation.concatenation_setup.os.rename') as mock_rename:
            mock_rename.side_effect = OSError('Permission denied')

            with pytest.raises(OSError, match='Permission denied'):
                write_concatenation_work_db(concatenation_work, output_file)

    def test_write_concatenation_work_db_complex_path_structure(self):
        """Test with complex directory paths in output and input files."""
        concatenation_work = {
            '/very/deep/output/path/Amon/tas/tas_Amon_model_exp_r1_20000101-20091231.nc': [
                '/very/deep/input/path/Amon/tas/tas_Amon_model_exp_r1_20000101-20041231.nc',
                '/very/deep/input/path/Amon/tas/tas_Amon_model_exp_r1_20050101-20091231.nc'
            ]
        }

        conn = write_concatenation_work_db(concatenation_work, ':memory:', close_db=False)

        cursor = conn.cursor()
        cursor.execute('SELECT candidate_file FROM concatenation_tasks')
        candidate_file = cursor.fetchone()[0]

        # Candidate should be in same directory as first input file
        assert candidate_file.startswith('/very/deep/input/path/Amon/tas/')
        assert candidate_file.endswith('_candidate.nc')
        conn.close()
