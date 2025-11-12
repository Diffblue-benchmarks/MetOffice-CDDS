"""
Tests for cdds.common.plugins.grid module.

This module tests:
- GridType enum and its from_name method
- GridLabel abstract enum (basic structure and requirements)
- GridInfo abstract class (basic structure and requirements)
"""

import pytest
from abc import ABCMeta
from enum import Enum

from cdds.common.plugins.grid import GridType, GridLabel, GridInfo
from cdds.common.enum_utils import ABCEnumMeta


class TestGridType:
    """Test suite for GridType enum."""

    def test_grid_type_is_enum(self):
        """Test that GridType is an Enum."""
        assert issubclass(GridType, Enum)

    def test_grid_type_has_atmos_member(self):
        """Test that GridType has ATMOS member with correct value."""
        assert hasattr(GridType, 'ATMOS')
        assert GridType.ATMOS.value == 'atmos'

    def test_grid_type_has_ocean_member(self):
        """Test that GridType has OCEAN member with correct value."""
        assert hasattr(GridType, 'OCEAN')
        assert GridType.OCEAN.value == 'ocean'

    def test_from_name_with_atmos_lowercase(self):
        """Test from_name returns ATMOS for 'atmos' input."""
        result = GridType.from_name('atmos')
        assert result == GridType.ATMOS

    def test_from_name_with_atmos_uppercase(self):
        """Test from_name returns ATMOS for 'ATMOS' input (case insensitive)."""
        result = GridType.from_name('ATMOS')
        assert result == GridType.ATMOS

    def test_from_name_with_atmos_mixedcase(self):
        """Test from_name returns ATMOS for 'AtMoS' input (case insensitive)."""
        result = GridType.from_name('AtMoS')
        assert result == GridType.ATMOS

    def test_from_name_with_ocean_lowercase(self):
        """Test from_name returns OCEAN for 'ocean' input."""
        result = GridType.from_name('ocean')
        assert result == GridType.OCEAN

    def test_from_name_with_ocean_uppercase(self):
        """Test from_name returns OCEAN for 'OCEAN' input (case insensitive)."""
        result = GridType.from_name('OCEAN')
        assert result == GridType.OCEAN

    def test_from_name_with_ocean_mixedcase(self):
        """Test from_name returns OCEAN for 'OcEaN' input (case insensitive)."""
        result = GridType.from_name('OcEaN')
        assert result == GridType.OCEAN

    def test_from_name_with_invalid_name_raises_key_error(self):
        """Test from_name raises KeyError for unsupported grid type."""
        with pytest.raises(KeyError) as excinfo:
            GridType.from_name('land')
        assert 'Not supported grid modelling for land' in str(excinfo.value)

    def test_from_name_with_empty_string_raises_key_error(self):
        """Test from_name raises KeyError for empty string."""
        with pytest.raises(KeyError) as excinfo:
            GridType.from_name('')
        assert 'Not supported grid modelling for' in str(excinfo.value)

    def test_from_name_with_partial_match_raises_key_error(self):
        """Test from_name raises KeyError for partial matches."""
        with pytest.raises(KeyError) as excinfo:
            GridType.from_name('atmo')
        assert 'Not supported grid modelling for atmo' in str(excinfo.value)

    def test_grid_type_iteration(self):
        """Test that GridType can be iterated over."""
        grid_types = list(GridType)
        assert len(grid_types) == 2
        assert GridType.ATMOS in grid_types
        assert GridType.OCEAN in grid_types

    def test_from_name_is_static_method(self):
        """Test that from_name can be called without instance."""
        # This should work without creating an instance
        result = GridType.from_name('ocean')
        assert result == GridType.OCEAN


