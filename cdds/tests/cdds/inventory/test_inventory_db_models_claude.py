# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.db_models module.
"""
import pytest
import tempfile
import os
import sqlite3
from cdds.inventory.db_models import (
    setup_db,
    connect,
    get_row_id_by_column_value,
    build_sql_query,
    populate_dataset_dictionary,
    get_simulation_datasets,
    is_expired
)


class TestSetupDb:
    """Tests for setup_db function."""

    def test_setup_db_creates_new_database(self):
        """Test that setup_db creates a new database with correct schema."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_file = f.name

        try:
            # Remove the file so setup_db creates it fresh
            os.unlink(db_file)

            conn = setup_db(db_file)

            # Verify connection is valid
            assert conn is not None
            assert isinstance(conn, sqlite3.Connection)

            # Verify foreign keys are enabled
            cursor = conn.cursor()
            cursor.execute('PRAGMA foreign_keys')
            assert cursor.fetchone()[0] == 1

            # Verify row_factory is set
            assert conn.row_factory == sqlite3.Row

            # Verify dictionary tables exist
            dictionary_tables = ['mip_era', 'mip', 'institution', 'model', 'mip_table', 'experiment', 'grid', 'status']
            for table in dictionary_tables:
                cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
                assert cursor.fetchone() is not None

            # Verify other tables exist
            for table in ['variable', 'dataset', 'netcdf_file']:
                cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
                assert cursor.fetchone() is not None

            conn.close()
        finally:
            if os.path.exists(db_file):
                os.unlink(db_file)

    def test_setup_db_memory_database(self):
        """Test that setup_db works with in-memory database."""
        conn = setup_db(':memory:')

        assert conn is not None
        assert isinstance(conn, sqlite3.Connection)

        # Verify tables exist
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='mip_era'")
        assert cursor.fetchone() is not None

        conn.close()

    def test_setup_db_table_columns(self):
        """Test that tables have correct columns."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        # Check dictionary table structure
        cursor.execute("PRAGMA table_info(mip_era)")
        columns = {row[1] for row in cursor.fetchall()}
        assert 'id' in columns
        assert 'created' in columns
        assert 'name' in columns

        # Check variable table structure
        cursor.execute("PRAGMA table_info(variable)")
        columns = {row[1] for row in cursor.fetchall()}
        assert 'id' in columns
        assert 'created' in columns
        assert 'name' in columns
        assert 'standard_name' in columns
        assert 'out_name' in columns
        assert 'long_name' in columns

        # Check dataset table structure
        cursor.execute("PRAGMA table_info(dataset)")
        columns = {row[1] for row in cursor.fetchall()}
        assert 'id' in columns
        assert 'created' in columns
        assert 'changed' in columns
        assert 'variant' in columns
        assert 'mip_era_id' in columns
        assert 'dataset_id' in columns
        assert 'timestamp' in columns

        conn.close()


class TestConnect:
    """Tests for connect function."""

    def test_connect_existing_database(self):
        """Test connecting to an existing database."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_file = f.name

        try:
            # Create database first
            setup_conn = setup_db(db_file)
            setup_conn.close()

            # Now connect to it
            conn = connect(db_file)

            assert conn is not None
            assert isinstance(conn, sqlite3.Connection)

            # Verify foreign keys are enabled
            cursor = conn.cursor()
            cursor.execute('PRAGMA foreign_keys')
            assert cursor.fetchone()[0] == 1

            # Verify row_factory is set
            assert conn.row_factory == sqlite3.Row

            conn.close()
        finally:
            if os.path.exists(db_file):
                os.unlink(db_file)

    def test_connect_nonexistent_database(self):
        """Test connecting to a nonexistent database creates it."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_file = f.name

        # Remove file so it doesn't exist
        os.unlink(db_file)

        try:
            conn = connect(db_file)

            assert conn is not None
            assert isinstance(conn, sqlite3.Connection)
            assert os.path.exists(db_file)

            conn.close()
        finally:
            if os.path.exists(db_file):
                os.unlink(db_file)

    def test_connect_adds_db_extension(self):
        """Test that connect adds .db extension if missing."""
        with tempfile.NamedTemporaryFile(delete=False) as f:
            db_file_without_ext = f.name

        os.unlink(db_file_without_ext)
        db_file_with_ext = db_file_without_ext + '.db'

        try:
            conn = connect(db_file_without_ext)

            assert conn is not None
            assert os.path.exists(db_file_with_ext)

            conn.close()
        finally:
            if os.path.exists(db_file_with_ext):
                os.unlink(db_file_with_ext)

    def test_connect_memory_database(self):
        """Test connecting to in-memory database."""
        conn = connect(':memory:')

        assert conn is not None
        assert isinstance(conn, sqlite3.Connection)

        conn.close()

    def test_connect_with_db_extension_already(self):
        """Test connect doesn't double-add .db extension."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_file = f.name

        os.unlink(db_file)

        try:
            conn = connect(db_file)

            assert conn is not None
            assert os.path.exists(db_file)
            # Verify no .db.db file was created
            assert not os.path.exists(db_file + '.db')

            conn.close()
        finally:
            if os.path.exists(db_file):
                os.unlink(db_file)


