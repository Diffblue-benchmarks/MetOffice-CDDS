"""
Tests for cdds.common.plugins.base.base_grid module.

This module tests the grid information classes:
- BaseGridInfo abstract base class
- OceanBaseGridInfo concrete implementation
- AtmosBaseGridInfo concrete implementation
"""

import pytest
from abc import ABCMeta

from cdds.common.plugins.grid import GridType
from cdds.common.plugins.base.base_grid import (
    BaseGridInfo,
    OceanBaseGridInfo,
    AtmosBaseGridInfo,
)


class TestBaseGridInfo:
    """Test suite for BaseGridInfo abstract class."""

    def test_base_grid_info_is_abstract(self):
        """Test that BaseGridInfo uses ABCMeta metaclass."""
        assert isinstance(BaseGridInfo, ABCMeta)

    def test_cannot_instantiate_base_grid_info_directly(self):
        """Test that BaseGridInfo cannot be instantiated due to abstract methods."""
        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        with pytest.raises(TypeError) as exc_info:
            BaseGridInfo(GridType.ATMOS, test_json)

        assert "Can't instantiate abstract class" in str(exc_info.value)

    def test_concrete_subclass_can_be_created(self):
        """Test that a concrete subclass implementing abstract methods can be instantiated."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        assert isinstance(instance, BaseGridInfo)
        assert instance.get_type() == GridType.ATMOS

    def test_model_info_property(self):
        """Test that model_info returns the correct value from JSON."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'HadGEM3-GC31-LL',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.OCEAN, test_json)
        assert instance.model_info == 'HadGEM3-GC31-LL'

    def test_nominal_resolution_property(self):
        """Test that nominal_resolution returns the correct value from JSON."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '250 km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        assert instance.nominal_resolution == '250 km'

    def test_grid_description_prefix_with_value(self):
        """Test grid_description_prefix returns custom value when provided."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'grid_description_prefix': 'CustomGrid',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        assert instance.grid_description_prefix == 'CustomGrid'

    def test_grid_description_prefix_default(self):
        """Test grid_description_prefix returns 'Native' when not provided."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        assert instance.grid_description_prefix == 'Native'

    def test_longitude_property(self):
        """Test that longitude returns integer value."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        assert instance.longitude == 360
        assert isinstance(instance.longitude, int)

    def test_latitude_property(self):
        """Test that latitude returns integer value."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        assert instance.latitude == 180
        assert isinstance(instance.latitude, int)

    def test_v_latitude_property(self):
        """Test that v_latitude returns integer value."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        assert instance.v_latitude == 181
        assert isinstance(instance.v_latitude, int)

    def test_levels_property(self):
        """Test that levels returns integer value."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        assert instance.levels == 85
        assert isinstance(instance.levels, int)

    def test_replacement_coordinates_file_property(self):
        """Test that replacement_coordinates_file returns the correct value."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'replacement_coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        assert instance.replacement_coordinates_file == 'replacement_coords.nc'

    def test_ancil_filenames_method(self):
        """Test that ancil_filenames returns list of filenames."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc', 'ancil2.nc', 'ancil3.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        filenames = instance.ancil_filenames()
        assert isinstance(filenames, list)
        assert len(filenames) == 3
        assert 'ancil1.nc' in filenames
        assert 'ancil2.nc' in filenames
        assert 'ancil3.nc' in filenames

    def test_ancil_variables_method_with_value(self):
        """Test that ancil_variables returns list of variables when provided."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
            'ancil_variables': ['var1', 'var2'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        variables = instance.ancil_variables()
        assert isinstance(variables, list)
        assert len(variables) == 2
        assert 'var1' in variables
        assert 'var2' in variables

    def test_ancil_variables_method_default(self):
        """Test that ancil_variables returns empty list when not provided."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '360',
            'latitude': '180',
            'v_latitude': '181',
            'levels': '85',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        variables = instance.ancil_variables()
        assert isinstance(variables, list)
        assert len(variables) == 0

    def test_to_int_static_method_with_valid_string(self):
        """Test _to_int converts string to integer."""
        result = BaseGridInfo._to_int('42')
        assert result == 42
        assert isinstance(result, int)

    def test_to_int_static_method_with_none(self):
        """Test _to_int returns None for None input."""
        result = BaseGridInfo._to_int(None)
        assert result is None

    def test_to_int_static_method_with_empty_string(self):
        """Test _to_int returns None for empty string."""
        result = BaseGridInfo._to_int('')
        assert result is None

    def test_to_int_static_method_with_numeric_string(self):
        """Test _to_int handles various numeric strings."""
        assert BaseGridInfo._to_int('0') == 0
        assert BaseGridInfo._to_int('1') == 1
        assert BaseGridInfo._to_int('999') == 999
        assert BaseGridInfo._to_int('-5') == -5

    def test_coordinate_properties_with_none_value(self):
        """Test that coordinate properties handle None values correctly."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': None,
            'latitude': None,
            'v_latitude': None,
            'levels': None,
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        assert instance.longitude is None
        assert instance.latitude is None
        assert instance.v_latitude is None
        assert instance.levels is None

    def test_coordinate_properties_with_empty_string(self):
        """Test that coordinate properties handle empty strings correctly."""

        class ConcreteGridInfo(BaseGridInfo):
            def masks(self):
                return {}

            def hybrid_heights_files(self):
                return []

        test_json = {
            'model_info': 'test_model',
            'nominal_resolution': '100km',
            'longitude': '',
            'latitude': '',
            'v_latitude': '',
            'levels': '',
            'replacement_coordinates_file': 'coords.nc',
            'ancil_filenames': ['ancil1.nc'],
        }

        instance = ConcreteGridInfo(GridType.ATMOS, test_json)
        assert instance.longitude is None
        assert instance.latitude is None
        assert instance.v_latitude is None
        assert instance.levels is None


class TestOceanBaseGridInfo:
    """Test suite for OceanBaseGridInfo class."""

    def test_ocean_base_grid_info_creation(self):
        """Test OceanBaseGridInfo can be instantiated with valid JSON."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {
                'grid-V': {
                    'slice_latitude': [-1, None, None],
                    'slice_longitude': [180, None, None]
                }
            }
        }

        instance = OceanBaseGridInfo(test_json)
        assert isinstance(instance, OceanBaseGridInfo)
        assert isinstance(instance, BaseGridInfo)

    def test_ocean_grid_type(self):
        """Test that OceanBaseGridInfo has OCEAN grid type."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)
        assert instance.get_type() == GridType.OCEAN

    def test_ocean_masks_property(self):
        """Test that masks property returns correctly formatted polar masks."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {
                'grid-V': {
                    'slice_latitude': [-1, None, None],
                    'slice_longitude': [180, None, None]
                },
                'cice-U': {
                    'slice_latitude': [-1, None, None],
                    'slice_longitude': [180, None, None]
                }
            }
        }

        instance = OceanBaseGridInfo(test_json)
        masks = instance.masks

        assert isinstance(masks, dict)
        assert 'grid-V' in masks
        assert 'cice-U' in masks
        assert masks['grid-V'] == '-1:None:None,180:None:None'
        assert masks['cice-U'] == '-1:None:None,180:None:None'

    def test_ocean_masks_empty(self):
        """Test that masks property handles empty masked data."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)
        masks = instance.masks

        assert isinstance(masks, dict)
        assert len(masks) == 0

    def test_to_mask_slice_str_static_method(self):
        """Test _to_mask_slice_str formats slice arguments correctly."""
        result = OceanBaseGridInfo._to_mask_slice_str([-1, None, None])
        assert result == '-1:None:None'

        result = OceanBaseGridInfo._to_mask_slice_str([0, 100, 2])
        assert result == '0:100:2'

        result = OceanBaseGridInfo._to_mask_slice_str([180, None, 1])
        assert result == '180:None:1'

    def test_hybrid_heights_files_returns_none(self):
        """Test that hybrid_heights_files returns None for ocean grids."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)
        assert instance.hybrid_heights_files() is None

    def test_bounds_coordinates_onm_scalar(self):
        """Test bounds_coordinates for onm scalar stream."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)
        coords = instance.bounds_coordinates('onm', 'scalar')

        assert isinstance(coords, list)
        assert coords == ['time_centered_bounds']

    def test_bounds_coordinates_onm_diaptr(self):
        """Test bounds_coordinates for onm diaptr stream."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)
        coords = instance.bounds_coordinates('onm', 'diaptr')

        assert isinstance(coords, list)
        assert coords == ['time_centered_bounds', 'deptht_bounds', 'depthw_bounds']

    def test_bounds_coordinates_onm_with_grid_point(self):
        """Test bounds_coordinates for onm with grid point suffix."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)

        coords_t = instance.bounds_coordinates('onm', 'dataT')
        assert coords_t == ['bounds_lon', 'bounds_lat', 'time_centered_bounds', 'deptht_bounds']

        coords_u = instance.bounds_coordinates('onm', 'dataU')
        assert coords_u == ['bounds_lon', 'bounds_lat', 'time_centered_bounds', 'depthu_bounds']

        coords_v = instance.bounds_coordinates('onm', 'dataV')
        assert coords_v == ['bounds_lon', 'bounds_lat', 'time_centered_bounds', 'depthv_bounds']

        coords_w = instance.bounds_coordinates('onm', 'dataW')
        assert coords_w == ['bounds_lon', 'bounds_lat', 'time_centered_bounds', 'depthw_bounds']

    def test_bounds_coordinates_ond(self):
        """Test bounds_coordinates for ond stream."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)
        coords = instance.bounds_coordinates('ond', 'dataT')

        assert coords == ['bounds_lon', 'bounds_lat', 'time_centered_bounds']

    def test_bounds_coordinates_inm(self):
        """Test bounds_coordinates for inm stream."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)
        coords = instance.bounds_coordinates('inm', 'data')

        assert coords == ['lont_bounds', 'latt_bounds', 'lonu_bounds', 'latu_bounds']

    def test_bounds_coordinates_ind(self):
        """Test bounds_coordinates for ind stream."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)
        coords = instance.bounds_coordinates('ind', 'data')

        assert coords == ['lont_bounds', 'latt_bounds', 'lonu_bounds', 'latu_bounds']

    def test_bounds_coordinates_with_override(self):
        """Test bounds_coordinates uses override when provided."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {},
            'bounds_coordinates': {
                'onm-dataT': ['custom_lon', 'custom_lat']
            }
        }

        instance = OceanBaseGridInfo(test_json)
        coords = instance.bounds_coordinates('onm', 'dataT')

        assert coords == ['custom_lon', 'custom_lat']

    def test_bounds_coordinates_invalid_stream(self):
        """Test bounds_coordinates raises error for unsupported stream."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)

        with pytest.raises(ValueError) as exc_info:
            instance.bounds_coordinates('invalid_stream', 'data')

        assert 'Bounds coordinatates for stream invalid_stream/data are not implemented' in str(exc_info.value)

    def test_bounds_coordinates_invalid_substream_suffix(self):
        """Test bounds_coordinates raises error for invalid substream suffix."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)

        with pytest.raises(RuntimeError) as exc_info:
            instance.bounds_coordinates('onm', 'dataX')

        assert 'Could not interpret substream "dataX"' in str(exc_info.value)

    def test_bounds_coordinate_overrides_empty_by_default(self):
        """Test that bounds_coordinate_overrides is empty when not provided."""
        test_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)
        assert instance.bounds_coordinate_overrides == {}

    def test_ocean_grid_inherits_base_properties(self):
        """Test that OceanBaseGridInfo inherits all base properties correctly."""
        test_json = {
            'model_info': 'NEMO-v3.6',
            'nominal_resolution': '0.25deg',
            'grid_description_prefix': 'ORCA',
            'longitude': '1440',
            'latitude': '1205',
            'v_latitude': '1206',
            'levels': '75',
            'replacement_coordinates_file': 'orca_coords.nc',
            'ancil_filenames': ['mask.nc', 'bathy.nc'],
            'ancil_variables': ['tmask', 'umask'],
            'masked': {}
        }

        instance = OceanBaseGridInfo(test_json)

        assert instance.model_info == 'NEMO-v3.6'
        assert instance.nominal_resolution == '0.25deg'
        assert instance.grid_description_prefix == 'ORCA'
        assert instance.longitude == 1440
        assert instance.latitude == 1205
        assert instance.v_latitude == 1206
        assert instance.levels == 75
        assert instance.replacement_coordinates_file == 'orca_coords.nc'
        assert instance.ancil_filenames() == ['mask.nc', 'bathy.nc']
        assert instance.ancil_variables() == ['tmask', 'umask']