class TestGridLabel:
    """Test suite for GridLabel abstract enum."""

    def test_grid_label_is_enum(self):
        """Test that GridLabel is an Enum."""
        assert issubclass(GridLabel, Enum)

    def test_grid_label_has_abc_enum_meta(self):
        """Test that GridLabel uses ABCEnumMeta metaclass."""
        assert type(GridLabel) == ABCEnumMeta

    def test_grid_label_has_from_name_method(self):
        """Test that GridLabel has from_name abstract method."""
        assert hasattr(GridLabel, 'from_name')
        assert callable(getattr(GridLabel, 'from_name'))

    def test_grid_label_init_parameters(self):
        """Test that GridLabel.__init__ accepts correct parameters."""
        # We can't instantiate abstract enum directly, but we can check signature
        import inspect
        sig = inspect.signature(GridLabel.__init__)
        params = list(sig.parameters.keys())
        assert 'self' in params
        assert 'grid_name' in params
        assert 'label' in params
        assert 'extra_info' in params

    def test_grid_label_cannot_be_instantiated_directly(self):
        """
        Test that GridLabel cannot be instantiated directly.

        This is a characteristic of abstract enums - they need concrete implementations.
        Since GridLabel has no concrete enum members defined and has abstract methods,
        it cannot be used directly.
        """
        # GridLabel itself has no members and is abstract
        # Attempting to iterate or access members should yield nothing
        members = list(GridLabel.__members__.values())
        assert len(members) == 0


class TestGridInfo:
    """Test suite for GridInfo abstract class."""

    def test_grid_info_is_abstract_base_class(self):
        """Test that GridInfo has ABCMeta as metaclass."""
        assert type(GridInfo) == ABCMeta

    def test_grid_info_has_init_method(self):
        """Test that GridInfo has __init__ method."""
        assert hasattr(GridInfo, '__init__')

    def test_grid_info_has_get_type_method(self):
        """Test that GridInfo has get_type method."""
        assert hasattr(GridInfo, 'get_type')
        assert callable(getattr(GridInfo, 'get_type'))

    def test_grid_info_has_model_info_property(self):
        """Test that GridInfo has model_info property."""
        assert hasattr(GridInfo, 'model_info')
        assert isinstance(GridInfo.model_info, property)

    def test_grid_info_has_nominal_resolution_property(self):
        """Test that GridInfo has nominal_resolution property."""
        assert hasattr(GridInfo, 'nominal_resolution')
        assert isinstance(GridInfo.nominal_resolution, property)

    def test_grid_info_has_grid_description_prefix_property(self):
        """Test that GridInfo has grid_description_prefix property."""
        assert hasattr(GridInfo, 'grid_description_prefix')
        assert isinstance(GridInfo.grid_description_prefix, property)

    def test_grid_info_has_longitude_property(self):
        """Test that GridInfo has longitude property."""
        assert hasattr(GridInfo, 'longitude')
        assert isinstance(GridInfo.longitude, property)

    def test_grid_info_has_latitude_property(self):
        """Test that GridInfo has latitude property."""
        assert hasattr(GridInfo, 'latitude')
        assert isinstance(GridInfo.latitude, property)

    def test_grid_info_has_v_latitude_property(self):
        """Test that GridInfo has v_latitude property."""
        assert hasattr(GridInfo, 'v_latitude')
        assert isinstance(GridInfo.v_latitude, property)

    def test_grid_info_has_levels_property(self):
        """Test that GridInfo has levels property."""
        assert hasattr(GridInfo, 'levels')
        assert isinstance(GridInfo.levels, property)

    def test_grid_info_has_masks_property(self):
        """Test that GridInfo has masks property."""
        assert hasattr(GridInfo, 'masks')
        assert isinstance(GridInfo.masks, property)

    def test_grid_info_has_replacement_coordinates_file_property(self):
        """Test that GridInfo has replacement_coordinates_file property."""
        assert hasattr(GridInfo, 'replacement_coordinates_file')
        assert isinstance(GridInfo.replacement_coordinates_file, property)

    def test_grid_info_has_ancil_filenames_method(self):
        """Test that GridInfo has ancil_filenames method."""
        assert hasattr(GridInfo, 'ancil_filenames')
        assert callable(getattr(GridInfo, 'ancil_filenames'))

    def test_grid_info_has_ancil_variables_method(self):
        """Test that GridInfo has ancil_variables method."""
        assert hasattr(GridInfo, 'ancil_variables')
        assert callable(getattr(GridInfo, 'ancil_variables'))

    def test_grid_info_has_hybrid_heights_files_method(self):
        """Test that GridInfo has hybrid_heights_files method."""
        assert hasattr(GridInfo, 'hybrid_heights_files')
        assert callable(getattr(GridInfo, 'hybrid_heights_files'))

    def test_grid_info_cannot_be_instantiated(self):
        """Test that GridInfo cannot be instantiated directly due to abstract methods."""
        with pytest.raises(TypeError) as excinfo:
            GridInfo(GridType.ATMOS)
        assert "abstract" in str(excinfo.value).lower()


