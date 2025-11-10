# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.inventory.db_models module.
Tests database setup, connection, query building, and helper functions.
"""
import pytest
import sqlite3
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock

from cdds.inventory import db_models
from cdds.common.sqlite import execute_query, execute_insert_query


class TestConnect:
    """Tests for connect function."""

    @pytest.fixture
    def temp_db_path(self):
        """Create a temporary database path (without file)."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            temp_path = f.name
        # Remove the file so we can test creation
        os.unlink(temp_path)
        yield temp_path
        if os.path.exists(temp_path):
            os.unlink(temp_path)

    def test_connect_memory_db(self):
        """Test connection to in-memory database."""
        conn = db_models.connect(':memory:')
        assert conn is not None
        assert isinstance(conn, sqlite3.Connection)
        conn.close()

    def test_connect_new_file_db(self, temp_db_path):
        """Test connection creates new database file."""
        conn = db_models.connect(temp_db_path)
        assert conn is not None
        assert isinstance(conn, sqlite3.Connection)
        conn.close()

    def test_connect_existing_db(self, temp_db_path):
        """Test connection to existing database file."""
        # Create the database first
        conn1 = db_models.connect(temp_db_path)
        conn1.close()

        # Connect to existing database
        conn2 = db_models.connect(temp_db_path)
        assert conn2 is not None
        conn2.close()

    def test_connect_without_extension(self, temp_db_path):
        """Test connection adds .db extension if not present."""
        path_no_ext = temp_db_path.replace('.db', '')
        conn = db_models.connect(path_no_ext)
        assert conn is not None
        conn.close()
        # Clean up the created file
        if os.path.exists(path_no_ext + '.db'):
            os.unlink(path_no_ext + '.db')

    def test_connect_sets_foreign_keys(self, temp_db_path):
        """Test that connection enables foreign key constraints for existing DB."""
        # Create the database first
        conn1 = db_models.connect(temp_db_path)
        conn1.close()

        # Connect to existing database - should set foreign keys
        conn = db_models.connect(temp_db_path)
        cursor = conn.cursor()
        result = cursor.execute('PRAGMA foreign_keys').fetchone()
        assert result[0] == 1  # Foreign keys should be enabled
        conn.close()

    def test_connect_sets_row_factory(self, temp_db_path):
        """Test that connection sets Row factory for existing DB."""
        # Create the database first
        conn1 = db_models.connect(temp_db_path)
        conn1.close()

        # Connect to existing database - should set row factory
        conn = db_models.connect(temp_db_path)
        assert conn.row_factory == sqlite3.Row
        conn.close()


