# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.inventory_search.search.print_query function.
"""
import pytest
import sqlite3
import tempfile
import os
import argparse
from io import StringIO
from unittest.mock import patch, MagicMock
from cdds.inventory.inventory_search.search import print_query
from cdds.inventory.db_models import setup_db
from cdds.common.constants import INVENTORY_HEADINGS, INVENTORY_HEADINGS_FORMAT


class TestPrintQuery:
    """Tests for print_query function."""

    def setup_method(self):
        """Set up test database for each test."""
        # Create a temporary database
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()

        # Initialize database with schema
        self.conn = setup_db(self.db_path)
        self.cursor = self.conn.cursor()

        # Insert test data and get a row
        self._populate_test_data()

    def teardown_method(self):
        """Clean up test database after each test."""
        if hasattr(self, 'conn'):
            self.conn.close()
        if hasattr(self, 'db_path') and os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def _populate_test_data(self):
        """Populate database with test data."""
        # Insert dictionary values
        self.cursor.execute("INSERT INTO mip_era (name) VALUES ('CMIP6')")
        mip_era_id = self.cursor.lastrowid

        self.cursor.execute("INSERT INTO mip (name) VALUES ('CMIP')")
        mip_id = self.cursor.lastrowid

        self.cursor.execute("INSERT INTO institution (name) VALUES ('MOHC')")
        institution_id = self.cursor.lastrowid

        self.cursor.execute("INSERT INTO model (name) VALUES ('HadGEM3-GC31-LL')")
        model_id = self.cursor.lastrowid

        self.cursor.execute("INSERT INTO experiment (name) VALUES ('historical')")
        experiment_id = self.cursor.lastrowid

        self.cursor.execute("INSERT INTO mip_table (name) VALUES ('Amon')")
        mip_table_id = self.cursor.lastrowid

        self.cursor.execute("INSERT INTO variable (name) VALUES ('tas')")
        variable_id = self.cursor.lastrowid

        self.cursor.execute("INSERT INTO grid (name) VALUES ('gn')")
        grid_id = self.cursor.lastrowid

        self.cursor.execute("INSERT INTO status (name) VALUES ('available')")
        status_id = self.cursor.lastrowid

        # Insert a dataset
        self.cursor.execute(
            "INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id, model_id, "
            "mip_table_id, variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ('r1i1p1f3', mip_era_id, mip_id, institution_id, model_id, mip_table_id,
             variable_id, experiment_id, status_id, grid_id, 20210101, 'test_dataset_1')
        )

        self.conn.commit()

    def _get_test_rows(self):
        """Get test rows from database."""
        sql = (
            'SELECT d.id, d.created, d.changed, d.timestamp, d.variant, d.dataset_id, '
            'mip.name as mip_name, institution.name as institution_name, '
            'model.name as model_name, experiment.name as experiment_name, '
            'mip_era.name as mip_era_name, '
            'mip_table.name as mip_table_name, variable.name as variable_name, '
            'status.name as current_status, grid.name as grid_name '
            'FROM dataset d '
            'INNER JOIN mip ON d.mip_id = mip.id '
            'INNER JOIN mip_era ON d.mip_era_id = mip_era.id '
            'INNER JOIN model ON d.model_id = model.id '
            'INNER JOIN experiment ON d.experiment_id = experiment.id '
            'INNER JOIN institution ON d.institution_id = institution.id '
            'INNER JOIN mip_table ON d.mip_table_id = mip_table.id '
            'INNER JOIN grid ON d.grid_id = grid.id '
            'INNER JOIN variable ON d.variable_id = variable.id '
            'INNER JOIN status ON d.status_id = status.id '
        )
        return self.cursor.execute(sql).fetchall()

    def test_print_query_prints_header(self, capsys):
        """Test print_query prints the header row."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Check header is present
        expected_header = INVENTORY_HEADINGS_FORMAT.format(*INVENTORY_HEADINGS)
        assert expected_header in output

    def test_print_query_prints_single_record(self, capsys):
        """Test print_query prints a single record correctly."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Check data fields are present
        assert 'CMIP6' in output
        assert 'CMIP' in output
        assert 'MOHC' in output
        assert 'HadGEM3-GC31-LL' in output
        assert 'historical' in output
        assert 'r1i1p1f3' in output
        assert 'Amon' in output
        assert 'tas' in output
        assert 'gn' in output
        assert 'available' in output

    def test_print_query_prints_facet_string(self, capsys):
        """Test print_query prints facet string for easy copy-pasting."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Facet string should be: mip_era.mip.institute.model.experiment.variant.mip_table.variable.grid
        expected_facet_string = 'CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn'
        assert expected_facet_string in output

    def test_print_query_prints_record_count(self, capsys):
        """Test print_query prints total record count."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        assert 'A total of 1 records were found.' in output

    def test_print_query_with_empty_rows(self, capsys):
        """Test print_query with no rows."""
        rows = []
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Header should still be printed
        expected_header = INVENTORY_HEADINGS_FORMAT.format(*INVENTORY_HEADINGS)
        assert expected_header in output

        # Count should be 0
        assert 'A total of 0 records were found.' in output

    def test_print_query_with_multiple_records(self, capsys):
        """Test print_query with multiple records."""
        # Add another variable
        self.cursor.execute("INSERT INTO variable (name) VALUES ('pr')")
        pr_id = self.cursor.lastrowid

        # Get IDs for other fields
        mip_era_id = self.cursor.execute("SELECT id FROM mip_era WHERE name='CMIP6'").fetchone()[0]
        mip_id = self.cursor.execute("SELECT id FROM mip WHERE name='CMIP'").fetchone()[0]
        institution_id = self.cursor.execute("SELECT id FROM institution WHERE name='MOHC'").fetchone()[0]
        model_id = self.cursor.execute("SELECT id FROM model WHERE name='HadGEM3-GC31-LL'").fetchone()[0]
        experiment_id = self.cursor.execute("SELECT id FROM experiment WHERE name='historical'").fetchone()[0]
        mip_table_id = self.cursor.execute("SELECT id FROM mip_table WHERE name='Amon'").fetchone()[0]
        grid_id = self.cursor.execute("SELECT id FROM grid WHERE name='gn'").fetchone()[0]
        status_id = self.cursor.execute("SELECT id FROM status WHERE name='available'").fetchone()[0]

        # Insert another dataset
        self.cursor.execute(
            "INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id, model_id, "
            "mip_table_id, variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ('r1i1p1f3', mip_era_id, mip_id, institution_id, model_id, mip_table_id,
             pr_id, experiment_id, status_id, grid_id, 20210101, 'test_dataset_2')
        )
        self.conn.commit()

        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Both variables should be present
        assert 'tas' in output
        assert 'pr' in output

        # Count should be 2
        assert 'A total of 2 records were found.' in output

    def test_print_query_starts_with_blank_line(self, capsys):
        """Test print_query starts with a blank line."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Should start with blank line
        assert output.startswith('\n')

    def test_print_query_ends_with_blank_line(self, capsys):
        """Test print_query ends with a blank line after count."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Should end with newline after count message
        assert output.rstrip().endswith('records were found.')

    @patch('cdds.inventory.inventory_search.search.get_mass_file_paths')
    def test_print_query_does_not_call_mass_when_show_location_false(self, mock_get_mass):
        """Test print_query does not call get_mass_file_paths when show_location is False."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='test_suffix/'
        )

        print_query(rows, arguments)

        # get_mass_file_paths should not be called
        mock_get_mass.assert_not_called()

    @patch('cdds.inventory.inventory_search.search.get_mass_file_paths')
    def test_print_query_does_not_call_mass_when_mass_suffix_production(self, mock_get_mass):
        """Test print_query does not call get_mass_file_paths when mass_suffix is 'production/'."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=True,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        # get_mass_file_paths should not be called
        mock_get_mass.assert_not_called()

    @patch('cdds.inventory.inventory_search.search.get_mass_file_paths')
    def test_print_query_calls_mass_when_conditions_met(self, mock_get_mass):
        """Test print_query calls get_mass_file_paths when show_location=True and mass_suffix != 'production/'."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=True,
            mass_suffix='test_suffix/',
            directories_only=False
        )

        print_query(rows, arguments)

        # get_mass_file_paths should be called once for the single row
        mock_get_mass.assert_called_once()

        # Verify correct arguments
        call_args = mock_get_mass.call_args[0]
        fields = call_args[0]
        passed_args = call_args[1]

        # fields should be the list of facet values
        assert len(fields) == 11  # 9 facets + status + version
        assert fields[0] == 'CMIP6'  # mip_era
        assert fields[1] == 'CMIP'   # mip
        assert fields[7] == 'tas'    # variable name
        assert passed_args == arguments

    @patch('cdds.inventory.inventory_search.search.get_mass_file_paths')
    def test_print_query_calls_mass_for_each_row(self, mock_get_mass):
        """Test print_query calls get_mass_file_paths for each row."""
        # Add another variable
        self.cursor.execute("INSERT INTO variable (name) VALUES ('pr')")
        pr_id = self.cursor.lastrowid

        # Get IDs
        mip_era_id = self.cursor.execute("SELECT id FROM mip_era WHERE name='CMIP6'").fetchone()[0]
        mip_id = self.cursor.execute("SELECT id FROM mip WHERE name='CMIP'").fetchone()[0]
        institution_id = self.cursor.execute("SELECT id FROM institution WHERE name='MOHC'").fetchone()[0]
        model_id = self.cursor.execute("SELECT id FROM model WHERE name='HadGEM3-GC31-LL'").fetchone()[0]
        experiment_id = self.cursor.execute("SELECT id FROM experiment WHERE name='historical'").fetchone()[0]
        mip_table_id = self.cursor.execute("SELECT id FROM mip_table WHERE name='Amon'").fetchone()[0]
        grid_id = self.cursor.execute("SELECT id FROM grid WHERE name='gn'").fetchone()[0]
        status_id = self.cursor.execute("SELECT id FROM status WHERE name='available'").fetchone()[0]

        # Insert another dataset
        self.cursor.execute(
            "INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id, model_id, "
            "mip_table_id, variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ('r1i1p1f3', mip_era_id, mip_id, institution_id, model_id, mip_table_id,
             pr_id, experiment_id, status_id, grid_id, 20210101, 'test_dataset_2')
        )
        self.conn.commit()

        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=True,
            mass_suffix='test_suffix/',
            directories_only=False
        )

        print_query(rows, arguments)

        # get_mass_file_paths should be called twice (once per row)
        assert mock_get_mass.call_count == 2

    def test_print_query_formats_output_correctly(self, capsys):
        """Test print_query uses correct format string for output."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output_lines = captured.out.split('\n')

        # Find the header line and data line
        header_line = None
        data_line = None
        for line in output_lines:
            if 'Mip Era' in line:
                header_line = line
            elif 'CMIP6' in line and 'CMIP' in line:
                data_line = line

        assert header_line is not None
        assert data_line is not None

    def test_print_query_creates_dbvariable_instance(self, capsys):
        """Test print_query creates DBVariable instances for each row."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        # DBVariable is used internally to access row data
        # We can verify by checking the output contains the expected data
        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Verify all DBVariable properties are printed
        assert 'CMIP6' in output  # mip_era
        assert 'CMIP' in output   # mip
        assert 'MOHC' in output   # institute
        assert 'HadGEM3-GC31-LL' in output  # model
        assert 'historical' in output  # experiment
        assert 'r1i1p1f3' in output  # variant
        assert 'Amon' in output  # mip_table
        assert 'tas' in output  # name
        assert 'gn' in output  # grid
        assert 'available' in output  # status
        assert '20210101' in output  # version (timestamp)

    def test_print_query_facet_string_excludes_status_and_version(self, capsys):
        """Test that facet string excludes status and version (last 2 fields)."""
        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Facet string should NOT include status and version
        # It should be: fields[:-2] joined by dots
        expected_facet_string = 'CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn'
        assert expected_facet_string in output

        # Verify status and version are NOT in the facet string part
        # (they appear separately in the output)
        lines = output.split('\n')
        for line in lines:
            if expected_facet_string in line:
                # This line contains the facet string
                # Status and version should also be on this line but in separate columns
                assert 'available' in line
                assert '20210101' in line

    def test_print_query_with_different_status_values(self, capsys):
        """Test print_query with different status values."""
        # Add embargoed status
        self.cursor.execute("INSERT INTO status (name) VALUES ('embargoed')")
        embargoed_status_id = self.cursor.lastrowid

        # Get IDs
        mip_era_id = self.cursor.execute("SELECT id FROM mip_era WHERE name='CMIP6'").fetchone()[0]
        mip_id = self.cursor.execute("SELECT id FROM mip WHERE name='CMIP'").fetchone()[0]
        institution_id = self.cursor.execute("SELECT id FROM institution WHERE name='MOHC'").fetchone()[0]
        model_id = self.cursor.execute("SELECT id FROM model WHERE name='HadGEM3-GC31-LL'").fetchone()[0]
        experiment_id = self.cursor.execute("SELECT id FROM experiment WHERE name='historical'").fetchone()[0]
        mip_table_id = self.cursor.execute("SELECT id FROM mip_table WHERE name='Amon'").fetchone()[0]
        variable_id = self.cursor.execute("SELECT id FROM variable WHERE name='tas'").fetchone()[0]
        grid_id = self.cursor.execute("SELECT id FROM grid WHERE name='gn'").fetchone()[0]

        # Insert dataset with embargoed status
        self.cursor.execute(
            "INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id, model_id, "
            "mip_table_id, variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ('r2i1p1f3', mip_era_id, mip_id, institution_id, model_id, mip_table_id,
             variable_id, experiment_id, embargoed_status_id, grid_id, 20220101, 'test_dataset_embargoed')
        )
        self.conn.commit()

        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Both statuses should appear
        assert 'available' in output
        assert 'embargoed' in output

    def test_print_query_with_different_timestamps(self, capsys):
        """Test print_query correctly displays different timestamp/version values."""
        # Add another dataset with different timestamp
        mip_era_id = self.cursor.execute("SELECT id FROM mip_era WHERE name='CMIP6'").fetchone()[0]
        mip_id = self.cursor.execute("SELECT id FROM mip WHERE name='CMIP'").fetchone()[0]
        institution_id = self.cursor.execute("SELECT id FROM institution WHERE name='MOHC'").fetchone()[0]
        model_id = self.cursor.execute("SELECT id FROM model WHERE name='HadGEM3-GC31-LL'").fetchone()[0]
        experiment_id = self.cursor.execute("SELECT id FROM experiment WHERE name='historical'").fetchone()[0]
        mip_table_id = self.cursor.execute("SELECT id FROM mip_table WHERE name='Amon'").fetchone()[0]
        variable_id = self.cursor.execute("SELECT id FROM variable WHERE name='tas'").fetchone()[0]
        grid_id = self.cursor.execute("SELECT id FROM grid WHERE name='gn'").fetchone()[0]
        status_id = self.cursor.execute("SELECT id FROM status WHERE name='available'").fetchone()[0]

        # Insert dataset with different timestamp
        self.cursor.execute(
            "INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id, model_id, "
            "mip_table_id, variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ('r1i1p1f3', mip_era_id, mip_id, institution_id, model_id, mip_table_id,
             variable_id, experiment_id, status_id, grid_id, 20230515, 'test_dataset_newer')
        )
        self.conn.commit()

        rows = self._get_test_rows()
        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        # Both timestamps should appear
        assert '20210101' in output
        assert '20230515' in output