class TestGridInfoConcrete:
    """Test suite for concrete GridInfo implementation to verify functionality."""

    def test_concrete_grid_info_initialization(self):
        """Test that a concrete implementation can be initialized and get_type works."""

        class ConcreteGridInfo(GridInfo):
            """Minimal concrete implementation for testing."""

            @property
            def model_info(self):
                return "test_model"

            @property
            def nominal_resolution(self):
                return "100km"

            @property
            def grid_description_prefix(self):
                return "test_prefix"

            @property
            def longitude(self):
                return 360

            @property
            def latitude(self):
                return 180

            @property
            def v_latitude(self):
                return 179

            @property
            def levels(self):
                return 85

            @property
            def masks(self):
                return {}

            @property
            def replacement_coordinates_file(self):
                return "coords.nc"

            def ancil_filenames(self):
                return ["ancil1.nc", "ancil2.nc"]

            def ancil_variables(self):
                return ["var1", "var2"]

            def hybrid_heights_files(self):
                return ["heights.nc"]

        # Test with ATMOS grid type
        grid_info = ConcreteGridInfo(GridType.ATMOS)
        assert grid_info.get_type() == GridType.ATMOS

        # Test with OCEAN grid type
        grid_info_ocean = ConcreteGridInfo(GridType.OCEAN)
        assert grid_info_ocean.get_type() == GridType.OCEAN

    def test_concrete_grid_info_all_properties_and_methods(self):
        """Test that all properties and methods work correctly on concrete implementation."""

        class DetailedConcreteGridInfo(GridInfo):
            """Detailed concrete implementation for comprehensive testing."""

            @property
            def model_info(self):
                return "detailed_model"

            @property
            def nominal_resolution(self):
                return "50km"

            @property
            def grid_description_prefix(self):
                return "detailed_prefix"

            @property
            def longitude(self):
                return 720

            @property
            def latitude(self):
                return 360

            @property
            def v_latitude(self):
                return 359

            @property
            def levels(self):
                return 100

            @property
            def masks(self):
                return {"grid-V": "-1:None:None,180:None:None"}

            @property
            def replacement_coordinates_file(self):
                return "replacement_coords.nc"

            def ancil_filenames(self):
                return ["file1.nc", "file2.nc", "file3.nc"]

            def ancil_variables(self):
                return ["temp", "pressure", "humidity"]

            def hybrid_heights_files(self):
                return ["heights1.nc", "heights2.nc"]

        grid_info = DetailedConcreteGridInfo(GridType.OCEAN)

        # Test get_type
        assert grid_info.get_type() == GridType.OCEAN

        # Test properties
        assert grid_info.model_info == "detailed_model"
        assert grid_info.nominal_resolution == "50km"
        assert grid_info.grid_description_prefix == "detailed_prefix"
        assert grid_info.longitude == 720
        assert grid_info.latitude == 360
        assert grid_info.v_latitude == 359
        assert grid_info.levels == 100
        assert grid_info.masks == {"grid-V": "-1:None:None,180:None:None"}
        assert grid_info.replacement_coordinates_file == "replacement_coords.nc"

        # Test methods
        assert grid_info.ancil_filenames() == ["file1.nc", "file2.nc", "file3.nc"]
        assert grid_info.ancil_variables() == ["temp", "pressure", "humidity"]
        assert grid_info.hybrid_heights_files() == ["heights1.nc", "heights2.nc"]

    def test_concrete_grid_info_with_empty_returns(self):
        """Test concrete implementation with empty lists and dicts."""

        class EmptyConcreteGridInfo(GridInfo):
            """Concrete implementation returning empty collections."""

            @property
            def model_info(self):
                return ""

            @property
            def nominal_resolution(self):
                return ""

            @property
            def grid_description_prefix(self):
                return ""

            @property
            def longitude(self):
                return 0

            @property
            def latitude(self):
                return 0

            @property
            def v_latitude(self):
                return 0

            @property
            def levels(self):
                return 0

            @property
            def masks(self):
                return {}

            @property
            def replacement_coordinates_file(self):
                return ""

            def ancil_filenames(self):
                return []

            def ancil_variables(self):
                return []

            def hybrid_heights_files(self):
                return []

        grid_info = EmptyConcreteGridInfo(GridType.ATMOS)

        assert grid_info.get_type() == GridType.ATMOS
        assert grid_info.model_info == ""
        assert grid_info.longitude == 0
        assert grid_info.ancil_filenames() == []
        assert grid_info.masks == {}


