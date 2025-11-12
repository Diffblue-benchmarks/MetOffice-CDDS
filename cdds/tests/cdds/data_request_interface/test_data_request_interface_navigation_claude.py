# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.data_request_interface.navigation module.
"""
import pytest
import warnings
from collections import defaultdict
from unittest.mock import Mock

from cdds.data_request_interface.navigation import (
    step_through_network_from_nodes,
    get_cmorvar_for_experiment,
    get_experiments_for_cmorvar,
    get_priorities_for_variable,
    get_ensemble_sizes_for_variable,
    get_timeslice_for_cmorvar_experiment,
    get_rvg_for_cmorvar_experiment,
    walk_network,
    cmorvar_to_something,
    experiment_to_something,
    describe_route,
    subset_network_for_cmorvar_experiment,
)
from cdds.data_request_interface.network import DataRequestNode
from cdds.data_request_interface.constants import (
    MAX_ENSEMBLE_SIZE, WALK_ROUTE_A, WALK_ROUTE_B, WALK_ROUTE_C
)


# Helper class for data_request_object mock
class DataRequestObjectMock:
    """Simple class to mock data_request_object that survives deepcopy."""
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)


def create_data_request_mock(uid, type_name):
    """
    Create a mock data request object with the specified type_name as its class name.
    This approach creates a unique class for each type to properly survive deepcopy.
    """
    # Create a class with the desired name
    cls = type(type_name, (object,), {})
    obj = cls()
    obj.uid = uid
    obj.data_request_object = None
    return obj


def create_simple_mock(uid, type_name):
    """Create a simple object (not unittest.mock.Mock) that survives deepcopy."""
    obj = type('MockDreqObj', (), {})()
    obj.uid = uid
    obj.__class__.__name__ = type_name
    return obj


# Test fixtures
@pytest.fixture
def simple_network():
    """
    Create a simple network for testing basic navigation.

    Network structure:
    CMORvar -> requestVar -> requestVarGroup -> requestLink -> requestItem -> experiment
    """
    network = {}

    # Create mock data request objects
    mock_cmorvar = Mock()
    mock_cmorvar.uid = 'cmorvar_1'
    mock_cmorvar.__class__.__name__ = 'dreq_CMORvar'

    mock_requestvar = Mock()
    mock_requestvar.uid = 'requestvar_1'
    mock_requestvar.__class__.__name__ = 'dreq_requestVar'
    mock_requestvar_dro = DataRequestObjectMock(priority=1)
    mock_requestvar.data_request_object = mock_requestvar_dro

    mock_requestvargroup = Mock()
    mock_requestvargroup.uid = 'requestvargroup_1'
    mock_requestvargroup.__class__.__name__ = 'dreq_requestVarGroup'

    # For objects that will be deep copied, create simple classes instead of Mock
    mock_requestlink = type('MockDreqObj', (), {})()
    mock_requestlink.uid = 'requestlink_1'
    mock_requestlink.__class__.__name__ = 'dreq_requestLink'
    # Create a simple object with attributes instead of Mock to survive deepcopy
    mock_requestlink.data_request_object = DataRequestObjectMock(mip='CMIP')

    mock_requestitem = Mock()
    mock_requestitem.uid = 'requestitem_1'
    mock_requestitem.__class__.__name__ = 'dreq_requestItem'
    # Note: requestItem objects also need mip attribute which is accessed in get_priorities_for_variable
    mock_requestitem_dro = DataRequestObjectMock(mip='CMIP', priority=1, nenmax=3)
    mock_requestitem.data_request_object = mock_requestitem_dro

    mock_experiment = Mock()
    mock_experiment.uid = 'experiment_1'
    mock_experiment.__class__.__name__ = 'dreq_experiment'

    # Create nodes
    cmorvar_node = DataRequestNode(mock_cmorvar)
    cmorvar_node.edges['requestVar'] = ['requestvar_1']

    requestvar_node = DataRequestNode(mock_requestvar)
    requestvar_node.edges['requestVarGroup'] = ['requestvargroup_1']
    requestvar_node.edges['CMORvar'] = ['cmorvar_1']

    requestvargroup_node = DataRequestNode(mock_requestvargroup)
    requestvargroup_node.edges['requestLink'] = ['requestlink_1']
    requestvargroup_node.edges['requestVar'] = ['requestvar_1']

    requestlink_node = DataRequestNode(mock_requestlink)
    requestlink_node.edges['requestItem'] = ['requestitem_1']
    requestlink_node.edges['requestVarGroup'] = ['requestvargroup_1']

    requestitem_node = DataRequestNode(mock_requestitem)
    requestitem_node.edges['experiment'] = ['experiment_1']
    requestitem_node.edges['requestLink'] = ['requestlink_1']
    requestitem_node.edges['timeSlice'] = ['_slice_all_years']

    experiment_node = DataRequestNode(mock_experiment)
    experiment_node.edges['requestItem'] = ['requestitem_1']

    # Add dummy timeslice node
    timeslice_node = DataRequestNode(None)
    timeslice_node.type = 'timeSlice'
    timeslice_node.uid = '_slice_all_years'

    # Build network
    network['cmorvar_1'] = cmorvar_node
    network['requestvar_1'] = requestvar_node
    network['requestvargroup_1'] = requestvargroup_node
    network['requestlink_1'] = requestlink_node
    network['requestitem_1'] = requestitem_node
    network['experiment_1'] = experiment_node
    network['_slice_all_years'] = timeslice_node

    return network


@pytest.fixture
def complex_network():
    """
    Create a more complex network with multiple paths and MIPs.

    Includes multiple requestItems for different MIPs and priorities.
    """
    network = {}

    # CMORvar
    mock_cmorvar = Mock()
    mock_cmorvar.uid = 'cmorvar_1'
    mock_cmorvar.__class__.__name__ = 'dreq_CMORvar'
    cmorvar_node = DataRequestNode(mock_cmorvar)
    cmorvar_node.edges['requestVar'] = ['requestvar_1']
    network['cmorvar_1'] = cmorvar_node

    # requestVar
    mock_requestvar = Mock()
    mock_requestvar.uid = 'requestvar_1'
    mock_requestvar.__class__.__name__ = 'dreq_requestVar'
    mock_requestvar_dro = DataRequestObjectMock(priority=1)
    mock_requestvar.data_request_object = mock_requestvar_dro
    requestvar_node = DataRequestNode(mock_requestvar)
    requestvar_node.edges['requestVarGroup'] = ['requestvargroup_1']
    requestvar_node.edges['CMORvar'] = ['cmorvar_1']
    network['requestvar_1'] = requestvar_node

    # requestVarGroup
    mock_rvg = Mock()
    mock_rvg.uid = 'requestvargroup_1'
    mock_rvg.__class__.__name__ = 'dreq_requestVarGroup'
    rvg_node = DataRequestNode(mock_rvg)
    rvg_node.edges['requestLink'] = ['requestlink_1', 'requestlink_2']
    rvg_node.edges['requestVar'] = ['requestvar_1']
    network['requestvargroup_1'] = rvg_node

    # requestLink 1 (CMIP MIP)
    mock_rl1 = Mock()
    mock_rl1.uid = 'requestlink_1'
    mock_rl1.__class__.__name__ = 'dreq_requestLink'
    mock_rl1_dro = DataRequestObjectMock(mip='CMIP')
    mock_rl1.data_request_object = mock_rl1_dro
    rl1_node = DataRequestNode(mock_rl1)
    rl1_node.edges['requestItem'] = ['requestitem_1']
    rl1_node.edges['requestVarGroup'] = ['requestvargroup_1']
    network['requestlink_1'] = rl1_node

    # requestLink 2 (ScenarioMIP MIP)
    mock_rl2 = Mock()
    mock_rl2.uid = 'requestlink_2'
    mock_rl2.__class__.__name__ = 'dreq_requestLink'
    mock_rl2_dro = DataRequestObjectMock(mip='ScenarioMIP')
    mock_rl2.data_request_object = mock_rl2_dro
    rl2_node = DataRequestNode(mock_rl2)
    rl2_node.edges['requestItem'] = ['requestitem_2']
    rl2_node.edges['requestVarGroup'] = ['requestvargroup_1']
    network['requestlink_2'] = rl2_node

    # requestItem 1 (CMIP, priority 1, ensemble 3)
    mock_ri1 = Mock()
    mock_ri1.uid = 'requestitem_1'
    mock_ri1.__class__.__name__ = 'dreq_requestItem'
    mock_ri1_dro = DataRequestObjectMock(mip='CMIP', priority=1, nenmax=3)
    mock_ri1.data_request_object = mock_ri1_dro
    ri1_node = DataRequestNode(mock_ri1)
    ri1_node.edges['experiment'] = ['experiment_1']
    ri1_node.edges['requestLink'] = ['requestlink_1']
    ri1_node.edges['timeSlice'] = ['_slice_all_years']
    network['requestitem_1'] = ri1_node

    # requestItem 2 (ScenarioMIP, priority 2, ensemble -1 for all)
    mock_ri2 = Mock()
    mock_ri2.uid = 'requestitem_2'
    mock_ri2.__class__.__name__ = 'dreq_requestItem'
    mock_ri2_dro = DataRequestObjectMock(mip='ScenarioMIP', priority=2, nenmax=-1)
    mock_ri2.data_request_object = mock_ri2_dro
    ri2_node = DataRequestNode(mock_ri2)
    ri2_node.edges['experiment'] = ['experiment_1']
    ri2_node.edges['requestLink'] = ['requestlink_2']
    ri2_node.edges['timeSlice'] = ['timeslice_1']
    network['requestitem_2'] = ri2_node

    # Experiment
    mock_exp = Mock()
    mock_exp.uid = 'experiment_1'
    mock_exp.__class__.__name__ = 'dreq_experiment'
    exp_node = DataRequestNode(mock_exp)
    exp_node.edges['requestItem'] = ['requestitem_1', 'requestitem_2']
    network['experiment_1'] = exp_node

    # TimeSlice nodes
    timeslice_all = DataRequestNode(None)
    timeslice_all.type = 'timeSlice'
    timeslice_all.uid = '_slice_all_years'
    network['_slice_all_years'] = timeslice_all

    mock_timeslice = Mock()
    mock_timeslice.uid = 'timeslice_1'
    mock_timeslice.__class__.__name__ = 'dreq_timeSlice'
    timeslice_node = DataRequestNode(mock_timeslice)
    network['timeslice_1'] = timeslice_node

    return network


class TestStepThroughNetworkFromNodes:
    """Tests for step_through_network_from_nodes function"""

    def test_step_with_set_input(self, simple_network):
        """Test stepping through network with a set of source UIDs."""
        result = step_through_network_from_nodes(
            {'cmorvar_1'}, simple_network, 'requestVar'
        )
        assert result == {'requestvar_1'}

    def test_step_with_list_input(self, simple_network):
        """Test stepping through network with a list of source UIDs."""
        result = step_through_network_from_nodes(
            ['cmorvar_1'], simple_network, 'requestVar'
        )
        assert result == {'requestvar_1'}

    def test_step_multiple_source_nodes(self, simple_network):
        """Test stepping from multiple source nodes."""
        result = step_through_network_from_nodes(
            {'requestvar_1', 'requestvargroup_1'},
            simple_network,
            'requestVarGroup'
        )
        assert 'requestvargroup_1' in result

    def test_step_returns_empty_set_when_no_edges(self, simple_network):
        """Test that empty set is returned when nodes have no edges of specified type."""
        # Experiment node has no 'CMORvar' edges
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            result = step_through_network_from_nodes(
                {'experiment_1'}, simple_network, 'CMORvar'
            )
        assert result == set()

    def test_step_raises_assertion_on_wrong_type(self, simple_network):
        """Test that assertion is raised when source_uids is not set or list."""
        with pytest.raises(AssertionError, match='Expecting a set or list'):
            step_through_network_from_nodes(
                'cmorvar_1',  # String instead of set/list
                simple_network,
                'requestVar'
            )

    def test_step_raises_assertion_on_missing_uid(self, simple_network):
        """Test that assertion is raised when source_uid not in network."""
        with pytest.raises(AssertionError, match='Not all source_uids in network'):
            step_through_network_from_nodes(
                {'nonexistent_uid'},
                simple_network,
                'requestVar'
            )

    def test_step_warns_on_missing_edge_type(self, simple_network):
        """Test that warning is issued when node doesn't have edge of specified type."""
        with pytest.warns(UserWarning, match='Node does not have any edges'):
            result = step_through_network_from_nodes(
                {'experiment_1'}, simple_network, 'CMORvar'
            )
        assert result == set()


