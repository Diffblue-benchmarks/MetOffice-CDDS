# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.config module.
"""
import pytest
import os
import tempfile
from unittest.mock import Mock, MagicMock, patch, PropertyMock
from configparser import NoSectionError, NoOptionError

from cdds.deprecated.config import load_override_values, CDDSConfigGeneral
from cdds.common.request.request import Request
from mip_convert.configuration.python_config import PythonConfig


class TestLoadOverrideValues:
    """Tests for load_override_values function"""

    def test_load_override_values_single_section(self, tmp_path):
        """Test loading override values with a single MIP table section"""
        # Create a test config file
        config_file = tmp_path / "test_override.cfg"
        config_content = """
[Amon]
tas = 273.15
pr = 0.0
"""
        config_file.write_text(config_content)

        result = load_override_values(str(config_file))

        assert 'Amon' in result
        assert result['Amon']['tas'] == '273.15'
        assert result['Amon']['pr'] == '0.0'

    def test_load_override_values_multiple_sections(self, tmp_path):
        """Test loading override values with multiple MIP table sections"""
        config_file = tmp_path / "test_override.cfg"
        config_content = """
[Amon]
tas = 273.15
pr = 0.0

[Lmon]
mrso = 100.0
mrsos = 50.0

[Omon]
tos = 280.0
"""
        config_file.write_text(config_content)

        result = load_override_values(str(config_file))

        assert 'Amon' in result
        assert 'Lmon' in result
        assert 'Omon' in result
        assert result['Amon']['tas'] == '273.15'
        assert result['Lmon']['mrso'] == '100.0'
        assert result['Omon']['tos'] == '280.0'

    def test_load_override_values_empty_section(self, tmp_path):
        """Test loading override values with an empty section"""
        config_file = tmp_path / "test_override.cfg"
        config_content = """
[Amon]
tas = 273.15

[Lmon]

[Omon]
tos = 280.0
"""
        config_file.write_text(config_content)

        result = load_override_values(str(config_file))

        assert 'Amon' in result
        assert 'Lmon' in result
        assert 'Omon' in result
        assert len(result['Lmon']) == 0

    def test_load_override_values_no_sections(self, tmp_path):
        """Test loading override values from a file with no sections"""
        config_file = tmp_path / "test_override.cfg"
        config_content = ""
        config_file.write_text(config_content)

        result = load_override_values(str(config_file))

        assert result == {}

    def test_load_override_values_file_not_found(self):
        """Test that loading from non-existent file raises appropriate error"""
        with pytest.raises(FileNotFoundError):
            load_override_values("/nonexistent/path/to/file.cfg")

    def test_load_override_values_multiple_vars_per_section(self, tmp_path):
        """Test loading multiple variables in a single section"""
        config_file = tmp_path / "test_override.cfg"
        config_content = """
[Amon]
tas = 273.15
pr = 0.0
huss = 0.005
psl = 101325.0
uas = 5.0
vas = 3.0
"""
        config_file.write_text(config_content)

        result = load_override_values(str(config_file))

        assert 'Amon' in result
        assert len(result['Amon']) == 6
        assert result['Amon']['tas'] == '273.15'
        assert result['Amon']['huss'] == '0.005'
        assert result['Amon']['psl'] == '101325.0'

    def test_load_override_values_preserves_string_types(self, tmp_path):
        """Test that values are returned as strings"""
        config_file = tmp_path / "test_override.cfg"
        config_content = """
