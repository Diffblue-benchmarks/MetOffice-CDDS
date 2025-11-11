# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.grids module.
"""
import pytest
from unittest.mock import Mock, patch

from cdds.common.grids import Grid, retrieve_grid_objects, retrieve_grid_info
from cdds.common.plugins.grid import GridType


class TestGridInit:
    """Tests for Grid.__init__ method"""

    @patch('cdds.common.grids.PluginStore')
    def test_init_with_atmos_native_grid(self, mock_plugin_store):
        """Test Grid initialization with atmosphere native grid."""
        # Setup mocks
        mock_plugin = Mock()
        mock_grid_labels = Mock()
        mock_grid_info = Mock()

        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        # Create Grid instance
        grid = Grid('test_model', 'atmos', 'native')

        # Verify attributes
        assert grid.grid_type == 'atmos'
        assert grid.grid_name == 'native'
        assert grid.plugin == mock_plugin
        assert grid.grid_labels == mock_grid_labels
        assert grid.grid_info == mock_grid_info

        # Verify plugin methods were called correctly
        mock_plugin.grid_labels.assert_called_once()
        mock_plugin.grid_info.assert_called_once_with('test_model', GridType.ATMOS)

    @patch('cdds.common.grids.PluginStore')
    def test_init_with_ocean_grid(self, mock_plugin_store):
        """Test Grid initialization with ocean grid."""
        # Setup mocks
        mock_plugin = Mock()
        mock_grid_labels = Mock()
        mock_grid_info = Mock()

        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        # Create Grid instance
        grid = Grid('ocean_model', 'ocean', 'grid-T')

        # Verify attributes
        assert grid.grid_type == 'ocean'
        assert grid.grid_name == 'grid-T'

        # Verify grid_type_enum is correctly computed
        mock_plugin.grid_info.assert_called_once_with('ocean_model', GridType.OCEAN)


class TestGridTypeEnum:
    """Tests for Grid.grid_type_enum property"""

    @patch('cdds.common.grids.PluginStore')
    def test_grid_type_enum_atmos(self, mock_plugin_store):
        """Test grid_type_enum property returns ATMOS enum for atmosphere grid."""
        mock_plugin = Mock()
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = Mock()
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'native')

        assert grid.grid_type_enum == GridType.ATMOS

    @patch('cdds.common.grids.PluginStore')
    def test_grid_type_enum_ocean(self, mock_plugin_store):
        """Test grid_type_enum property returns OCEAN enum for ocean grid."""
        mock_plugin = Mock()
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = Mock()
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'ocean', 'grid-T')

        assert grid.grid_type_enum == GridType.OCEAN


class TestGridId:
    """Tests for Grid.id property"""

    @patch('cdds.common.grids.PluginStore')
    def test_id_with_regridded_grid_name(self, mock_plugin_store):
        """Test id property with 'regridded' grid name returns special id."""
        mock_plugin = Mock()
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = Mock()
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'regridded')

        assert grid.id == 'seaice-from-atmos'

    @patch('cdds.common.grids.PluginStore')
    def test_id_with_atmos_native(self, mock_plugin_store):
        """Test id property with atmosphere native grid."""
        mock_plugin = Mock()
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = Mock()
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'native')

        assert grid.id == 'atmos-native'

    @patch('cdds.common.grids.PluginStore')
    def test_id_with_ocean_grid(self, mock_plugin_store):
        """Test id property with ocean grid."""
        mock_plugin = Mock()
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = Mock()
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'ocean', 'grid-T')

        assert grid.id == 'ocean-grid-T'


class TestGridLabel:
    """Tests for Grid.label property"""

    @patch('cdds.common.grids.PluginStore')
    def test_label_property(self, mock_plugin_store):
        """Test label property returns correct label from grid_labels."""
        mock_plugin = Mock()
        mock_grid_labels = Mock()
        mock_grid_label_enum = Mock()
        mock_grid_label_enum.label = 'gn'
        mock_grid_labels.from_name.return_value = mock_grid_label_enum
        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = Mock()
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'native')

        assert grid.label == 'gn'
        mock_grid_labels.from_name.assert_called_once_with('native')


class TestGridNominalResolution:
    """Tests for Grid.nominal_resolution property"""

    @patch('cdds.common.grids.PluginStore')
    def test_nominal_resolution_property(self, mock_plugin_store):
        """Test nominal_resolution property returns correct value."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.nominal_resolution = '250 km'
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'native')

        assert grid.nominal_resolution == '250 km'


