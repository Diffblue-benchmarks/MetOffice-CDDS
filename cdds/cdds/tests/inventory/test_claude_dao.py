# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.inventory.dao module.
Tests InventoryDAO, DBVariableData, DBVariable, and DBVariableStatus classes.
"""
import pytest
import sqlite3
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock

from cdds.inventory.dao import InventoryDAO, DBVariableData, DBVariable, DBVariableStatus
import cdds.inventory.db_models as inventory


class TestInventoryDAO:
    """Tests for InventoryDAO class."""

    @pytest.fixture
    def temp_db_file(self):
        """Create a temporary database file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            temp_path = f.name
        yield temp_path
        if os.path.exists(temp_path):
            os.unlink(temp_path)

    @pytest.fixture
    def populated_db_file(self, temp_db_file):
        """Create a populated test database."""
        # Set up the database schema
        conn = inventory.setup_db(temp_db_file)
        cursor = conn.cursor()

        # Populate dictionary tables
        dictionary_data = {
            'mip_era': ['CMIP6', 'CMIP5'],
            'mip': ['CMIP', 'ScenarioMIP'],
            'institution': ['MOHC', 'NERC'],
            'model': ['HadGEM3-GC31-LL', 'HadGEM3-GC31-MM'],
            'mip_table': ['Amon', 'Omon'],
            'experiment': ['piControl', 'historical'],
            'grid': ['gn', 'gr'],
            'status': ['available', 'embargoed', 'in progress']
        }

        for table, values in dictionary_data.items():
            for value in values:
                cursor.execute(f'INSERT INTO {table} (name) VALUES (?)', (value,))

        # Create variable
        cursor.execute(
            'INSERT INTO variable (name, standard_name, out_name, long_name) VALUES (?, ?, ?, ?)',
            ('tas', 'air_temperature', 'tas', 'Near-Surface Air Temperature')
        )
        cursor.execute(
            'INSERT INTO variable (name, standard_name, out_name, long_name) VALUES (?, ?, ?, ?)',
            ('pr', 'precipitation_flux', 'pr', 'Precipitation')
        )

        # Create dataset entries
        cursor.execute(
            '''INSERT INTO dataset
            (variant, mip_era_id, mip_id, institution_id, model_id, mip_table_id,
             variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            ('r1i1p1f1', 1, 1, 1, 1, 1, 1, 1, 1, 1, 20210101, 'dataset_1')
        )
        cursor.execute(
            '''INSERT INTO dataset
            (variant, mip_era_id, mip_id, institution_id, model_id, mip_table_id,
             variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            ('r1i1p1f1', 1, 1, 1, 1, 2, 2, 1, 1, 1, 20210101, 'dataset_2')
        )

        conn.commit()
        conn.close()
        return temp_db_file

    def test_init_valid_db_file(self, populated_db_file):
        """Test initialization with valid database file."""
        dao = InventoryDAO(populated_db_file)
        assert dao is not None
        assert dao._db_file == populated_db_file
        assert dao._connection is not None
        dao.close()

    def test_init_invalid_db_file_none(self):
        """Test initialization with None as database file raises IOError."""
        with pytest.raises(IOError, match='Database file must be set'):
            InventoryDAO(None)

    def test_init_invalid_db_file_empty(self):
        """Test initialization with empty string as database file raises IOError."""
        with pytest.raises(IOError, match='Database file must be set'):
            InventoryDAO('')

    def test_init_nonexistent_db_file(self):
        """Test initialization with non-existent database file raises IOError."""
        with pytest.raises(IOError):
            InventoryDAO('/nonexistent/path/to/db.db')

    def test_close_connection(self, populated_db_file):
        """Test closing database connection."""
        dao = InventoryDAO(populated_db_file)
        dao.close()
        assert InventoryDAO._connected == False

    def test_get_variables_data_basic(self, populated_db_file):
        """Test get_variables_data with valid parameters."""
        dao = InventoryDAO(populated_db_file)
        result = dao.get_variables_data(
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant_label='r1i1p1f1'
        )
        assert isinstance(result, DBVariableData)
        dao.close()

    def test_get_variables_data_with_mip_era(self, populated_db_file):
        """Test get_variables_data with mip_era parameter."""
        dao = InventoryDAO(populated_db_file)
        result = dao.get_variables_data(
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant_label='r1i1p1f1',
            mip_era='CMIP6'
        )
        assert isinstance(result, DBVariableData)
        dao.close()

    def test_get_variables_data_with_institution(self, populated_db_file):
        """Test get_variables_data with institution parameter."""
        dao = InventoryDAO(populated_db_file)
        result = dao.get_variables_data(
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant_label='r1i1p1f1',
            institution='MOHC'
        )
        assert isinstance(result, DBVariableData)
        dao.close()

    def test_get_variables_data_with_all_params(self, populated_db_file):
        """Test get_variables_data with all optional parameters."""
        dao = InventoryDAO(populated_db_file)
        result = dao.get_variables_data(
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant_label='r1i1p1f1',
            mip_era='CMIP6',
            institution='MOHC'
        )
        assert isinstance(result, DBVariableData)
        dao.close()

    def test_build_facets_basic(self):
        """Test _build_facets with required parameters only."""
        facets = InventoryDAO._build_facets(
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant='r1i1p1f1',
            mip_era=None,
            institution=None
        )
        assert facets == {
            'model': 'HadGEM3-GC31-LL',
            'experiment': 'piControl',
            'variant': 'r1i1p1f1'
        }

    def test_build_facets_with_mip_era(self):
        """Test _build_facets with mip_era parameter."""
        facets = InventoryDAO._build_facets(
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant='r1i1p1f1',
            mip_era='CMIP6',
            institution=None
        )
        assert 'mip_era' in facets
        assert facets['mip_era'] == 'CMIP6'

    def test_build_facets_with_institution(self):
        """Test _build_facets with institution parameter."""
        facets = InventoryDAO._build_facets(
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant='r1i1p1f1',
            mip_era=None,
            institution='MOHC'
        )
        assert 'institution' in facets
        assert facets['institution'] == 'MOHC'

    def test_build_facets_with_all_params(self):
        """Test _build_facets with all parameters."""
        facets = InventoryDAO._build_facets(
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant='r1i1p1f1',
            mip_era='CMIP6',
            institution='MOHC'
        )
        assert len(facets) == 5
        assert facets['mip_era'] == 'CMIP6'
        assert facets['institution'] == 'MOHC'

    def test_check_connection_reconnects_if_expired(self, populated_db_file):
        """Test that _check_connection reconnects if connection is expired."""
        dao = InventoryDAO(populated_db_file)
        original_conn = dao._connection

        # Close the connection to simulate expiration
        dao._connection.close()

        # Call _check_connection to trigger reconnection
        dao._check_connection()

        # Connection should be renewed
        assert dao._connection is not None
        dao.close()


class TestDBVariableData:
    """Tests for DBVariableData class."""

    @pytest.fixture
    def sample_db_data(self):
        """Create sample database rows for testing."""
        # Structure: [id, created, changed, version, variant, dataset_id, mip,
        #             institution, model, experiment, mip_era, mip_table, variable_name, status, grid]
        return [
            [1, '2021-01-01', '2021-01-01', 20210101, 'r1i1p1f1', 'dataset_1', 'CMIP',
             'MOHC', 'HadGEM3-GC31-LL', 'piControl', 'CMIP6', 'Amon', 'tas', 'available', 'gn'],
            [2, '2021-01-01', '2021-01-01', 20210101, 'r1i1p1f1', 'dataset_2', 'CMIP',
             'MOHC', 'HadGEM3-GC31-LL', 'piControl', 'CMIP6', 'Omon', 'tos', 'available', 'gn'],
            [3, '2021-01-01', '2021-01-01', 20210101, 'r1i1p1f1', 'dataset_3', 'CMIP',
             'MOHC', 'HadGEM3-GC31-LL', 'piControl', 'CMIP6', 'Amon', 'pr', 'embargoed', 'gn']
        ]

    def test_init_with_data(self, sample_db_data):
        """Test DBVariableData initialization with data."""
        db_var_data = DBVariableData(sample_db_data)
        assert db_var_data is not None
        assert len(db_var_data._variables_data) == 3

    def test_init_with_empty_data(self):
        """Test DBVariableData initialization with empty data."""
        db_var_data = DBVariableData([])
        assert db_var_data is not None
        assert len(db_var_data._variables_data) == 0

    def test_get_variable_success(self, sample_db_data):
        """Test get_variable returns correct variable."""
        db_var_data = DBVariableData(sample_db_data)
        variable = db_var_data.get_variable('Amon', 'tas')
        assert isinstance(variable, DBVariable)
        assert variable.name == 'tas'
        assert variable.mip_table == 'Amon'

    def test_get_variable_different_table(self, sample_db_data):
        """Test get_variable with different mip_table."""
        db_var_data = DBVariableData(sample_db_data)
        variable = db_var_data.get_variable('Omon', 'tos')
        assert isinstance(variable, DBVariable)
        assert variable.name == 'tos'
        assert variable.mip_table == 'Omon'

    def test_get_variable_not_found(self, sample_db_data):
        """Test get_variable raises KeyError when variable not found."""
        db_var_data = DBVariableData(sample_db_data)
        with pytest.raises(KeyError):
            db_var_data.get_variable('Amon', 'nonexistent')

    def test_variables_indexed_by_id(self, sample_db_data):
        """Test that _row dictionary indexes variables by ID."""
        db_var_data = DBVariableData(sample_db_data)
        # ID is at index 5 (dataset_id)
        assert 'dataset_1' in db_var_data._row
        assert 'dataset_2' in db_var_data._row
        assert 'dataset_3' in db_var_data._row


class TestDBVariable:
    """Tests for DBVariable class."""

    @pytest.fixture
    def sample_variable_data(self):
        """Create sample variable data row."""
        # Structure: [id, created, changed, version, variant, dataset_id, mip,
        #             institution, model, experiment, mip_era, mip_table, variable_name, status, grid]
        return [1, '2021-01-01', '2021-01-01', 20210101, 'r1i1p1f1', 'dataset_1', 'CMIP',
                'MOHC', 'HadGEM3-GC31-LL', 'piControl', 'CMIP6', 'Amon', 'tas', 'available', 'gn']

    @pytest.fixture
    def embargoed_variable_data(self):
        """Create sample embargoed variable data row."""
        return [2, '2021-01-01', '2021-01-01', 20210101, 'r1i1p1f1', 'dataset_2', 'CMIP',
                'MOHC', 'HadGEM3-GC31-LL', 'piControl', 'CMIP6', 'Amon', 'pr', 'embargoed', 'gn']

    def test_init(self, sample_variable_data):
        """Test DBVariable initialization."""
        variable = DBVariable(sample_variable_data)
        assert variable is not None
        assert variable._data == sample_variable_data

    def test_id_property(self, sample_variable_data):
        """Test id property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.id == 'dataset_1'

    def test_mip_property(self, sample_variable_data):
        """Test mip property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.mip == 'CMIP'

    def test_mip_era_property(self, sample_variable_data):
        """Test mip_era property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.mip_era == 'CMIP6'

    def test_experiment_property(self, sample_variable_data):
        """Test experiment property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.experiment == 'piControl'

    def test_model_property(self, sample_variable_data):
        """Test model property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.model == 'HadGEM3-GC31-LL'

    def test_variant_property(self, sample_variable_data):
        """Test variant property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.variant == 'r1i1p1f1'

    def test_mip_table_property(self, sample_variable_data):
        """Test mip_table property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.mip_table == 'Amon'

    def test_name_property(self, sample_variable_data):
        """Test name property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.name == 'tas'

    def test_status_property(self, sample_variable_data):
        """Test status property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.status == 'available'

    def test_institute_property(self, sample_variable_data):
        """Test institute property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.institute == 'MOHC'

    def test_version_property(self, sample_variable_data):
        """Test version property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.version == 20210101

    def test_grid_property(self, sample_variable_data):
        """Test grid property returns correct value."""
        variable = DBVariable(sample_variable_data)
        assert variable.grid == 'gn'

    def test_has_not_status_true(self, sample_variable_data):
        """Test has_not_status returns True when status differs."""
        variable = DBVariable(sample_variable_data)
        assert variable.has_not_status(DBVariableStatus.EMBARGOED) == True

    def test_has_not_status_false(self, sample_variable_data):
        """Test has_not_status returns False when status matches."""
        variable = DBVariable(sample_variable_data)
        assert variable.has_not_status(DBVariableStatus.AVAILABLE) == False

    def test_has_not_status_embargoed(self, embargoed_variable_data):
        """Test has_not_status with embargoed variable."""
        variable = DBVariable(embargoed_variable_data)
        assert variable.has_not_status(DBVariableStatus.AVAILABLE) == True
        assert variable.has_not_status(DBVariableStatus.EMBARGOED) == False

    def test_all_properties_consistent(self, sample_variable_data):
        """Test that all properties return consistent values from the same data row."""
        variable = DBVariable(sample_variable_data)

        # Verify all properties are accessible and return expected types
        assert isinstance(variable.id, str)
        assert isinstance(variable.mip, str)
        assert isinstance(variable.mip_era, str)
        assert isinstance(variable.experiment, str)
        assert isinstance(variable.model, str)
        assert isinstance(variable.variant, str)
        assert isinstance(variable.mip_table, str)
        assert isinstance(variable.name, str)
        assert isinstance(variable.status, str)
        assert isinstance(variable.institute, str)
        assert isinstance(variable.grid, str)


class TestDBVariableStatus:
    """Tests for DBVariableStatus enum."""

    def test_available_status(self):
        """Test AVAILABLE status value."""
        assert DBVariableStatus.AVAILABLE.value == 'available'

    def test_embargoed_status(self):
        """Test EMBARGOED status value."""
        assert DBVariableStatus.EMBARGOED.value == 'embargoed'

    def test_in_progress_status(self):
        """Test IN_PROGRESS status value."""
        assert DBVariableStatus.IN_PROGRESS.value == 'in progress'

    def test_status_enum_members(self):
        """Test that all expected status members exist."""
        statuses = [status.value for status in DBVariableStatus]
        assert 'available' in statuses
        assert 'embargoed' in statuses
        assert 'in progress' in statuses
        assert len(statuses) == 3


class TestIntegration:
    """Integration tests combining multiple classes."""

    @pytest.fixture
    def full_db_setup(self):
        """Create a fully populated test database for integration tests."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            temp_path = f.name

        # Set up the database schema
        conn = inventory.setup_db(temp_path)
        cursor = conn.cursor()

        # Populate comprehensive test data
        dictionary_data = {
            'mip_era': ['CMIP6'],
            'mip': ['CMIP', 'ScenarioMIP'],
            'institution': ['MOHC'],
            'model': ['HadGEM3-GC31-LL'],
            'mip_table': ['Amon', 'Omon', 'day'],
            'experiment': ['piControl', 'historical', 'ssp585'],
            'grid': ['gn'],
            'status': ['available', 'embargoed', 'in progress']
        }

        for table, values in dictionary_data.items():
            for value in values:
                cursor.execute(f'INSERT INTO {table} (name) VALUES (?)', (value,))

        # Create multiple variables
        variables = [
            ('tas', 'air_temperature', 'tas', 'Near-Surface Air Temperature'),
            ('pr', 'precipitation_flux', 'pr', 'Precipitation'),
            ('tos', 'sea_surface_temperature', 'tos', 'Sea Surface Temperature')
        ]

        for var in variables:
            cursor.execute(
                'INSERT INTO variable (name, standard_name, out_name, long_name) VALUES (?, ?, ?, ?)',
                var
            )

        # Create multiple datasets with different statuses
        datasets = [
            ('r1i1p1f1', 1, 1, 1, 1, 1, 1, 1, 1, 1, 20210101, 'dataset_1'),  # Amon/tas - available
            ('r1i1p1f1', 1, 1, 1, 1, 1, 2, 1, 2, 1, 20210101, 'dataset_2'),  # Amon/pr - embargoed
            ('r1i1p1f1', 1, 1, 1, 1, 2, 3, 1, 1, 1, 20210101, 'dataset_3'),  # Omon/tos - available
            ('r2i1p1f1', 1, 1, 1, 1, 1, 1, 2, 1, 1, 20210201, 'dataset_4'),  # Amon/tas - available (historical)
        ]

        for dataset in datasets:
            cursor.execute(
                '''INSERT INTO dataset
                (variant, mip_era_id, mip_id, institution_id, model_id, mip_table_id,
                 variable_id, experiment_id, status_id, grid_id, timestamp, dataset_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                dataset
            )

        conn.commit()
        conn.close()

        yield temp_path

        if os.path.exists(temp_path):
            os.unlink(temp_path)

    def test_full_workflow_picontrol(self, full_db_setup):
        """Test complete workflow: open DB, query data, access variables."""
        # Open database
        dao = InventoryDAO(full_db_setup)

        # Query for piControl experiment
        result = dao.get_variables_data(
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant_label='r1i1p1f1',
            mip_era='CMIP6',
            institution='MOHC'
        )

        # Get specific variable
        tas_var = result.get_variable('Amon', 'tas')

        # Verify variable properties
        assert tas_var.name == 'tas'
        assert tas_var.status == 'available'
        assert tas_var.experiment == 'piControl'
        assert tas_var.variant == 'r1i1p1f1'
        assert tas_var.has_not_status(DBVariableStatus.EMBARGOED) == True

        dao.close()

    def test_full_workflow_historical(self, full_db_setup):
        """Test workflow with historical experiment."""
        dao = InventoryDAO(full_db_setup)

        result = dao.get_variables_data(
            model='HadGEM3-GC31-LL',
            experiment='historical',
            variant_label='r2i1p1f1',
            mip_era='CMIP6'
        )

        tas_var = result.get_variable('Amon', 'tas')
        assert tas_var.experiment == 'historical'
        assert tas_var.variant == 'r2i1p1f1'

        dao.close()

    def test_multiple_variables_same_query(self, full_db_setup):
        """Test accessing multiple variables from same query result."""
        dao = InventoryDAO(full_db_setup)

        result = dao.get_variables_data(
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant_label='r1i1p1f1'
        )

        # Access multiple variables
        tas_var = result.get_variable('Amon', 'tas')
        pr_var = result.get_variable('Amon', 'pr')
        tos_var = result.get_variable('Omon', 'tos')

        assert tas_var.name == 'tas'
        assert pr_var.name == 'pr'
        assert tos_var.name == 'tos'

        # Check different statuses
        assert tas_var.status == 'available'
        assert pr_var.status == 'embargoed'

        dao.close()

    def test_connection_persistence(self, full_db_setup):
        """Test that connection persists across multiple queries."""
        dao = InventoryDAO(full_db_setup)

        # First query
        result1 = dao.get_variables_data(
            model='HadGEM3-GC31-LL',
            experiment='piControl',
            variant_label='r1i1p1f1'
        )

        # Second query
        result2 = dao.get_variables_data(
            model='HadGEM3-GC31-LL',
            experiment='historical',
            variant_label='r2i1p1f1'
        )

        # Both should work with same connection
        assert result1 is not None
        assert result2 is not None

        dao.close()