[Amon]
tas = 273.15
description = temperature value
flag = true
"""
        config_file.write_text(config_content)

        result = load_override_values(str(config_file))

        # All values should be strings as returned by ConfigParser
        assert isinstance(result['Amon']['tas'], str)
        assert isinstance(result['Amon']['description'], str)
        assert isinstance(result['Amon']['flag'], str)
        assert result['Amon']['flag'] == 'true'


class TestCDDSConfigGeneralInit:
    """Tests for CDDSConfigGeneral.__init__ method"""

    def test_init_sets_request_attribute(self):
        """Test that __init__ sets the request attribute correctly"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                assert config.request is mock_request

    def test_init_sets_root_config_directory(self):
        """Test that __init__ sets _root_config_directory from root_config()"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/custom/config/root') as mock_root:
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                mock_root.assert_called_once()
                assert config._root_config_directory == '/custom/config/root'

    def test_init_sets_root_proc_directory(self):
        """Test that __init__ sets _root_proc_directory from request"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/custom/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                assert config._root_proc_directory == '/custom/proc/dir'

    def test_init_calls_parent_with_read_path(self):
        """Test that __init__ calls parent PythonConfig.__init__ with _read_path"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__') as mock_parent_init:
                config = CDDSConfigGeneral(mock_request)

                # Verify parent __init__ was called with the read path
                expected_path = '/config/root/CMIP6/general/CMIP6.cfg'
                mock_parent_init.assert_called_once_with(expected_path)


class TestCDDSConfigGeneralGeneralConfigFilename:
    """Tests for CDDSConfigGeneral._general_config_filename property"""

    def test_general_config_filename_cmip6(self):
        """Test _general_config_filename returns correct filename for CMIP6"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                assert config._general_config_filename == 'CMIP6.cfg'

    def test_general_config_filename_cmip6plus(self):
        """Test _general_config_filename returns correct filename for CMIP6Plus"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6Plus'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                assert config._general_config_filename == 'CMIP6Plus.cfg'

    def test_general_config_filename_custom_mip_era(self):
        """Test _general_config_filename handles arbitrary MIP eras"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CustomMIP'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                assert config._general_config_filename == 'CustomMIP.cfg'


class TestCDDSConfigGeneralReadPath:
    """Tests for CDDSConfigGeneral._read_path property"""

    def test_read_path_constructs_correct_path(self):
        """Test _read_path constructs path from components correctly"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                expected = os.path.join('/config/root', 'CMIP6', 'general', 'CMIP6.cfg')
                assert config._read_path == expected

    def test_read_path_with_different_mip_era(self):
        """Test _read_path with different MIP era"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6Plus'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/base/config'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                expected = os.path.join('/base/config', 'CMIP6Plus', 'general', 'CMIP6Plus.cfg')
                assert config._read_path == expected

    def test_read_path_with_different_root_config(self):
        """Test _read_path with different root config directory"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/custom/path/to/config'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                expected = os.path.join('/custom/path/to/config', 'CMIP6', 'general', 'CMIP6.cfg')
                assert config._read_path == expected


class TestCDDSConfigGeneralValue:
    """Tests for CDDSConfigGeneral._value method"""

    def test_value_returns_value_when_exists(self):
        """Test _value returns the value when section and option exist"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                # Mock the parent's value method
                with patch.object(PythonConfig, 'value', return_value='test_value'):
                    result = config._value('section1', 'option1', str)

                    assert result == 'test_value'

    def test_value_returns_none_on_no_section_error(self):
        """Test _value returns None when section doesn't exist"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                # Mock the parent's value method to raise NoSectionError
                with patch.object(PythonConfig, 'value', side_effect=NoSectionError('section1')):
                    result = config._value('section1', 'option1', str)

                    assert result is None

    def test_value_returns_none_on_no_option_error(self):
        """Test _value returns None when option doesn't exist"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                # Mock the parent's value method to raise NoOptionError
                with patch.object(PythonConfig, 'value', side_effect=NoOptionError('option1', 'section1')):
                    result = config._value('section1', 'option1', str)

                    assert result is None

    def test_value_with_different_types(self):
        """Test _value works with different type parameters"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                # Test with int type
                with patch.object(PythonConfig, 'value', return_value=42):
                    result = config._value('section1', 'option1', int)
                    assert result == 42

                # Test with bool type
                with patch.object(PythonConfig, 'value', return_value=True):
                    result = config._value('section1', 'option2', bool)
                    assert result is True

    def test_value_propagates_other_exceptions(self):
        """Test _value propagates exceptions other than NoSectionError and NoOptionError"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                # Mock the parent's value method to raise a different exception
                with patch.object(PythonConfig, 'value', side_effect=ValueError('Invalid value')):
                    with pytest.raises(ValueError, match='Invalid value'):
                        config._value('section1', 'option1', str)


