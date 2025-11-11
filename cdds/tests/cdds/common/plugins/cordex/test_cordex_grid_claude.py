"""
Tests for cdds.common.plugins.cordex.cordex_grid module.

This module tests the CordexGridLabel enum class:
- __init__: Initialization with grid_name, label, and extra_info
- from_name: Retrieve grid label by name
"""

import pytest

from cdds.common.plugins.cordex.cordex_grid import CordexGridLabel
from cdds.common.plugins.grid import GridLabel


class TestCordexGridLabelInit:
    """Test suite for CordexGridLabel.__init__ method."""

    def test_native_grid_initialization(self):
        """Test that NATIVE grid label is correctly initialized."""
        grid = CordexGridLabel.NATIVE

        assert grid.grid_name == 'native'
        assert grid.label == 'gn'
        assert grid.extra_info is False

    def test_native_zonal_grid_initialization(self):
        """Test that NATIVE_ZONAL grid label is correctly initialized."""
        grid = CordexGridLabel.NATIVE_ZONAL

        assert grid.grid_name == 'native-zonal'
        assert grid.label == 'gnz'
        assert grid.extra_info is False

    def test_regridded_grid_initialization(self):
        """Test that REGRIDDED grid label is correctly initialized."""
        grid = CordexGridLabel.REGRIDDED

        assert grid.grid_name == 'regridded'
        assert grid.label == 'gr'
        assert grid.extra_info is False

    def test_global_mean_grid_initialization(self):
        """Test that GLOBAL_MEAN grid label is correctly initialized."""
        grid = CordexGridLabel.GLOBAL_MEAN

        assert grid.grid_name == 'global-mean'
        assert grid.label == 'gm'
        assert grid.extra_info is False

    def test_ugrid_grid_initialization(self):
        """Test that UGRID grid label is correctly initialized."""
        grid = CordexGridLabel.UGRID

        assert grid.grid_name == 'ugrid'
        assert grid.label == 'gn'
        assert grid.extra_info is True

    def test_vgrid_grid_initialization(self):
        """Test that VGRID grid label is correctly initialized."""
        grid = CordexGridLabel.VGRID

        assert grid.grid_name == 'vgrid'
        assert grid.label == 'gn'
        assert grid.extra_info is True

    def test_uvgrid_grid_initialization(self):
        """Test that UVGRID grid label is correctly initialized."""
        grid = CordexGridLabel.UVGRID

        assert grid.grid_name == 'uvgrid'
        assert grid.label == 'gn'
        assert grid.extra_info is True

    def test_uvgrid_zonal_grid_initialization(self):
        """Test that UVGRID_ZONAL grid label is correctly initialized."""
        grid = CordexGridLabel.UVGRID_ZONAL

        assert grid.grid_name == 'uvgrid-zonal'
        assert grid.label == 'gnz'
        assert grid.extra_info is True

    def test_sites_grid_initialization(self):
        """Test that SITES grid label is correctly initialized."""
        grid = CordexGridLabel.SITES

        assert grid.grid_name == 'sites'
        assert grid.label == 'gn'
        assert grid.extra_info is False

    def test_all_grids_are_enumerable(self):
        """Test that all grid labels can be iterated."""
        grid_labels = list(CordexGridLabel)

        assert len(grid_labels) == 9
        assert CordexGridLabel.NATIVE in grid_labels
        assert CordexGridLabel.NATIVE_ZONAL in grid_labels
        assert CordexGridLabel.REGRIDDED in grid_labels
        assert CordexGridLabel.GLOBAL_MEAN in grid_labels
        assert CordexGridLabel.UGRID in grid_labels
        assert CordexGridLabel.VGRID in grid_labels
        assert CordexGridLabel.UVGRID in grid_labels
        assert CordexGridLabel.UVGRID_ZONAL in grid_labels
        assert CordexGridLabel.SITES in grid_labels

    def test_cordex_grid_label_is_subclass_of_grid_label(self):
        """Test that CordexGridLabel is a proper subclass of GridLabel."""
        assert issubclass(CordexGridLabel, GridLabel)

    def test_extra_info_flag_variations(self):
        """Test that extra_info flag correctly differentiates grid types."""
        grids_without_extra_info = [
            CordexGridLabel.NATIVE,
            CordexGridLabel.NATIVE_ZONAL,
            CordexGridLabel.REGRIDDED,
            CordexGridLabel.GLOBAL_MEAN,
            CordexGridLabel.SITES,
        ]

        grids_with_extra_info = [
            CordexGridLabel.UGRID,
            CordexGridLabel.VGRID,
            CordexGridLabel.UVGRID,
            CordexGridLabel.UVGRID_ZONAL,
        ]

        for grid in grids_without_extra_info:
            assert grid.extra_info is False, f"{grid.grid_name} should not have extra_info"

        for grid in grids_with_extra_info:
            assert grid.extra_info is True, f"{grid.grid_name} should have extra_info"