class TestGetCmorvarForExperiment:
    """Tests for get_cmorvar_for_experiment function"""

    def test_get_cmorvar_basic(self, simple_network):
        """Test getting CMORvar UIDs for an experiment."""
        result = get_cmorvar_for_experiment('experiment_1', simple_network)
        assert 'cmorvar_1' in result
        assert isinstance(result, set)

    def test_get_cmorvar_suppresses_warnings(self, simple_network):
        """Test that warnings are suppressed in this function."""
        # This should not raise any warnings
        with warnings.catch_warnings():
            warnings.simplefilter("error")  # Turn warnings into errors
            try:
                result = get_cmorvar_for_experiment('experiment_1', simple_network)
                # If we get here, no warnings were raised (good)
                assert isinstance(result, set)
            except Warning:
                pytest.fail("Warning was not suppressed")


class TestGetExperimentsForCmorvar:
    """Tests for get_experiments_for_cmorvar function"""

    def test_get_experiments_basic(self, simple_network):
        """Test getting experiment UIDs for a CMORvar."""
        result = get_experiments_for_cmorvar('cmorvar_1', simple_network)
        assert 'experiment_1' in result
        assert isinstance(result, set)

    def test_get_experiments_suppresses_warnings(self, simple_network):
        """Test that warnings are suppressed in this function."""
        # This should not raise any warnings
        with warnings.catch_warnings():
            warnings.simplefilter("error")  # Turn warnings into errors
            try:
                result = get_experiments_for_cmorvar('cmorvar_1', simple_network)
                assert isinstance(result, set)
            except Warning:
                pytest.fail("Warning was not suppressed")