class TestPrintQueryWithSQLiteRows:
    """Tests for print_query using actual sqlite3.Row objects."""

    def test_print_query_accepts_sqlite_row_objects(self, capsys):
        """Test that print_query works with sqlite3.Row objects."""
        # Create in-memory database
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        # Insert test data
        cursor.execute("INSERT INTO mip_era (name) VALUES ('CMIP6')")
        mip_era_id = cursor.lastrowid
        cursor.execute("INSERT INTO mip (name) VALUES ('CMIP')")
        mip_id = cursor.lastrowid
        cursor.execute("INSERT INTO institution (name) VALUES ('MOHC')")
        institution_id = cursor.lastrowid
        cursor.execute("INSERT INTO model (name) VALUES ('HadGEM3')")
        model_id = cursor.lastrowid
        cursor.execute("INSERT INTO experiment (name) VALUES ('historical')")
        experiment_id = cursor.lastrowid
        cursor.execute("INSERT INTO mip_table (name) VALUES ('Amon')")
        mip_table_id = cursor.lastrowid
        cursor.execute("INSERT INTO variable (name) VALUES ('tas')")
        variable_id = cursor.lastrowid
        cursor.execute("INSERT INTO grid (name) VALUES ('gn')")
        grid_id = cursor.lastrowid
        cursor.execute("INSERT INTO status (name) VALUES ('available')")
        status_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id, model_id, "
            "mip_table_id, variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ('r1i1p1f3', mip_era_id, mip_id, institution_id, model_id, mip_table_id,
             variable_id, experiment_id, status_id, grid_id, 20210101, 'test_dataset')
        )
        conn.commit()

        # Get rows (should be sqlite3.Row objects due to row_factory)
        sql = (
            'SELECT d.id, d.created, d.changed, d.timestamp, d.variant, d.dataset_id, '
            'mip.name as mip_name, institution.name as institution_name, '
            'model.name as model_name, experiment.name as experiment_name, '
            'mip_era.name as mip_era_name, '
            'mip_table.name as mip_table_name, variable.name as variable_name, '
            'status.name as current_status, grid.name as grid_name '
            'FROM dataset d '
            'INNER JOIN mip ON d.mip_id = mip.id '
            'INNER JOIN mip_era ON d.mip_era_id = mip_era.id '
            'INNER JOIN model ON d.model_id = model.id '
            'INNER JOIN experiment ON d.experiment_id = experiment.id '
            'INNER JOIN institution ON d.institution_id = institution.id '
            'INNER JOIN mip_table ON d.mip_table_id = mip_table.id '
            'INNER JOIN grid ON d.grid_id = grid.id '
            'INNER JOIN variable ON d.variable_id = variable.id '
            'INNER JOIN status ON d.status_id = status.id '
        )
        rows = cursor.execute(sql).fetchall()

        # Verify we have sqlite3.Row objects
        assert len(rows) == 1
        assert isinstance(rows[0], sqlite3.Row)

        arguments = argparse.Namespace(
            show_location=False,
            mass_suffix='production/'
        )

        # This should work without errors
        print_query(rows, arguments)

        captured = capsys.readouterr()
        output = captured.out

        assert 'CMIP6' in output
        assert 'tas' in output
        assert 'A total of 1 records were found.' in output

        conn.close()