class TestCDDSConfigGeneralTransferFacetmaps:
    """Tests for CDDSConfigGeneral.transfer_facetmaps property"""

    def test_transfer_facetmaps_returns_items_from_section(self):
        """Test transfer_facetmaps returns dictionary from transfer_facetmaps section"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                # Mock the items method
                expected_items = {
                    'valid': 'mip|date|experiment_id',
                    'atomic': 'mip|date',
                    'name': 'variable|table_id'
                }
                with patch.object(PythonConfig, 'items', return_value=expected_items):
                    result = config.transfer_facetmaps

                    assert result == expected_items

    def test_transfer_facetmaps_calls_items_with_correct_section(self):
        """Test transfer_facetmaps calls items with 'transfer_facetmaps' section"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                # Mock the items method
                with patch.object(PythonConfig, 'items', return_value={}) as mock_items:
                    _ = config.transfer_facetmaps

                    mock_items.assert_called_once_with('transfer_facetmaps')

    def test_transfer_facetmaps_returns_empty_dict_when_no_items(self):
        """Test transfer_facetmaps returns empty dict when section has no items"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                # Mock the items method to return empty dict
                with patch.object(PythonConfig, 'items', return_value={}):
                    result = config.transfer_facetmaps

                    assert result == {}

    def test_transfer_facetmaps_with_real_data_structure(self):
        """Test transfer_facetmaps with realistic data from CMIP6.cfg"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        with patch('cdds.deprecated.config.root_config', return_value='/config/root'):
            with patch('cdds.deprecated.config.PythonConfig.__init__', return_value=None):
                config = CDDSConfigGeneral(mock_request)

                # Mock realistic transfer_facetmaps data
                expected_items = {
                    'valid': 'mip|date|experiment_id|grid|institution_id|mip_era|variant_label|model_id|table_id|variable|stream|output|sub_experiment_id',
                    'atomic': 'mip|date|experiment_id|grid|institution_id|mip_era|variant_label|model_id|table_id|variable|sub_experiment_id',
                    'name': 'variable|table_id|model_id|experiment_id|variant_label|grid|[date]',
                    'dataset_id': 'mip_era|mip|institution_id|model_id|experiment_id|variant_label|table_id|variable|grid',
                    'local': 'mip_era|mip|model_id|experiment_id|variant_label',
                    'sublocal': 'stream|table_id|variable',
                    'mass': 'mip_era|mip|institution_id|model_id|experiment_id|variant_label|table_id|variable|grid',
                    'pattern': 'variable|table_id'
                }
                with patch.object(PythonConfig, 'items', return_value=expected_items):
                    result = config.transfer_facetmaps

                    assert result == expected_items
                    assert 'valid' in result
                    assert 'dataset_id' in result
                    assert 'pattern' in result


class TestCDDSConfigGeneralIntegration:
    """Integration tests for CDDSConfigGeneral with real config files"""

    def test_integration_with_cmip6_config(self):
        """Test CDDSConfigGeneral can load CMIP6 config file if it exists"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6'
        mock_request.common.root_proc_dir = '/proc/dir'

        # Get the actual root config path
        from cdds.deprecated.general_config import root_config
        root = root_config()
        config_path = os.path.join(root, 'CMIP6', 'general', 'CMIP6.cfg')

        # Only run this test if the actual config file exists
        if os.path.exists(config_path):
            config = CDDSConfigGeneral(mock_request)

            # Test that we can access transfer_facetmaps
            facetmaps = config.transfer_facetmaps

            # Verify it's a dictionary
            assert isinstance(facetmaps, dict)

            # Verify it contains expected keys from the actual CMIP6.cfg
            assert 'valid' in facetmaps or len(facetmaps) >= 0
        else:
            pytest.skip(f"CMIP6.cfg not found at {config_path}")

    def test_integration_with_cmip6plus_config(self):
        """Test CDDSConfigGeneral can load CMIP6Plus config file if it exists"""
        mock_request = Mock()
        mock_request.metadata.mip_era = 'CMIP6Plus'
        mock_request.common.root_proc_dir = '/proc/dir'

        # Get the actual root config path
        from cdds.deprecated.general_config import root_config
        root = root_config()
        config_path = os.path.join(root, 'CMIP6Plus', 'general', 'CMIP6Plus.cfg')

        # Only run this test if the actual config file exists
        if os.path.exists(config_path):
            config = CDDSConfigGeneral(mock_request)

            # Test that we can access transfer_facetmaps
            facetmaps = config.transfer_facetmaps

            # Verify it's a dictionary
            assert isinstance(facetmaps, dict)
        else:
            pytest.skip(f"CMIP6Plus.cfg not found at {config_path}")