class TestGridLabelConcrete:
    """Test suite for concrete GridLabel implementation to verify functionality."""

    def test_concrete_grid_label_initialization(self):
        """Test that a concrete GridLabel enum can be created and initialized."""

        class ConcreteGridLabel(GridLabel):
            """Minimal concrete implementation for testing."""

            @classmethod
            def from_name(cls, name: str):
                for label in ConcreteGridLabel:
                    if label.grid_name == name.lower():
                        return label
                raise KeyError(f'Not supported grid label for {name}')

            NATIVE = 'native', 'gn', False
            REGRIDDED = 'regridded', 'gr', True

        # Test that enum members have correct attributes
        assert ConcreteGridLabel.NATIVE.grid_name == 'native'
        assert ConcreteGridLabel.NATIVE.label == 'gn'
        assert ConcreteGridLabel.NATIVE.extra_info is False

        assert ConcreteGridLabel.REGRIDDED.grid_name == 'regridded'
        assert ConcreteGridLabel.REGRIDDED.label == 'gr'
        assert ConcreteGridLabel.REGRIDDED.extra_info is True

    def test_concrete_grid_label_from_name(self):
        """Test from_name method on concrete implementation."""

        class TestGridLabel(GridLabel):
            """Test concrete implementation."""

            @classmethod
            def from_name(cls, name: str):
                for label in TestGridLabel:
                    if label.grid_name == name.lower():
                        return label
                raise KeyError(f'Not supported grid label for {name}')

            NATIVE = 'native', 'gn', False
            UGRID = 'ugrid', 'gn', True

        # Test successful lookups
        result = TestGridLabel.from_name('native')
        assert result == TestGridLabel.NATIVE

        result = TestGridLabel.from_name('NATIVE')
        assert result == TestGridLabel.NATIVE

        result = TestGridLabel.from_name('ugrid')
        assert result == TestGridLabel.UGRID

        # Test failure case
        with pytest.raises(KeyError) as excinfo:
            TestGridLabel.from_name('unknown')
        assert 'Not supported grid label for unknown' in str(excinfo.value)

    def test_concrete_grid_label_iteration(self):
        """Test that concrete GridLabel can be iterated."""

        class IterableGridLabel(GridLabel):
            """Concrete implementation for iteration testing."""

            @classmethod
            def from_name(cls, name: str):
                for label in IterableGridLabel:
                    if label.grid_name == name.lower():
                        return label
                raise KeyError(f'Not supported grid label for {name}')

            LABEL1 = 'label1', 'l1', False
            LABEL2 = 'label2', 'l2', True
            LABEL3 = 'label3', 'l3', False

        labels = list(IterableGridLabel)
        assert len(labels) == 3
        assert IterableGridLabel.LABEL1 in labels
        assert IterableGridLabel.LABEL2 in labels
        assert IterableGridLabel.LABEL3 in labels

    def test_concrete_grid_label_extra_info_combinations(self):
        """Test GridLabel with various extra_info flag values."""

        class FlagTestGridLabel(GridLabel):
            """Test implementation with different flag values."""

            @classmethod
            def from_name(cls, name: str):
                for label in FlagTestGridLabel:
                    if label.grid_name == name.lower():
                        return label
                raise KeyError(f'Not supported grid label for {name}')

            NO_EXTRA = 'no-extra', 'ne', False
            WITH_EXTRA = 'with-extra', 'we', True

        assert FlagTestGridLabel.NO_EXTRA.extra_info is False
        assert FlagTestGridLabel.WITH_EXTRA.extra_info is True

        # Verify we can retrieve via from_name and check flags
        result = FlagTestGridLabel.from_name('no-extra')
        assert result.extra_info is False

        result = FlagTestGridLabel.from_name('with-extra')
        assert result.extra_info is True
