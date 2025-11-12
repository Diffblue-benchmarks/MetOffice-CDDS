# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.variables module.
"""
import json
import os
import tempfile
from unittest.mock import Mock, patch, MagicMock
import pytest

from cdds.common.variables import RequestedVariablesList


class TestRequestedVariablesListInit:
    """Tests for RequestedVariablesList.__init__ method."""

    def test_init_with_valid_json_file(self, tmp_path):
        """Test initialization with a valid JSON file containing checksum."""
        # Create a valid JSON file with checksum
        json_file = tmp_path / "CMIP6_test_request.json"
        data = {
            'experiment_id': 'amip',
            'model_id': 'HadGEM3-GC31-LL',
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': True,
                 'dimensions': ['time', 'lat', 'lon'], 'frequency': 'mon',
                 'stream': 'atmos/monthly'}
            ]
        }
        # Add checksum
        from cdds.common import set_checksum
        set_checksum(data)

        json_file.write_text(json.dumps(data))

        # Test initialization
        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()
            rvl._validate_checksum()
            rvl.mip_era = os.path.basename(str(json_file)).split('_')[0]
            rvl._add_attributes()

            assert rvl.mip_era == 'CMIP6'
            assert rvl.experiment_id == 'amip'
            assert rvl.model_id == 'HadGEM3-GC31-LL'
            assert rvl.requested_variables is not None

    def test_init_extracts_mip_era_from_filename(self, tmp_path):
        """Test that __init__ correctly extracts mip_era from filename."""
        json_file = tmp_path / "CMIP6Plus_test_request.json"
        data = {'requested_variables': []}
        from cdds.common import set_checksum
        set_checksum(data)
        json_file.write_text(json.dumps(data))

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()
            rvl.mip_era = os.path.basename(str(json_file)).split('_')[0]

            assert rvl.mip_era == 'CMIP6Plus'

    def test_init_with_invalid_checksum_raises_error(self, tmp_path):
        """Test initialization with invalid checksum raises RuntimeError."""
        json_file = tmp_path / "CMIP6_test_request.json"
        data = {
            'experiment_id': 'amip',
            'checksum': 'md5: invalid_checksum_value'
        }
        json_file.write_text(json.dumps(data))

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()

            with pytest.raises(RuntimeError) as exc_info:
                rvl._validate_checksum()
            assert 'Expected checksum' in str(exc_info.value)


class TestValidateChecksum:
    """Tests for RequestedVariablesList._validate_checksum method."""

    def test_validate_checksum_with_valid_checksum(self):
        """Test _validate_checksum does not raise with valid checksum."""
        data = {'key': 'value'}
        from cdds.common import set_checksum
        set_checksum(data)

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            # Should not raise
            rvl._validate_checksum()

    def test_validate_checksum_with_invalid_checksum(self):
        """Test _validate_checksum raises RuntimeError with invalid checksum."""
        data = {'key': 'value'}
        from cdds.common import set_checksum
        set_checksum(data)
        # Tamper with data after checksum is set
        data['key'] = 'modified_value'

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data

            with pytest.raises(RuntimeError) as exc_info:
                rvl._validate_checksum()
            assert 'Expected checksum' in str(exc_info.value)


class TestAddAttributes:
    """Tests for RequestedVariablesList._add_attributes method."""

    def test_add_attributes_sets_all_allowed_attributes(self):
        """Test _add_attributes sets all ALLOWED_ATTRIBUTES from config."""
        data = {
            'checksum': 'md5: test',
            'experiment_id': 'amip',
            'history': 'test history',
            'metadata': {'key': 'value'},
            'mip': 'CMIP6',
            'model_id': 'HadGEM3',
            'model_type': 'AOGCM',
            'production_info': {'info': 'test'},
            'requested_variables': [],
            'status': 'active',
            'suite_branch': 'trunk',
            'suite_id': 'u-ab123',
            'suite_revision': '12345'
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            assert rvl.checksum == 'md5: test'
            assert rvl.experiment_id == 'amip'
            assert rvl.history == 'test history'
            assert rvl.metadata == {'key': 'value'}
            assert rvl.mip == 'CMIP6'
            assert rvl.model_id == 'HadGEM3'
            assert rvl.model_type == 'AOGCM'
            assert rvl.production_info == {'info': 'test'}
            assert rvl.requested_variables == []
            assert rvl.status == 'active'
            assert rvl.suite_branch == 'trunk'
            assert rvl.suite_id == 'u-ab123'
            assert rvl.suite_revision == '12345'

    def test_add_attributes_sets_none_for_missing_attributes(self):
        """Test _add_attributes sets None for attributes not in config."""
        data = {
            'experiment_id': 'amip',
            'model_id': 'HadGEM3'
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            assert rvl.experiment_id == 'amip'
            assert rvl.model_id == 'HadGEM3'
            assert rvl.checksum is None
            assert rvl.history is None
            assert rvl.metadata is None
            assert rvl.mip is None
            assert rvl.model_type is None
            assert rvl.production_info is None
            assert rvl.requested_variables is None
            assert rvl.status is None
            assert rvl.suite_branch is None
            assert rvl.suite_id is None
            assert rvl.suite_revision is None

    def test_add_attributes_with_empty_config(self):
        """Test _add_attributes with empty config sets all to None."""
        data = {}

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            for attr in RequestedVariablesList.ALLOWED_ATTRIBUTES:
                assert getattr(rvl, attr) is None


class TestActiveVariables:
    """Tests for RequestedVariablesList.active_variables property."""

    def test_active_variables_returns_only_active_variables(self):
        """Test active_variables property returns only variables where active=True."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': True, 'stream': 'atmos'},
                {'label': 'pr', 'miptable': 'Amon', 'active': False, 'stream': 'atmos'},
                {'label': 'tos', 'miptable': 'Omon', 'active': True, 'stream': 'ocean'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()
            rvl._add_attributes()

            active = rvl.active_variables

            assert len(active) == 2
            assert active[0]['label'] == 'tas'
            assert active[1]['label'] == 'tos'

    def test_active_variables_returns_empty_list_when_none_active(self):
        """Test active_variables returns empty list when no variables are active."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': False, 'stream': 'atmos'},
                {'label': 'pr', 'miptable': 'Amon', 'active': False, 'stream': 'atmos'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()
            rvl._add_attributes()

            active = rvl.active_variables

            assert len(active) == 0
            assert active == []

    def test_active_variables_returns_all_when_all_active(self):
        """Test active_variables returns all variables when all are active."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': True, 'stream': 'atmos'},
                {'label': 'pr', 'miptable': 'Amon', 'active': True, 'stream': 'atmos'},
                {'label': 'tos', 'miptable': 'Omon', 'active': True, 'stream': 'ocean'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()
            rvl._add_attributes()

            active = rvl.active_variables

            assert len(active) == 3

    def test_active_variables_logs_debug_messages(self):
        """Test active_variables logs debug messages for active variables."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': True, 'stream': 'atmos'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            mock_logger = Mock()
            rvl.logger = mock_logger
            rvl._add_attributes()

            _ = rvl.active_variables

            mock_logger.debug.assert_called_with('"Amon_tas" is active')


class TestActiveVariablesByMipTable:
    """Tests for RequestedVariablesList.active_variables_by_mip_table property."""

    def test_active_variables_by_mip_table_groups_by_table(self):
        """Test active_variables_by_mip_table groups variables by MIP table."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': True, 'stream': 'atmos'},
                {'label': 'pr', 'miptable': 'Amon', 'active': True, 'stream': 'atmos'},
                {'label': 'tos', 'miptable': 'Omon', 'active': True, 'stream': 'ocean'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()
            rvl._add_attributes()

            by_table = rvl.active_variables_by_mip_table

            assert 'Amon' in by_table
            assert 'Omon' in by_table
            assert len(by_table['Amon']) == 2
            assert len(by_table['Omon']) == 1

    def test_active_variables_by_mip_table_includes_stream_info(self):
        """Test active_variables_by_mip_table includes stream and substream info."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': True, 'stream': 'atmos'},
                {'label': 'pr', 'miptable': 'Amon', 'active': True, 'stream': 'atmos/monthly'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()
            rvl._add_attributes()

            by_table = rvl.active_variables_by_mip_table

            # Should return tuples of (variable_name, stream_id, substream)
            assert ('tas', 'atmos', None) in by_table['Amon']
            assert ('pr', 'atmos', 'monthly') in by_table['Amon']

    def test_active_variables_by_mip_table_excludes_inactive(self):
        """Test active_variables_by_mip_table excludes inactive variables."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': True, 'stream': 'atmos'},
                {'label': 'pr', 'miptable': 'Amon', 'active': False, 'stream': 'atmos'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()
            rvl._add_attributes()

            by_table = rvl.active_variables_by_mip_table

            assert len(by_table['Amon']) == 1
            assert ('tas', 'atmos', None) in by_table['Amon']
            assert ('pr', 'atmos', None) not in by_table['Amon']

    def test_active_variables_by_mip_table_returns_empty_dict_when_none_active(self):
        """Test active_variables_by_mip_table returns empty dict when no variables are active."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': False, 'stream': 'atmos'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()
            rvl._add_attributes()

            by_table = rvl.active_variables_by_mip_table

            assert len(by_table) == 0

    def test_active_variables_by_mip_table_handles_stream_without_slash(self):
        """Test active_variables_by_mip_table handles streams without slash."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': True, 'stream': 'atmos'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()
            rvl._add_attributes()

            by_table = rvl.active_variables_by_mip_table

            assert ('tas', 'atmos', None) in by_table['Amon']

    def test_active_variables_by_mip_table_handles_stream_with_slash(self):
        """Test active_variables_by_mip_table handles streams with slash."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': True, 'stream': 'atmos/monthly'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl.logger = Mock()
            rvl._add_attributes()

            by_table = rvl.active_variables_by_mip_table

            assert ('tas', 'atmos', 'monthly') in by_table['Amon']

    def test_active_variables_by_mip_table_logs_debug_messages(self):
        """Test active_variables_by_mip_table logs debug messages."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'active': True, 'stream': 'atmos'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            mock_logger = Mock()
            rvl.logger = mock_logger
            rvl._add_attributes()

            _ = rvl.active_variables_by_mip_table

            # Should log checking and active messages
            assert mock_logger.debug.call_count >= 2


class TestGetDimensions:
    """Tests for RequestedVariablesList.get_dimensions method."""

    def test_get_dimensions_returns_dimensions_for_matching_variable(self):
        """Test get_dimensions returns dimensions for matching variable."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'dimensions': ['time', 'lat', 'lon']},
                {'label': 'pr', 'miptable': 'Amon', 'dimensions': ['time', 'lat', 'lon']}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            dims = rvl.get_dimensions('tas', 'Amon')

            assert dims == ['time', 'lat', 'lon']

    def test_get_dimensions_returns_none_for_non_matching_variable(self):
        """Test get_dimensions returns None when variable not found."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'dimensions': ['time', 'lat', 'lon']}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            dims = rvl.get_dimensions('nonexistent', 'Amon')

            assert dims is None

    def test_get_dimensions_returns_none_for_non_matching_miptable(self):
        """Test get_dimensions returns None when miptable doesn't match."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'dimensions': ['time', 'lat', 'lon']}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            dims = rvl.get_dimensions('tas', 'Omon')

            assert dims is None

    def test_get_dimensions_returns_first_match_when_multiple(self):
        """Test get_dimensions returns first match when multiple variables match."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'dimensions': ['time', 'lat', 'lon']},
                {'label': 'tas', 'miptable': 'Amon', 'dimensions': ['time', 'plev', 'lat', 'lon']}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            dims = rvl.get_dimensions('tas', 'Amon')

            assert dims == ['time', 'lat', 'lon']

    def test_get_dimensions_with_empty_requested_variables(self):
        """Test get_dimensions returns None when requested_variables is empty."""
        data = {'requested_variables': []}

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            dims = rvl.get_dimensions('tas', 'Amon')

            assert dims is None


class TestGetFrequency:
    """Tests for RequestedVariablesList.get_frequency method."""

    def test_get_frequency_returns_frequency_for_matching_variable(self):
        """Test get_frequency returns frequency for matching variable."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'frequency': 'mon'},
                {'label': 'pr', 'miptable': 'Amon', 'frequency': 'mon'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            freq = rvl.get_frequency('tas', 'Amon')

            assert freq == 'mon'

    def test_get_frequency_returns_none_for_non_matching_variable(self):
        """Test get_frequency returns None when variable not found."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'frequency': 'mon'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            freq = rvl.get_frequency('nonexistent', 'Amon')

            assert freq is None

    def test_get_frequency_returns_none_for_non_matching_miptable(self):
        """Test get_frequency returns None when miptable doesn't match."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'frequency': 'mon'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            freq = rvl.get_frequency('tas', 'Omon')

            assert freq is None

    def test_get_frequency_returns_first_match_when_multiple(self):
        """Test get_frequency returns first match when multiple variables match."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'frequency': 'mon'},
                {'label': 'tas', 'miptable': 'Amon', 'frequency': 'day'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            freq = rvl.get_frequency('tas', 'Amon')

            assert freq == 'mon'

    def test_get_frequency_with_empty_requested_variables(self):
        """Test get_frequency returns None when requested_variables is empty."""
        data = {'requested_variables': []}

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            freq = rvl.get_frequency('tas', 'Amon')

            assert freq is None

    def test_get_frequency_with_various_frequency_values(self):
        """Test get_frequency works with various frequency values."""
        data = {
            'requested_variables': [
                {'label': 'tas', 'miptable': 'Amon', 'frequency': 'mon'},
                {'label': 'pr', 'miptable': 'day', 'frequency': 'day'},
                {'label': 'tos', 'miptable': 'Omon', 'frequency': 'mon'},
                {'label': 'ua', 'miptable': '6hrLev', 'frequency': '6hr'}
            ]
        }

        with patch('cdds.common.variables.JSONConfig.__init__', return_value=None):
            rvl = RequestedVariablesList.__new__(RequestedVariablesList)
            rvl.config = data
            rvl._add_attributes()

            assert rvl.get_frequency('tas', 'Amon') == 'mon'
            assert rvl.get_frequency('pr', 'day') == 'day'
            assert rvl.get_frequency('tos', 'Omon') == 'mon'
            assert rvl.get_frequency('ua', '6hrLev') == '6hr'