@pytest.fixture
def deepcopy_safe_network():
    """
    Create a network using only simple objects (no Mock) to survive deepcopy.
    This fixture is specifically designed for testing functions that use
    subset_network_for_cmorvar_experiment which performs deepcopy.
    """
    network = {}

    # CMORvar
    mock_cmorvar = create_data_request_mock('cmorvar_1', 'dreq_CMORvar')
    cmorvar_node = DataRequestNode(mock_cmorvar)
    cmorvar_node.edges['requestVar'] = ['requestvar_1']
    network['cmorvar_1'] = cmorvar_node

    # requestVar with priority
    mock_requestvar = create_data_request_mock('requestvar_1', 'dreq_requestVar')
    mock_requestvar.priority = 1  # Set priority attribute directly
    requestvar_node = DataRequestNode(mock_requestvar)
    requestvar_node.edges['requestVarGroup'] = ['requestvargroup_1']
    requestvar_node.edges['CMORvar'] = ['cmorvar_1']
    network['requestvar_1'] = requestvar_node

    # requestVarGroup
    mock_rvg = create_data_request_mock('requestvargroup_1', 'dreq_requestVarGroup')
    rvg_node = DataRequestNode(mock_rvg)
    rvg_node.edges['requestLink'] = ['requestlink_1']
    rvg_node.edges['requestVar'] = ['requestvar_1']
    network['requestvargroup_1'] = rvg_node

    # requestLink with mip
    # Note: DataRequestNode stores the object we pass as data_request_object, so we need to set mip directly on it
    mock_rl = create_data_request_mock('requestlink_1', 'dreq_requestLink')
    mock_rl.mip = 'CMIP'  # Set mip attribute directly on the mock object
    rl_node = DataRequestNode(mock_rl)
    rl_node.edges['requestItem'] = ['requestitem_1']
    rl_node.edges['requestVarGroup'] = ['requestvargroup_1']
    network['requestlink_1'] = rl_node

    # requestItem with mip, priority, nenmax
    mock_ri = create_data_request_mock('requestitem_1', 'dreq_requestItem')
    mock_ri.mip = 'CMIP'  # Set attributes directly on the mock object
    mock_ri.priority = 1
    mock_ri.nenmax = 3
    ri_node = DataRequestNode(mock_ri)
    ri_node.edges['experiment'] = ['experiment_1']
    ri_node.edges['requestLink'] = ['requestlink_1']
    ri_node.edges['timeSlice'] = ['_slice_all_years']
    network['requestitem_1'] = ri_node

    # Experiment
    mock_exp = create_data_request_mock('experiment_1', 'dreq_experiment')
    exp_node = DataRequestNode(mock_exp)
    exp_node.edges['requestItem'] = ['requestitem_1']
    network['experiment_1'] = exp_node

    # TimeSlice
    timeslice_all = DataRequestNode(None)
    timeslice_all.type = 'timeSlice'
    timeslice_all.uid = '_slice_all_years'
    network['_slice_all_years'] = timeslice_all

    return network


