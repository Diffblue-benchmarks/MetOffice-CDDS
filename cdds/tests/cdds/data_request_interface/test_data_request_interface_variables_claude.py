# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.data_request_interface.variables module.
"""
import pytest
from unittest.mock import Mock, patch
from collections import defaultdict

from cdds.data_request_interface.variables import (
    _blank_to_none,
    DataRequestVariable,
    retrieve_data_request_variables,
    describe_differences,
)
from cdds.data_request_interface.constants import (
    CMORVAR_ATTR_MAPPINGS,
    VARIABLE_ATTR_MAPPINGS,
    STRUCTURE_ATTR_MAPPINGS,
)


# Helper functions for creating mock objects

def create_mock_cmorvar(uid='cmorvar_1', mip_table='Amon', label='tas',
                       frequency='mon', vid='variable_1', stid='structure_1',
                       description='Test variable', title='Test Title',
                       defaultPriority='1', modeling_realm='atmos',
                       positive='', type='real'):
    """Create a mock CMORvar object."""
    mock = Mock()
    mock.uid = uid
    mock.mipTable = mip_table
    mock.label = label
    mock.frequency = frequency
    mock.vid = vid
    mock.stid = stid
    mock.description = description
    mock.title = title
    mock.defaultPriority = defaultPriority
    mock.modeling_realm = modeling_realm
    mock.positive = positive
    mock.type = type
    return mock


def create_mock_variable(uid='variable_1', label='tas', description='Air temperature',
                        sn='air_temperature', units='K'):
    """Create a mock Variable object."""
    mock = Mock()
    mock.uid = uid
    mock.label = label
    mock.description = description
    mock.sn = sn
    mock.units = units
    return mock


def create_mock_structure(uid='structure_1', cell_measures='', cell_methods='time: mean',
                         spid='spatial_1', tmid='temporal_1', odims=None,
                         cids=None, dids=None):
    """Create a mock Structure object."""
    mock = Mock()
    mock.uid = uid
    mock.cell_measures = cell_measures
    mock.cell_methods = cell_methods
    mock.spid = spid
    mock.tmid = tmid
    mock.odims = odims
    mock.cids = cids
    mock.dids = dids
    return mock


def create_mock_spatial_structure(uid='spatial_1', dimensions='latitude|longitude'):
    """Create a mock spatial structure object."""
    mock = Mock()
    mock.uid = uid
    mock.dimensions = dimensions
    return mock


def create_mock_temporal_structure(uid='temporal_1', dimensions='time'):
    """Create a mock temporal structure object."""
    mock = Mock()
    mock.uid = uid
    mock.dimensions = dimensions
    return mock


def create_mock_data_request(version='01.00.10'):
    """Create a mock DataRequestWrapper object."""
    mock_dr = Mock()
    mock_dr.version = version
    mock_dr.files_loaded = {'file1': 'path1'}
    mock_dr.code_version = '01.00.10'
    return mock_dr


# Test classes

class TestBlankToNone:
    """Tests for _blank_to_none helper function"""

    def test_blank_string_returns_none(self):
        """Test that empty string is converted to None."""
        assert _blank_to_none('') is None

    def test_non_blank_string_returns_same(self):
        """Test that non-empty string is returned unchanged."""
        assert _blank_to_none('test') == 'test'

    def test_none_returns_none(self):
        """Test that None is returned unchanged."""
        assert _blank_to_none(None) is None

    def test_whitespace_string_returns_same(self):
        """Test that whitespace string is not converted to None."""
        assert _blank_to_none('  ') == '  '

    def test_numeric_returns_same(self):
        """Test that numeric values are returned unchanged."""
        assert _blank_to_none(0) == 0
        assert _blank_to_none(123) == 123


class TestDataRequestVariableInit:
    """Tests for DataRequestVariable.__init__ method"""

    def test_init_with_uid(self):
        """Test initialization with UID."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,  # First call for cmorvar
            mock_variable,  # Second call for variable
            mock_structure,  # Third call for structure
            mock_structure,  # Fourth call for structure (in _set_dimensions)
            mock_spatial,  # Fifth call for spatial structure
            mock_temporal,  # Sixth call for temporal structure
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')

        assert var.uid == 'cmorvar_1'
        assert var.data_request == mock_dr
        assert var.data_request_object == mock_cmorvar
        assert var.priorities is None
        assert var.ensemble_sizes is None

    def test_init_with_mip_table_and_var_name(self):
        """Test initialization with mip_table and var_name."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar(uid='cmorvar_tas')
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_label = Mock(return_value=[mock_cmorvar])
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, mip_table='Amon', var_name='tas')

        assert var.uid == 'cmorvar_tas'
        assert var.data_request == mock_dr
        mock_dr.get_object_by_label.assert_called_once_with('CMORvar', 'tas')

    def test_init_with_neither_uid_nor_table_raises_error(self):
        """Test that RuntimeError is raised when neither UID nor table/name provided."""
        mock_dr = create_mock_data_request()

        with pytest.raises(RuntimeError, match='Either uid or mip_table and var_name'):
            DataRequestVariable(mock_dr)

    def test_init_with_both_uid_and_table_raises_error(self):
        """Test that RuntimeError is raised when both UID and table/name provided."""
        mock_dr = create_mock_data_request()

        with pytest.raises(RuntimeError, match='Either uid or mip_table and var_name'):
            DataRequestVariable(mock_dr, uid='cmorvar_1', mip_table='Amon', var_name='tas')

    def test_init_with_mip_table_only_raises_error(self):
        """Test that RuntimeError is raised with only mip_table provided."""
        mock_dr = create_mock_data_request()

        with pytest.raises(RuntimeError, match='Either uid or mip_table and var_name'):
            DataRequestVariable(mock_dr, mip_table='Amon')

    def test_init_with_var_name_only_raises_error(self):
        """Test that RuntimeError is raised with only var_name provided."""
        mock_dr = create_mock_data_request()

        with pytest.raises(RuntimeError, match='Either uid or mip_table and var_name'):
            DataRequestVariable(mock_dr, var_name='tas')


class TestDataRequestVariableSetUidForVariable:
    """Tests for DataRequestVariable._set_uid_for_variable method"""

    def test_set_uid_single_match(self):
        """Test setting UID when exactly one matching CMORvar is found."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar(uid='cmorvar_tas', mip_table='Amon')
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_label = Mock(return_value=[mock_cmorvar])
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, mip_table='Amon', var_name='tas')

        assert var.uid == 'cmorvar_tas'

    def test_set_uid_multiple_matches_different_tables(self):
        """Test setting UID when multiple CMORvars exist but only one matches table."""
        mock_dr = create_mock_data_request()
        mock_cmorvar1 = create_mock_cmorvar(uid='cmorvar_tas_amon', mip_table='Amon')
        mock_cmorvar2 = create_mock_cmorvar(uid='cmorvar_tas_day', mip_table='day')
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_label = Mock(return_value=[mock_cmorvar1, mock_cmorvar2])
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar1,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, mip_table='Amon', var_name='tas')

        assert var.uid == 'cmorvar_tas_amon'

    def test_set_uid_no_matches_raises_error(self):
        """Test that RuntimeError is raised when no matching CMORvar is found."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar(uid='cmorvar_tas', mip_table='Amon')

        mock_dr.get_object_by_label = Mock(return_value=[mock_cmorvar])

        with pytest.raises(RuntimeError, match='Did not find one UID'):
            DataRequestVariable(mock_dr, mip_table='day', var_name='tas')

    def test_set_uid_multiple_same_table_raises_error(self):
        """Test that RuntimeError is raised when multiple CMORvars match same table."""
        mock_dr = create_mock_data_request()
        mock_cmorvar1 = create_mock_cmorvar(uid='cmorvar_tas_1', mip_table='Amon')
        mock_cmorvar2 = create_mock_cmorvar(uid='cmorvar_tas_2', mip_table='Amon')

        mock_dr.get_object_by_label = Mock(return_value=[mock_cmorvar1, mock_cmorvar2])

        with pytest.raises(RuntimeError, match='Did not find one UID'):
            DataRequestVariable(mock_dr, mip_table='Amon', var_name='tas')


class TestDataRequestVariableSetAttributesFromCmorvar:
    """Tests for DataRequestVariable._set_attributes_from_cmorvar method"""

    def test_attributes_set_from_cmorvar(self):
        """Test that attributes are correctly set from CMORvar object."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar(
            description='Temperature',
            label='tas',
            defaultPriority='1',
            frequency='mon',
            title='Near-Surface Air Temperature',
            mip_table='Amon',
            modeling_realm='atmos',
            positive='',
            type='real',
        )
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')

        # Check attributes from CMORVAR_ATTR_MAPPINGS
        assert var.comment == 'Temperature'
        assert var.variable_name == 'tas'
        assert var.default_priority == '1'
        assert var.frequency == 'mon'
        assert var.long_name == 'Near-Surface Air Temperature'
        assert var.mip_table == 'Amon'
        assert var.modeling_realm == 'atmos'
        assert var.positive is None  # Empty string converted to None
        assert var.type == 'real'

    def test_blank_values_converted_to_none(self):
        """Test that blank string values are converted to None."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar(
            description='',
            positive='',
        )
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')

        assert var.comment is None
        assert var.positive is None


class TestDataRequestVariableSetAttributesFromVariable:
    """Tests for DataRequestVariable._set_attributes_from_variable method"""

    def test_attributes_set_from_variable(self):
        """Test that attributes are correctly set from Variable object."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable(
            label='tas',
            description='Air temperature at 2m',
            sn='air_temperature',
            units='K',
        )
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')

        # Check attributes from VARIABLE_ATTR_MAPPINGS
        assert var.output_variable_name == 'tas'
        assert var.description == 'Air temperature at 2m'
        assert var.standard_name == 'air_temperature'
        assert var.units == 'K'