class TestGetRowIdByColumnValue:
    """Tests for get_row_id_by_column_value function."""

    def test_get_existing_row_id(self):
        """Test retrieving ID of an existing row."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        # Insert a row
        cursor.execute("INSERT INTO mip_era (name) VALUES ('CMIP6')")
        inserted_id = cursor.lastrowid
        conn.commit()

        # Retrieve the row ID
        row_id = get_row_id_by_column_value(cursor, 'mip_era', 'CMIP6')

        assert row_id == inserted_id

        conn.close()

    def test_get_nonexistent_row_id_with_populate(self):
        """Test retrieving ID of nonexistent row with populate=True creates it."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        # Try to get ID for nonexistent value
        row_id = get_row_id_by_column_value(cursor, 'mip_era', 'CMIP6', populate=True)

        assert row_id is not None
        assert isinstance(row_id, int)

        # Verify the row was created
        cursor.execute("SELECT name FROM mip_era WHERE id = ?", (row_id,))
        result = cursor.fetchone()
        assert result is not None
        assert result['name'] == 'CMIP6'

        conn.close()

    def test_get_nonexistent_row_id_without_populate(self):
        """Test retrieving ID of nonexistent row with populate=False returns None."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        row_id = get_row_id_by_column_value(cursor, 'mip_era', 'CMIP6', populate=False)

        assert row_id is None

        # Verify the row was not created
        cursor.execute("SELECT name FROM mip_era WHERE name = 'CMIP6'")
        assert cursor.fetchone() is None

        conn.close()

    def test_get_row_id_custom_column_name(self):
        """Test retrieving ID using a custom column name."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        # Insert a variable with out_name
        cursor.execute("INSERT INTO variable (name, out_name) VALUES ('temp', 'temperature')")
        inserted_id = cursor.lastrowid
        conn.commit()

        # Retrieve by out_name column
        row_id = get_row_id_by_column_value(cursor, 'variable', 'temperature', col_name='out_name')

        assert row_id == inserted_id

        conn.close()

    def test_get_row_id_custom_column_with_populate(self):
        """Test that custom column search works with existing data."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        # Insert a variable first (with required 'name' column)
        cursor.execute("INSERT INTO variable (name, out_name) VALUES ('temp_var', 'temperature')")
        inserted_id = cursor.lastrowid
        conn.commit()

        # Now search by out_name column
        row_id = get_row_id_by_column_value(cursor, 'variable', 'temperature', col_name='out_name', populate=False)

        assert row_id == inserted_id

        # Verify the row has correct column
        cursor.execute("SELECT out_name FROM variable WHERE id = ?", (row_id,))
        result = cursor.fetchone()
        assert result is not None
        assert result['out_name'] == 'temperature'

        conn.close()


class TestBuildSqlQuery:
    """Tests for build_sql_query function."""

    def test_build_sql_query_single_facet(self):
        """Test building SQL query with a single facet."""
        facets = {'mip_era': 'CMIP6'}
        sql = build_sql_query(facets)

        assert 'SELECT d.id' in sql
        assert 'FROM dataset d' in sql
        assert 'INNER JOIN mip_era ON d.mip_era_id = mip_era.id' in sql
        assert 'WHERE mip_era.name = :mip_era' in sql

    def test_build_sql_query_multiple_facets(self):
        """Test building SQL query with multiple facets."""
        facets = {
            'mip_era': 'CMIP6',
            'model': 'HadGEM3',
            'experiment': 'historical'
        }
        sql = build_sql_query(facets)

        assert 'SELECT d.id' in sql
        assert 'FROM dataset d' in sql
        assert 'mip_era.name = :mip_era' in sql
        assert 'model.name = :model' in sql
        assert 'experiment.name = :experiment' in sql
        assert ' AND ' in sql

    def test_build_sql_query_variant_facet(self):
        """Test building SQL query with variant facet (no table join)."""
        facets = {'variant': 'r1i1p1f3'}
        sql = build_sql_query(facets)

        assert 'variant = :variant' in sql
        # Variant doesn't need a join, just direct column access

    def test_build_sql_query_status_facet(self):
        """Test building SQL query with status facet."""
        facets = {'status': 'complete'}
        sql = build_sql_query(facets)

        # Status uses 'current_status' in the WHERE clause
        assert 'current_status = :status' in sql

    def test_build_sql_query_all_facets(self):
        """Test building SQL query with all possible facets."""
        facets = {
            'mip_era': 'CMIP6',
            'mip': 'CMIP',
            'model': 'HadGEM3',
            'experiment': 'historical',
            'variant': 'r1i1p1f3',
            'mip_table': 'Amon',
            'variable': 'tas',
            'institution': 'MOHC',
            'grid': 'gn',
            'status': 'complete'
        }
        sql = build_sql_query(facets)

        # Verify all joins are present
        assert 'INNER JOIN mip ON' in sql
        assert 'INNER JOIN mip_era ON' in sql
        assert 'INNER JOIN model ON' in sql
        assert 'INNER JOIN experiment ON' in sql
        assert 'INNER JOIN institution ON' in sql
        assert 'INNER JOIN mip_table ON' in sql
        assert 'INNER JOIN grid ON' in sql
        assert 'INNER JOIN variable ON' in sql
        assert 'INNER JOIN status ON' in sql

        # Verify all conditions are present
        assert 'mip_era.name = :mip_era' in sql
        assert 'mip.name = :mip' in sql
        assert 'model.name = :model' in sql
        assert 'experiment.name = :experiment' in sql
        assert 'variant = :variant' in sql
        assert 'mip_table.name = :mip_table' in sql
        assert 'variable.name = :variable' in sql
        assert 'institution.name = :institution' in sql
        assert 'grid.name = :grid' in sql
        assert 'current_status = :status' in sql

    def test_build_sql_query_none_values_excluded(self):
        """Test that facets with None values are excluded from query."""
        facets = {
            'mip_era': 'CMIP6',
            'model': None,
            'experiment': 'historical'
        }
        sql = build_sql_query(facets)

        assert 'mip_era.name = :mip_era' in sql
        assert 'experiment.name = :experiment' in sql
        assert 'model.name = :model' not in sql

    def test_build_sql_query_returns_correct_columns(self):
        """Test that query selects correct columns."""
        facets = {'mip_era': 'CMIP6'}
        sql = build_sql_query(facets)

        # Verify selected columns
        assert 'd.id' in sql
        assert 'd.created' in sql
        assert 'd.changed' in sql
        assert 'd.timestamp' in sql
        assert 'd.variant' in sql
        assert 'd.dataset_id' in sql
        assert 'mip.name as mip_name' in sql
        assert 'institution.name as institution_name' in sql
        assert 'model.name as model_name' in sql
        assert 'experiment.name as experiment_name' in sql


class TestPopulateDatasetDictionary:
    """Tests for populate_dataset_dictionary function."""

    def test_populate_dataset_dictionary_new_values(self):
        """Test populating dictionary with new values."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        facet_dict = {
            'mip_era': 'CMIP6',
            'mip': 'CMIP',
            'model': 'HadGEM3'
        }

        result = populate_dataset_dictionary(cursor, facet_dict)

        assert 'mip_era_id' in result
        assert 'mip_id' in result
        assert 'model_id' in result

        assert isinstance(result['mip_era_id'], int)
        assert isinstance(result['mip_id'], int)
        assert isinstance(result['model_id'], int)

        # Verify values were inserted
        cursor.execute("SELECT name FROM mip_era WHERE id = ?", (result['mip_era_id'],))
        assert cursor.fetchone()['name'] == 'CMIP6'

        conn.close()

    def test_populate_dataset_dictionary_existing_values(self):
        """Test populating dictionary with existing values returns same IDs."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        # Pre-populate values
        cursor.execute("INSERT INTO mip_era (name) VALUES ('CMIP6')")
        mip_era_id = cursor.lastrowid
        cursor.execute("INSERT INTO mip (name) VALUES ('CMIP')")
        mip_id = cursor.lastrowid
        conn.commit()

        facet_dict = {
            'mip_era': 'CMIP6',
            'mip': 'CMIP'
        }

        result = populate_dataset_dictionary(cursor, facet_dict)

        assert result['mip_era_id'] == mip_era_id
        assert result['mip_id'] == mip_id

        conn.close()

    def test_populate_dataset_dictionary_empty(self):
        """Test populating dictionary with empty facet dict."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        result = populate_dataset_dictionary(cursor, {})

        assert result == {}

        conn.close()

    def test_populate_dataset_dictionary_appends_id_suffix(self):
        """Test that function correctly appends '_id' suffix to facet names."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        facet_dict = {'institution': 'MOHC'}

        result = populate_dataset_dictionary(cursor, facet_dict)

        assert 'institution_id' in result
        assert 'institution' not in result

        conn.close()


class TestGetSimulationDatasets:
    """Tests for get_simulation_datasets function."""

    def test_get_simulation_datasets_no_results(self):
        """Test getting simulation datasets when none match."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        results = get_simulation_datasets(
            cursor,
            mip_era='CMIP6',
            mip='CMIP',
            model='HadGEM3',
            experiment='historical',
            variant='r1i1p1f3',
            status='complete'
        )

        assert results == []

        conn.close()

    def test_get_simulation_datasets_with_results(self):
        """Test getting simulation datasets with matching records."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        # Populate reference tables
        cursor.execute("INSERT INTO mip_era (name) VALUES ('CMIP6')")
        mip_era_id = cursor.lastrowid
        cursor.execute("INSERT INTO mip (name) VALUES ('CMIP')")
        mip_id = cursor.lastrowid
        cursor.execute("INSERT INTO institution (name) VALUES ('MOHC')")
        institution_id = cursor.lastrowid
        cursor.execute("INSERT INTO model (name) VALUES ('HadGEM3')")
        model_id = cursor.lastrowid
        cursor.execute("INSERT INTO mip_table (name) VALUES ('Amon')")
        mip_table_id = cursor.lastrowid
        cursor.execute("INSERT INTO variable (name) VALUES ('tas')")
        variable_id = cursor.lastrowid
        cursor.execute("INSERT INTO experiment (name) VALUES ('historical')")
        experiment_id = cursor.lastrowid
        cursor.execute("INSERT INTO status (name) VALUES ('complete')")
        status_id = cursor.lastrowid
        cursor.execute("INSERT INTO grid (name) VALUES ('gn')")
        grid_id = cursor.lastrowid

        # Insert dataset
        cursor.execute(
            "INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id, model_id, "
            "mip_table_id, variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ('r1i1p1f3', mip_era_id, mip_id, institution_id, model_id,
             mip_table_id, variable_id, experiment_id, status_id, grid_id, 1234567890, 'test_dataset')
        )
        conn.commit()

        results = get_simulation_datasets(
            cursor,
            mip_era='CMIP6',
            mip='CMIP',
            model='HadGEM3',
            experiment='historical',
            variant='r1i1p1f3',
            status='complete'
        )

        assert len(results) == 1
        assert results[0]['variant'] == 'r1i1p1f3'
        assert results[0]['mip_era_name'] == 'CMIP6'
        assert results[0]['model_name'] == 'HadGEM3'

        conn.close()

    def test_get_simulation_datasets_multiple_results(self):
        """Test getting multiple simulation datasets."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        # Populate reference tables
        cursor.execute("INSERT INTO mip_era (name) VALUES ('CMIP6')")
        mip_era_id = cursor.lastrowid
        cursor.execute("INSERT INTO mip (name) VALUES ('CMIP')")
        mip_id = cursor.lastrowid
        cursor.execute("INSERT INTO institution (name) VALUES ('MOHC')")
        institution_id = cursor.lastrowid
        cursor.execute("INSERT INTO model (name) VALUES ('HadGEM3')")
        model_id = cursor.lastrowid
        cursor.execute("INSERT INTO mip_table (name) VALUES ('Amon')")
        mip_table_id = cursor.lastrowid
        cursor.execute("INSERT INTO experiment (name) VALUES ('historical')")
        experiment_id = cursor.lastrowid
        cursor.execute("INSERT INTO status (name) VALUES ('complete')")
        status_id = cursor.lastrowid
        cursor.execute("INSERT INTO grid (name) VALUES ('gn')")
        grid_id = cursor.lastrowid

        # Insert variables
        cursor.execute("INSERT INTO variable (name) VALUES ('tas')")
        var1_id = cursor.lastrowid
        cursor.execute("INSERT INTO variable (name) VALUES ('pr')")
        var2_id = cursor.lastrowid

        # Insert two datasets with different variables
        cursor.execute(
            "INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id, model_id, "
            "mip_table_id, variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ('r1i1p1f3', mip_era_id, mip_id, institution_id, model_id,
             mip_table_id, var1_id, experiment_id, status_id, grid_id, 1234567890, 'test_dataset1')
        )
        cursor.execute(
            "INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id, model_id, "
            "mip_table_id, variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ('r1i1p1f3', mip_era_id, mip_id, institution_id, model_id,
             mip_table_id, var2_id, experiment_id, status_id, grid_id, 1234567890, 'test_dataset2')
        )
        conn.commit()

        results = get_simulation_datasets(
            cursor,
            mip_era='CMIP6',
            mip='CMIP',
            model='HadGEM3',
            experiment='historical',
            variant='r1i1p1f3',
            status='complete'
        )

        assert len(results) == 2
        variable_names = {row['variable_name'] for row in results}
        assert 'tas' in variable_names
        assert 'pr' in variable_names

        conn.close()

    def test_get_simulation_datasets_none_parameter(self):
        """Test get_simulation_datasets with None parameter excludes it from query."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        # Populate reference tables for two different statuses
        cursor.execute("INSERT INTO mip_era (name) VALUES ('CMIP6')")
        mip_era_id = cursor.lastrowid
        cursor.execute("INSERT INTO mip (name) VALUES ('CMIP')")
        mip_id = cursor.lastrowid
        cursor.execute("INSERT INTO institution (name) VALUES ('MOHC')")
        institution_id = cursor.lastrowid
        cursor.execute("INSERT INTO model (name) VALUES ('HadGEM3')")
        model_id = cursor.lastrowid
        cursor.execute("INSERT INTO mip_table (name) VALUES ('Amon')")
        mip_table_id = cursor.lastrowid
        cursor.execute("INSERT INTO variable (name) VALUES ('tas')")
        variable_id = cursor.lastrowid
        cursor.execute("INSERT INTO experiment (name) VALUES ('historical')")
        experiment_id = cursor.lastrowid
        cursor.execute("INSERT INTO grid (name) VALUES ('gn')")
        grid_id = cursor.lastrowid

        # Insert statuses
        cursor.execute("INSERT INTO status (name) VALUES ('complete')")
        status1_id = cursor.lastrowid
        cursor.execute("INSERT INTO status (name) VALUES ('incomplete')")
        status2_id = cursor.lastrowid

        # Insert datasets with different statuses
        cursor.execute(
            "INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id, model_id, "
            "mip_table_id, variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ('r1i1p1f3', mip_era_id, mip_id, institution_id, model_id,
             mip_table_id, variable_id, experiment_id, status1_id, grid_id, 1234567890, 'test_dataset1')
        )
        cursor.execute(
            "INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id, model_id, "
            "mip_table_id, variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ('r1i1p1f3', mip_era_id, mip_id, institution_id, model_id,
             mip_table_id, variable_id, experiment_id, status2_id, grid_id, 1234567890, 'test_dataset2')
        )
        conn.commit()

        # Query with status=None should return both datasets
        results = get_simulation_datasets(
            cursor,
            mip_era='CMIP6',
            mip='CMIP',
            model='HadGEM3',
            experiment='historical',
            variant='r1i1p1f3',
            status=None
        )

        assert len(results) == 2

        conn.close()


class TestIsExpired:
    """Tests for is_expired function."""

    def test_is_expired_active_connection(self):
        """Test that active connection returns False."""
        conn = setup_db(':memory:')

        result = is_expired(conn)

        assert result is False

        conn.close()

    def test_is_expired_closed_connection(self):
        """Test that closed connection returns True."""
        conn = setup_db(':memory:')
        conn.close()

        result = is_expired(conn)

        assert result is True

    def test_is_expired_with_valid_operations(self):
        """Test that connection remains valid after operations."""
        conn = setup_db(':memory:')
        cursor = conn.cursor()

        # Perform some operations
        cursor.execute("INSERT INTO mip_era (name) VALUES ('CMIP6')")
        conn.commit()

        result = is_expired(conn)

        assert result is False

        conn.close()