class TestAtmosBaseGridInfo:
    """Test suite for AtmosBaseGridInfo class."""

    def test_atmos_base_grid_info_creation(self):
        """Test AtmosBaseGridInfo can be instantiated with valid JSON."""
        test_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos_ancil.nc'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': ['height.nc']
        }

        instance = AtmosBaseGridInfo(test_json)
        assert isinstance(instance, AtmosBaseGridInfo)
        assert isinstance(instance, BaseGridInfo)

    def test_atmos_grid_type(self):
        """Test that AtmosBaseGridInfo has ATMOS grid type."""
        test_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos_ancil.nc'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': ['height.nc']
        }

        instance = AtmosBaseGridInfo(test_json)
        assert instance.get_type() == GridType.ATMOS

    def test_atmos_masks_property_returns_none(self):
        """Test that masks property returns None for atmosphere grids."""
        test_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos_ancil.nc'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': ['height.nc']
        }

        instance = AtmosBaseGridInfo(test_json)
        assert instance.masks is None

    def test_atmos_timestep_property(self):
        """Test that atmos_timestep returns the correct integer value."""
        test_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos_ancil.nc'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': ['height.nc']
        }

        instance = AtmosBaseGridInfo(test_json)
        assert instance.atmos_timestep == 1200
        assert isinstance(instance.atmos_timestep, int)

    def test_atmos_timestep_different_values(self):
        """Test atmos_timestep with various values."""
        test_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos_ancil.nc'],
            'atmos_timestep': 600,
            'hybrid_heights_files': ['height.nc']
        }

        instance = AtmosBaseGridInfo(test_json)
        assert instance.atmos_timestep == 600

    def test_hybrid_heights_files_method(self):
        """Test that hybrid_heights_files returns list of files."""
        test_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos_ancil.nc'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': ['height1.nc', 'height2.nc']
        }

        instance = AtmosBaseGridInfo(test_json)
        heights = instance.hybrid_heights_files()

        assert isinstance(heights, list)
        assert len(heights) == 2
        assert 'height1.nc' in heights
        assert 'height2.nc' in heights

    def test_hybrid_heights_files_empty_list(self):
        """Test hybrid_heights_files with empty list."""
        test_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos_ancil.nc'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': []
        }

        instance = AtmosBaseGridInfo(test_json)
        heights = instance.hybrid_heights_files()

        assert isinstance(heights, list)
        assert len(heights) == 0

    def test_atmos_grid_inherits_base_properties(self):
        """Test that AtmosBaseGridInfo inherits all base properties correctly."""
        test_json = {
            'model_info': 'HadGEM3-GC31-LL',
            'nominal_resolution': 'N96',
            'grid_description_prefix': 'MetUM',
            'longitude': '192',
            'latitude': '144',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'um_coords.nc',
            'ancil_filenames': ['orog.nc', 'lsm.nc'],
            'ancil_variables': ['orography', 'land_sea_mask'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': ['hybrid_heights.nc']
        }

        instance = AtmosBaseGridInfo(test_json)

        assert instance.model_info == 'HadGEM3-GC31-LL'
        assert instance.nominal_resolution == 'N96'
        assert instance.grid_description_prefix == 'MetUM'
        assert instance.longitude == 192
        assert instance.latitude == 144
        assert instance.v_latitude == 145
        assert instance.levels == 85
        assert instance.replacement_coordinates_file == 'um_coords.nc'
        assert instance.ancil_filenames() == ['orog.nc', 'lsm.nc']
        assert instance.ancil_variables() == ['orography', 'land_sea_mask']
        assert instance.atmos_timestep == 1200
        assert instance.hybrid_heights_files() == ['hybrid_heights.nc']

    def test_atmos_grid_with_default_prefix(self):
        """Test AtmosBaseGridInfo with default grid_description_prefix."""
        test_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos_ancil.nc'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': ['height.nc']
        }

        instance = AtmosBaseGridInfo(test_json)
        assert instance.grid_description_prefix == 'Native'


