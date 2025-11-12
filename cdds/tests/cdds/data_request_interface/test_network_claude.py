# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.data_request_interface.network module.
"""
import pytest
from unittest.mock import Mock, MagicMock
from collections import defaultdict

from cdds.data_request_interface.network import (
    DataRequestNode,
    build_data_request_network,
    _add_dummy_timeslice
)
from cdds.data_request_interface.constants import (
    DATA_REQUEST_LINKAGES,
    IGNORED_NODE_TYPES
)


class TestDataRequestNodeInit:
    """Tests for DataRequestNode.__init__ method"""

    def test_init_with_valid_object(self):
        """Test initialization with a valid data request object."""
        # Create a mock data request object
        mock_obj = Mock()
        mock_obj.__class__.__name__ = 'dreqPy_CMORvar'
        mock_obj.uid = 'test_uid_123'

        # Create node
        node = DataRequestNode(mock_obj)

        # Verify attributes
        assert node.data_request_object == mock_obj
        assert node.type == 'CMORvar'
        assert node.uid == 'test_uid_123'
        assert isinstance(node.edges, defaultdict)
        assert len(node.edges) == 0

    def test_init_with_none_creates_dummy_node(self):
        """Test initialization with None creates a dummy node."""
        # Create node with None
        node = DataRequestNode(None)

        # Verify attributes for dummy node
        assert node.data_request_object is None
        assert node.type is None
        assert node.uid is None
        assert isinstance(node.edges, defaultdict)
        assert len(node.edges) == 0

    def test_init_extracts_simple_type_name(self):
        """Test that __init__ correctly extracts simple type from class name."""
        # Test various class naming patterns
        test_cases = [
            ('dreqPy_requestVar', 'requestVar'),
            ('prefix_experiment', 'experiment'),
            ('mip', 'mip'),
            ('complex_prefix_timeSlice', 'timeSlice'),
        ]

        for class_name, expected_type in test_cases:
            mock_obj = Mock()
            mock_obj.__class__.__name__ = class_name
            mock_obj.uid = 'test_uid'

            node = DataRequestNode(mock_obj)
            assert node.type == expected_type


class TestDataRequestNodeStrRepr:
    """Tests for DataRequestNode.__str__ and __repr__ methods"""

    def test_str_with_valid_object(self):
        """Test __str__ method with a valid object."""
        mock_obj = Mock()
        mock_obj.__class__.__name__ = 'dreqPy_CMORvar'
        mock_obj.uid = 'test_uid'
        mock_obj.__str__ = Mock(return_value='CMORvar object')

        node = DataRequestNode(mock_obj)
        result = str(node)

        assert result == 'Node (CMORvar): CMORvar object'

    def test_str_with_none_object(self):
        """Test __str__ method with None object."""
        node = DataRequestNode(None)
        result = str(node)

        assert result == 'Node (None): None'

    def test_repr_calls_str(self):
        """Test that __repr__ returns same as __str__."""
        mock_obj = Mock()
        mock_obj.__class__.__name__ = 'dreqPy_requestVar'
        mock_obj.uid = 'test_uid'
        mock_obj.__str__ = Mock(return_value='requestVar object')

        node = DataRequestNode(mock_obj)

        assert repr(node) == str(node)


class TestDataRequestNodeAddEdge:
    """Tests for DataRequestNode.add_edge method"""

    def test_add_edge_to_valid_object(self):
        """Test adding edge to a valid data request object."""
        # Create source node
        mock_source = Mock()
        mock_source.__class__.__name__ = 'dreqPy_requestVar'
        mock_source.uid = 'source_uid'
        source_node = DataRequestNode(mock_source)

        # Create target object
        mock_target = Mock()
        mock_target.__class__.__name__ = 'dreqPy_CMORvar'
        mock_target.uid = 'target_uid'

        # Add edge
        source_node.add_edge(mock_target)

        # Verify edge was added
        assert 'CMORvar' in source_node.edges
        assert 'target_uid' in source_node.edges['CMORvar']

    def test_add_multiple_edges_of_same_type(self):
        """Test adding multiple edges to objects of the same type."""
        mock_source = Mock()
        mock_source.__class__.__name__ = 'dreqPy_requestVarGroup'
        mock_source.uid = 'source_uid'
        source_node = DataRequestNode(mock_source)

        # Add multiple edges of same type
        for i in range(3):
            mock_target = Mock()
            mock_target.__class__.__name__ = 'dreqPy_requestVar'
            mock_target.uid = f'target_uid_{i}'
            source_node.add_edge(mock_target)

        # Verify all edges were added
        assert len(source_node.edges['requestVar']) == 3
        assert 'target_uid_0' in source_node.edges['requestVar']
        assert 'target_uid_1' in source_node.edges['requestVar']
        assert 'target_uid_2' in source_node.edges['requestVar']

    def test_add_edge_to_ignored_node_type(self):
        """Test that edges to ignored node types are not added."""
        mock_source = Mock()
        mock_source.__class__.__name__ = 'dreqPy_requestItem'
        mock_source.uid = 'source_uid'
        source_node = DataRequestNode(mock_source)

        # Try to add edge to remarks object (ignored type)
        mock_target = Mock()
        mock_target.__class__.__name__ = 'dreqPy_remarks'
        mock_target.uid = 'remarks_uid'
        source_node.add_edge(mock_target)

        # Verify edge was NOT added
        assert 'remarks' not in source_node.edges
        assert len(source_node.edges) == 0

    def test_add_edges_of_different_types(self):
        """Test adding edges to objects of different types."""
        mock_source = Mock()
        mock_source.__class__.__name__ = 'dreqPy_requestItem'
        mock_source.uid = 'source_uid'
        source_node = DataRequestNode(mock_source)

        # Add edges to different types
        types_and_uids = [
            ('dreqPy_experiment', 'exp_uid'),
            ('dreqPy_requestLink', 'link_uid'),
            ('dreqPy_timeSlice', 'slice_uid'),
        ]

        for class_name, uid in types_and_uids:
            mock_target = Mock()
            mock_target.__class__.__name__ = class_name
            mock_target.uid = uid
            source_node.add_edge(mock_target)

        # Verify all edges were added to correct types
        assert len(source_node.edges) == 3
        assert 'experiment' in source_node.edges
        assert 'requestLink' in source_node.edges
        assert 'timeSlice' in source_node.edges


class TestDataRequestNodeCreateOutgoingEdges:
    """Tests for DataRequestNode.create_outgoing_edges_from_data_request method"""

    def test_create_outgoing_edges_with_valid_attributes(self):
        """Test creating outgoing edges when object has expected attributes."""
        # Create a requestVar node (has 'vid' and 'vgid' linkages)
        mock_req_var = Mock()
        mock_req_var.__class__.__name__ = 'dreqPy_requestVar'
        mock_req_var.uid = 'req_var_uid'
        mock_req_var.hasattr = Mock(return_value=True)
        mock_req_var.vid = 'cmorvar_uid'
        mock_req_var.vgid = 'vargroup_uid'

        node = DataRequestNode(mock_req_var)

        # Create mock data request
        mock_data_request = Mock()

        # Create mock target objects
        mock_cmorvar = Mock()
        mock_cmorvar.__class__.__name__ = 'dreqPy_CMORvar'
        mock_cmorvar.uid = 'cmorvar_uid'

        mock_vargroup = Mock()
        mock_vargroup.__class__.__name__ = 'dreqPy_requestVarGroup'
        mock_vargroup.uid = 'vargroup_uid'

        def get_object_by_uid(uid):
            if uid == 'cmorvar_uid':
                return mock_cmorvar
            elif uid == 'vargroup_uid':
                return mock_vargroup
            return None

        mock_data_request.get_object_by_uid = get_object_by_uid

        # Create outgoing edges
        node.create_outgoing_edges_from_data_request(mock_data_request)

        # Verify edges were created
        assert 'CMORvar' in node.edges
        assert 'cmorvar_uid' in node.edges['CMORvar']
        assert 'requestVarGroup' in node.edges
        assert 'vargroup_uid' in node.edges['requestVarGroup']

    def test_create_outgoing_edges_skips_missing_attributes(self):
        """Test that edges are not created for missing attributes."""
        # Create a requestItem node (has 'esid', 'rlid', 'tslice' linkages)
        mock_req_item = Mock()
        mock_req_item.__class__.__name__ = 'dreqPy_requestItem'
        mock_req_item.uid = 'req_item_uid'

        # Only 'rlid' is present
        def hasattr_check(attr):
            return attr == 'rlid'

        mock_req_item.hasattr = hasattr_check
        mock_req_item.rlid = 'link_uid'

        node = DataRequestNode(mock_req_item)

        # Create mock data request
        mock_data_request = Mock()
        mock_link = Mock()
        mock_link.__class__.__name__ = 'dreqPy_requestLink'
        mock_link.uid = 'link_uid'
        mock_data_request.get_object_by_uid = Mock(return_value=mock_link)

        # Create outgoing edges
        node.create_outgoing_edges_from_data_request(mock_data_request)

        # Verify only the edge for rlid was created
        assert 'requestLink' in node.edges
        assert len(node.edges) == 1

    def test_create_outgoing_edges_for_node_without_linkages(self):
        """Test creating edges for node type with empty linkage list."""
        # Create a mip node (has no linkages in DATA_REQUEST_LINKAGES)
        mock_mip = Mock()
        mock_mip.__class__.__name__ = 'dreqPy_mip'
        mock_mip.uid = 'mip_uid'

        node = DataRequestNode(mock_mip)

        # Create mock data request
        mock_data_request = Mock()

        # Create outgoing edges
        node.create_outgoing_edges_from_data_request(mock_data_request)

        # Verify no edges were created
        assert len(node.edges) == 0


class TestDataRequestNodeUpdateIncomingEdges:
    """Tests for DataRequestNode.update_incoming_edges_from_network method"""

    def test_update_incoming_edges_success(self):
        """Test updating incoming edges on target nodes in network."""
        # Create source node with edges
        mock_source = Mock()
        mock_source.__class__.__name__ = 'dreqPy_requestVar'
        mock_source.uid = 'source_uid'
        source_node = DataRequestNode(mock_source)

        # Create target node
        mock_target = Mock()
        mock_target.__class__.__name__ = 'dreqPy_CMORvar'
        mock_target.uid = 'target_uid'
        target_node = DataRequestNode(mock_target)

        # Add edge from source to target
        source_node.edges['CMORvar'] = ['target_uid']

        # Create network
        network = {
            'source_uid': source_node,
            'target_uid': target_node
        }

        # Update incoming edges
        failures = source_node.update_incoming_edges_from_network(network)

        # Verify target node now has edge back to source
        assert 'requestVar' in target_node.edges
        assert 'source_uid' in target_node.edges['requestVar']
        assert len(failures) == 0

    def test_update_incoming_edges_with_missing_target(self):
        """Test handling of missing target nodes in network."""
        # Create source node with edge to non-existent target
        mock_source = Mock()
        mock_source.__class__.__name__ = 'dreqPy_requestVar'
        mock_source.uid = 'source_uid'
        source_node = DataRequestNode(mock_source)
        source_node.edges['CMORvar'] = ['missing_uid']

        # Create network without target
        network = {'source_uid': source_node}

        # Update incoming edges
        failures = source_node.update_incoming_edges_from_network(network)

        # Verify failure was reported
        assert len(failures) == 1
        assert 'missing_uid' in failures[0]

    def test_update_incoming_edges_avoids_duplicates(self):
        """Test that duplicate edges are not created."""
        # Create source and target nodes
        mock_source = Mock()
        mock_source.__class__.__name__ = 'dreqPy_requestVar'
        mock_source.uid = 'source_uid'
        source_node = DataRequestNode(mock_source)

        mock_target = Mock()
        mock_target.__class__.__name__ = 'dreqPy_CMORvar'
        mock_target.uid = 'target_uid'
        target_node = DataRequestNode(mock_target)

        # Pre-populate target with edge back to source
        target_node.edges['requestVar'] = ['source_uid']

        # Add edge from source to target
        source_node.edges['CMORvar'] = ['target_uid']

        # Create network
        network = {
            'source_uid': source_node,
            'target_uid': target_node
        }

        # Update incoming edges
        failures = source_node.update_incoming_edges_from_network(network)

        # Verify edge was not duplicated
        assert target_node.edges['requestVar'].count('source_uid') == 1
        assert len(failures) == 0

    def test_update_incoming_edges_with_multiple_targets(self):
        """Test updating edges to multiple target nodes."""
        # Create source node
        mock_source = Mock()
        mock_source.__class__.__name__ = 'dreqPy_requestVarGroup'
        mock_source.uid = 'source_uid'
        source_node = DataRequestNode(mock_source)

        # Create multiple target nodes
        target_nodes = {}
        for i in range(3):
            mock_target = Mock()
            mock_target.__class__.__name__ = 'dreqPy_requestVar'
            mock_target.uid = f'target_uid_{i}'
            target_nodes[f'target_uid_{i}'] = DataRequestNode(mock_target)

        # Add edges to all targets
        source_node.edges['requestVar'] = list(target_nodes.keys())

        # Create network
        network = {'source_uid': source_node}
        network.update(target_nodes)

        # Update incoming edges
        failures = source_node.update_incoming_edges_from_network(network)

        # Verify all targets have edge back to source
        for uid, node in target_nodes.items():
            assert 'requestVarGroup' in node.edges
            assert 'source_uid' in node.edges['requestVarGroup']
        assert len(failures) == 0


class TestDataRequestNodeSimpleType:
    """Tests for DataRequestNode._simple_data_request_object_type static method"""

    def test_simple_type_with_prefix(self):
        """Test extracting simple type from prefixed class name."""
        mock_obj = Mock()
        mock_obj.__class__.__name__ = 'dreqPy_CMORvar'

        result = DataRequestNode._simple_data_request_object_type(mock_obj)
        assert result == 'CMORvar'

    def test_simple_type_without_prefix(self):
        """Test extracting simple type from unprefixed class name."""
        mock_obj = Mock()
        mock_obj.__class__.__name__ = 'experiment'

        result = DataRequestNode._simple_data_request_object_type(mock_obj)
        assert result == 'experiment'

    def test_simple_type_with_multiple_underscores(self):
        """Test extracting simple type from class name with multiple underscores."""
        mock_obj = Mock()
        mock_obj.__class__.__name__ = 'some_complex_prefix_requestVar'

        result = DataRequestNode._simple_data_request_object_type(mock_obj)
        assert result == 'requestVar'


class TestBuildDataRequestNetwork:
    """Tests for build_data_request_network function"""

    def test_build_network_creates_nodes_for_all_types(self):
        """Test that network includes nodes for all object types in linkages."""
        # Create mock data request
        mock_data_request = Mock()

        # Create mock dictionaries for each type
        def get_object_dict(node_type):
            if node_type == 'experiment':
                mock_exp = Mock()
                mock_exp.__class__.__name__ = 'dreqPy_experiment'
                mock_exp.uid = 'exp_uid'
                mock_exp.hasattr = Mock(return_value=False)
                return {'exp_uid': mock_exp}
            elif node_type == 'CMORvar':
                mock_var = Mock()
                mock_var.__class__.__name__ = 'dreqPy_CMORvar'
                mock_var.uid = 'var_uid'
                mock_var.hasattr = Mock(return_value=False)
                return {'var_uid': mock_var}
            return {}

        mock_data_request.get_object_dictionary = get_object_dict
        mock_data_request.get_object_by_uid = Mock(return_value=None)

        # Build network
        network, failures = build_data_request_network(mock_data_request)

        # Verify network contains expected nodes
        assert 'exp_uid' in network
        assert 'var_uid' in network
        assert isinstance(network['exp_uid'], DataRequestNode)
        assert isinstance(network['var_uid'], DataRequestNode)

    def test_build_network_creates_dummy_timeslice(self):
        """Test that network includes dummy timeslice node."""
        # Create minimal mock data request
        mock_data_request = Mock()

        def get_object_dict(node_type):
            return {}

        mock_data_request.get_object_dictionary = get_object_dict

        # Build network
        network, failures = build_data_request_network(mock_data_request)

        # Verify dummy timeslice exists
        assert '_slice_all_years' in network
        assert network['_slice_all_years'].type == 'timeSlice'
        assert network['_slice_all_years'].uid == '_slice_all_years'
        assert network['_slice_all_years'].data_request_object is None

    def test_build_network_links_request_items_to_dummy_timeslice(self):
        """Test that requestItems without tslice are linked to dummy."""
        # Create mock data request with requestItem
        mock_data_request = Mock()

        mock_req_item = Mock()
        mock_req_item.__class__.__name__ = 'dreqPy_requestItem'
        mock_req_item.uid = 'req_item_uid'
        mock_req_item.hasattr = Mock(return_value=False)

        def get_object_dict(node_type):
            if node_type == 'requestItem':
                return {'req_item_uid': mock_req_item}
            return {}

        mock_data_request.get_object_dictionary = get_object_dict
        mock_data_request.get_object_by_uid = Mock(return_value=None)

        # Build network
        network, failures = build_data_request_network(mock_data_request)

        # Verify requestItem is linked to dummy timeslice
        req_item_node = network['req_item_uid']
        assert 'timeSlice' in req_item_node.edges
        assert '_slice_all_years' in req_item_node.edges['timeSlice']

    def test_build_network_creates_bidirectional_edges(self):
        """Test that network creates bidirectional edges between nodes."""
        # Create mock data request with connected objects
        mock_data_request = Mock()

        # Create requestVar with link to CMORvar
        mock_req_var = Mock()
        mock_req_var.__class__.__name__ = 'dreqPy_requestVar'
        mock_req_var.uid = 'req_var_uid'
        mock_req_var.vid = 'var_uid'

        def hasattr_check(attr):
            return attr == 'vid'
        mock_req_var.hasattr = hasattr_check

        # Create CMORvar
        mock_var = Mock()
        mock_var.__class__.__name__ = 'dreqPy_CMORvar'
        mock_var.uid = 'var_uid'
        mock_var.hasattr = Mock(return_value=False)

        def get_object_dict(node_type):
            if node_type == 'requestVar':
                return {'req_var_uid': mock_req_var}
            elif node_type == 'CMORvar':
                return {'var_uid': mock_var}
            return {}

        def get_object_by_uid(uid):
            if uid == 'var_uid':
                return mock_var
            elif uid == 'req_var_uid':
                return mock_req_var
            return None

        mock_data_request.get_object_dictionary = get_object_dict
        mock_data_request.get_object_by_uid = get_object_by_uid

        # Build network
        network, failures = build_data_request_network(mock_data_request)

        # Verify bidirectional edges
        req_var_node = network['req_var_uid']
        var_node = network['var_uid']

        # Forward edge: requestVar -> CMORvar
        assert 'CMORvar' in req_var_node.edges
        assert 'var_uid' in req_var_node.edges['CMORvar']

        # Reverse edge: CMORvar -> requestVar
        assert 'requestVar' in var_node.edges
        assert 'req_var_uid' in var_node.edges['requestVar']

    def test_build_network_reports_missing_targets(self):
        """Test that missing target nodes are reported in failures list."""
        # Create mock data request
        mock_data_request = Mock()

        # Create requestVar with link to non-existent CMORvar
        mock_req_var = Mock()
        mock_req_var.__class__.__name__ = 'dreqPy_requestVar'
        mock_req_var.uid = 'req_var_uid'
        mock_req_var.vid = 'missing_var_uid'

        def hasattr_check(attr):
            return attr == 'vid'
        mock_req_var.hasattr = hasattr_check

        def get_object_dict(node_type):
            if node_type == 'requestVar':
                return {'req_var_uid': mock_req_var}
            return {}

        def get_object_by_uid(uid):
            # Simulate object lookup during edge creation
            if uid == 'missing_var_uid':
                mock_missing = Mock()
                mock_missing.__class__.__name__ = 'dreqPy_CMORvar'
                mock_missing.uid = 'missing_var_uid'
                return mock_missing
            return None

        mock_data_request.get_object_dictionary = get_object_dict
        mock_data_request.get_object_by_uid = get_object_by_uid

        # Build network
        network, failures = build_data_request_network(mock_data_request)

        # Verify failures were reported (missing target during bidirectional linking)
        assert len(failures) > 0


class TestAddDummyTimeslice:
    """Tests for _add_dummy_timeslice function"""

    def test_add_dummy_timeslice_creates_node(self):
        """Test that dummy timeslice node is created and added to network."""
        network = {}

        _add_dummy_timeslice(network)

        # Verify dummy node was added
        assert '_slice_all_years' in network
        node = network['_slice_all_years']
        assert node.type == 'timeSlice'
        assert node.uid == '_slice_all_years'
        assert node.data_request_object is None

    def test_add_dummy_timeslice_links_request_items_without_tslice(self):
        """Test that requestItems without timeSlice edge are linked to dummy."""
        network = {}

        # Create requestItem without timeSlice edge
        mock_req_item = Mock()
        mock_req_item.__class__.__name__ = 'dreqPy_requestItem'
        mock_req_item.uid = 'req_item_1'
        node1 = DataRequestNode(mock_req_item)
        network['req_item_1'] = node1

        # Create requestItem with timeSlice edge
        mock_req_item2 = Mock()
        mock_req_item2.__class__.__name__ = 'dreqPy_requestItem'
        mock_req_item2.uid = 'req_item_2'
        node2 = DataRequestNode(mock_req_item2)
        node2.edges['timeSlice'] = ['existing_slice_uid']
        network['req_item_2'] = node2

        # Create non-requestItem node
        mock_other = Mock()
        mock_other.__class__.__name__ = 'dreqPy_experiment'
        mock_other.uid = 'exp_1'
        node3 = DataRequestNode(mock_other)
        network['exp_1'] = node3

        _add_dummy_timeslice(network)

        # Verify only req_item_1 was linked to dummy
        assert 'timeSlice' in node1.edges
        assert node1.edges['timeSlice'] == ['_slice_all_years']

        # Verify req_item_2 kept its existing edge
        assert node2.edges['timeSlice'] == ['existing_slice_uid']

        # Verify non-requestItem wasn't linked
        assert 'timeSlice' not in node3.edges

    def test_add_dummy_timeslice_with_empty_network(self):
        """Test adding dummy timeslice to empty network."""
        network = {}

        _add_dummy_timeslice(network)

        # Verify dummy was added even to empty network
        assert len(network) == 1
        assert '_slice_all_years' in network

    def test_add_dummy_timeslice_preserves_existing_nodes(self):
        """Test that adding dummy timeslice doesn't affect other nodes."""
        network = {}

        # Add various nodes
        for i in range(3):
            mock_obj = Mock()
            mock_obj.__class__.__name__ = 'dreqPy_CMORvar'
            mock_obj.uid = f'var_{i}'
            network[f'var_{i}'] = DataRequestNode(mock_obj)

        original_count = len(network)

        _add_dummy_timeslice(network)

        # Verify all original nodes still exist plus dummy
        assert len(network) == original_count + 1
        for i in range(3):
            assert f'var_{i}' in network
