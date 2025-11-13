# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.request_transform.request_transform.transform_request function.
"""
import json
import os
import tempfile
import pytest
from unittest.mock import Mock, patch, MagicMock, call, ANY

from cdds.request_transform.request_transform import transform_request


class TestTransformRequest:
    """Tests for transform_request function."""

    @pytest.fixture
    def minimal_request_json_no_parent(self):
        """Fixture providing minimal valid request JSON data with no parent."""
        return {
            'mip_era': 'CMIP6',
            'branch_method': 'no parent',
            'child_base_date': '1850-01-01T00:00:00Z',
            'calendar': 'gregorian',
            'experiment_id': 'historical',
            'institution_id': 'MOHC',
            'license': 'Test License',
            'mip': 'CMIP',
            'sub_experiment_id': 'none',
            'variant_label': 'r1i1p1f1',
            'model_id': 'HadGEM3-GC31-LL',
            'model_type': 'AOGCM',
            'mip_table_dir': '/path/to/mip_tables',
            'package': 'test_package',
            'request_id': 'test_request_001',
            'suite_id': 'u-ab123',
            'run_bounds': '1850-01-01T00:00:00Z 1851-01-01T00:00:00Z',
            'atmos_timestep': '1200'
        }

    @pytest.fixture
    def minimal_request_json_with_parent(self):
        """Fixture providing minimal valid request JSON data with parent."""
        return {
            'mip_era': 'CMIP6',
            'branch_method': 'standard',
            'branch_date_in_child': '1850-01-01T00:00:00Z',
            'branch_date_in_parent': '1850-01-01T00:00:00Z',
            'child_base_date': '1850-01-01T00:00:00Z',
            'parent_base_date': '1850-01-01T00:00:00Z',
            'parent_time_units': 'days since 1850-01-01',
            'calendar': 'gregorian',
            'experiment_id': 'historical',
            'institution_id': 'MOHC',
            'license': 'Test License',
            'mip': 'CMIP',
            'parent_experiment_id': 'piControl',
            'parent_mip': 'CMIP',
            'parent_mip_era': 'CMIP6',
            'parent_model_id': 'HadGEM3-GC31-LL',
            'parent_variant_label': 'r1i1p1f1',
            'sub_experiment_id': 'none',
            'variant_label': 'r1i1p1f1',
            'model_id': 'HadGEM3-GC31-LL',
            'model_type': 'AOGCM',
            'mip_table_dir': '/path/to/mip_tables',
            'package': 'test_package',
            'request_id': 'test_request_002',
            'suite_id': 'u-ab124',
            'run_bounds': '1850-01-01T00:00:00Z 1851-01-01T00:00:00Z',
            'atmos_timestep': '1200'
        }

    @pytest.fixture
    def mock_env_vars(self):
        """Mock environment variables needed by transform_request."""
        with patch.dict(os.environ, {
            'CDDS_ETC': '/mock/cdds/etc'
        }):
            yield

    @pytest.fixture(autouse=True)
    def mock_validation(self):
        """Mock validation functions to avoid file system checks."""
        with patch('cdds.common.request.common_section.validate_common_section'):
            yield

    @patch('cdds.request_transform.request_transform.Request.write')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_no_parent_basic(
        self, mock_read_json, mock_load_plugin, mock_write,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request with no parent branch method."""
        # Setup
        mock_read_json.return_value = minimal_request_json_no_parent

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify
        mock_read_json.assert_called_once_with('/fake/input.json')
        mock_load_plugin.assert_called_once_with('CMIP6', '', '')

        # Verify write was called with the output path
        mock_write.assert_called_once_with('/fake/output.cfg')

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_with_parent_branch_method(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_with_parent, mock_env_vars
    ):
        """Test transform_request with parent branch method."""
        # Setup
        mock_read_json.return_value = minimal_request_json_with_parent
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify
        mock_read_json.assert_called_once_with('/fake/input.json')
        mock_load_plugin.assert_called_once_with('CMIP6', '', '')

        # Verify Request was created with metadata containing parent info
        assert mock_request_class.called
        call_args = mock_request_class.call_args
        metadata = call_args[1]['metadata']
        assert metadata.parent_experiment_id == 'piControl'
        assert metadata.parent_mip == 'CMIP'
        assert metadata.branch_method == 'standard'

    @patch('cdds.request_transform.request_transform.Request.write')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_with_external_plugin(
        self, mock_read_json, mock_load_plugin, mock_write,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request with external plugin specified."""
        # Setup
        json_data = minimal_request_json_no_parent.copy()
        json_data['external_plugin'] = 'my_plugin'
        json_data['external_plugin_location'] = '/path/to/plugin'
        mock_read_json.return_value = json_data

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify load_plugin was called with external plugin info
        mock_load_plugin.assert_called_once_with('CMIP6', 'my_plugin', '/path/to/plugin')

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_with_streams(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request with multiple streams."""
        # Setup
        json_data = minimal_request_json_no_parent.copy()
        json_data['run_bounds_for_stream_ap1'] = '1850-01-01T00:00:00Z 1851-01-01T00:00:00Z'
        json_data['run_bounds_for_stream_ap2'] = '1850-01-01T00:00:00Z 1851-01-01T00:00:00Z'
        mock_read_json.return_value = json_data
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify streams were extracted
        call_args = mock_request_class.call_args
        data_section = call_args[1]['data']
        assert 'ap1' in data_section.streams
        assert 'ap2' in data_section.streams

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_with_mass_data_class(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request with custom mass_data_class."""
        # Setup
        json_data = minimal_request_json_no_parent.copy()
        json_data['mass_data_class'] = 'custom_class'
        mock_read_json.return_value = json_data
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify mass_data_class was set correctly
        call_args = mock_request_class.call_args
        data_section = call_args[1]['data']
        assert data_section.mass_data_class == 'custom_class'

    @patch('cdds.request_transform.request_transform.Request.write')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_missing_required_field_raises_error(
        self, mock_read_json, mock_load_plugin, mock_write, mock_env_vars
    ):
        """Test transform_request raises error when required field is missing."""
        # Setup - missing 'mip_era'
        json_data = {
            'branch_method': 'no parent',
            'calendar': 'gregorian'
        }
        mock_read_json.return_value = json_data

        # Execute and verify
        with pytest.raises(KeyError):
            transform_request('/fake/input.json', '/fake/output.cfg')

    @patch('cdds.request_transform.request_transform.Request.write')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_invalid_run_bounds_format(
        self, mock_read_json, mock_load_plugin, mock_write,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request with invalid run_bounds format."""
        # Setup - run_bounds with only one date
        json_data = minimal_request_json_no_parent.copy()
        json_data['run_bounds'] = '1850-01-01T00:00:00Z'
        mock_read_json.return_value = json_data

        # Execute and verify
        with pytest.raises(ValueError):
            transform_request('/fake/input.json', '/fake/output.cfg')

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_atmos_timestep_conversion(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request converts atmos_timestep to integer."""
        # Setup
        json_data = minimal_request_json_no_parent.copy()
        json_data['atmos_timestep'] = '3600'
        mock_read_json.return_value = json_data
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify atmos_timestep was converted to int
        call_args = mock_request_class.call_args
        misc_section = call_args[1]['misc']
        assert misc_section.atmos_timestep == 3600
        assert isinstance(misc_section.atmos_timestep, int)

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_data_version_set_to_space(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request sets data_version to single space."""
        # Setup
        mock_read_json.return_value = minimal_request_json_no_parent
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify data_version is set to a single space to avoid default
        call_args = mock_request_class.call_args
        data_section = call_args[1]['data']
        assert data_section.data_version == ' '

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_common_section_defaults(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request sets common section with correct defaults."""
        # Setup
        mock_read_json.return_value = minimal_request_json_no_parent
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify common section defaults
        call_args = mock_request_class.call_args
        common_section = call_args[1]['common']
        assert common_section.mode == 'strict'
        assert common_section.simulation is False
        assert common_section.log_level == 'INFO'
        assert common_section.standard_names_version == 'latest'

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_conversion_section_defaults(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request sets conversion section with correct defaults."""
        # Setup
        mock_read_json.return_value = minimal_request_json_no_parent
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify conversion section defaults
        call_args = mock_request_class.call_args
        conversion_section = call_args[1]['conversion']
        assert conversion_section.skip_extract is False
        assert conversion_section.skip_configure is False
        assert conversion_section.skip_qc is False
        assert conversion_section.skip_archive is False
        assert conversion_section.no_email_notifications is True

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_default_mass_data_class(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request uses default mass_data_class if not provided."""
        # Setup - no mass_data_class
        mock_read_json.return_value = minimal_request_json_no_parent
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify default mass_data_class is 'crum'
        call_args = mock_request_class.call_args
        data_section = call_args[1]['data']
        assert data_section.mass_data_class == 'crum'

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_default_suite_branch(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request uses default suite_branch if not provided."""
        # Setup - no suite_branch
        mock_read_json.return_value = minimal_request_json_no_parent
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify default suite_branch is 'cdds'
        call_args = mock_request_class.call_args
        data_section = call_args[1]['data']
        assert data_section.model_workflow_branch == 'cdds'

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_workflow_basename_from_request_id(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request sets workflow_basename from request_id."""
        # Setup
        mock_read_json.return_value = minimal_request_json_no_parent
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify workflow_basename matches request_id
        call_args = mock_request_class.call_args
        common_section = call_args[1]['common']
        assert common_section.workflow_basename == 'test_request_001'

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_empty_global_attributes(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request with missing global_attributes."""
        # Setup - no global_attributes
        mock_read_json.return_value = minimal_request_json_no_parent
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify attributes section created with empty dict
        call_args = mock_request_class.call_args
        attributes_section = call_args[1]['netcdf_global_attributes']
        assert attributes_section.attributes == {}

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_no_parent_metadata_fields(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request creates metadata without parent fields when branch_method is 'no parent'."""
        # Setup
        mock_read_json.return_value = minimal_request_json_no_parent
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify metadata section created without parent fields
        call_args = mock_request_class.call_args
        metadata = call_args[1]['metadata']
        assert metadata.branch_method == 'no parent'
        assert metadata.experiment_id == 'historical'
        assert metadata.variant_label == 'r1i1p1f1'
        # When 'no parent' is specified, parent fields have default values (None or empty string)
        # This verifies the code uses the correct constructor for MetadataSection
        assert metadata.parent_experiment_id == '' or metadata.parent_experiment_id is None
        assert metadata.parent_base_date is None

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_suite_id_to_model_workflow_id(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent, mock_env_vars
    ):
        """Test transform_request maps suite_id to model_workflow_id."""
        # Setup
        mock_read_json.return_value = minimal_request_json_no_parent
        mock_request_instance = Mock()
        mock_request_class.return_value = mock_request_instance

        # Execute
        transform_request('/fake/input.json', '/fake/output.cfg')

        # Verify suite_id mapped to model_workflow_id
        call_args = mock_request_class.call_args
        data_section = call_args[1]['data']
        assert data_section.model_workflow_id == 'u-ab123'

    @patch('cdds.request_transform.request_transform.Request')
    @patch('cdds.request_transform.request_transform.load_plugin')
    @patch('cdds.request_transform.request_transform.read_json')
    def test_transform_request_paths_use_cdds_etc_env_var(
        self, mock_read_json, mock_load_plugin, mock_request_class,
        minimal_request_json_no_parent
    ):
        """Test transform_request uses CDDS_ETC environment variable for paths."""
        # Setup
        test_cdds_etc = '/custom/cdds/etc'
        with patch.dict(os.environ, {'CDDS_ETC': test_cdds_etc}):
            mock_read_json.return_value = minimal_request_json_no_parent
            mock_request_instance = Mock()
            mock_request_class.return_value = mock_request_instance

            # Execute
            transform_request('/fake/input.json', '/fake/output.cfg')

            # Verify paths contain CDDS_ETC
            call_args = mock_request_class.call_args
            common_section = call_args[1]['common']
            assert test_cdds_etc in common_section.root_ancil_dir
            assert test_cdds_etc in common_section.root_hybrid_heights_dir
            assert test_cdds_etc in common_section.standard_names_dir
