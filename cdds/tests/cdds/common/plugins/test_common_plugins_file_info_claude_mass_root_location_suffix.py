"""
Tests for cdds.common.plugins.file_info.mass_root_location_suffix method.

This module tests the mass_root_location_suffix method for:
- GlobalModelFileInfo class
- RegionalModelFileInfo class
"""

import pytest
from unittest.mock import Mock
from cdds.common.plugins.file_info import GlobalModelFileInfo, RegionalModelFileInfo
from cdds.common.request.request import Request
from cdds.common.request.metadata_section import MetadataSection
from cdds.common.request.attributes_section import GlobalAttributesSection


class TestGlobalModelFileInfoMassRootLocationSuffix:
    """Test suite for GlobalModelFileInfo.mass_root_location_suffix method."""

    def test_mass_root_location_suffix_basic(self):
        """Test mass_root_location_suffix returns correct path with basic parameters."""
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
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = 'CMIP6/CMIP/MOHC/HadGEM3-GC31-LL/historical/r1i1p1f1'
        assert result == expected

    def test_mass_root_location_suffix_with_scenario_mip(self):
        """Test mass_root_location_suffix with ScenarioMIP."""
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
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = 'CMIP6/ScenarioMIP/MOHC/HadGEM3-GC31-LL/ssp585/r1i1p1f1'
        assert result == expected

    def test_mass_root_location_suffix_with_different_variant_label(self):
        """Test mass_root_location_suffix with different variant_label."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP6'
        request.metadata.mip = 'CMIP'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadGEM3-GC31-LL'
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r2i1p1f2'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = 'CMIP6/CMIP/MOHC/HadGEM3-GC31-LL/historical/r2i1p1f2'
        assert result == expected

    def test_mass_root_location_suffix_with_different_model_id(self):
        """Test mass_root_location_suffix with different model_id."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP6'
        request.metadata.mip = 'CMIP'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadGEM3-GC31-MM'
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = 'CMIP6/CMIP/MOHC/HadGEM3-GC31-MM/historical/r1i1p1f1'
        assert result == expected

    def test_mass_root_location_suffix_with_different_experiment(self):
        """Test mass_root_location_suffix with different experiment_id."""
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
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = 'CMIP6/CMIP/MOHC/HadGEM3-GC31-LL/piControl/r1i1p1f1'
        assert result == expected

    def test_mass_root_location_suffix_with_different_institution(self):
        """Test mass_root_location_suffix with different institution_id."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP6'
        request.metadata.mip = 'CMIP'
        request.metadata.institution_id = 'NCAR'
        request.metadata.model_id = 'CESM2'
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = 'CMIP6/CMIP/NCAR/CESM2/historical/r1i1p1f1'
        assert result == expected

    def test_mass_root_location_suffix_with_cmip5(self):
        """Test mass_root_location_suffix with CMIP5 mip_era."""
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
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = 'CMIP5/historical/MOHC/HadGEM2-ES/historical/r1i1p1'
        assert result == expected

    def test_mass_root_location_suffix_path_components(self):
        """Test that mass_root_location_suffix contains expected number of path components."""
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
        result = file_info.mass_root_location_suffix(request)

        # Assert - should have 5 path separators (6 components)
        assert result.count('/') == 5


class TestRegionalModelFileInfoMassRootLocationSuffix:
    """Test suite for RegionalModelFileInfo.mass_root_location_suffix method."""

    def test_mass_root_location_suffix_basic(self):
        """Test mass_root_location_suffix returns correct path with basic parameters."""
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
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/EUR-11/MOHC/MOHC-HadGEM3-GC31-LL/'
                   'historical/r1i1p1f1/HadREM3-GA7-05/v1')
        assert result == expected

    def test_mass_root_location_suffix_with_different_domain(self):
        """Test mass_root_location_suffix with different domain."""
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
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/AFR-44/MOHC/MOHC-HadGEM3-GC31-LL/'
                   'historical/r1i1p1f1/HadREM3-GA7-05/v1')
        assert result == expected

    def test_mass_root_location_suffix_with_different_driving_source(self):
        """Test mass_root_location_suffix with different driving_source_id."""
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
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/EUR-11/MOHC/ECMWF-EC-EARTH/'
                   'historical/r1i1p1f1/HadREM3-GA7-05/v1')
        assert result == expected

    def test_mass_root_location_suffix_with_different_driving_experiment(self):
        """Test mass_root_location_suffix with different driving_experiment."""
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
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/EUR-11/MOHC/MOHC-HadGEM3-GC31-LL/'
                   'ssp585/r1i1p1f1/HadREM3-GA7-05/v1')
        assert result == expected

    def test_mass_root_location_suffix_with_different_driving_variant_label(self):
        """Test mass_root_location_suffix with different driving_variant_label."""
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
            'driving_variant_label': 'r2i1p1f2',
            'version_realization': 'v1'
        }

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/EUR-11/MOHC/MOHC-HadGEM3-GC31-LL/'
                   'historical/r2i1p1f2/HadREM3-GA7-05/v1')
        assert result == expected

    def test_mass_root_location_suffix_with_different_version_realization(self):
        """Test mass_root_location_suffix with different version_realization."""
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
            'version_realization': 'v2'
        }

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/EUR-11/MOHC/MOHC-HadGEM3-GC31-LL/'
                   'historical/r1i1p1f1/HadREM3-GA7-05/v2')
        assert result == expected

    def test_mass_root_location_suffix_with_different_model_id(self):
        """Test mass_root_location_suffix with different model_id."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CORDEX'
        request.metadata.mip = 'CMIP6'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadREM3-GA7-10'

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
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/EUR-11/MOHC/MOHC-HadGEM3-GC31-LL/'
                   'historical/r1i1p1f1/HadREM3-GA7-10/v1')
        assert result == expected

    def test_mass_root_location_suffix_with_different_institution(self):
        """Test mass_root_location_suffix with different institution_id."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CORDEX'
        request.metadata.mip = 'CMIP6'
        request.metadata.institution_id = 'SMHI'
        request.metadata.model_id = 'RCA4'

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
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = ('CORDEX/CORDEX/CMIP6/EUR-11/SMHI/MOHC-HadGEM3-GC31-LL/'
                   'historical/r1i1p1f1/RCA4/v1')
        assert result == expected

    def test_mass_root_location_suffix_path_components(self):
        """Test that mass_root_location_suffix contains expected number of path components."""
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
        result = file_info.mass_root_location_suffix(request)

        # Assert - should have 9 path separators (10 components)
        assert result.count('/') == 9

    def test_mass_root_location_suffix_with_different_mip_era(self):
        """Test mass_root_location_suffix with different mip_era."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.mip_era = 'CMIP5'
        request.metadata.mip = 'CMIP5'
        request.metadata.institution_id = 'MOHC'
        request.metadata.model_id = 'HadREM3-GA7-05'

        request.netcdf_global_attributes = Mock(spec=GlobalAttributesSection)
        request.netcdf_global_attributes.attributes = {
            'project_id': 'CORDEX',
            'domain': 'EUR-11',
            'driving_source_id': 'MOHC-HadGEM2-ES',
            'driving_experiment': 'historical',
            'driving_variant_label': 'r1i1p1',
            'version_realization': 'v1'
        }

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.mass_root_location_suffix(request)

        # Assert
        expected = ('CORDEX/CMIP5/CMIP5/EUR-11/MOHC/MOHC-HadGEM2-ES/'
                   'historical/r1i1p1/HadREM3-GA7-05/v1')
        assert result == expected