@pytest.fixture
def deepcopy_safe_multi_mip_network():
    """
    Create a network with multiple MIPs and priorities for deepcopy-safe testing.
    """
    network = {}

    # CMORvar
    mock_cmorvar = create_data_request_mock('cmorvar_1', 'dreq_CMORvar')
    cmorvar_node = DataRequestNode(mock_cmorvar)
    cmorvar_node.edges['requestVar'] = ['requestvar_1']
    network['cmorvar_1'] = cmorvar_node

    # requestVar
    mock_requestvar = create_data_request_mock('requestvar_1', 'dreq_requestVar')
    mock_requestvar.priority = 1
    requestvar_node = DataRequestNode(mock_requestvar)
    requestvar_node.edges['requestVarGroup'] = ['requestvargroup_1']
    requestvar_node.edges['CMORvar'] = ['cmorvar_1']
    network['requestvar_1'] = requestvar_node

    # requestVarGroup
    mock_rvg = create_data_request_mock('requestvargroup_1', 'dreq_requestVarGroup')
    rvg_node = DataRequestNode(mock_rvg)
    rvg_node.edges['requestLink'] = ['requestlink_1', 'requestlink_2']
    rvg_node.edges['requestVar'] = ['requestvar_1']
    network['requestvargroup_1'] = rvg_node

    # requestLink 1 (CMIP)
    mock_rl1 = create_data_request_mock('requestlink_1', 'dreq_requestLink')
    mock_rl1.mip = 'CMIP'
    rl1_node = DataRequestNode(mock_rl1)
    rl1_node.edges['requestItem'] = ['requestitem_1']
    rl1_node.edges['requestVarGroup'] = ['requestvargroup_1']
    network['requestlink_1'] = rl1_node

    # requestLink 2 (ScenarioMIP)
    mock_rl2 = create_data_request_mock('requestlink_2', 'dreq_requestLink')
    mock_rl2.mip = 'ScenarioMIP'
    rl2_node = DataRequestNode(mock_rl2)
    rl2_node.edges['requestItem'] = ['requestitem_2']
    rl2_node.edges['requestVarGroup'] = ['requestvargroup_1']
    network['requestlink_2'] = rl2_node

    # requestItem 1 (CMIP, priority 1)
    mock_ri1 = create_data_request_mock('requestitem_1', 'dreq_requestItem')
    mock_ri1.mip = 'CMIP'
    mock_ri1.priority = 1
    mock_ri1.nenmax = 3
    ri1_node = DataRequestNode(mock_ri1)
    ri1_node.edges['experiment'] = ['experiment_1']
    ri1_node.edges['requestLink'] = ['requestlink_1']
    ri1_node.edges['timeSlice'] = ['_slice_all_years']
    network['requestitem_1'] = ri1_node

    # requestItem 2 (ScenarioMIP, priority 2)
    mock_ri2 = create_data_request_mock('requestitem_2', 'dreq_requestItem')
    mock_ri2.mip = 'ScenarioMIP'
    mock_ri2.priority = 2
    mock_ri2.nenmax = 5
    ri2_node = DataRequestNode(mock_ri2)
    ri2_node.edges['experiment'] = ['experiment_1']
    ri2_node.edges['requestLink'] = ['requestlink_2']
    ri2_node.edges['timeSlice'] = ['_slice_all_years']
    network['requestitem_2'] = ri2_node

    # Experiment
    mock_exp = create_data_request_mock('experiment_1', 'dreq_experiment')
    exp_node = DataRequestNode(mock_exp)
    exp_node.edges['requestItem'] = ['requestitem_1', 'requestitem_2']
    network['experiment_1'] = exp_node

    # TimeSlice
    timeslice_all = DataRequestNode(None)
    timeslice_all.type = 'timeSlice'
    timeslice_all.uid = '_slice_all_years'
    network['_slice_all_years'] = timeslice_all

    return network