class TestGridInfoIntegration:
    """Integration tests for BaseGridInfo subclasses."""

    def test_ocean_and_atmos_grid_comparison(self):
        """Test that ocean and atmosphere grids have different types."""
        ocean_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        atmos_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos_ancil.nc'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': ['height.nc']
        }

        ocean = OceanBaseGridInfo(ocean_json)
        atmos = AtmosBaseGridInfo(atmos_json)

        assert ocean.get_type() == GridType.OCEAN
        assert atmos.get_type() == GridType.ATMOS
        assert ocean.get_type() != atmos.get_type()

    def test_ocean_has_masks_atmos_does_not(self):
        """Test that ocean grids can have masks while atmosphere grids return None."""
        ocean_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {
                'grid-V': {
                    'slice_latitude': [-1, None, None],
                    'slice_longitude': [180, None, None]
                }
            }
        }

        atmos_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos_ancil.nc'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': ['height.nc']
        }

        ocean = OceanBaseGridInfo(ocean_json)
        atmos = AtmosBaseGridInfo(atmos_json)

        assert ocean.masks is not None
        assert isinstance(ocean.masks, dict)
        assert len(ocean.masks) > 0
        assert atmos.masks is None

    def test_ocean_no_hybrid_heights_atmos_has(self):
        """Test that ocean grids return None for hybrid heights while atmosphere grids return list."""
        ocean_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean_ancil.nc'],
            'masked': {}
        }

        atmos_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos_ancil.nc'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': ['height.nc']
        }

        ocean = OceanBaseGridInfo(ocean_json)
        atmos = AtmosBaseGridInfo(atmos_json)

        assert ocean.hybrid_heights_files() is None
        assert atmos.hybrid_heights_files() is not None
        assert isinstance(atmos.hybrid_heights_files(), list)

    def test_both_grids_support_ancil_data(self):
        """Test that both grid types support ancillary files and variables."""
        ocean_json = {
            'model_info': 'ocean_model',
            'nominal_resolution': '1deg',
            'longitude': '360',
            'latitude': '330',
            'v_latitude': '331',
            'levels': '75',
            'replacement_coordinates_file': 'ocean_coords.nc',
            'ancil_filenames': ['ocean1.nc', 'ocean2.nc'],
            'ancil_variables': ['var1', 'var2'],
            'masked': {}
        }

        atmos_json = {
            'model_info': 'atmos_model',
            'nominal_resolution': 'N96',
            'longitude': '192',
            'latitude': '145',
            'v_latitude': '145',
            'levels': '85',
            'replacement_coordinates_file': 'atmos_coords.nc',
            'ancil_filenames': ['atmos1.nc', 'atmos2.nc'],
            'ancil_variables': ['var3', 'var4'],
            'atmos_timestep': 1200,
            'hybrid_heights_files': ['height.nc']
        }

        ocean = OceanBaseGridInfo(ocean_json)
        atmos = AtmosBaseGridInfo(atmos_json)

        assert len(ocean.ancil_filenames()) == 2
        assert len(atmos.ancil_filenames()) == 2
        assert len(ocean.ancil_variables()) == 2
        assert len(atmos.ancil_variables()) == 2
