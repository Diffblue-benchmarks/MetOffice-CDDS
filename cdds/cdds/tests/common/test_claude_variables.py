# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive test suite for cdds.common.variables module
Tests the RequestedVariablesList class and its methods
"""
import hashlib
import json
import os
import tempfile
import pytest
from unittest.mock import Mock, patch

from cdds.common.variables import RequestedVariablesList


@pytest.fixture
def sample_variable_dict():
    """Create a sample variable dictionary"""
    return {
        'label': 'tas',
        'miptable': 'Amon',
        'active': True,
        'stream': 'ap5',
        'frequency': 'mon',
        'dimensions': ['time', 'lat', 'lon']
    }


@pytest.fixture
def sample_variable_dict_inactive():
    """Create a sample inactive variable dictionary"""
    return {
        'label': 'pr',
        'miptable': 'Amon',
        'active': False,
        'stream': 'ap5',
        'frequency': 'mon',
        'dimensions': ['time', 'lat', 'lon']
    }


@pytest.fixture
def sample_variable_with_substream():
    """Create a sample variable with substream"""
    return {
        'label': 'ua',
        'miptable': '6hrLev',
        'active': True,
        'stream': 'ap5/substream1',
        'frequency': '6hr',
        'dimensions': ['time', 'plev', 'lat', 'lon']
    }


@pytest.fixture
def sample_requested_variables_dict(sample_variable_dict, sample_variable_dict_inactive, sample_variable_with_substream):
    """Create a sample requested variables list dictionary"""
    variables_dict = {
        'experiment_id': 'historical',
        'model_id': 'HadGEM3-GC31-LL',
        'model_type': 'GC31',
        'mip': 'CMIP6',
        'suite_id': 'u-ab123',
        'suite_branch': 'main',
        'suite_revision': '12345',
        'status': 'active',
        'history': ['Created on 2024-11-06'],
        'metadata': {'author': 'test_user'},
        'production_info': {'notes': 'test production'},
        'requested_variables': [
            sample_variable_dict,
            sample_variable_dict_inactive,
            sample_variable_with_substream,
            {
                'label': 'ps',
                'miptable': 'Amon',
                'active': True,
                'stream': 'ap5',
                'frequency': 'mon',
                'dimensions': ['time', 'lat', 'lon']
            }
        ]
    }

    # Calculate checksum
    checksum = _calculate_checksum(variables_dict)
    variables_dict['checksum'] = checksum

    return variables_dict


def _calculate_checksum(obj):
    """Helper function to calculate checksum"""
    obj_str = json.dumps(obj, sort_keys=True)
    checksum_hex = hashlib.md5(obj_str.encode('utf8')).hexdigest()
    return f'md5: {checksum_hex}'


@pytest.fixture
def temp_json_file(sample_requested_variables_dict):
    """Create a temporary JSON file with sample data"""
    with tempfile.NamedTemporaryFile(
        mode='w',
        suffix='.json',
        prefix='CMIP6_test_',
        delete=False
    ) as f:
        json.dump(sample_requested_variables_dict, f)
        temp_path = f.name

    yield temp_path

    # Cleanup
    if os.path.exists(temp_path):
        os.remove(temp_path)


@pytest.fixture
def temp_json_file_invalid_checksum(sample_requested_variables_dict):
    """Create a temporary JSON file with invalid checksum"""
    # Modify the checksum to make it invalid
    invalid_dict = sample_requested_variables_dict.copy()
    invalid_dict['checksum'] = 'md5: invalid_checksum'

    with tempfile.NamedTemporaryFile(
        mode='w',
        suffix='.json',
        prefix='CMIP6_test_',
        delete=False
    ) as f:
        json.dump(invalid_dict, f)
        temp_path = f.name

    yield temp_path

    # Cleanup
    if os.path.exists(temp_path):
        os.remove(temp_path)


@pytest.fixture
def temp_json_file_no_checksum(sample_requested_variables_dict):
    """Create a temporary JSON file without checksum"""
    no_checksum_dict = sample_requested_variables_dict.copy()
    del no_checksum_dict['checksum']

    with tempfile.NamedTemporaryFile(
        mode='w',
        suffix='.json',
        prefix='CMIP6_test_',
        delete=False
    ) as f:
        json.dump(no_checksum_dict, f)
        temp_path = f.name

    yield temp_path

    # Cleanup
    if os.path.exists(temp_path):
        os.remove(temp_path)


@pytest.fixture
def requested_variables_list(temp_json_file):
    """Create a RequestedVariablesList instance"""
    return RequestedVariablesList(temp_json_file)


class TestRequestedVariablesListInitialization:
    """Tests for RequestedVariablesList initialization"""

    def test_initialization_success(self, temp_json_file):
        """Test successful initialization with valid JSON file"""
        rvl = RequestedVariablesList(temp_json_file)

        assert rvl is not None
        assert hasattr(rvl, 'config')
        assert hasattr(rvl, 'mip_era')
        assert rvl.mip_era == 'CMIP6'

    def test_initialization_sets_attributes(self, temp_json_file, sample_requested_variables_dict):
        """Test that all allowed attributes are set during initialization"""
        rvl = RequestedVariablesList(temp_json_file)

        assert rvl.experiment_id == sample_requested_variables_dict['experiment_id']
        assert rvl.model_id == sample_requested_variables_dict['model_id']
        assert rvl.model_type == sample_requested_variables_dict['model_type']
        assert rvl.mip == sample_requested_variables_dict['mip']
        assert rvl.suite_id == sample_requested_variables_dict['suite_id']
        assert rvl.suite_branch == sample_requested_variables_dict['suite_branch']
        assert rvl.suite_revision == sample_requested_variables_dict['suite_revision']
        assert rvl.status == sample_requested_variables_dict['status']
        assert rvl.checksum == sample_requested_variables_dict['checksum']
        assert rvl.history == sample_requested_variables_dict['history']
        assert rvl.metadata == sample_requested_variables_dict['metadata']
        assert rvl.production_info == sample_requested_variables_dict['production_info']
        assert rvl.requested_variables == sample_requested_variables_dict['requested_variables']

    def test_initialization_missing_attributes(self):
        """Test initialization with minimal required fields"""
        minimal_dict = {
            'requested_variables': []
        }
        checksum = _calculate_checksum(minimal_dict)
        minimal_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_minimal_',
            delete=False
        ) as f:
            json.dump(minimal_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)

            # All missing attributes should be None
            assert rvl.experiment_id is None
            assert rvl.model_id is None
            assert rvl.mip is None
            assert rvl.requested_variables == []
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_initialization_invalid_checksum(self, temp_json_file_invalid_checksum):
        """Test that initialization fails with invalid checksum"""
        with pytest.raises(RuntimeError, match='Expected checksum'):
            RequestedVariablesList(temp_json_file_invalid_checksum)

    def test_initialization_no_checksum(self, temp_json_file_no_checksum):
        """Test that initialization fails without checksum"""
        with pytest.raises(KeyError, match='No checksum to validate'):
            RequestedVariablesList(temp_json_file_no_checksum)

    def test_initialization_nonexistent_file(self):
        """Test initialization with nonexistent file"""
        with pytest.raises(FileNotFoundError):
            RequestedVariablesList('/nonexistent/path/to/file.json')

    def test_mip_era_extraction(self):
        """Test MIP era extraction from filename"""
        test_cases = [
            ('CMIP6_test.json', 'CMIP6'),
            ('CMIP5_variables.json', 'CMIP5'),
            ('CORDEX_test.json', 'CORDEX'),
        ]

        for filename, expected_mip_era in test_cases:
            minimal_dict = {'requested_variables': []}
            checksum = _calculate_checksum(minimal_dict)
            minimal_dict['checksum'] = checksum

            with tempfile.NamedTemporaryFile(
                mode='w',
                suffix='.json',
                prefix=filename.split('.')[0] + '_',
                delete=False
            ) as f:
                json.dump(minimal_dict, f)
                temp_path = f.name

            try:
                # Rename to match expected pattern
                dirname = os.path.dirname(temp_path)
                new_path = os.path.join(dirname, filename)
                os.rename(temp_path, new_path)

                rvl = RequestedVariablesList(new_path)
                assert rvl.mip_era == expected_mip_era
            finally:
                if os.path.exists(new_path):
                    os.remove(new_path)


class TestActiveVariables:
    """Tests for active_variables property"""

    def test_active_variables_returns_only_active(self, requested_variables_list):
        """Test that active_variables returns only variables where active=True"""
        active_vars = requested_variables_list.active_variables

        assert len(active_vars) == 3  # Only 3 out of 4 are active
        assert all(var['active'] for var in active_vars)

        # Check specific variables
        labels = [var['label'] for var in active_vars]
        assert 'tas' in labels
        assert 'ua' in labels
        assert 'ps' in labels
        assert 'pr' not in labels  # This one is inactive

    def test_active_variables_empty_list(self):
        """Test active_variables with no active variables"""
        variables_dict = {
            'requested_variables': [
                {
                    'label': 'var1',
                    'miptable': 'Amon',
                    'active': False,
                    'stream': 'ap5',
                    'frequency': 'mon',
                    'dimensions': []
                }
            ]
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_empty_',
            delete=False
        ) as f:
            json.dump(variables_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)
            assert rvl.active_variables == []
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_active_variables_all_active(self):
        """Test active_variables when all variables are active"""
        variables_dict = {
            'requested_variables': [
                {
                    'label': 'var1',
                    'miptable': 'Amon',
                    'active': True,
                    'stream': 'ap5',
                    'frequency': 'mon',
                    'dimensions': []
                },
                {
                    'label': 'var2',
                    'miptable': 'Amon',
                    'active': True,
                    'stream': 'ap5',
                    'frequency': 'mon',
                    'dimensions': []
                }
            ]
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_all_active_',
            delete=False
        ) as f:
            json.dump(variables_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)
            assert len(rvl.active_variables) == 2
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


class TestActiveVariablesByMipTable:
    """Tests for active_variables_by_mip_table property"""

    def test_active_variables_by_mip_table_structure(self, requested_variables_list):
        """Test the structure of active_variables_by_mip_table"""
        active_by_table = requested_variables_list.active_variables_by_mip_table

        assert isinstance(active_by_table, dict)
        assert 'Amon' in active_by_table
        assert '6hrLev' in active_by_table

    def test_active_variables_by_mip_table_content(self, requested_variables_list):
        """Test the content of active_variables_by_mip_table"""
        active_by_table = requested_variables_list.active_variables_by_mip_table

        # Check Amon table
        amon_vars = active_by_table['Amon']
        assert len(amon_vars) == 2  # tas and ps

        # Variables should be tuples of (label, stream_id, substream)
        labels = [var[0] for var in amon_vars]
        assert 'tas' in labels
        assert 'ps' in labels
        assert 'pr' not in labels  # inactive

        # Check stream IDs
        streams = [var[1] for var in amon_vars]
        assert all(stream == 'ap5' for stream in streams)

        # Check substreams (should be None for Amon variables)
        substreams = [var[2] for var in amon_vars]
        assert all(sub is None for sub in substreams)

    def test_active_variables_by_mip_table_with_substream(self, requested_variables_list):
        """Test handling of variables with substream"""
        active_by_table = requested_variables_list.active_variables_by_mip_table

        # Check 6hrLev table
        lev_vars = active_by_table['6hrLev']
        assert len(lev_vars) == 1

        var_label, stream_id, substream = lev_vars[0]
        assert var_label == 'ua'
        assert stream_id == 'ap5'
        assert substream == 'substream1'

    def test_active_variables_by_mip_table_empty(self):
        """Test with no active variables"""
        variables_dict = {
            'requested_variables': [
                {
                    'label': 'var1',
                    'miptable': 'Amon',
                    'active': False,
                    'stream': 'ap5',
                    'frequency': 'mon',
                    'dimensions': []
                }
            ]
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_empty_',
            delete=False
        ) as f:
            json.dump(variables_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)
            active_by_table = rvl.active_variables_by_mip_table
            assert len(active_by_table) == 0
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_active_variables_by_mip_table_multiple_tables(self):
        """Test with variables across multiple MIP tables"""
        variables_dict = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'stream': 'ap5',
                    'frequency': 'mon',
                    'dimensions': []
                },
                {
                    'label': 'pr',
                    'miptable': 'day',
                    'active': True,
                    'stream': 'ap5',
                    'frequency': 'day',
                    'dimensions': []
                },
                {
                    'label': 'ua',
                    'miptable': '6hrLev',
                    'active': True,
                    'stream': 'ap5/sub',
                    'frequency': '6hr',
                    'dimensions': []
                }
            ]
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_multi_',
            delete=False
        ) as f:
            json.dump(variables_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)
            active_by_table = rvl.active_variables_by_mip_table

            assert len(active_by_table) == 3
            assert 'Amon' in active_by_table
            assert 'day' in active_by_table
            assert '6hrLev' in active_by_table
            assert len(active_by_table['Amon']) == 1
            assert len(active_by_table['day']) == 1
            assert len(active_by_table['6hrLev']) == 1
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


class TestGetDimensions:
    """Tests for get_dimensions method"""

    def test_get_dimensions_existing_variable(self, requested_variables_list):
        """Test getting dimensions for an existing variable"""
        dims = requested_variables_list.get_dimensions('tas', 'Amon')

        assert dims is not None
        assert dims == ['time', 'lat', 'lon']

    def test_get_dimensions_nonexistent_variable(self, requested_variables_list):
        """Test getting dimensions for a nonexistent variable"""
        dims = requested_variables_list.get_dimensions('nonexistent', 'Amon')

        assert dims is None

    def test_get_dimensions_wrong_mip_table(self, requested_variables_list):
        """Test getting dimensions with wrong MIP table"""
        dims = requested_variables_list.get_dimensions('tas', 'WrongTable')

        assert dims is None

    def test_get_dimensions_variable_with_levels(self, requested_variables_list):
        """Test getting dimensions for a variable with multiple dimensions"""
        dims = requested_variables_list.get_dimensions('ua', '6hrLev')

        assert dims is not None
        assert dims == ['time', 'plev', 'lat', 'lon']
        assert 'plev' in dims

    def test_get_dimensions_empty_dimensions(self):
        """Test getting dimensions when dimensions list is empty"""
        variables_dict = {
            'requested_variables': [
                {
                    'label': 'var1',
                    'miptable': 'Amon',
                    'active': True,
                    'stream': 'ap5',
                    'frequency': 'mon',
                    'dimensions': []
                }
            ]
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_empty_dims_',
            delete=False
        ) as f:
            json.dump(variables_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)
            dims = rvl.get_dimensions('var1', 'Amon')
            assert dims == []
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_get_dimensions_duplicate_variables(self):
        """Test get_dimensions when there are duplicate variable/table combinations"""
        # In practice this shouldn't happen, but test the behavior
        variables_dict = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'stream': 'ap5',
                    'frequency': 'mon',
                    'dimensions': ['time', 'lat', 'lon']
                },
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'stream': 'ap6',
                    'frequency': 'mon',
                    'dimensions': ['time', 'y', 'x']
                }
            ]
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_dup_',
            delete=False
        ) as f:
            json.dump(variables_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)
            dims = rvl.get_dimensions('tas', 'Amon')
            # Should return the first match
            assert dims == ['time', 'lat', 'lon']
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


class TestGetFrequency:
    """Tests for get_frequency method"""

    def test_get_frequency_existing_variable(self, requested_variables_list):
        """Test getting frequency for an existing variable"""
        freq = requested_variables_list.get_frequency('tas', 'Amon')

        assert freq is not None
        assert freq == 'mon'

    def test_get_frequency_nonexistent_variable(self, requested_variables_list):
        """Test getting frequency for a nonexistent variable"""
        freq = requested_variables_list.get_frequency('nonexistent', 'Amon')

        assert freq is None

    def test_get_frequency_wrong_mip_table(self, requested_variables_list):
        """Test getting frequency with wrong MIP table"""
        freq = requested_variables_list.get_frequency('tas', 'WrongTable')

        assert freq is None

    def test_get_frequency_different_frequencies(self, requested_variables_list):
        """Test getting different frequency values"""
        # Monthly frequency
        freq_mon = requested_variables_list.get_frequency('tas', 'Amon')
        assert freq_mon == 'mon'

        # 6-hourly frequency
        freq_6hr = requested_variables_list.get_frequency('ua', '6hrLev')
        assert freq_6hr == '6hr'

    def test_get_frequency_all_frequency_types(self):
        """Test various frequency types"""
        variables_dict = {
            'requested_variables': [
                {
                    'label': 'var_mon',
                    'miptable': 'Amon',
                    'active': True,
                    'stream': 'ap5',
                    'frequency': 'mon',
                    'dimensions': []
                },
                {
                    'label': 'var_day',
                    'miptable': 'day',
                    'active': True,
                    'stream': 'ap5',
                    'frequency': 'day',
                    'dimensions': []
                },
                {
                    'label': 'var_6hr',
                    'miptable': '6hrLev',
                    'active': True,
                    'stream': 'ap5',
                    'frequency': '6hr',
                    'dimensions': []
                },
                {
                    'label': 'var_3hr',
                    'miptable': '3hr',
                    'active': True,
                    'stream': 'ap5',
                    'frequency': '3hr',
                    'dimensions': []
                }
            ]
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_freq_',
            delete=False
        ) as f:
            json.dump(variables_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)

            assert rvl.get_frequency('var_mon', 'Amon') == 'mon'
            assert rvl.get_frequency('var_day', 'day') == 'day'
            assert rvl.get_frequency('var_6hr', '6hrLev') == '6hr'
            assert rvl.get_frequency('var_3hr', '3hr') == '3hr'
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_get_frequency_duplicate_variables(self):
        """Test get_frequency when there are duplicate variable/table combinations"""
        variables_dict = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'stream': 'ap5',
                    'frequency': 'mon',
                    'dimensions': []
                },
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    'active': True,
                    'stream': 'ap6',
                    'frequency': 'day',
                    'dimensions': []
                }
            ]
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_dup_freq_',
            delete=False
        ) as f:
            json.dump(variables_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)
            freq = rvl.get_frequency('tas', 'Amon')
            # Should return the first match
            assert freq == 'mon'
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


class TestEdgeCases:
    """Tests for edge cases and error handling"""

    def test_empty_requested_variables_list(self):
        """Test with empty requested_variables list"""
        variables_dict = {
            'requested_variables': []
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_empty_',
            delete=False
        ) as f:
            json.dump(variables_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)

            assert rvl.requested_variables == []
            assert rvl.active_variables == []
            assert len(rvl.active_variables_by_mip_table) == 0
            assert rvl.get_dimensions('any', 'any') is None
            assert rvl.get_frequency('any', 'any') is None
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_malformed_json(self):
        """Test with malformed JSON file"""
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_malformed_',
            delete=False
        ) as f:
            f.write('{ "invalid": json content }')
            temp_path = f.name

        try:
            with pytest.raises(json.JSONDecodeError):
                RequestedVariablesList(temp_path)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_variable_missing_required_fields(self):
        """Test with variables missing required fields"""
        variables_dict = {
            'requested_variables': [
                {
                    'label': 'tas',
                    'miptable': 'Amon',
                    # Missing 'active' field
                    'stream': 'ap5'
                }
            ]
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_missing_',
            delete=False
        ) as f:
            json.dump(variables_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)
            # Should raise KeyError when trying to access missing 'active'
            with pytest.raises(KeyError):
                _ = rvl.active_variables
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_stream_without_slash(self, requested_variables_list):
        """Test handling of stream without substream separator"""
        # Variables with stream 'ap5' (no slash) should work
        active_by_table = requested_variables_list.active_variables_by_mip_table

        amon_vars = active_by_table['Amon']
        for label, stream_id, substream in amon_vars:
            if label == 'tas':
                assert stream_id == 'ap5'
                assert substream is None

    def test_unicode_in_metadata(self):
        """Test handling of unicode characters in metadata"""
        variables_dict = {
            'metadata': {
                'author': 'Test User \u2713',  # Unicode checkmark
                'notes': 'Special chars: \u00e9\u00e8\u00e7'  # accented chars
            },
            'requested_variables': []
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_unicode_',
            delete=False,
            encoding='utf-8'
        ) as f:
            json.dump(variables_dict, f, ensure_ascii=False)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)
            assert '\u2713' in rvl.metadata['author']
            assert '\u00e9' in rvl.metadata['notes']
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_large_variable_list(self):
        """Test with a large number of variables"""
        variables_dict = {
            'requested_variables': [
                {
                    'label': f'var_{i}',
                    'miptable': 'Amon',
                    'active': i % 2 == 0,  # Half active, half inactive
                    'stream': 'ap5',
                    'frequency': 'mon',
                    'dimensions': ['time', 'lat', 'lon']
                }
                for i in range(100)
            ]
        }
        checksum = _calculate_checksum(variables_dict)
        variables_dict['checksum'] = checksum

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.json',
            prefix='CMIP6_large_',
            delete=False
        ) as f:
            json.dump(variables_dict, f)
            temp_path = f.name

        try:
            rvl = RequestedVariablesList(temp_path)

            assert len(rvl.requested_variables) == 100
            assert len(rvl.active_variables) == 50
            assert len(rvl.active_variables_by_mip_table['Amon']) == 50
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