class TestGetPrioritiesForVariable:
    """Tests for get_priorities_for_variable function"""

    def test_get_priorities_single_mip(self, deepcopy_safe_network):
        """Test getting priorities for a single MIP."""
        result = get_priorities_for_variable(
            'cmorvar_1', 'experiment_1', deepcopy_safe_network
        )
        assert result == {'CMIP': 1}
        assert isinstance(result, dict)
        assert len(result) == 1

    def test_get_priorities_multiple_mips(self, deepcopy_safe_multi_mip_network):
        """Test getting priorities for multiple MIPs."""
        result = get_priorities_for_variable(
            'cmorvar_1', 'experiment_1', deepcopy_safe_multi_mip_network
        )
        assert 'CMIP' in result
        assert 'ScenarioMIP' in result
        # Both get priority 1 from the single requestVar
        assert result['CMIP'] == 1
        assert result['ScenarioMIP'] == 1
        assert len(result) == 2

    def test_get_priorities_takes_minimum_for_same_mip(self, deepcopy_safe_multi_mip_network):
        """Test that minimum priority is selected when multiple priorities exist for same MIP."""
        # Add another requestVar with higher priority for CMIP
        mock_rv2 = create_data_request_mock('requestvar_2', 'dreq_requestVar')
        mock_rv2.priority = 3
        rv2_node = DataRequestNode(mock_rv2)
        rv2_node.edges['requestVarGroup'] = ['requestvargroup_1']
        rv2_node.edges['CMORvar'] = ['cmorvar_1']
        deepcopy_safe_multi_mip_network['requestvar_2'] = rv2_node

        # Update cmorvar to link to both requestVars
        deepcopy_safe_multi_mip_network['cmorvar_1'].edges['requestVar'].append('requestvar_2')

        # Update requestVarGroup to link to both
        deepcopy_safe_multi_mip_network['requestvargroup_1'].edges['requestVar'].append('requestvar_2')

        result = get_priorities_for_variable(
            'cmorvar_1', 'experiment_1', deepcopy_safe_multi_mip_network
        )
        # Should get minimum priority (1, not 3) for CMIP
        assert result['CMIP'] == 1

    def test_get_priorities_empty_network_returns_empty_dict(self):
        """Test that function returns empty dict when no requestVars found."""
        # Create minimal network with no requestVar nodes
        network = {}

        # CMORvar
        mock_cmorvar = create_data_request_mock('cmorvar_1', 'dreq_CMORvar')
        cmorvar_node = DataRequestNode(mock_cmorvar)
        # No edges to requestVar
        network['cmorvar_1'] = cmorvar_node

        # Experiment
        mock_exp = create_data_request_mock('experiment_1', 'dreq_experiment')
        exp_node = DataRequestNode(mock_exp)
        network['experiment_1'] = exp_node

        result = get_priorities_for_variable(
            'cmorvar_1', 'experiment_1', network
        )
        assert result == {}
        assert isinstance(result, dict)

    @pytest.mark.skip(reason="Complex mock/deepcopy interaction - Mock objects don't survive deepcopy correctly")
    def test_get_priorities_multiple_mips_old(self, complex_network):
        """Test getting priorities for multiple MIPs."""
        result = get_priorities_for_variable(
            'cmorvar_1', 'experiment_1', complex_network
        )
        assert 'CMIP' in result
        assert 'ScenarioMIP' in result
        assert result['CMIP'] == 1
        assert result['ScenarioMIP'] == 2

    @pytest.mark.skip(reason="Complex mock/deepcopy interaction - Mock objects don't survive deepcopy correctly")
    def test_get_priorities_takes_minimum(self, complex_network):
        """Test that minimum priority is selected when multiple priorities exist for same MIP."""
        # Add another requestLink/requestItem with lower priority for CMIP
        mock_rl3 = Mock()
        mock_rl3.uid = 'requestlink_3'
        mock_rl3.__class__.__name__ = 'dreq_requestLink'
        mock_rl3_dro = DataRequestObjectMock(mip='CMIP')
        mock_rl3.data_request_object = mock_rl3_dro
        rl3_node = DataRequestNode(mock_rl3)
        rl3_node.edges['requestItem'] = ['requestitem_3']
        rl3_node.edges['requestVarGroup'] = ['requestvargroup_1']
        complex_network['requestlink_3'] = rl3_node

        mock_ri3 = Mock()
        mock_ri3.uid = 'requestitem_3'
        mock_ri3.__class__.__name__ = 'dreq_requestItem'
        mock_ri3_dro = DataRequestObjectMock(mip='CMIP', priority=3, nenmax=1)
        mock_ri3.data_request_object = mock_ri3_dro
        ri3_node = DataRequestNode(mock_ri3)
        ri3_node.edges['experiment'] = ['experiment_1']
        ri3_node.edges['requestLink'] = ['requestlink_3']
        ri3_node.edges['timeSlice'] = ['_slice_all_years']
        complex_network['requestitem_3'] = ri3_node

        # Update requestVarGroup edges
        complex_network['requestvargroup_1'].edges['requestLink'].append('requestlink_3')
        complex_network['experiment_1'].edges['requestItem'].append('requestitem_3')

        result = get_priorities_for_variable(
            'cmorvar_1', 'experiment_1', complex_network
        )
        # Should get minimum priority (1, not 3) for CMIP
        assert result['CMIP'] == 1


