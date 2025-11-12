# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.common module.
"""
import pytest
import os
import tempfile
import logging
from unittest.mock import Mock, patch, MagicMock, call
from cdds.deprecated.transfer import common, config, drs, state
from cdds.deprecated.config import CDDSConfigGeneral


class TestLoadRabbitMqCredentials:
    """Tests for the load_rabbit_mq_credentials function"""

    def test_load_credentials_file_not_exists(self, tmp_path, monkeypatch):
        """Test load_rabbit_mq_credentials returns False when credentials file does not exist"""
        # Set HOME to a temporary directory without credentials file
        monkeypatch.setenv('HOME', str(tmp_path))

        cfg = Mock()
        cfg._cp = Mock()

        result = common.load_rabbit_mq_credentials(cfg)

        assert result is False
        cfg._cp.read.assert_not_called()

    def test_load_credentials_file_exists_with_correct_permissions(self, tmp_path, monkeypatch):
        """Test load_rabbit_mq_credentials returns True when file exists with correct permissions"""
        # Create credentials file with correct permissions (0o600)
        credentials_file = tmp_path / '.cdds_credentials'
        credentials_file.write_text('[rabbitmq]\nuser=test\npass=secret')
        os.chmod(credentials_file, 0o600)

        monkeypatch.setenv('HOME', str(tmp_path))

        cfg = Mock()
        cfg._cp = Mock()
        cfg._cp.read = Mock(return_value=[str(credentials_file)])

        result = common.load_rabbit_mq_credentials(cfg)

        assert result is True
        cfg._cp.read.assert_called_once_with(str(credentials_file))

    def test_load_credentials_file_exists_with_incorrect_permissions(self, tmp_path, monkeypatch):
        """Test load_rabbit_mq_credentials returns False when file has incorrect permissions"""
        # Create credentials file with incorrect permissions (0o644)
        credentials_file = tmp_path / '.cdds_credentials'
        credentials_file.write_text('[rabbitmq]\nuser=test\npass=secret')
        os.chmod(credentials_file, 0o644)

        monkeypatch.setenv('HOME', str(tmp_path))

        cfg = Mock()
        cfg._cp = Mock()

        result = common.load_rabbit_mq_credentials(cfg)

        assert result is False
        cfg._cp.read.assert_not_called()

    def test_load_credentials_file_group_readable(self, tmp_path, monkeypatch):
        """Test load_rabbit_mq_credentials returns False when file is group-readable"""
        # Create credentials file with group-readable permissions (0o640)
        credentials_file = tmp_path / '.cdds_credentials'
        credentials_file.write_text('[rabbitmq]\nuser=test\npass=secret')
        os.chmod(credentials_file, 0o640)

        monkeypatch.setenv('HOME', str(tmp_path))

        cfg = Mock()
        cfg._cp = Mock()

        result = common.load_rabbit_mq_credentials(cfg)

        assert result is False
        cfg._cp.read.assert_not_called()

    def test_load_credentials_file_world_readable(self, tmp_path, monkeypatch):
        """Test load_rabbit_mq_credentials returns False when file is world-readable"""
        # Create credentials file with world-readable permissions (0o604)
        credentials_file = tmp_path / '.cdds_credentials'
        credentials_file.write_text('[rabbitmq]\nuser=test\npass=secret')
        os.chmod(credentials_file, 0o604)

        monkeypatch.setenv('HOME', str(tmp_path))

        cfg = Mock()
        cfg._cp = Mock()

        result = common.load_rabbit_mq_credentials(cfg)

        assert result is False
        cfg._cp.read.assert_not_called()

    def test_load_credentials_with_owner_write_only(self, tmp_path, monkeypatch):
        """Test load_rabbit_mq_credentials handles owner write-only permissions (0o200)"""
        # Create credentials file with write-only permissions (0o200)
        credentials_file = tmp_path / '.cdds_credentials'
        credentials_file.write_text('[rabbitmq]\nuser=test\npass=secret')
        os.chmod(credentials_file, 0o200)

        monkeypatch.setenv('HOME', str(tmp_path))

        cfg = Mock()
        cfg._cp = Mock()
        cfg._cp.read = Mock(return_value=[str(credentials_file)])

        result = common.load_rabbit_mq_credentials(cfg)

        assert result is True
        cfg._cp.read.assert_called_once()


class TestCfgFromCddsGeneralConfig:
    """Tests for the cfg_from_cdds_general_config function"""

    def test_cfg_from_cdds_general_config_creates_proper_config(self):
        """Test cfg_from_cdds_general_config creates config with correct sections"""
        # Create mock general_config
        general_config = Mock(spec=CDDSConfigGeneral)
        general_config.transfer_facetmaps = {
            'facet1': 'value1',
            'facet2': 'value2'
        }

        # Create mock request
        request = Mock()
        request.metadata.mip_era = 'CMIP6'
        request.metadata.institution_id = 'MOHC'
        request.data.output_mass_root = '/mass/root'
        request.data.output_mass_suffix = 'suffix'

        with patch('cdds.deprecated.transfer.common.log_directory') as mock_log_dir:
            mock_log_dir.return_value = '/log/archive'

            result = common.cfg_from_cdds_general_config(general_config, request)

            assert isinstance(result, config.Config)
            assert result._cp.has_section('CMIP6')
            assert result._cp.has_section('mass')
            assert result._cp.has_section('msg_store')

            # Verify facetmaps were copied
            assert result._cp.get('CMIP6', 'facet1') == 'value1'
            assert result._cp.get('CMIP6', 'facet2') == 'value2'

            # Verify institution_id was set
            assert result._cp.get('CMIP6', 'institution_id') == 'MOHC'

            # Verify mass top_dir was set correctly
            expected_mass_dir = '/mass/root/suffix'
            assert result._cp.get('mass', 'top_dir') == expected_mass_dir

            # Verify msg_store was set
            assert result._cp.get('msg_store', 'top_dir') == '/log/archive'
            mock_log_dir.assert_called_once_with(request, 'archive')

    def test_cfg_from_cdds_general_config_with_different_mip_era(self):
        """Test cfg_from_cdds_general_config works with different MIP eras"""
        general_config = Mock(spec=CDDSConfigGeneral)
        general_config.transfer_facetmaps = {'test': 'value'}

        request = Mock()
        request.metadata.mip_era = 'CMIP5'
        request.metadata.institution_id = 'TEST-INST'
        request.data.output_mass_root = '/test/mass'
        request.data.output_mass_suffix = 'test_suffix'

        with patch('cdds.deprecated.transfer.common.log_directory') as mock_log_dir:
            mock_log_dir.return_value = '/test/log'

            result = common.cfg_from_cdds_general_config(general_config, request)

            assert result._cp.has_section('CMIP5')
            assert result._cp.get('CMIP5', 'test') == 'value'
            assert result._cp.get('CMIP5', 'institution_id') == 'TEST-INST'

    def test_cfg_from_cdds_general_config_with_empty_facetmaps(self):
        """Test cfg_from_cdds_general_config handles empty facetmaps"""
        general_config = Mock(spec=CDDSConfigGeneral)
        general_config.transfer_facetmaps = {}

        request = Mock()
        request.metadata.mip_era = 'TEST'
        request.metadata.institution_id = 'INST'
        request.data.output_mass_root = '/mass'
        request.data.output_mass_suffix = 'suff'

        with patch('cdds.deprecated.transfer.common.log_directory') as mock_log_dir:
            mock_log_dir.return_value = '/log'

            result = common.cfg_from_cdds_general_config(general_config, request)

            assert isinstance(result, config.Config)
            assert result._cp.has_section('TEST')


class TestDrsFacetBuilderFromRequest:
    """Tests for the drs_facet_builder_from_request function"""

    def test_drs_facet_builder_from_request_basic(self):
        """Test drs_facet_builder_from_request creates DataRefSyntax object"""
        # Create mock request
        request = Mock()
        request.metadata.mip_era = 'CMIP6'
        request.flattened_items = {
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        }

        # Create mock config
        cfg = Mock(spec=CDDSConfigGeneral)

        with patch('cdds.deprecated.transfer.common.drs.DataRefSyntax') as mock_drs:
            mock_drs_instance = Mock()
            mock_drs_instance._project_config = {'valid': 'variable|table_id|experiment_id'}
            mock_drs.return_value = mock_drs_instance

            result = common.drs_facet_builder_from_request(request, cfg)

            mock_drs.assert_called_once_with(cfg, 'CMIP6')
            mock_drs_instance.fill_facets_from_dict.assert_called_once()
            call_args = mock_drs_instance.fill_facets_from_dict.call_args[0][0]
            assert 'variable' in call_args
            assert 'table_id' in call_args
            assert 'experiment_id' in call_args

    def test_drs_facet_builder_from_request_filters_invalid_facets(self):
        """Test drs_facet_builder_from_request filters out invalid facets"""
        request = Mock()
        request.metadata.mip_era = 'CMIP6'
        request.flattened_items = {
            'variable': 'tas',
            'table_id': 'Amon',
            'invalid_facet': 'value',
            'another_invalid': 'value2'
        }

        cfg = Mock(spec=CDDSConfigGeneral)

        with patch('cdds.deprecated.transfer.common.drs.DataRefSyntax') as mock_drs:
            mock_drs_instance = Mock()
            mock_drs_instance._project_config = {'valid': 'variable|table_id'}
            mock_drs.return_value = mock_drs_instance

            result = common.drs_facet_builder_from_request(request, cfg)

            call_args = mock_drs_instance.fill_facets_from_dict.call_args[0][0]
            assert 'variable' in call_args
            assert 'table_id' in call_args
            assert 'invalid_facet' not in call_args
            assert 'another_invalid' not in call_args

    def test_drs_facet_builder_from_request_handles_space_in_value(self):
        """Test drs_facet_builder_from_request handles spaces in values by taking first part"""
        request = Mock()
        request.metadata.mip_era = 'CMIP6'
        request.flattened_items = {
            'variable': 'tas with space',
            'table_id': 'Amon',
            'experiment_id': 'historical more text'
        }

        cfg = Mock(spec=CDDSConfigGeneral)

        with patch('cdds.deprecated.transfer.common.drs.DataRefSyntax') as mock_drs:
            mock_drs_instance = Mock()
            mock_drs_instance._project_config = {'valid': 'variable|table_id|experiment_id'}
            mock_drs.return_value = mock_drs_instance

            result = common.drs_facet_builder_from_request(request, cfg)

            call_args = mock_drs_instance.fill_facets_from_dict.call_args[0][0]
            assert call_args['variable'] == 'tas'
            assert call_args['table_id'] == 'Amon'
            assert call_args['experiment_id'] == 'historical'

    def test_drs_facet_builder_from_request_handles_non_string_values(self):
        """Test drs_facet_builder_from_request handles non-string values properly"""
        request = Mock()
        request.metadata.mip_era = 'CMIP6'
        request.flattened_items = {
            'variable': 'tas',
            'table_id': 123,  # integer value
            'experiment_id': ['list', 'value']  # list value
        }

        cfg = Mock(spec=CDDSConfigGeneral)

        with patch('cdds.deprecated.transfer.common.drs.DataRefSyntax') as mock_drs:
            mock_drs_instance = Mock()
            mock_drs_instance._project_config = {'valid': 'variable|table_id|experiment_id'}
            mock_drs.return_value = mock_drs_instance

            result = common.drs_facet_builder_from_request(request, cfg)

            call_args = mock_drs_instance.fill_facets_from_dict.call_args[0][0]
            # Non-string values should pass through unchanged
            assert call_args['variable'] == 'tas'
            assert call_args['table_id'] == 123
            assert call_args['experiment_id'] == ['list', 'value']


class TestLogFilesets:
    """Tests for the log_filesets function"""

    def test_log_filesets_with_single_fileset(self, caplog):
        """Test log_filesets logs information about a single fileset"""
        # Create mock filesets
        filesets = Mock()

        # Create a mock DRS facet builder with files
        mock_drs = Mock()
        mock_drs._files = ['file1.nc', 'file2.nc', 'file3.nc']

        filesets._atoms = {
            'dataset_id_1': {
                'tas': mock_drs
            }
        }

        with caplog.at_level(logging.INFO):
            common.log_filesets(filesets)

        # Check that logging occurred with expected content
        assert 'Found "1" filesets' in caplog.text
        assert 'dataset_id_1' in caplog.text
        assert 'tas' in caplog.text
        assert 'file1.nc' in caplog.text
        assert 'file2.nc' in caplog.text
        assert 'file3.nc' in caplog.text

    def test_log_filesets_with_multiple_filesets(self, caplog):
        """Test log_filesets logs information about multiple filesets"""
        filesets = Mock()

        mock_drs1 = Mock()
        mock_drs1._files = ['file1.nc']

        mock_drs2 = Mock()
        mock_drs2._files = ['file2.nc', 'file3.nc']

        mock_drs3 = Mock()
        mock_drs3._files = ['file4.nc']

        filesets._atoms = {
            'dataset_id_1': {
                'tas': mock_drs1,
                'pr': mock_drs2
            },
            'dataset_id_2': {
                'uas': mock_drs3
            }
        }

        with caplog.at_level(logging.INFO):
            common.log_filesets(filesets)

        assert 'Found "3" filesets' in caplog.text
        assert 'dataset_id_1' in caplog.text
        assert 'dataset_id_2' in caplog.text
        assert 'tas' in caplog.text
        assert 'pr' in caplog.text
        assert 'uas' in caplog.text

    def test_log_filesets_with_empty_filesets(self, caplog):
        """Test log_filesets handles empty filesets collection"""
        filesets = Mock()
        filesets._atoms = {}

        with caplog.at_level(logging.INFO):
            common.log_filesets(filesets)

        assert 'Found "0" filesets' in caplog.text

    def test_log_filesets_with_empty_file_list(self, caplog):
        """Test log_filesets handles fileset with no files"""
        filesets = Mock()

        mock_drs = Mock()
        mock_drs._files = []

        filesets._atoms = {
            'dataset_id_1': {
                'tas': mock_drs
            }
        }

        with caplog.at_level(logging.INFO):
            common.log_filesets(filesets)

        assert 'Found "1" filesets' in caplog.text
        assert 'dataset_id_1' in caplog.text
        assert 'tas' in caplog.text


class TestFindLocal:
    """Tests for the find_local function"""

    def test_find_local_success(self, tmp_path):
        """Test find_local successfully finds local files"""
        # Create a temporary directory structure
        local_dir = tmp_path / "local" / "data"
        local_dir.mkdir(parents=True)
        (local_dir / "file1.nc").touch()
        (local_dir / "file2.nc").touch()

        # Create mocks
        drs_fixed_facet_builder = Mock()
        transfer_service = Mock()
        transfer_service._local_path_to_facet = Mock(return_value=str(local_dir))

        # Create mock return value
        mock_local_collection = Mock()
        mock_local_collection.get_drs_facet_builder_list = Mock(return_value=['file1', 'file2'])
        transfer_service.find_local_facets = Mock(return_value=mock_local_collection)

        result = common.find_local(str(tmp_path), drs_fixed_facet_builder, transfer_service)

        assert result == mock_local_collection
        transfer_service._local_path_to_facet.assert_called_once_with(str(tmp_path), drs_fixed_facet_builder)
        transfer_service.find_local_facets.assert_called_once_with(str(tmp_path), drs_fixed_facet_builder)

    def test_find_local_raises_error_when_directory_not_exists(self):
        """Test find_local raises RuntimeError when local directory does not exist"""
        drs_fixed_facet_builder = Mock()
        transfer_service = Mock()
        transfer_service._local_path_to_facet = Mock(return_value='/nonexistent/path')

        with pytest.raises(RuntimeError) as exc_info:
            common.find_local('/some/path', drs_fixed_facet_builder, transfer_service)

        assert 'Local directory "/nonexistent/path" does not exist' in str(exc_info.value)

    def test_find_local_raises_error_when_no_files_found(self, tmp_path):
        """Test find_local raises RuntimeError when no files are found"""
        local_dir = tmp_path / "local" / "data"
        local_dir.mkdir(parents=True)

        drs_fixed_facet_builder = Mock()
        transfer_service = Mock()
        transfer_service._local_path_to_facet = Mock(return_value=str(local_dir))

        # Return empty collection
        mock_local_collection = Mock()
        mock_local_collection.get_drs_facet_builder_list = Mock(return_value=[])
        transfer_service.find_local_facets = Mock(return_value=mock_local_collection)

        with pytest.raises(RuntimeError) as exc_info:
            common.find_local(str(tmp_path), drs_fixed_facet_builder, transfer_service)

        assert 'Found no files with facets matching this request' in str(exc_info.value)

    def test_find_local_logs_search_directory(self, tmp_path, caplog):
        """Test find_local logs the directory being searched"""
        local_dir = tmp_path / "local" / "data"
        local_dir.mkdir(parents=True)

        drs_fixed_facet_builder = Mock()
        transfer_service = Mock()
        transfer_service._local_path_to_facet = Mock(return_value=str(local_dir))

        mock_local_collection = Mock()
        mock_local_collection.get_drs_facet_builder_list = Mock(return_value=['file1'])
        transfer_service.find_local_facets = Mock(return_value=mock_local_collection)

        with caplog.at_level(logging.INFO):
            result = common.find_local(str(tmp_path), drs_fixed_facet_builder, transfer_service)

        assert f'Searching "{local_dir}" for files' in caplog.text
        assert 'Found "1" local files' in caplog.text


class TestFindMass:
    """Tests for the find_mass function"""

    def test_find_mass_success(self):
        """Test find_mass successfully finds files in MASS"""
        drs_fixed_facet_builder = Mock()
        transfer_service = Mock()

        # Create mock return value
        mock_mass_collection = Mock()
        mock_mass_collection.get_drs_facet_builder_list = Mock(return_value=['file1', 'file2', 'file3'])
        transfer_service.find_mass_facets = Mock(return_value=mock_mass_collection)

        result = common.find_mass(drs_fixed_facet_builder, 'embargoed', transfer_service)

        assert result == mock_mass_collection
        # Verify that state.make_state was called with correct argument
        transfer_service.find_mass_facets.assert_called_once()
        call_args = transfer_service.find_mass_facets.call_args[0]
        assert call_args[0] == drs_fixed_facet_builder
        # Second argument should be a state object

    def test_find_mass_raises_error_when_no_files_found(self):
        """Test find_mass raises RuntimeError when no matching facets are found"""
        drs_fixed_facet_builder = Mock()
        transfer_service = Mock()

        # Return empty collection
        mock_mass_collection = Mock()
        mock_mass_collection.get_drs_facet_builder_list = Mock(return_value=[])
        transfer_service.find_mass_facets = Mock(return_value=mock_mass_collection)

        with pytest.raises(RuntimeError) as exc_info:
            common.find_mass(drs_fixed_facet_builder, 'available', transfer_service)

        assert 'Found no matching facets' in str(exc_info.value)

    def test_find_mass_with_different_states(self):
        """Test find_mass works with different state values"""
        drs_fixed_facet_builder = Mock()
        transfer_service = Mock()

        mock_mass_collection = Mock()
        mock_mass_collection.get_drs_facet_builder_list = Mock(return_value=['file1'])
        transfer_service.find_mass_facets = Mock(return_value=mock_mass_collection)

        for test_state in ['embargoed', 'available', 'withdrawn', 'superseded']:
            transfer_service.find_mass_facets.reset_mock()

            result = common.find_mass(drs_fixed_facet_builder, test_state, transfer_service)

            assert result == mock_mass_collection
            transfer_service.find_mass_facets.assert_called_once()

    def test_find_mass_passes_state_object_to_service(self):
        """Test find_mass converts state string to state object"""
        drs_fixed_facet_builder = Mock()
        transfer_service = Mock()

        mock_mass_collection = Mock()
        mock_mass_collection.get_drs_facet_builder_list = Mock(return_value=['file1'])
        transfer_service.find_mass_facets = Mock(return_value=mock_mass_collection)

        with patch('cdds.deprecated.transfer.common.state.make_state') as mock_make_state:
            mock_state_obj = Mock()
            mock_make_state.return_value = mock_state_obj

            result = common.find_mass(drs_fixed_facet_builder, 'embargoed', transfer_service)

            mock_make_state.assert_called_once_with('embargoed')
            transfer_service.find_mass_facets.assert_called_once_with(drs_fixed_facet_builder, mock_state_obj)