class TestCordexGridLabelFromName:
    """Test suite for CordexGridLabel.from_name class method."""

    def test_from_name_native(self):
        """Test from_name returns correct grid for 'native'."""
        grid = CordexGridLabel.from_name('native')

        assert grid == CordexGridLabel.NATIVE
        assert grid.grid_name == 'native'
        assert grid.label == 'gn'

    def test_from_name_native_uppercase(self):
        """Test from_name is case-insensitive for 'NATIVE'."""
        grid = CordexGridLabel.from_name('NATIVE')

        assert grid == CordexGridLabel.NATIVE
        assert grid.grid_name == 'native'

    def test_from_name_native_mixed_case(self):
        """Test from_name is case-insensitive for 'NaTiVe'."""
        grid = CordexGridLabel.from_name('NaTiVe')

        assert grid == CordexGridLabel.NATIVE
        assert grid.grid_name == 'native'

    def test_from_name_native_zonal(self):
        """Test from_name returns correct grid for 'native-zonal'."""
        grid = CordexGridLabel.from_name('native-zonal')

        assert grid == CordexGridLabel.NATIVE_ZONAL
        assert grid.grid_name == 'native-zonal'
        assert grid.label == 'gnz'

    def test_from_name_regridded(self):
        """Test from_name returns correct grid for 'regridded'."""
        grid = CordexGridLabel.from_name('regridded')

        assert grid == CordexGridLabel.REGRIDDED
        assert grid.grid_name == 'regridded'
        assert grid.label == 'gr'

    def test_from_name_global_mean(self):
        """Test from_name returns correct grid for 'global-mean'."""
        grid = CordexGridLabel.from_name('global-mean')

        assert grid == CordexGridLabel.GLOBAL_MEAN
        assert grid.grid_name == 'global-mean'
        assert grid.label == 'gm'

    def test_from_name_ugrid(self):
        """Test from_name returns correct grid for 'ugrid'."""
        grid = CordexGridLabel.from_name('ugrid')

        assert grid == CordexGridLabel.UGRID
        assert grid.grid_name == 'ugrid'
        assert grid.extra_info is True

    def test_from_name_vgrid(self):
        """Test from_name returns correct grid for 'vgrid'."""
        grid = CordexGridLabel.from_name('vgrid')

        assert grid == CordexGridLabel.VGRID
        assert grid.grid_name == 'vgrid'
        assert grid.extra_info is True

    def test_from_name_uvgrid(self):
        """Test from_name returns correct grid for 'uvgrid'."""
        grid = CordexGridLabel.from_name('uvgrid')

        assert grid == CordexGridLabel.UVGRID
        assert grid.grid_name == 'uvgrid'
        assert grid.extra_info is True

    def test_from_name_uvgrid_zonal(self):
        """Test from_name returns correct grid for 'uvgrid-zonal'."""
        grid = CordexGridLabel.from_name('uvgrid-zonal')

        assert grid == CordexGridLabel.UVGRID_ZONAL
        assert grid.grid_name == 'uvgrid-zonal'
        assert grid.label == 'gnz'

    def test_from_name_sites(self):
        """Test from_name returns correct grid for 'sites'."""
        grid = CordexGridLabel.from_name('sites')

        assert grid == CordexGridLabel.SITES
        assert grid.grid_name == 'sites'

    def test_from_name_case_insensitive_regridded(self):
        """Test from_name is case-insensitive for 'REGRIDDED'."""
        grid = CordexGridLabel.from_name('REGRIDDED')

        assert grid == CordexGridLabel.REGRIDDED

    def test_from_name_case_insensitive_hyphenated(self):
        """Test from_name is case-insensitive for hyphenated names."""
        grid = CordexGridLabel.from_name('GLOBAL-MEAN')

        assert grid == CordexGridLabel.GLOBAL_MEAN

    def test_from_name_invalid_raises_key_error(self):
        """Test from_name raises KeyError for invalid grid name."""
        with pytest.raises(KeyError) as exc_info:
            CordexGridLabel.from_name('invalid-grid')

        assert 'Not supported grid labels for invalid-grid' in str(exc_info.value)

    def test_from_name_empty_string_raises_key_error(self):
        """Test from_name raises KeyError for empty string."""
        with pytest.raises(KeyError) as exc_info:
            CordexGridLabel.from_name('')

        assert 'Not supported grid labels for ' in str(exc_info.value)

    def test_from_name_partial_match_raises_key_error(self):
        """Test from_name raises KeyError for partial match."""
        with pytest.raises(KeyError) as exc_info:
            CordexGridLabel.from_name('nat')

        assert 'Not supported grid labels for nat' in str(exc_info.value)

    def test_from_name_with_whitespace_raises_key_error(self):
        """Test from_name raises KeyError when name includes whitespace."""
        with pytest.raises(KeyError) as exc_info:
            CordexGridLabel.from_name('native ')

        assert 'Not supported grid labels for native ' in str(exc_info.value)

    def test_from_name_returns_enum_member(self):
        """Test that from_name returns an actual enum member, not just a value."""
        grid = CordexGridLabel.from_name('native')

        # Verify it's an enum member by checking it's in the enum
        assert grid in CordexGridLabel
        # Verify we can access enum-specific attributes
        assert hasattr(grid, 'name')
        assert grid.name == 'NATIVE'

    def test_from_name_all_valid_grids(self):
        """Test from_name works for all valid grid names."""
        test_cases = [
            ('native', CordexGridLabel.NATIVE),
            ('native-zonal', CordexGridLabel.NATIVE_ZONAL),
            ('regridded', CordexGridLabel.REGRIDDED),
            ('global-mean', CordexGridLabel.GLOBAL_MEAN),
            ('ugrid', CordexGridLabel.UGRID),
            ('vgrid', CordexGridLabel.VGRID),
            ('uvgrid', CordexGridLabel.UVGRID),
            ('uvgrid-zonal', CordexGridLabel.UVGRID_ZONAL),
            ('sites', CordexGridLabel.SITES),
        ]

        for name, expected_grid in test_cases:
            result = CordexGridLabel.from_name(name)
            assert result == expected_grid, f"from_name('{name}') should return {expected_grid}"