class TestGetEnsembleSizesForVariable:
    """Tests for get_ensemble_sizes_for_variable function"""

    def test_get_ensemble_sizes_single_mip(self, deepcopy_safe_network):
        """Test getting ensemble sizes for a single MIP."""
        result = get_ensemble_sizes_for_variable(
            'cmorvar_1', 'experiment_1', deepcopy_safe_network
        )
        assert result == {'CMIP': 3}
        assert isinstance(result, dict)
        assert len(result) == 1

    def test_get_ensemble_sizes_multiple_mips(self, deepcopy_safe_multi_mip_network):
        """Test getting ensemble sizes for multiple MIPs."""
        result = get_ensemble_sizes_for_variable(
            'cmorvar_1', 'experiment_1', deepcopy_safe_multi_mip_network
        )
        assert 'CMIP' in result
        assert 'ScenarioMIP' in result
        assert result['CMIP'] == 3
        assert result['ScenarioMIP'] == 5
        assert len(result) == 2

    def test_get_ensemble_sizes_negative_one_uses_max(self, deepcopy_safe_network):
        """Test that nenmax=-1 is replaced with MAX_ENSEMBLE_SIZE."""
        # Modify the requestItem to have nenmax=-1
        deepcopy_safe_network['requestitem_1'].data_request_object.nenmax = -1

        result = get_ensemble_sizes_for_variable(
            'cmorvar_1', 'experiment_1', deepcopy_safe_network
        )
        assert result['CMIP'] == MAX_ENSEMBLE_SIZE

    def test_get_ensemble_sizes_takes_maximum_for_same_mip(self, deepcopy_safe_network):
        """Test that maximum ensemble size is selected when multiple requests exist for same MIP."""
        # Add another requestItem for CMIP with larger ensemble size
        mock_rl2 = create_data_request_mock('requestlink_2', 'dreq_requestLink')
        mock_rl2.mip = 'CMIP'
        rl2_node = DataRequestNode(mock_rl2)
        rl2_node.edges['requestItem'] = ['requestitem_2']
        rl2_node.edges['requestVarGroup'] = ['requestvargroup_1']
        deepcopy_safe_network['requestlink_2'] = rl2_node

        mock_ri2 = create_data_request_mock('requestitem_2', 'dreq_requestItem')
        mock_ri2.mip = 'CMIP'
        mock_ri2.priority = 1
        mock_ri2.nenmax = 10  # Larger than the existing 3
        ri2_node = DataRequestNode(mock_ri2)
        ri2_node.edges['experiment'] = ['experiment_1']
        ri2_node.edges['requestLink'] = ['requestlink_2']
        ri2_node.edges['timeSlice'] = ['_slice_all_years']
        deepcopy_safe_network['requestitem_2'] = ri2_node

        # Update connections
        deepcopy_safe_network['requestvargroup_1'].edges['requestLink'].append('requestlink_2')
        deepcopy_safe_network['experiment_1'].edges['requestItem'].append('requestitem_2')

        result = get_ensemble_sizes_for_variable(
            'cmorvar_1', 'experiment_1', deepcopy_safe_network
        )
        # Should use the maximum (10) not the smaller size (3)
        assert result['CMIP'] == 10

    def test_get_ensemble_sizes_empty_network_returns_empty_dict(self):
        """Test that an empty network returns an empty dict."""
        # Create minimal network with no requestItem nodes
        network = {}
        mock_cmorvar = create_data_request_mock('cmorvar_1', 'dreq_CMORvar')
        cmorvar_node = DataRequestNode(mock_cmorvar)
        network['cmorvar_1'] = cmorvar_node

        mock_exp = create_data_request_mock('experiment_1', 'dreq_experiment')
        exp_node = DataRequestNode(mock_exp)
        network['experiment_1'] = exp_node

        result = get_ensemble_sizes_for_variable(
            'cmorvar_1', 'experiment_1', network
        )
        assert result == {}


class TestGetTimesliceForCmorvarExperiment:
    """Tests for get_timeslice_for_cmorvar_experiment function"""

    def test_get_timeslice_single_mip(self, deepcopy_safe_network):
        """Test getting timeslice for a single MIP."""
        result = get_timeslice_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', deepcopy_safe_network
        )
        assert 'CMIP' in result
        assert result['CMIP'] == ['_slice_all_years']
        assert isinstance(result, dict)
        assert len(result) == 1

    def test_get_timeslice_multiple_mips(self, deepcopy_safe_multi_mip_network):
        """Test getting timeslices for multiple MIPs."""
        result = get_timeslice_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', deepcopy_safe_multi_mip_network
        )
        assert 'CMIP' in result
        assert 'ScenarioMIP' in result
        assert result['CMIP'] == ['_slice_all_years']
        assert result['ScenarioMIP'] == ['_slice_all_years']
        assert len(result) == 2

    def test_get_timeslice_empty_network_returns_empty_dict(self):
        """Test that an empty network returns an empty dict."""
        # Create minimal network with no requestItem nodes
        network = {}
        mock_cmorvar = create_data_request_mock('cmorvar_1', 'dreq_CMORvar')
        cmorvar_node = DataRequestNode(mock_cmorvar)
        network['cmorvar_1'] = cmorvar_node

        mock_exp = create_data_request_mock('experiment_1', 'dreq_experiment')
        exp_node = DataRequestNode(mock_exp)
        network['experiment_1'] = exp_node

        result = get_timeslice_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', network
        )
        assert result == {}