class TestSetupDb:
    """Tests for setup_db function."""

    @pytest.fixture
    def temp_db_path(self):
        """Create a temporary database path."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            temp_path = f.name
        os.unlink(temp_path)
        yield temp_path
        if os.path.exists(temp_path):
            os.unlink(temp_path)

    def test_setup_db_creates_tables(self, temp_db_path):
        """Test that setup_db creates all required tables."""
        conn = db_models.setup_db(temp_db_path)
        cursor = conn.cursor()

        # Check dictionary tables exist
        dictionary_tables = ['mip_era', 'mip', 'institution', 'model',
                             'mip_table', 'experiment', 'grid', 'status']
        for table in dictionary_tables:
            result = cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (table,)
            ).fetchone()
            assert result is not None, f"Table {table} should exist"

        # Check variable table exists
        result = cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='variable'"
        ).fetchone()
        assert result is not None

        # Check dataset table exists
        result = cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='dataset'"
        ).fetchone()
        assert result is not None

        # Check netcdf_file table exists
        result = cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='netcdf_file'"
        ).fetchone()
        assert result is not None

        conn.close()

    def test_setup_db_memory(self):
        """Test setup_db with in-memory database."""
        conn = db_models.setup_db(':memory:')
        assert conn is not None
        cursor = conn.cursor()

        # Verify at least one table was created
        result = cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='mip_era'"
        ).fetchone()
        assert result is not None
        conn.close()

    def test_setup_db_enables_foreign_keys(self, temp_db_path):
        """Test that setup_db enables foreign key constraints."""
        conn = db_models.setup_db(temp_db_path)
        cursor = conn.cursor()
        result = cursor.execute('PRAGMA foreign_keys').fetchone()
        assert result[0] == 1
        conn.close()

    def test_setup_db_dictionary_tables_structure(self, temp_db_path):
        """Test that dictionary tables have correct structure."""
        conn = db_models.setup_db(temp_db_path)
        cursor = conn.cursor()

        # Check structure of one dictionary table
        result = cursor.execute("PRAGMA table_info(mip_era)").fetchall()
        column_names = [row[1] for row in result]

        assert 'id' in column_names
        assert 'created' in column_names
        assert 'name' in column_names

        conn.close()

    def test_setup_db_variable_table_structure(self, temp_db_path):
        """Test that variable table has correct structure."""
        conn = db_models.setup_db(temp_db_path)
        cursor = conn.cursor()

        result = cursor.execute("PRAGMA table_info(variable)").fetchall()
        column_names = [row[1] for row in result]

        assert 'id' in column_names
        assert 'created' in column_names
        assert 'name' in column_names
        assert 'standard_name' in column_names
        assert 'out_name' in column_names
        assert 'long_name' in column_names

        conn.close()

    def test_setup_db_dataset_table_structure(self, temp_db_path):
        """Test that dataset table has correct structure."""
        conn = db_models.setup_db(temp_db_path)
        cursor = conn.cursor()

        result = cursor.execute("PRAGMA table_info(dataset)").fetchall()
        column_names = [row[1] for row in result]

        required_columns = [
            'id', 'created', 'changed', 'variant', 'mip_era_id', 'mip_id',
            'institution_id', 'model_id', 'mip_table_id', 'variable_id',
            'experiment_id', 'status_id', 'grid_id', 'timestamp', 'dataset_id'
        ]

        for col in required_columns:
            assert col in column_names, f"Column {col} should exist in dataset table"

        conn.close()


class TestGetRowIdByColumnValue:
    """Tests for get_row_id_by_column_value function."""

    @pytest.fixture
    def populated_db(self):
        """Create a populated test database."""
        conn = db_models.setup_db(':memory:')
        cursor = conn.cursor()

        # Add some test data
        cursor.execute('INSERT INTO mip_era (name) VALUES (?)', ('CMIP6',))
        cursor.execute('INSERT INTO mip_era (name) VALUES (?)', ('CMIP5',))
        conn.commit()

        yield conn, cursor
        conn.close()

    def test_get_row_id_existing_value(self, populated_db):
        """Test getting row ID for existing value."""
        conn, cursor = populated_db
        row_id = db_models.get_row_id_by_column_value(cursor, 'mip_era', 'CMIP6')
        assert row_id == 1

    def test_get_row_id_second_value(self, populated_db):
        """Test getting row ID for second inserted value."""
        conn, cursor = populated_db
        row_id = db_models.get_row_id_by_column_value(cursor, 'mip_era', 'CMIP5')
        assert row_id == 2

    def test_get_row_id_nonexistent_with_populate(self, populated_db):
        """Test that nonexistent value is inserted when populate=True."""
        conn, cursor = populated_db
        row_id = db_models.get_row_id_by_column_value(
            cursor, 'mip_era', 'CMIP7', populate=True
        )
        assert row_id is not None
        assert isinstance(row_id, int)

        # Verify it was inserted
        result = cursor.execute(
            'SELECT id FROM mip_era WHERE name = ?', ('CMIP7',)
        ).fetchone()
        assert result['id'] == row_id

    def test_get_row_id_nonexistent_without_populate(self, populated_db):
        """Test that nonexistent value returns None when populate=False."""
        conn, cursor = populated_db
        row_id = db_models.get_row_id_by_column_value(
            cursor, 'mip_era', 'CMIP7', populate=False
        )
        assert row_id is None

    def test_get_row_id_custom_column(self):
        """Test getting row ID with custom column name."""
        conn = db_models.setup_db(':memory:')
        cursor = conn.cursor()

        # Use id column instead of name
        cursor.execute('INSERT INTO mip_era (name) VALUES (?)', ('CMIP6',))
        conn.commit()

        # This should work with default col_name='name'
        row_id = db_models.get_row_id_by_column_value(cursor, 'mip_era', 'CMIP6')
        assert row_id == 1

        conn.close()


class TestBuildSqlQuery:
    """Tests for build_sql_query function."""

    def test_build_sql_query_basic(self):
        """Test building SQL query with basic facets."""
        facets = {
            'model': 'HadGEM3-GC31-LL',
            'experiment': 'piControl',
            'variant': 'r1i1p1f1'
        }
        sql = db_models.build_sql_query(facets)

        assert 'SELECT' in sql
        assert 'FROM dataset' in sql
        assert 'WHERE' in sql
        assert 'model.name = :model' in sql
        assert 'experiment.name = :experiment' in sql
        assert 'variant = :variant' in sql

    def test_build_sql_query_with_mip_era(self):
        """Test building SQL query with mip_era facet."""
        facets = {
            'model': 'HadGEM3-GC31-LL',
            'experiment': 'piControl',
            'variant': 'r1i1p1f1',
            'mip_era': 'CMIP6'
        }
        sql = db_models.build_sql_query(facets)

        assert 'mip_era.name = :mip_era' in sql

    def test_build_sql_query_with_institution(self):
        """Test building SQL query with institution facet."""
        facets = {
            'model': 'HadGEM3-GC31-LL',
            'experiment': 'piControl',
            'variant': 'r1i1p1f1',
            'institution': 'MOHC'
        }
        sql = db_models.build_sql_query(facets)

        assert 'institution.name = :institution' in sql

    def test_build_sql_query_with_all_facets(self):
        """Test building SQL query with all possible facets."""
        facets = {
            'model': 'HadGEM3-GC31-LL',
            'experiment': 'piControl',
            'variant': 'r1i1p1f1',
            'mip_era': 'CMIP6',
            'institution': 'MOHC',
            'mip_table': 'Amon',
            'variable': 'tas',
            'grid': 'gn',
            'status': 'available'
        }
        sql = db_models.build_sql_query(facets)

        # Verify all facets are in the query
        assert 'model.name = :model' in sql
        assert 'experiment.name = :experiment' in sql
        assert 'variant = :variant' in sql
        assert 'mip_era.name = :mip_era' in sql
        assert 'institution.name = :institution' in sql
        assert 'mip_table.name = :mip_table' in sql
        assert 'variable.name = :variable' in sql
        assert 'grid.name = :grid' in sql
        assert 'current_status = :status' in sql

    def test_build_sql_query_joins(self):
        """Test that SQL query includes necessary joins."""
        facets = {
            'model': 'HadGEM3-GC31-LL',
            'experiment': 'piControl',
            'variant': 'r1i1p1f1'
        }
        sql = db_models.build_sql_query(facets)

        # Check all required joins exist
        assert 'INNER JOIN mip' in sql
        assert 'INNER JOIN mip_era' in sql
        assert 'INNER JOIN model' in sql
        assert 'INNER JOIN experiment' in sql
        assert 'INNER JOIN institution' in sql
        assert 'INNER JOIN mip_table' in sql
        assert 'INNER JOIN grid' in sql
        assert 'INNER JOIN variable' in sql
        assert 'INNER JOIN status' in sql

    def test_build_sql_query_selected_columns(self):
        """Test that SQL query selects required columns."""
        facets = {
            'model': 'HadGEM3-GC31-LL',
            'experiment': 'piControl',
            'variant': 'r1i1p1f1'
        }
        sql = db_models.build_sql_query(facets)

        # Check selected columns
        assert 'd.id' in sql
        assert 'd.created' in sql
        assert 'd.changed' in sql
        assert 'd.variant' in sql
        assert 'd.dataset_id' in sql
        assert 'mip.name as mip_name' in sql
        assert 'institution.name as institution_name' in sql
        assert 'model.name as model_name' in sql
        assert 'experiment.name as experiment_name' in sql
        assert 'mip_era.name as mip_era_name' in sql
        assert 'mip_table.name as mip_table_name' in sql
        assert 'variable.name as variable_name' in sql
        assert 'status.name as current_status' in sql
        assert 'grid.name as grid_name' in sql

    def test_build_sql_query_ignores_none_values(self):
        """Test that SQL query ignores facets with None values."""
        facets = {
            'model': 'HadGEM3-GC31-LL',
            'experiment': 'piControl',
            'variant': 'r1i1p1f1',
            'mip_era': None,
            'institution': None
        }
        sql = db_models.build_sql_query(facets)

        # Should not include None-valued facets in WHERE clause
        assert 'mip_era.name = :mip_era' not in sql
        assert 'institution.name = :institution' not in sql


class TestPopulateDatasetDictionary:
    """Tests for populate_dataset_dictionary function."""

    @pytest.fixture
    def populated_db(self):
        """Create a populated test database."""
        conn = db_models.setup_db(':memory:')
        cursor = conn.cursor()

        # Add test data to multiple tables
        cursor.execute('INSERT INTO mip_era (name) VALUES (?)', ('CMIP6',))
        cursor.execute('INSERT INTO mip (name) VALUES (?)', ('CMIP',))
        cursor.execute('INSERT INTO model (name) VALUES (?)', ('HadGEM3-GC31-LL',))
        cursor.execute('INSERT INTO experiment (name) VALUES (?)', ('piControl',))
        conn.commit()

        yield conn, cursor
        conn.close()

    def test_populate_dataset_dictionary_basic(self, populated_db):
        """Test populating dataset dictionary with facets."""
        conn, cursor = populated_db

        facet_dict = {
            'mip_era': 'CMIP6',
            'mip': 'CMIP',
            'model': 'HadGEM3-GC31-LL',
            'experiment': 'piControl'
        }

        result = db_models.populate_dataset_dictionary(cursor, facet_dict)

        assert 'mip_era_id' in result
        assert 'mip_id' in result
        assert 'model_id' in result
        assert 'experiment_id' in result

        assert result['mip_era_id'] == 1
        assert result['mip_id'] == 1
        assert result['model_id'] == 1
        assert result['experiment_id'] == 1

    def test_populate_dataset_dictionary_creates_new_entries(self, populated_db):
        """Test that populate_dataset_dictionary creates new entries."""
        conn, cursor = populated_db

        facet_dict = {
            'mip_era': 'CMIP7',  # Doesn't exist yet
            'mip': 'NewMIP'      # Doesn't exist yet
        }

        result = db_models.populate_dataset_dictionary(cursor, facet_dict)

        # Should have created new entries and returned their IDs
        assert result['mip_era_id'] is not None
        assert result['mip_id'] is not None

        # Verify they were actually inserted
        mip_era_id = cursor.execute(
            'SELECT id FROM mip_era WHERE name = ?', ('CMIP7',)
        ).fetchone()['id']
        assert mip_era_id == result['mip_era_id']

    def test_populate_dataset_dictionary_empty_dict(self, populated_db):
        """Test populating with empty dictionary."""
        conn, cursor = populated_db

        result = db_models.populate_dataset_dictionary(cursor, {})

        assert result == {}


class TestGetSimulationDatasets:
    """Tests for get_simulation_datasets function."""

    @pytest.fixture
    def full_db_setup(self):
        """Create a fully populated test database."""
        conn = db_models.setup_db(':memory:')
        cursor = conn.cursor()

        # Populate all required tables
        cursor.execute('INSERT INTO mip_era (name) VALUES (?)', ('CMIP6',))
        cursor.execute('INSERT INTO mip (name) VALUES (?)', ('CMIP',))
        cursor.execute('INSERT INTO institution (name) VALUES (?)', ('MOHC',))
        cursor.execute('INSERT INTO model (name) VALUES (?)', ('HadGEM3-GC31-LL',))
        cursor.execute('INSERT INTO mip_table (name) VALUES (?)', ('Amon',))
        cursor.execute('INSERT INTO experiment (name) VALUES (?)', ('piControl',))
        cursor.execute('INSERT INTO grid (name) VALUES (?)', ('gn',))
        cursor.execute('INSERT INTO status (name) VALUES (?)', ('available',))
        cursor.execute(
            'INSERT INTO variable (name, standard_name, out_name, long_name) VALUES (?, ?, ?, ?)',
            ('tas', 'air_temperature', 'tas', 'Near-Surface Air Temperature')
        )

        # Create a dataset
        cursor.execute(
            '''INSERT INTO dataset
            (variant, mip_era_id, mip_id, institution_id, model_id, mip_table_id,
             variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            ('r1i1p1f1', 1, 1, 1, 1, 1, 1, 1, 1, 1, 20210101, 'dataset_1')
        )

        conn.commit()
        yield conn, cursor
        conn.close()

    def test_get_simulation_datasets_success(self, full_db_setup):
        """Test getting simulation datasets with valid parameters."""
        conn, cursor = full_db_setup

        results = db_models.get_simulation_datasets(
            cursor,
            mip_era='CMIP6',
            mip='CMIP',
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant='r1i1p1f1',
            status='available'
        )

        assert len(results) == 1
        assert results[0]['variant'] == 'r1i1p1f1'

    def test_get_simulation_datasets_no_match(self, full_db_setup):
        """Test getting simulation datasets with no matching data."""
        conn, cursor = full_db_setup

        results = db_models.get_simulation_datasets(
            cursor,
            mip_era='CMIP6',
            mip='CMIP',
            model='NonExistentModel',
            experiment='piControl',
            variant='r1i1p1f1',
            status='available'
        )

        assert len(results) == 0


class TestIsExpired:
    """Tests for is_expired function."""

    def test_is_expired_active_connection(self):
        """Test that active connection is not expired."""
        conn = db_models.connect(':memory:')
        assert db_models.is_expired(conn) == False
        conn.close()

    def test_is_expired_closed_connection(self):
        """Test that closed connection is expired."""
        conn = db_models.connect(':memory:')
        conn.close()
        assert db_models.is_expired(conn) == True

    def test_is_expired_new_connection(self):
        """Test that newly created connection is not expired."""
        conn = sqlite3.connect(':memory:')
        assert db_models.is_expired(conn) == False
        conn.close()


class TestIntegrationDbModels:
    """Integration tests for db_models module."""

    def test_full_database_workflow(self):
        """Test complete database workflow from setup to query."""
        # Set up database
        conn = db_models.setup_db(':memory:')
        cursor = conn.cursor()

        # Populate using helper function
        facet_dict = {
            'mip_era': 'CMIP6',
            'mip': 'CMIP',
            'institution': 'MOHC',
            'model': 'HadGEM3-GC31-LL',
            'mip_table': 'Amon',
            'experiment': 'piControl',
            'grid': 'gn',
            'status': 'available'
        }

        ids = db_models.populate_dataset_dictionary(cursor, facet_dict)

        # Create a variable
        execute_insert_query(
            cursor, 'variable',
            {'name': 'tas', 'standard_name': 'air_temperature',
             'out_name': 'tas', 'long_name': 'Near-Surface Air Temperature'}
        )
        variable_id = cursor.lastrowid

        # Create a dataset
        dataset_dict = {
            'variant': 'r1i1p1f1',
            'timestamp': 20210101,
            'dataset_id': 'test_dataset_1'
        }
        dataset_dict.update(ids)
        dataset_dict['variable_id'] = variable_id

        cursor.execute(
            '''INSERT INTO dataset
            (variant, mip_era_id, mip_id, institution_id, model_id, mip_table_id,
             variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id)
            VALUES (:variant, :mip_era_id, :mip_id, :institution_id, :model_id,
                    :mip_table_id, :variable_id, :experiment_id, :status_id,
                    :grid_id, :timestamp, :dataset_id)''',
            dataset_dict
        )
        conn.commit()

        # Build and execute query
        query_facets = {
            'model': 'HadGEM3-GC31-LL',
            'experiment': 'piControl',
            'variant': 'r1i1p1f1'
        }
        sql = db_models.build_sql_query(query_facets)
        results = execute_query(cursor, sql, query_facets).fetchall()

        # Verify results
        assert len(results) == 1
        assert results[0]['model_name'] == 'HadGEM3-GC31-LL'
        assert results[0]['experiment_name'] == 'piControl'
        assert results[0]['variant'] == 'r1i1p1f1'

        conn.close()

    def test_multiple_datasets_same_experiment(self):
        """Test handling multiple datasets for same experiment."""
        conn = db_models.setup_db(':memory:')
        cursor = conn.cursor()

        # Populate base data
        facet_dict = {
            'mip_era': 'CMIP6',
            'mip': 'CMIP',
            'institution': 'MOHC',
            'model': 'HadGEM3-GC31-LL',
            'mip_table': 'Amon',
            'experiment': 'piControl',
            'grid': 'gn',
            'status': 'available'
        }

        ids = db_models.populate_dataset_dictionary(cursor, facet_dict)

        # Create multiple variables
        variables = ['tas', 'pr', 'ua']
        for var_name in variables:
            execute_insert_query(
                cursor, 'variable',
                {'name': var_name, 'standard_name': f'{var_name}_standard',
                 'out_name': var_name, 'long_name': f'{var_name} long name'}
            )
            variable_id = cursor.lastrowid

            # Create dataset for each variable
            dataset_dict = {
                'variant': 'r1i1p1f1',
                'timestamp': 20210101,
                'dataset_id': f'dataset_{var_name}'
            }
            dataset_dict.update(ids)
            dataset_dict['variable_id'] = variable_id

            cursor.execute(
                '''INSERT INTO dataset
                (variant, mip_era_id, mip_id, institution_id, model_id, mip_table_id,
                 variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id)
                VALUES (:variant, :mip_era_id, :mip_id, :institution_id, :model_id,
                        :mip_table_id, :variable_id, :experiment_id, :status_id,
                        :grid_id, :timestamp, :dataset_id)''',
                dataset_dict
            )

        conn.commit()

        # Query all datasets
        query_facets = {
            'model': 'HadGEM3-GC31-LL',
            'experiment': 'piControl',
            'variant': 'r1i1p1f1'
        }
        sql = db_models.build_sql_query(query_facets)
        results = execute_query(cursor, sql, query_facets).fetchall()

        # Should get all three variables
        assert len(results) == 3
        variable_names = [row['variable_name'] for row in results]
        assert 'tas' in variable_names
        assert 'pr' in variable_names
        assert 'ua' in variable_names

        conn.close()
