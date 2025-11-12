"""
Tests for cdds.common.plugins.file_info.mass_location_suffix method.

This module tests the mass_location_suffix method for:
- GlobalModelFileInfo class
- RegionalModelFileInfo class
"""

import pytest
from unittest.mock import Mock
from cdds.common.plugins.file_info import GlobalModelFileInfo, RegionalModelFileInfo
from cdds.common.request.request import Request
from cdds.common.request.metadata_section import MetadataSection
from cdds.common.request.attributes_section import GlobalAttributesSection


class TestGlobalModelFileInfoMassLocationSuffix:
    """Test suite for GlobalModelFileInfo.mass_location_suffix method."""

    def test_mass_location_suffix_with_all_parameters(self):
        """Test mass_location_suffix returns correct path with all parameters."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP6'
        request.metadata.mip = 'ScenarioMIP'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.metadata.experiment_id = 'ssp585'
        request.metadata.variant_label = 'r1i1p1f1'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='Amon',
            variable='tas',
            grid_label='gn',
            frequency='mon'
        )

        # Assert
        expected = 'CMIP6/ScenarioMIP/MOHC/HadGEM3-GC31-LL/ssp585/r1i1p1f1/Amon/tas/gn'
        assert result == expected

    def test_mass_location_suffix_with_different_mip_table(self):
        """Test mass_location_suffix with different mip_table parameter."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP6'
        request.metadata.mip = 'CMIP'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadGEM3-GC31-MM'
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r2i1p1f1'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='day',
            variable='pr',
            grid_label='gn',
            frequency='day'
        )

        # Assert
        expected = 'CMIP6/CMIP/MOHC/HadGEM3-GC31-MM/historical/r2i1p1f1/day/pr/gn'
        assert result == expected

    def test_mass_location_suffix_with_different_variable(self):
        """Test mass_location_suffix with different variable parameter."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP6'
        request.metadata.mip = 'CMIP'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.metadata.experiment_id = 'piControl'
        request.metadata.variant_label = 'r1i1p1f1'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='Amon',
            variable='hus',
            grid_label='gn',
            frequency='mon'
        )

        # Assert
        expected = 'CMIP6/CMIP/MOHC/HadGEM3-GC31-LL/piControl/r1i1p1f1/Amon/hus/gn'
        assert result == expected

    def test_mass_location_suffix_with_different_grid_label(self):
        """Test mass_location_suffix with different grid_label parameter."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP6'
        request.metadata.mip = 'CMIP'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='Amon',
            variable='tas',
            grid_label='gr',
            frequency='mon'
        )

        # Assert
        expected = 'CMIP6/CMIP/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/tas/gr'
        assert result == expected

    def test_mass_location_suffix_frequency_parameter_not_used(self):
        """Test that frequency parameter does not affect the output path for GlobalModelFileInfo."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP6'
        request.metadata.mip = 'CMIP'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'

        file_info = GlobalModelFileInfo()

        # Act - call with different frequencies
        result1 = file_info.mass_location_suffix(
            request=request,
            mip_table='Amon',
            variable='tas',
            grid_label='gn',
            frequency='mon'
        )
        result2 = file_info.mass_location_suffix(
            request=request,
            mip_table='Amon',
            variable='tas',
            grid_label='gn',
            frequency='day'
        )

        # Assert - both should produce the same result
        assert result1 == result2
        assert result1 == 'CMIP6/CMIP/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1/Amon/tas/gn'

    def test_mass_location_suffix_with_different_variant_label(self):
        """Test mass_location_suffix with different variant_label in metadata."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP6'
        request.metadata.mip = 'CMIP'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r3i2p1f2'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='Amon',
            variable='tas',
            grid_label='gn',
            frequency='mon'
        )

        # Assert
        expected = 'CMIP6/CMIP/MOHC/HadGEM3-GC31-LL/historical/r3i2p1f2/Amon/tas/gn'
        assert result == expected

    def test_mass_location_suffix_with_cmip5_era(self):
        """Test mass_location_suffix with CMIP5 mip_era."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP5'
        request.metadata.mip = 'historical'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadGEM2-ES'
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='Amon',
            variable='tas',
            grid_label='gn',
            frequency='mon'
        )

        # Assert
        expected = 'CMIP5/historical/MOHC/HadGEM2-ES/historical/r1i1p1/Amon/tas/gn'
        assert result == expected

    def test_mass_location_suffix_path_separators(self):
        """Test that mass_location_suffix uses correct OS path separators."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP6'
        request.metadata.mip = 'CMIP'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='Amon',
            variable='tas',
            grid_label='gn',
            frequency='mon'
        )

        # Assert - verify path contains forward slashes (os.path.join on Linux)
        assert '/' in result
        assert result.count('/') == 8