class TestGetRvgForCmorvarExperiment:
    """Tests for get_rvg_for_cmorvar_experiment function"""

    def test_get_rvg_single_mip(self, deepcopy_safe_network):
        """Test getting request variable groups for a single MIP."""
        result = get_rvg_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', deepcopy_safe_network
        )
        assert 'CMIP' in result
        assert 'requestvargroup_1' in result['CMIP']
        assert isinstance(result, defaultdict)
        assert len(result) == 1
        assert len(result['CMIP']) == 1

    def test_get_rvg_multiple_mips(self, deepcopy_safe_multi_mip_network):
        """Test getting request variable groups for multiple MIPs."""
        result = get_rvg_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', deepcopy_safe_multi_mip_network
        )
        assert 'CMIP' in result
        assert 'ScenarioMIP' in result
        assert 'requestvargroup_1' in result['CMIP']
        assert 'requestvargroup_1' in result['ScenarioMIP']
        # Same requestVarGroup can appear in multiple MIPs
        assert len(result) == 2

    def test_get_rvg_returns_defaultdict(self, deepcopy_safe_network):
        """Test that result is a defaultdict with lists."""
        result = get_rvg_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', deepcopy_safe_network
        )
        assert isinstance(result, defaultdict)
        # Accessing non-existent key should return empty list
        assert result['NonExistentMIP'] == []

    def test_get_rvg_empty_network_returns_empty_defaultdict(self):
        """Test that an empty network returns an empty defaultdict."""
        # Create minimal network with no requestVarGroup nodes
        network = {}
        mock_cmorvar = create_data_request_mock('cmorvar_1', 'dreq_CMORvar')
        cmorvar_node = DataRequestNode(mock_cmorvar)
        network['cmorvar_1'] = cmorvar_node

        mock_exp = create_data_request_mock('experiment_1', 'dreq_experiment')
        exp_node = DataRequestNode(mock_exp)
        network['experiment_1'] = exp_node

        result = get_rvg_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', network
        )
        assert isinstance(result, defaultdict)
        assert len(result) == 0


class TestWalkNetwork:
    """Tests for walk_network function"""

    def test_walk_single_step(self, simple_network):
        """Test walking network with single step."""
        result = walk_network(['cmorvar_1'], ['requestVar'], simple_network)
        assert result == {'requestvar_1'}

    def test_walk_multiple_steps(self, simple_network):
        """Test walking network with multiple steps."""
        result = walk_network(
            ['cmorvar_1'],
            ['requestVar', 'requestVarGroup'],
            simple_network
        )
        assert result == {'requestvargroup_1'}

    def test_walk_full_route(self, simple_network):
        """Test walking full route from CMORvar to experiment."""
        result = walk_network(
            ['cmorvar_1'],
            ['requestVar', 'requestVarGroup', 'requestLink', 'requestItem', 'experiment'],
            simple_network
        )
        assert result == {'experiment_1'}

    def test_walk_with_set_input(self, simple_network):
        """Test walking network with set as input."""
        result = walk_network(
            {'cmorvar_1'},
            ['requestVar'],
            simple_network
        )
        assert result == {'requestvar_1'}


class TestCmorvarToSomething:
    """Tests for cmorvar_to_something function"""

    def test_cmorvar_to_experiment(self, simple_network):
        """Test navigating from CMORvar to experiment."""
        result = cmorvar_to_something('cmorvar_1', 'experiment', simple_network)
        assert 'experiment_1' in result
        assert isinstance(result, set)

    def test_cmorvar_to_requestvar(self, simple_network):
        """Test navigating from CMORvar to requestVar."""
        result = cmorvar_to_something('cmorvar_1', 'requestVar', simple_network)
        assert 'requestvar_1' in result

    def test_cmorvar_to_requestitem(self, simple_network):
        """Test navigating from CMORvar to requestItem."""
        result = cmorvar_to_something('cmorvar_1', 'requestItem', simple_network)
        assert 'requestitem_1' in result

    def test_cmorvar_to_something_uses_all_routes(self, simple_network):
        """Test that function tries all available routes (A, B, C)."""
        # The function should try WALK_ROUTE_A, WALK_ROUTE_B, and WALK_ROUTE_C
        result = cmorvar_to_something('cmorvar_1', 'experiment', simple_network)
        assert isinstance(result, set)
        assert len(result) > 0

    def test_cmorvar_to_nonexistent_type_returns_empty(self, simple_network):
        """Test that empty set is returned for non-existent type in routes."""
        result = cmorvar_to_something('cmorvar_1', 'nonexistent_type', simple_network)
        assert result == set()


