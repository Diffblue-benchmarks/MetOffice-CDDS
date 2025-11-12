# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.dao module.
"""
import pytest
import tempfile
import os
import sqlite3
from cdds.inventory.dao import InventoryDAO, DBVariableData, DBVariable, DBVariableStatus
from cdds.inventory.db_models import setup_db


class TestInventoryDAO:
    """Tests for InventoryDAO class."""

    def test_init_with_valid_db_file(self):
        """Test InventoryDAO initialization with a valid database file."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_file = f.name

        try:
            # Create the database
            setup_db(db_file)

            # Initialize DAO
            dao = InventoryDAO(db_file)

            # Verify connection was established
            assert dao._db_file == db_file
            assert dao._connection is not None

            dao.close()
        finally:
            if os.path.exists(db_file):
                os.unlink(db_file)

    def test_init_with_none_db_file(self):
        """Test InventoryDAO initialization with None as db_file."""
        with pytest.raises(IOError, match="Database file must be set"):
            InventoryDAO(None)

    def test_init_with_empty_db_file(self):
        """Test InventoryDAO initialization with empty string as db_file."""
        with pytest.raises(IOError, match="Database file must be set"):
            InventoryDAO('')

    def test_init_with_nonexistent_db_file(self):
        """Test InventoryDAO initialization with nonexistent database file."""
        with pytest.raises(IOError, match="does not exist"):
            InventoryDAO('/nonexistent/path/to/database.db')

    def test_close_connection(self):
        """Test closing the database connection."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_file = f.name

        try:
            setup_db(db_file)
            dao = InventoryDAO(db_file)

            # Close the connection
            dao.close()

            # Verify the connection is closed by attempting an operation
            with pytest.raises(sqlite3.ProgrammingError):
                dao._connection.cursor().execute("SELECT 1")
        finally:
            if os.path.exists(db_file):
                os.unlink(db_file)

    def test_close_already_closed_connection(self):
        """Test closing an already closed connection doesn't raise an error."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_file = f.name

        try:
            setup_db(db_file)
            dao = InventoryDAO(db_file)
            dao.close()

            # Closing again should not raise an error
            dao.close()
        finally:
            if os.path.exists(db_file):
                os.unlink(db_file)

    def test_build_facets_with_all_parameters(self):
        """Test _build_facets static method with all parameters."""
        facets = InventoryDAO._build_facets(
            model='HadGEM3',
            experiment='historical',
            variant='r1i1p1f3',
            mip_era='CMIP6',
            institution='MOHC'
        )

        assert facets == {
            'model': 'HadGEM3',
            'experiment': 'historical',
            'variant': 'r1i1p1f3',
            'mip_era': 'CMIP6',
            'institution': 'MOHC'
        }

    def test_build_facets_without_optional_parameters(self):
        """Test _build_facets without optional parameters."""
        facets = InventoryDAO._build_facets(
            model='HadGEM3',
            experiment='historical',
            variant='r1i1p1f3',
            mip_era=None,
            institution=None
        )

        assert facets == {
            'model': 'HadGEM3',
            'experiment': 'historical',
            'variant': 'r1i1p1f3'
        }
        assert 'mip_era' not in facets
        assert 'institution' not in facets

    def test_build_facets_with_mip_era_only(self):
        """Test _build_facets with only mip_era optional parameter."""
        facets = InventoryDAO._build_facets(
            model='HadGEM3',
            experiment='historical',
            variant='r1i1p1f3',
            mip_era='CMIP6',
            institution=None
        )

        assert 'mip_era' in facets
        assert facets['mip_era'] == 'CMIP6'
        assert 'institution' not in facets

    def test_build_facets_with_institution_only(self):
        """Test _build_facets with only institution optional parameter."""
        facets = InventoryDAO._build_facets(
            model='HadGEM3',
            experiment='historical',
            variant='r1i1p1f3',
            mip_era=None,
            institution='MOHC'
        )

        assert 'institution' in facets
        assert facets['institution'] == 'MOHC'
        assert 'mip_era' not in facets

    def test_get_variables_data_with_empty_database(self):
        """Test get_variables_data on empty database."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_file = f.name

        try:
            setup_db(db_file)
            dao = InventoryDAO(db_file)

            result = dao.get_variables_data(
                model='HadGEM3',
                experiment='historical',
                variant_label='r1i1p1f3'
            )

            # Should return empty DBVariableData
            assert isinstance(result, DBVariableData)

            dao.close()
        finally:
            if os.path.exists(db_file):
                os.unlink(db_file)

    def test_get_variables_data_with_populated_database(self):
        """Test get_variables_data with populated database."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_file = f.name

        try:
            conn = setup_db(db_file)
            cursor = conn.cursor()

            # Populate the database with test data
            cursor.execute("INSERT INTO mip_era (name) VALUES ('CMIP6')")
            mip_era_id = cursor.lastrowid

            cursor.execute("INSERT INTO mip (name) VALUES ('CMIP')")
            mip_id = cursor.lastrowid

            cursor.execute("INSERT INTO institution (name) VALUES ('MOHC')")
            institution_id = cursor.lastrowid

            cursor.execute("INSERT INTO model (name) VALUES ('HadGEM3-GC31-LL')")
            model_id = cursor.lastrowid

            cursor.execute("INSERT INTO experiment (name) VALUES ('historical')")
            experiment_id = cursor.lastrowid

            cursor.execute("INSERT INTO mip_table (name) VALUES ('Amon')")
            mip_table_id = cursor.lastrowid

            cursor.execute("INSERT INTO variable (name) VALUES ('tas')")
            variable_id = cursor.lastrowid

            cursor.execute("INSERT INTO status (name) VALUES ('available')")
            status_id = cursor.lastrowid

            cursor.execute("INSERT INTO grid (name) VALUES ('gn')")
            grid_id = cursor.lastrowid

            cursor.execute("""
                INSERT INTO dataset (variant, mip_era_id, mip_id, institution_id,
                                   model_id, mip_table_id, variable_id, experiment_id,
                                   status_id, grid_id, timestamp, dataset_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, ('r1i1p1f3', mip_era_id, mip_id, institution_id, model_id,
                  mip_table_id, variable_id, experiment_id, status_id, grid_id,
                  'v20191218', 'test_dataset_id'))

            conn.commit()
            conn.close()

            # Now test the DAO
            dao = InventoryDAO(db_file)
            result = dao.get_variables_data(
                model='HadGEM3-GC31-LL',
                experiment='historical',
                variant_label='r1i1p1f3',
                mip_era='CMIP6',
                institution='MOHC'
            )

            assert isinstance(result, DBVariableData)

            # Verify we can get the variable
            variable = result.get_variable('Amon', 'tas')
            assert isinstance(variable, DBVariable)
            assert variable.name == 'tas'
            assert variable.mip_table == 'Amon'
            assert variable.model == 'HadGEM3-GC31-LL'
            assert variable.experiment == 'historical'
            assert variable.variant == 'r1i1p1f3'

            dao.close()
        finally:
            if os.path.exists(db_file):
                os.unlink(db_file)

    def test_get_variables_data_with_optional_parameters_none(self):
        """Test get_variables_data with optional parameters as None."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_file = f.name

        try:
            setup_db(db_file)
            dao = InventoryDAO(db_file)

            result = dao.get_variables_data(
                model='HadGEM3',
                experiment='historical',
                variant_label='r1i1p1f3',
                mip_era=None,
                institution=None
            )

            assert isinstance(result, DBVariableData)

            dao.close()
        finally:
            if os.path.exists(db_file):
                os.unlink(db_file)

    def test_get_variables_data_reconnects_when_connection_expired(self):
        """Test get_variables_data reconnects when connection has expired."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_file = f.name

        try:
            setup_db(db_file)
            dao = InventoryDAO(db_file)

            # Close the connection to simulate an expired connection
            dao._connection.close()

            # This should reconnect and work without error
            result = dao.get_variables_data(
                model='HadGEM3',
                experiment='historical',
                variant_label='r1i1p1f3'
            )

            assert isinstance(result, DBVariableData)

            dao.close()
        finally:
            if os.path.exists(db_file):
                os.unlink(db_file)


class TestDBVariableData:
    """Tests for DBVariableData class."""

    def test_init_with_empty_data(self):
        """Test DBVariableData initialization with empty data."""
        db_data = []
        var_data = DBVariableData(db_data)

        assert var_data._row == {}
        assert var_data._variables_data == {}

    def test_init_with_single_row(self):
        """Test DBVariableData initialization with a single row."""
        # Create a sample row matching the database structure
        # Indices: 0=id, 1=created, 2=changed, 3=timestamp, 4=variant, 5=dataset_id,
        #          6=mip_name, 7=institution_name, 8=model_name, 9=experiment_name,
        #          10=mip_era_name, 11=mip_table_name, 12=variable_name, 13=status, 14=grid_name
        row = [
            1, '2020-01-01', '2020-01-01', 'v20200101', 'r1i1p1f3', 'dataset_1',
            'CMIP', 'MOHC', 'HadGEM3', 'historical', 'CMIP6',
            'Amon', 'tas', 'available', 'gn'
        ]

        var_data = DBVariableData([row])

        # Verify both dictionaries are populated
        assert 'dataset_1' in var_data._row
        assert ('Amon', 'tas') in var_data._variables_data

    def test_init_with_multiple_rows(self):
        """Test DBVariableData initialization with multiple rows."""
        row1 = [
            1, '2020-01-01', '2020-01-01', 'v20200101', 'r1i1p1f3', 'dataset_1',
            'CMIP', 'MOHC', 'HadGEM3', 'historical', 'CMIP6',
            'Amon', 'tas', 'available', 'gn'
        ]
        row2 = [
            2, '2020-01-01', '2020-01-01', 'v20200101', 'r1i1p1f3', 'dataset_2',
            'CMIP', 'MOHC', 'HadGEM3', 'historical', 'CMIP6',
            'Amon', 'pr', 'available', 'gn'
        ]

        var_data = DBVariableData([row1, row2])

        assert len(var_data._row) == 2
        assert len(var_data._variables_data) == 2
        assert ('Amon', 'tas') in var_data._variables_data
        assert ('Amon', 'pr') in var_data._variables_data

    def test_get_variable_existing(self):
        """Test get_variable with existing variable."""
        row = [
            1, '2020-01-01', '2020-01-01', 'v20200101', 'r1i1p1f3', 'dataset_1',
            'CMIP', 'MOHC', 'HadGEM3', 'historical', 'CMIP6',
            'Amon', 'tas', 'available', 'gn'
        ]

        var_data = DBVariableData([row])
        variable = var_data.get_variable('Amon', 'tas')

        assert isinstance(variable, DBVariable)
        assert variable.mip_table == 'Amon'
        assert variable.name == 'tas'

    def test_get_variable_nonexistent(self):
        """Test get_variable with nonexistent variable."""
        row = [
            1, '2020-01-01', '2020-01-01', 'v20200101', 'r1i1p1f3', 'dataset_1',
            'CMIP', 'MOHC', 'HadGEM3', 'historical', 'CMIP6',
            'Amon', 'tas', 'available', 'gn'
        ]

        var_data = DBVariableData([row])

        with pytest.raises(KeyError):
            var_data.get_variable('Omon', 'tos')

    def test_get_variable_different_mip_table_same_name(self):
        """Test retrieving variables with same name but different mip_table."""
        row1 = [
            1, '2020-01-01', '2020-01-01', 'v20200101', 'r1i1p1f3', 'dataset_1',
            'CMIP', 'MOHC', 'HadGEM3', 'historical', 'CMIP6',
            'Amon', 'ta', 'available', 'gn'
        ]
        row2 = [
            2, '2020-01-01', '2020-01-01', 'v20200101', 'r1i1p1f3', 'dataset_2',
            'CMIP', 'MOHC', 'HadGEM3', 'historical', 'CMIP6',
            'Omon', 'ta', 'available', 'gn'
        ]

        var_data = DBVariableData([row1, row2])

        var_amon = var_data.get_variable('Amon', 'ta')
        var_omon = var_data.get_variable('Omon', 'ta')

        assert var_amon.mip_table == 'Amon'
        assert var_omon.mip_table == 'Omon'
        assert var_amon.name == 'ta'
        assert var_omon.name == 'ta'


class TestDBVariable:
    """Tests for DBVariable class."""

    def create_sample_row(self, **overrides):
        """Helper to create a sample database row."""
        defaults = {
            'id': 1,
            'created': '2020-01-01',
            'changed': '2020-01-01',
            'timestamp': 'v20200101',
            'variant': 'r1i1p1f3',
            'dataset_id': 'dataset_1',
            'mip': 'CMIP',
            'institution': 'MOHC',
            'model': 'HadGEM3',
            'experiment': 'historical',
            'mip_era': 'CMIP6',
            'mip_table': 'Amon',
            'name': 'tas',
            'status': 'available',
            'grid': 'gn'
        }
        defaults.update(overrides)

        # Return as list matching the expected structure
        return [
            defaults['id'], defaults['created'], defaults['changed'],
            defaults['timestamp'], defaults['variant'], defaults['dataset_id'],
            defaults['mip'], defaults['institution'], defaults['model'],
            defaults['experiment'], defaults['mip_era'], defaults['mip_table'],
            defaults['name'], defaults['status'], defaults['grid']
        ]

    def test_init(self):
        """Test DBVariable initialization."""
        row = self.create_sample_row()
        var = DBVariable(row)

        assert var._data == row

    def test_id_property(self):
        """Test id property."""
        row = self.create_sample_row(dataset_id='test_id_123')
        var = DBVariable(row)

        assert var.id == 'test_id_123'

    def test_mip_property(self):
        """Test mip property."""
        row = self.create_sample_row(mip='CMIP')
        var = DBVariable(row)

        assert var.mip == 'CMIP'

    def test_mip_era_property(self):
        """Test mip_era property."""
        row = self.create_sample_row(mip_era='CMIP6')
        var = DBVariable(row)

        assert var.mip_era == 'CMIP6'

    def test_experiment_property(self):
        """Test experiment property."""
        row = self.create_sample_row(experiment='historical')
        var = DBVariable(row)

        assert var.experiment == 'historical'

    def test_model_property(self):
        """Test model property."""
        row = self.create_sample_row(model='HadGEM3-GC31-LL')
        var = DBVariable(row)

        assert var.model == 'HadGEM3-GC31-LL'

    def test_variant_property(self):
        """Test variant property."""
        row = self.create_sample_row(variant='r1i1p1f3')
        var = DBVariable(row)

        assert var.variant == 'r1i1p1f3'

    def test_mip_table_property(self):
        """Test mip_table property."""
        row = self.create_sample_row(mip_table='Amon')
        var = DBVariable(row)

        assert var.mip_table == 'Amon'

    def test_name_property(self):
        """Test name property."""
        row = self.create_sample_row(name='tas')
        var = DBVariable(row)

        assert var.name == 'tas'

    def test_status_property(self):
        """Test status property."""
        row = self.create_sample_row(status='available')
        var = DBVariable(row)

        assert var.status == 'available'

    def test_institute_property(self):
        """Test institute property."""
        row = self.create_sample_row(institution='MOHC')
        var = DBVariable(row)

        assert var.institute == 'MOHC'

    def test_version_property(self):
        """Test version property."""
        row = self.create_sample_row(timestamp='v20200101')
        var = DBVariable(row)

        assert var.version == 'v20200101'

    def test_grid_property(self):
        """Test grid property."""
        row = self.create_sample_row(grid='gn')
        var = DBVariable(row)

        assert var.grid == 'gn'

    def test_has_not_status_returns_true_when_different(self):
        """Test has_not_status returns True when status is different."""
        row = self.create_sample_row(status='available')
        var = DBVariable(row)

        assert var.has_not_status(DBVariableStatus.EMBARGOED) is True
        assert var.has_not_status(DBVariableStatus.IN_PROGRESS) is True

    def test_has_not_status_returns_false_when_same(self):
        """Test has_not_status returns False when status is the same."""
        row = self.create_sample_row(status='available')
        var = DBVariable(row)

        assert var.has_not_status(DBVariableStatus.AVAILABLE) is False

    def test_has_not_status_with_in_progress(self):
        """Test has_not_status with in progress status."""
        row = self.create_sample_row(status='in progress')
        var = DBVariable(row)

        assert var.has_not_status(DBVariableStatus.IN_PROGRESS) is False
        assert var.has_not_status(DBVariableStatus.AVAILABLE) is True
        assert var.has_not_status(DBVariableStatus.EMBARGOED) is True

    def test_has_not_status_with_embargoed(self):
        """Test has_not_status with embargoed status."""
        row = self.create_sample_row(status='embargoed')
        var = DBVariable(row)

        assert var.has_not_status(DBVariableStatus.EMBARGOED) is False
        assert var.has_not_status(DBVariableStatus.AVAILABLE) is True
        assert var.has_not_status(DBVariableStatus.IN_PROGRESS) is True

    def test_all_properties_together(self):
        """Test all properties can be accessed together."""
        row = self.create_sample_row(
            dataset_id='full_dataset_id',
            mip='ScenarioMIP',
            mip_era='CMIP5',
            experiment='ssp585',
            model='UKESM1',
            variant='r2i1p1f2',
            mip_table='Oday',
            name='tos',
            status='embargoed',
            institution='NERC',
            timestamp='v20210615',
            grid='gr'
        )
        var = DBVariable(row)

        assert var.id == 'full_dataset_id'
        assert var.mip == 'ScenarioMIP'
        assert var.mip_era == 'CMIP5'
        assert var.experiment == 'ssp585'
        assert var.model == 'UKESM1'
        assert var.variant == 'r2i1p1f2'
        assert var.mip_table == 'Oday'
        assert var.name == 'tos'
        assert var.status == 'embargoed'
        assert var.institute == 'NERC'
        assert var.version == 'v20210615'
        assert var.grid == 'gr'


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

    def test_enum_has_all_statuses(self):
        """Test that the enum has exactly three statuses."""
        statuses = list(DBVariableStatus)
        assert len(statuses) == 3
        assert DBVariableStatus.AVAILABLE in statuses
        assert DBVariableStatus.EMBARGOED in statuses
        assert DBVariableStatus.IN_PROGRESS in statuses