class TestGridDescription:
    """Tests for Grid.description property"""

    @patch('cdds.common.grids.PluginStore')
    def test_description_without_extra_info(self, mock_plugin_store):
        """Test description property without extra info."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.grid_description_prefix = 'Native'
        mock_grid_info.model_info = 'UM atmosphere'
        mock_grid_info.longitude = 360
        mock_grid_info.latitude = 180

        mock_grid_labels = Mock()
        mock_grid_label_enum = Mock()
        mock_grid_label_enum.extra_info = False
        mock_grid_labels.from_name.return_value = mock_grid_label_enum

        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'native')

        expected = 'Native UM atmosphere; 360 x 180 longitude/latitude'
        assert grid.description == expected

    @patch('cdds.common.grids.PluginStore')
    def test_description_with_zonal_mean_atmos(self, mock_plugin_store):
        """Test description property with zonal mean atmosphere grid."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.grid_description_prefix = 'Zonal Mean'
        mock_grid_info.model_info = 'UM atmosphere'
        mock_grid_info.latitude = 180

        mock_grid_labels = Mock()
        mock_grid_label_enum = Mock()
        mock_grid_label_enum.extra_info = False
        mock_grid_labels.from_name.return_value = mock_grid_label_enum

        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'zonal')

        expected = 'Zonal Mean UM atmosphere; Zonal mean, 180 latitude'
        assert grid.description == expected

    @patch('cdds.common.grids.PluginStore')
    def test_description_with_zonal_mean_ocean(self, mock_plugin_store):
        """Test description property with zonal mean ocean grid."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.grid_description_prefix = 'Zonal Mean'
        mock_grid_info.model_info = 'NEMO ocean'
        mock_grid_info.latitude = 330

        mock_grid_labels = Mock()
        mock_grid_label_enum = Mock()
        mock_grid_label_enum.extra_info = False
        mock_grid_labels.from_name.return_value = mock_grid_label_enum

        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'ocean', 'zonal')

        expected = 'Zonal Mean NEMO ocean; Quasi-zonal mean, 330 latitude'
        assert grid.description == expected

    @patch('cdds.common.grids.PluginStore')
    def test_description_with_global_mean(self, mock_plugin_store):
        """Test description property with global mean grid."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.grid_description_prefix = 'Global Mean'
        mock_grid_info.model_info = 'UM atmosphere'

        mock_grid_labels = Mock()
        mock_grid_label_enum = Mock()
        mock_grid_label_enum.extra_info = False
        mock_grid_labels.from_name.return_value = mock_grid_label_enum

        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'mean')

        expected = 'Global Mean UM atmosphere; Global mean'
        assert grid.description == expected

    @patch('cdds.common.grids.PluginStore')
    def test_description_with_sites(self, mock_plugin_store):
        """Test description property with sites grid."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.grid_description_prefix = 'Sites'
        mock_grid_info.model_info = 'UM atmosphere'

        mock_grid_labels = Mock()
        mock_grid_label_enum = Mock()
        mock_grid_label_enum.extra_info = False
        mock_grid_labels.from_name.return_value = mock_grid_label_enum

        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'sites')

        expected = 'Sites UM atmosphere; CF Sites'
        assert grid.description == expected


class TestGridPrivateProperties:
    """Tests for Grid private property methods"""

    @patch('cdds.common.grids.PluginStore')
    def test_model_info_property(self, mock_plugin_store):
        """Test _model_info property returns grid_info.model_info."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.model_info = 'UM atmosphere N96'
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'native')

        assert grid._model_info == 'UM atmosphere N96'

    @patch('cdds.common.grids.PluginStore')
    def test_extra_info_with_extra_info_true(self, mock_plugin_store):
        """Test _extra_info property when extra_info is True."""
        mock_plugin = Mock()
        mock_grid_labels = Mock()
        mock_grid_label_enum = Mock()
        mock_grid_label_enum.extra_info = True
        mock_grid_labels.from_name.return_value = mock_grid_label_enum
        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = Mock()
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'grid1920')

        # The shortened grid name is derived from grid_name.split('-')[0][:-4]
        # 'grid1920' -> 'grid1920'.split('-')[0] -> 'grid1920'
        # 'grid1920'[:-4] -> 'grid'
        assert grid._extra_info == ' (GRID points)'

    @patch('cdds.common.grids.PluginStore')
    def test_extra_info_with_extra_info_false(self, mock_plugin_store):
        """Test _extra_info property when extra_info is False."""
        mock_plugin = Mock()
        mock_grid_labels = Mock()
        mock_grid_label_enum = Mock()
        mock_grid_label_enum.extra_info = False
        mock_grid_labels.from_name.return_value = mock_grid_label_enum
        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = Mock()
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'native')

        assert grid._extra_info == ''

    @patch('cdds.common.grids.PluginStore')
    def test_shortened_grid_name(self, mock_plugin_store):
        """Test _shortened_grid_name property."""
        mock_plugin = Mock()
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = Mock()
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        # Test with 'grid1920'
        grid = Grid('model', 'atmos', 'grid1920')
        # 'grid1920'.split('-')[0] -> 'grid1920'
        # 'grid1920'[:-4] -> 'grid'
        assert grid._shortened_grid_name == 'grid'

        # Test with 'ugrid1920-mean'
        grid2 = Grid('model', 'atmos', 'ugrid1920-mean')
        # 'ugrid1920-mean'.split('-')[0] -> 'ugrid1920'
        # 'ugrid1920'[:-4] -> 'ugrid'
        assert grid2._shortened_grid_name == 'ugrid'

    @patch('cdds.common.grids.PluginStore')
    def test_longitude_property(self, mock_plugin_store):
        """Test _longitude property returns grid_info.longitude."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.longitude = 360
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'native')

        assert grid._longitude == 360

    @patch('cdds.common.grids.PluginStore')
    def test_latitude_property_without_v(self, mock_plugin_store):
        """Test _latitude property returns grid_info.latitude when no 'v' in grid name."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.latitude = 180
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'grid1920')

        assert grid._latitude == 180

    @patch('cdds.common.grids.PluginStore')
    def test_latitude_property_with_v(self, mock_plugin_store):
        """Test _latitude property returns grid_info.v_latitude when 'v' in grid name."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.latitude = 180
        mock_grid_info.v_latitude = 179
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'ocean', 'gridv1920')

        # 'gridv1920'.split('-')[0][:-4] -> 'gridv'
        # 'v' is in 'gridv', so should use v_latitude
        assert grid._latitude == 179

    @patch('cdds.common.grids.PluginStore')
    def test_horizontal_grid_info_lon_lat(self, mock_plugin_store):
        """Test _horizontal_grid_info property for standard lon/lat grid."""
        mock_plugin = Mock()
        mock_grid_info = Mock()
        mock_grid_info.longitude = 360
        mock_grid_info.latitude = 180
        mock_grid_labels = Mock()
        mock_grid_label_enum = Mock()
        mock_grid_label_enum.extra_info = False
        mock_grid_labels.from_name.return_value = mock_grid_label_enum
        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        grid = Grid('model', 'atmos', 'native')

        assert grid._horizontal_grid_info == '360 x 180 longitude/latitude'


class TestRetrieveGridObjects:
    """Tests for retrieve_grid_objects function"""

    @patch('cdds.common.grids.PluginStore')
    def test_retrieve_grid_objects_with_valid_mapping(self, mock_plugin_store):
        """Test retrieve_grid_objects returns Grid object when mapping exists."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_grids_mapping = Mock()
        mock_grids_mapping.retrieve_mapping.return_value = ('atmos', 'native')
        mock_models_params.grids_mapping.return_value = mock_grids_mapping
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin.grid_labels.return_value = Mock()
        mock_plugin.grid_info.return_value = Mock()
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        result = retrieve_grid_objects('tas', 'Amon', 'test_model')

        assert result is not None
        assert isinstance(result, Grid)
        assert result.grid_type == 'atmos'
        assert result.grid_name == 'native'
        mock_grids_mapping.retrieve_mapping.assert_called_once_with('tas', 'Amon')

    @patch('cdds.common.grids.PluginStore')
    def test_retrieve_grid_objects_with_none_grid_type(self, mock_plugin_store):
        """Test retrieve_grid_objects returns None when grid_type is None."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_grids_mapping = Mock()
        mock_grids_mapping.retrieve_mapping.return_value = (None, 'native')
        mock_models_params.grids_mapping.return_value = mock_grids_mapping
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        result = retrieve_grid_objects('unknown_var', 'Amon', 'test_model')

        assert result is None

    @patch('cdds.common.grids.PluginStore')
    def test_retrieve_grid_objects_with_none_grid_name(self, mock_plugin_store):
        """Test retrieve_grid_objects returns None when grid_name is None."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_grids_mapping = Mock()
        mock_grids_mapping.retrieve_mapping.return_value = ('atmos', None)
        mock_models_params.grids_mapping.return_value = mock_grids_mapping
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        result = retrieve_grid_objects('unknown_var', 'Amon', 'test_model')

        assert result is None

    @patch('cdds.common.grids.PluginStore')
    def test_retrieve_grid_objects_with_both_none(self, mock_plugin_store):
        """Test retrieve_grid_objects returns None when both grid_type and grid_name are None."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_grids_mapping = Mock()
        mock_grids_mapping.retrieve_mapping.return_value = (None, None)
        mock_models_params.grids_mapping.return_value = mock_grids_mapping
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        result = retrieve_grid_objects('unknown_var', 'Amon', 'test_model')

        assert result is None


class TestRetrieveGridInfo:
    """Tests for retrieve_grid_info function"""

    @patch('cdds.common.grids.PluginStore')
    def test_retrieve_grid_info_with_valid_grid(self, mock_plugin_store):
        """Test retrieve_grid_info returns tuple with grid info when grid exists."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_grids_mapping = Mock()
        mock_grids_mapping.retrieve_mapping.return_value = ('atmos', 'native')
        mock_models_params.grids_mapping.return_value = mock_grids_mapping

        mock_grid_labels = Mock()
        mock_grid_label_enum = Mock()
        mock_grid_label_enum.label = 'gn'
        mock_grid_label_enum.extra_info = False
        mock_grid_labels.from_name.return_value = mock_grid_label_enum

        mock_grid_info = Mock()
        mock_grid_info.nominal_resolution = '250 km'
        mock_grid_info.grid_description_prefix = 'Native'
        mock_grid_info.model_info = 'UM atmosphere'
        mock_grid_info.longitude = 360
        mock_grid_info.latitude = 180

        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        result = retrieve_grid_info('tas', 'Amon', 'test_model')

        assert result is not None
        assert len(result) == 4
        assert result[0] == 'atmos-native'  # grid.id
        assert result[1] == 'Native UM atmosphere; 360 x 180 longitude/latitude'  # grid.description
        assert result[2] == 'gn'  # grid.label
        assert result[3] == '250 km'  # grid.nominal_resolution

    @patch('cdds.common.grids.PluginStore')
    def test_retrieve_grid_info_with_no_grid(self, mock_plugin_store):
        """Test retrieve_grid_info returns None when no grid is found."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_grids_mapping = Mock()
        mock_grids_mapping.retrieve_mapping.return_value = (None, None)
        mock_models_params.grids_mapping.return_value = mock_grids_mapping
        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        result = retrieve_grid_info('unknown_var', 'Amon', 'test_model')

        assert result is None

    @patch('cdds.common.grids.retrieve_grid_objects')
    def test_retrieve_grid_info_with_key_error(self, mock_retrieve_grid_objects):
        """Test retrieve_grid_info returns None when KeyError is raised."""
        mock_retrieve_grid_objects.side_effect = KeyError('Grid not found')

        result = retrieve_grid_info('tas', 'Amon', 'test_model')

        assert result is None

    @patch('cdds.common.grids.retrieve_grid_objects')
    def test_retrieve_grid_info_with_value_error(self, mock_retrieve_grid_objects):
        """Test retrieve_grid_info returns None when ValueError is raised."""
        mock_retrieve_grid_objects.side_effect = ValueError('Invalid grid type')

        result = retrieve_grid_info('tas', 'Amon', 'test_model')

        assert result is None

    @patch('cdds.common.grids.PluginStore')
    def test_retrieve_grid_info_with_regridded_grid(self, mock_plugin_store):
        """Test retrieve_grid_info with regridded grid returns special id."""
        mock_plugin = Mock()
        mock_models_params = Mock()
        mock_grids_mapping = Mock()
        mock_grids_mapping.retrieve_mapping.return_value = ('atmos', 'regridded')
        mock_models_params.grids_mapping.return_value = mock_grids_mapping

        mock_grid_labels = Mock()
        mock_grid_label_enum = Mock()
        mock_grid_label_enum.label = 'gn'
        mock_grid_label_enum.extra_info = False
        mock_grid_labels.from_name.return_value = mock_grid_label_enum

        mock_grid_info = Mock()
        mock_grid_info.nominal_resolution = '100 km'
        mock_grid_info.grid_description_prefix = 'Regridded'
        mock_grid_info.model_info = 'Regridded data'
        mock_grid_info.longitude = 360
        mock_grid_info.latitude = 180

        mock_plugin.models_parameters.return_value = mock_models_params
        mock_plugin.grid_labels.return_value = mock_grid_labels
        mock_plugin.grid_info.return_value = mock_grid_info
        mock_plugin_store.instance().get_plugin.return_value = mock_plugin

        result = retrieve_grid_info('siconc', 'SImon', 'test_model')

        assert result is not None
        assert result[0] == 'seaice-from-atmos'  # Special id for regridded