class TestExperimentToSomething:
    """Tests for experiment_to_something function"""

    def test_experiment_to_cmorvar(self, simple_network):
        """Test navigating from experiment to CMORvar."""
        result = experiment_to_something('experiment_1', 'CMORvar', simple_network)
        assert 'cmorvar_1' in result
        assert isinstance(result, set)

    def test_experiment_to_requestitem(self, simple_network):
        """Test navigating from experiment to requestItem."""
        result = experiment_to_something('experiment_1', 'requestItem', simple_network)
        assert 'requestitem_1' in result

    def test_experiment_to_requestlink(self, simple_network):
        """Test navigating from experiment to requestLink."""
        result = experiment_to_something('experiment_1', 'requestLink', simple_network)
        assert 'requestlink_1' in result

    def test_experiment_to_something_reverses_routes(self, simple_network):
        """Test that function reverses routes (walks backwards)."""
        result = experiment_to_something('experiment_1', 'CMORvar', simple_network)
        assert isinstance(result, set)
        assert len(result) > 0

    def test_experiment_to_nonexistent_type_returns_empty(self, simple_network):
        """Test that empty set is returned for non-existent type in routes."""
        result = experiment_to_something('experiment_1', 'nonexistent_type', simple_network)
        assert result == set()


class TestDescribeRoute:
    """Tests for describe_route function"""

    def test_describe_route_basic(self, simple_network):
        """Test describing route between CMORvar and experiment."""
        result = describe_route('cmorvar_1', 'experiment_1', simple_network)

        # Check that result contains expected keys
        assert 'CMORvar' in result
        assert 'experiment' in result
        assert 'requestVar' in result
        assert 'requestVarGroup' in result
        assert 'requestLink' in result
        assert 'requestItem' in result
        assert 'timeSlice' in result

        # Check values
        assert result['CMORvar'] == ['cmorvar_1']
        assert result['experiment'] == ['experiment_1']
        assert 'requestvar_1' in result['requestVar']
        assert 'requestvargroup_1' in result['requestVarGroup']

    def test_describe_route_includes_timeslice(self, simple_network):
        """Test that timeSlice information is included in route description."""
        result = describe_route('cmorvar_1', 'experiment_1', simple_network)

        assert 'timeSlice' in result
        assert isinstance(result['timeSlice'], dict)
        # timeSlice should be keyed by requestItem
        assert 'requestitem_1' in result['timeSlice']

    def test_describe_route_suppresses_warnings(self, simple_network):
        """Test that warnings are suppressed when describing route."""
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            try:
                result = describe_route('cmorvar_1', 'experiment_1', simple_network)
                assert isinstance(result, dict)
            except Warning:
                pytest.fail("Warning was not suppressed")


class TestSubsetNetworkForCmorvarExperiment:
    """Tests for subset_network_for_cmorvar_experiment function"""

    def test_subset_network_basic(self, simple_network):
        """Test creating subset network for CMORvar and experiment."""
        result = subset_network_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', simple_network
        )

        # Result should be a dictionary
        assert isinstance(result, dict)

        # Should contain the nodes on the route
        assert 'cmorvar_1' in result
        assert 'experiment_1' in result
        assert 'requestvar_1' in result
        assert 'requestitem_1' in result

    def test_subset_network_preserves_node_types(self, simple_network):
        """Test that nodes in subset preserve their types."""
        result = subset_network_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', simple_network
        )

        # Check node types are preserved
        assert result['cmorvar_1'].type == 'CMORvar'
        assert result['experiment_1'].type == 'experiment'
        assert result['requestvar_1'].type == 'requestVar'

    def test_subset_network_filters_edges(self, simple_network):
        """Test that edges are filtered to only include allowed UIDs."""
        result = subset_network_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', simple_network
        )

        # Edges should only point to nodes in the subset
        for node in result.values():
            for edge_list in node.edges.values():
                for uid in edge_list:
                    # timeSlice edges are preserved as-is
                    if node.edges.get('timeSlice') and uid in node.edges['timeSlice']:
                        continue
                    # All other edges should point to nodes in subset or be timeSlice
                    assert uid in result or uid == '_slice_all_years'

    def test_subset_network_preserves_timeslice_edges(self, simple_network):
        """Test that timeSlice edges are always preserved."""
        result = subset_network_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', simple_network
        )

        # requestItem should have its timeSlice edge preserved
        assert 'timeSlice' in result['requestitem_1'].edges
        assert result['requestitem_1'].edges['timeSlice'] == ['_slice_all_years']

    def test_subset_network_is_copy(self, simple_network):
        """Test that subset network is a deep copy, not references."""
        result = subset_network_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', simple_network
        )

        # Modifying result should not affect original
        original_edges = simple_network['cmorvar_1'].edges.copy()
        result['cmorvar_1'].edges['newEdgeType'] = ['new_uid']

        # Original should be unchanged
        assert 'newEdgeType' not in simple_network['cmorvar_1'].edges
        assert simple_network['cmorvar_1'].edges == original_edges

    def test_subset_network_with_complex_routes(self, complex_network):
        """Test subset network with multiple paths and MIPs."""
        result = subset_network_for_cmorvar_experiment(
            'cmorvar_1', 'experiment_1', complex_network
        )

        # Should include nodes from both CMIP and ScenarioMIP paths
        assert 'requestlink_1' in result
        assert 'requestlink_2' in result
        assert 'requestitem_1' in result
        assert 'requestitem_2' in result