class TestRegionalModelFileInfoMassLocationSuffix:
    """Test suite for RegionalModelFileInfo.mass_location_suffix method."""

    def test_mass_location_suffix_with_all_parameters(self):
        """Test mass_location_suffix returns correct path with all parameters."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CORDEX'
        request.metadata.mip = 'CMIP6'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadREM3-GA7-05'

        request.netcdf_global_attributes = Mock(spec=GlobalAttributesSection)
        request.netcdf_global_attributes.attributes = {
            'project_id': 'CORDEX',
            'domain': 'EUR-11',
            'driving_source_id': 'MOHC-HadGEM3-GC31-LL',
            'driving_experiment': 'historical',
            'driving_variant_label': 'r1i1p1f1',
            'version_realization': 'v1'
        }

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='mon',
            variable='tas',
            grid_label='v1',
            frequency='mon'
        )

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/EUR-11/MOHC/MOHC-HadGEM3-GC31-LL/'
                   'historical/r1i1p1f1/HadREM3-GA7-05/v1/mon/tas')
        assert result == expected

    def test_mass_location_suffix_with_different_frequency(self):
        """Test mass_location_suffix with different frequency parameter."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CORDEX'
        request.metadata.mip = 'CMIP6'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadREM3-GA7-05'

        request.netcdf_global_attributes = Mock(spec=GlobalAttributesSection)
        request.netcdf_global_attributes.attributes = {
            'project_id': 'CORDEX',
            'domain': 'EUR-11',
            'driving_source_id': 'MOHC-HadGEM3-GC31-LL',
            'driving_experiment': 'historical',
            'driving_variant_label': 'r1i1p1f1',
            'version_realization': 'v1'
        }

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='day',
            variable='pr',
            grid_label='v1',
            frequency='day'
        )

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/EUR-11/MOHC/MOHC-HadGEM3-GC31-LL/'
                   'historical/r1i1p1f1/HadREM3-GA7-05/v1/day/pr')
        assert result == expected

    def test_mass_location_suffix_with_different_variable(self):
        """Test mass_location_suffix with different variable parameter."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CORDEX'
        request.metadata.mip = 'CMIP6'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadREM3-GA7-05'

        request.netcdf_global_attributes = Mock(spec=GlobalAttributesSection)
        request.netcdf_global_attributes.attributes = {
            'project_id': 'CORDEX',
            'domain': 'EUR-11',
            'driving_source_id': 'MOHC-HadGEM3-GC31-LL',
            'driving_experiment': 'ssp585',
            'driving_variant_label': 'r1i1p1f1',
            'version_realization': 'v1'
        }

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='mon',
            variable='hurs',
            grid_label='v1',
            frequency='mon'
        )

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/EUR-11/MOHC/MOHC-HadGEM3-GC31-LL/'
                   'ssp585/r1i1p1f1/HadREM3-GA7-05/v1/mon/hurs')
        assert result == expected

    def test_mass_location_suffix_mip_table_parameter_not_used(self):
        """Test that mip_table parameter does not affect the output path for RegionalModelFileInfo."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CORDEX'
        request.metadata.mip = 'CMIP6'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadREM3-GA7-05'

        request.netcdf_global_attributes = Mock(spec=GlobalAttributesSection)
        request.netcdf_global_attributes.attributes = {
            'project_id': 'CORDEX',
            'domain': 'EUR-11',
            'driving_source_id': 'MOHC-HadGEM3-GC31-LL',
            'driving_experiment': 'historical',
            'driving_variant_label': 'r1i1p1f1',
            'version_realization': 'v1'
        }

        file_info = RegionalModelFileInfo()

        # Act - call with different mip_tables
        result1 = file_info.mass_location_suffix(
            request=request,
            mip_table='mon',
            variable='tas',
            grid_label='v1',
            frequency='mon'
        )
        result2 = file_info.mass_location_suffix(
            request=request,
            mip_table='different_table',
            variable='tas',
            grid_label='v1',
            frequency='mon'
        )

        # Assert - both should produce the same result (mip_table ignored)
        assert result1 == result2

    def test_mass_location_suffix_grid_label_parameter_not_used(self):
        """Test that grid_label parameter does not affect the output path for RegionalModelFileInfo."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CORDEX'
        request.metadata.mip = 'CMIP6'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadREM3-GA7-05'

        request.netcdf_global_attributes = Mock(spec=GlobalAttributesSection)
        request.netcdf_global_attributes.attributes = {
            'project_id': 'CORDEX',
            'domain': 'EUR-11',
            'driving_source_id': 'MOHC-HadGEM3-GC31-LL',
            'driving_experiment': 'historical',
            'driving_variant_label': 'r1i1p1f1',
            'version_realization': 'v1'
        }

        file_info = RegionalModelFileInfo()

        # Act - call with different grid_labels
        result1 = file_info.mass_location_suffix(
            request=request,
            mip_table='mon',
            variable='tas',
            grid_label='gn',
            frequency='mon'
        )
        result2 = file_info.mass_location_suffix(
            request=request,
            mip_table='mon',
            variable='tas',
            grid_label='gr',
            frequency='mon'
        )

        # Assert - both should produce the same result (grid_label ignored)
        assert result1 == result2

    def test_mass_location_suffix_with_different_domain(self):
        """Test mass_location_suffix with different domain in global attributes."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CORDEX'
        request.metadata.mip = 'CMIP6'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadREM3-GA7-05'

        request.netcdf_global_attributes = Mock(spec=GlobalAttributesSection)
        request.netcdf_global_attributes.attributes = {
            'project_id': 'CORDEX',
            'domain': 'AFR-44',
            'driving_source_id': 'MOHC-HadGEM3-GC31-LL',
            'driving_experiment': 'historical',
            'driving_variant_label': 'r1i1p1f1',
            'version_realization': 'v1'
        }

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='mon',
            variable='tas',
            grid_label='v1',
            frequency='mon'
        )

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/AFR-44/MOHC/MOHC-HadGEM3-GC31-LL/'
                   'historical/r1i1p1f1/HadREM3-GA7-05/v1/mon/tas')
        assert result == expected

    def test_mass_location_suffix_with_different_driving_model(self):
        """Test mass_location_suffix with different driving_source_id."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CORDEX'
        request.metadata.mip = 'CMIP6'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadREM3-GA7-05'

        request.netcdf_global_attributes = Mock(spec=GlobalAttributesSection)
        request.netcdf_global_attributes.attributes = {
            'project_id': 'CORDEX',
            'domain': 'EUR-11',
            'driving_source_id': 'ECMWF-EC-EARTH',
            'driving_experiment': 'historical',
            'driving_variant_label': 'r1i1p1f1',
            'version_realization': 'v1'
        }

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='mon',
            variable='tas',
            grid_label='v1',
            frequency='mon'
        )

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/EUR-11/MOHC/ECMWF-EC-EARTH/'
                   'historical/r1i1p1f1/HadREM3-GA7-05/v1/mon/tas')
        assert result == expected

    def test_mass_location_suffix_path_separators(self):
        """Test that mass_location_suffix uses correct OS path separators."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CORDEX'
        request.metadata.mip = 'CMIP6'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadREM3-GA7-05'

        request.netcdf_global_attributes = Mock(spec=GlobalAttributesSection)
        request.netcdf_global_attributes.attributes = {
            'project_id': 'CORDEX',
            'domain': 'EUR-11',
            'driving_source_id': 'MOHC-HadGEM3-GC31-LL',
            'driving_experiment': 'historical',
            'driving_variant_label': 'r1i1p1f1',
            'version_realization': 'v1'
        }

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.mass_location_suffix(
            request=request,
            mip_table='mon',
            variable='tas',
            grid_label='v1',
            frequency='mon'
        )

        # Assert - verify path contains forward slashes (os.path.join on Linux)
        assert '/' in result
        assert result.count('/') == 11