class TestDataRequestVariableSetAttributesFromStructure:
    """Tests for DataRequestVariable._set_attributes_from_structure method"""

    def test_attributes_set_from_structure(self):
        """Test that attributes are correctly set from Structure object."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure(
            cell_measures='area: areacella',
            cell_methods='time: mean',
        )
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')

        # Check attributes from STRUCTURE_ATTR_MAPPINGS
        assert var.cell_measures == 'area: areacella'
        assert var.cell_methods == 'time: mean'


class TestDataRequestVariableSetDimensions:
    """Tests for DataRequestVariable._set_dimensions method"""

    def test_dimensions_with_spatial_and_temporal(self):
        """Test dimensions set from spatial and temporal structures."""
        mock_dr = create_mock_data_request(version='01.00.10')
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure(dimensions='latitude|longitude')
        mock_temporal = create_mock_temporal_structure(dimensions='time')

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')

        assert var.dimensions == ['latitude', 'longitude', 'time']

    def test_dimensions_with_no_spatial_dimensions(self):
        """Test dimensions when spatial structure has no dimensions (e.g., global mean)."""
        mock_dr = create_mock_data_request(version='01.00.10')
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure(dimensions='')
        mock_temporal = create_mock_temporal_structure(dimensions='time')

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')

        assert var.dimensions == ['time']

    def test_dimensions_with_odims_old_version(self):
        """Test dimensions with odims for old data request version (<0.09)."""
        mock_dr = create_mock_data_request(version='01.00.08')
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure(odims='plev19|latitude|longitude')
        mock_spatial = create_mock_spatial_structure(dimensions='')
        mock_temporal = create_mock_temporal_structure(dimensions='time')

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')

        assert 'plev19' in var.dimensions
        assert 'latitude' in var.dimensions
        assert 'longitude' in var.dimensions

    def test_dimensions_with_cids_new_version(self):
        """Test dimensions with cids for new data request version (>=0.09)."""
        mock_dr = create_mock_data_request(version='01.00.10')
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure(cids=('dim:plev19',))
        mock_spatial = create_mock_spatial_structure(dimensions='latitude|longitude')
        mock_temporal = create_mock_temporal_structure(dimensions='time')

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')

        assert 'plev19' in var.dimensions
        assert 'latitude' in var.dimensions
        assert 'longitude' in var.dimensions

    def test_dimensions_with_dids_new_version(self):
        """Test dimensions with dids for new data request version (>=0.09)."""
        mock_dr = create_mock_data_request(version='01.00.10')
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure(dids=('dim:depth',))
        mock_spatial = create_mock_spatial_structure(dimensions='latitude|longitude')
        mock_temporal = create_mock_temporal_structure(dimensions='time')

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')

        assert 'depth' in var.dimensions
        assert 'latitude' in var.dimensions
        assert 'longitude' in var.dimensions

    def test_dimensions_with_no_temporal_dimensions(self):
        """Test dimensions when temporal structure has no dimensions."""
        mock_dr = create_mock_data_request(version='01.00.10')
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure(dimensions='latitude|longitude')
        mock_temporal = create_mock_temporal_structure(dimensions='')

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')

        assert var.dimensions == ['latitude', 'longitude']


class TestDataRequestVariableGetPriorities:
    """Tests for DataRequestVariable.get_priorities method"""

    def test_get_priorities_sets_attribute(self):
        """Test that get_priorities sets the priorities attribute."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')
        assert var.priorities is None

        network = {}
        expected_priorities = {'CMIP': 1}

        with patch('cdds.data_request_interface.variables.get_priorities_for_variable',
                   return_value=expected_priorities) as mock_get_priorities:
            var.get_priorities('experiment_1', network)

            mock_get_priorities.assert_called_once_with('cmorvar_1', 'experiment_1', network)
            assert var.priorities == expected_priorities

    def test_get_priorities_multiple_mips(self):
        """Test get_priorities with multiple MIPs."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')
        network = {}
        expected_priorities = {'CMIP': 1, 'ScenarioMIP': 2}

        with patch('cdds.data_request_interface.variables.get_priorities_for_variable',
                   return_value=expected_priorities):
            var.get_priorities('experiment_1', network)

            assert var.priorities == expected_priorities


class TestDataRequestVariableGetEnsembleSizes:
    """Tests for DataRequestVariable.get_ensemble_sizes method"""

    def test_get_ensemble_sizes_sets_attribute(self):
        """Test that get_ensemble_sizes sets the ensemble_sizes attribute."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')
        assert var.ensemble_sizes is None

        network = {}
        expected_sizes = {'CMIP': 3}

        with patch('cdds.data_request_interface.variables.get_ensemble_sizes_for_variable',
                   return_value=expected_sizes) as mock_get_ensemble:
            var.get_ensemble_sizes('experiment_1', network)

            mock_get_ensemble.assert_called_once_with('cmorvar_1', 'experiment_1', network)
            assert var.ensemble_sizes == expected_sizes

    def test_get_ensemble_sizes_multiple_mips(self):
        """Test get_ensemble_sizes with multiple MIPs."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])

        var = DataRequestVariable(mock_dr, uid='cmorvar_1')
        network = {}
        expected_sizes = {'CMIP': 3, 'ScenarioMIP': 5}

        with patch('cdds.data_request_interface.variables.get_ensemble_sizes_for_variable',
                   return_value=expected_sizes):
            var.get_ensemble_sizes('experiment_1', network)

            assert var.ensemble_sizes == expected_sizes


class TestRetrieveDataRequestVariables:
    """Tests for retrieve_data_request_variables function"""

    def test_retrieve_basic(self):
        """Test basic retrieval of data request variables."""
        mock_dr = create_mock_data_request()
        mock_experiment = Mock()
        mock_experiment.uid = 'experiment_1'
        mock_experiment.description = 'Test experiment'
        mock_experiment.endy = 2100
        mock_experiment.ensz = 3
        mock_experiment.mip = 'CMIP'
        mock_experiment.nstart = 1
        mock_experiment.starty = 2000
        mock_experiment.tier = 1
        mock_experiment.title = 'Test Experiment'
        mock_experiment.yps = 100

        mock_dr.get_experiment_uid = Mock(return_value='experiment_1')
        mock_dr.get_object_by_uid = Mock(return_value=mock_experiment)

        network = {}
        failures = []

        with patch('cdds.data_request_interface.variables.build_data_request_network',
                   return_value=(network, failures)):
            with patch('cdds.data_request_interface.variables.get_cmorvar_for_experiment',
                       return_value={'cmorvar_1'}):
                with patch('cdds.data_request_interface.variables.DataRequestVariable') as mock_var_class:
                    mock_var = Mock()
                    mock_var.get_priorities = Mock()
                    mock_var.get_ensemble_sizes = Mock()
                    mock_var_class.return_value = mock_var

                    variables, metadata = retrieve_data_request_variables('piControl', mock_dr)

                    assert len(variables) == 1
                    assert variables[0] == mock_var
                    assert metadata['experiment_id'] == 'piControl'
                    assert metadata['data_request_version'] == '01.00.10'
                    assert metadata['experiment_uid'] == 'experiment_1'
                    assert metadata['experiment description'] == 'Test experiment'

    def test_retrieve_logs_failures(self):
        """Test that network build failures are logged."""
        mock_dr = create_mock_data_request()
        mock_experiment = Mock()
        mock_experiment.uid = 'experiment_1'

        mock_dr.get_experiment_uid = Mock(return_value='experiment_1')
        mock_dr.get_object_by_uid = Mock(return_value=mock_experiment)

        network = {}
        failures = ['failure1', 'failure2']

        with patch('cdds.data_request_interface.variables.build_data_request_network',
                   return_value=(network, failures)):
            with patch('cdds.data_request_interface.variables.get_cmorvar_for_experiment',
                       return_value=set()):
                variables, metadata = retrieve_data_request_variables('piControl', mock_dr)

                # Should log the failures but still return results
                assert variables == []
                assert metadata['experiment_id'] == 'piControl'

    def test_retrieve_handles_experiment_not_found(self):
        """Test that RuntimeError from get_experiment_uid is raised."""
        mock_dr = create_mock_data_request()
        mock_dr.get_experiment_uid = Mock(side_effect=RuntimeError('Experiment not found'))

        network = {}
        failures = []

        with patch('cdds.data_request_interface.variables.build_data_request_network',
                   return_value=(network, failures)):
            with pytest.raises(RuntimeError, match='Experiment not found'):
                retrieve_data_request_variables('invalid_experiment', mock_dr)

    def test_retrieve_multiple_variables(self):
        """Test retrieval of multiple variables."""
        mock_dr = create_mock_data_request()
        mock_experiment = Mock()
        mock_experiment.uid = 'experiment_1'

        mock_dr.get_experiment_uid = Mock(return_value='experiment_1')
        mock_dr.get_object_by_uid = Mock(return_value=mock_experiment)

        network = {}
        failures = []

        with patch('cdds.data_request_interface.variables.build_data_request_network',
                   return_value=(network, failures)):
            with patch('cdds.data_request_interface.variables.get_cmorvar_for_experiment',
                       return_value={'cmorvar_1', 'cmorvar_2', 'cmorvar_3'}):
                with patch('cdds.data_request_interface.variables.DataRequestVariable') as mock_var_class:
                    mock_var = Mock()
                    mock_var_class.return_value = mock_var

                    variables, metadata = retrieve_data_request_variables('piControl', mock_dr)

                    assert len(variables) == 3
                    # Verify DataRequestVariable was called 3 times
                    assert mock_var_class.call_count == 3


class TestDescribeDifferences:
    """Tests for describe_differences function"""

    def test_no_differences(self):
        """Test comparing two identical variables."""
        mock_dr = create_mock_data_request()
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        # Create first variable
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var1 = DataRequestVariable(mock_dr, uid='cmorvar_1')

        # Create second variable with same attributes
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var2 = DataRequestVariable(mock_dr, uid='cmorvar_1')

        differences = describe_differences(var1, var2)

        assert differences == {}

    def test_differences_in_attributes(self):
        """Test comparing variables with different attributes."""
        mock_dr = create_mock_data_request()
        mock_cmorvar1 = create_mock_cmorvar(frequency='mon')
        mock_cmorvar2 = create_mock_cmorvar(frequency='day')
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        # Create first variable
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar1,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var1 = DataRequestVariable(mock_dr, uid='cmorvar_1')

        # Create second variable with different frequency
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar2,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var2 = DataRequestVariable(mock_dr, uid='cmorvar_2')

        differences = describe_differences(var1, var2, check_variable_comparability=False)

        assert 'frequency' in differences
        assert differences['frequency'] == '"mon" -> "day"'

    def test_raises_error_different_mip_table(self):
        """Test that RuntimeError is raised for different MIP tables."""
        mock_dr = create_mock_data_request()
        mock_cmorvar1 = create_mock_cmorvar(mip_table='Amon')
        mock_cmorvar2 = create_mock_cmorvar(mip_table='day')
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        # Create first variable
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar1,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var1 = DataRequestVariable(mock_dr, uid='cmorvar_1')

        # Create second variable with different MIP table
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar2,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var2 = DataRequestVariable(mock_dr, uid='cmorvar_2')

        with pytest.raises(RuntimeError, match='Should not compare two completely different'):
            describe_differences(var1, var2)

    def test_raises_error_different_variable_name(self):
        """Test that RuntimeError is raised for different variable names."""
        mock_dr = create_mock_data_request()
        mock_cmorvar1 = create_mock_cmorvar(label='tas')
        mock_cmorvar2 = create_mock_cmorvar(label='pr')
        mock_variable1 = create_mock_variable()
        mock_variable2 = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        # Create first variable
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar1,
            mock_variable1,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var1 = DataRequestVariable(mock_dr, uid='cmorvar_1')

        # Create second variable with different name
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar2,
            mock_variable2,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var2 = DataRequestVariable(mock_dr, uid='cmorvar_2')

        with pytest.raises(RuntimeError, match='Should not compare two completely different'):
            describe_differences(var1, var2)

    def test_compare_different_variables_with_flag_disabled(self):
        """Test comparing different variables with check_variable_comparability=False."""
        mock_dr = create_mock_data_request()
        mock_cmorvar1 = create_mock_cmorvar(label='tas', mip_table='Amon')
        mock_cmorvar2 = create_mock_cmorvar(label='pr', mip_table='day')
        mock_variable1 = create_mock_variable()
        mock_variable2 = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        # Create first variable
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar1,
            mock_variable1,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var1 = DataRequestVariable(mock_dr, uid='cmorvar_1')

        # Create second variable
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar2,
            mock_variable2,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var2 = DataRequestVariable(mock_dr, uid='cmorvar_2')

        # Should not raise error with flag disabled
        differences = describe_differences(var1, var2, check_variable_comparability=False)

        assert isinstance(differences, dict)
        assert 'variable_name' in differences
        assert 'mip_table' in differences

    def test_data_request_attributes_not_compared(self):
        """Test that data_request attributes are excluded from comparison."""
        mock_dr1 = create_mock_data_request(version='01.00.10')
        mock_dr2 = create_mock_data_request(version='01.00.20')
        mock_cmorvar = create_mock_cmorvar()
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        # Create first variable with dr1
        mock_dr1.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var1 = DataRequestVariable(mock_dr1, uid='cmorvar_1')

        # Create second variable with dr2 (different data request)
        mock_dr2.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var2 = DataRequestVariable(mock_dr2, uid='cmorvar_1')

        differences = describe_differences(var1, var2)

        # Should not include data_request or data_request_object in differences
        assert 'data_request' not in differences
        assert 'data_request_object' not in differences

    def test_differences_with_none_values(self):
        """Test comparing variables where some attributes are None."""
        mock_dr = create_mock_data_request()
        mock_cmorvar1 = create_mock_cmorvar(positive='')
        mock_cmorvar2 = create_mock_cmorvar(positive='up')
        mock_variable = create_mock_variable()
        mock_structure = create_mock_structure()
        mock_spatial = create_mock_spatial_structure()
        mock_temporal = create_mock_temporal_structure()

        # Create first variable (positive will be None)
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar1,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var1 = DataRequestVariable(mock_dr, uid='cmorvar_1')

        # Create second variable (positive will be 'up')
        mock_dr.get_object_by_uid = Mock(side_effect=[
            mock_cmorvar2,
            mock_variable,
            mock_structure,
            mock_structure,
            mock_spatial,
            mock_temporal,
        ])
        var2 = DataRequestVariable(mock_dr, uid='cmorvar_2')

        differences = describe_differences(var1, var2, check_variable_comparability=False)

        assert 'positive' in differences
        assert differences['positive'] == '"None" -> "up"'
