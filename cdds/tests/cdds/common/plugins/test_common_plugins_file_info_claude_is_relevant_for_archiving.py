"""
Tests for cdds.common.plugins.file_info.is_relevant_for_archiving method.

This module tests the is_relevant_for_archiving method for:
- GlobalModelFileInfo class
- RegionalModelFileInfo class
"""

import pytest
from unittest.mock import Mock
from cdds.common.plugins.file_info import GlobalModelFileInfo, RegionalModelFileInfo
from cdds.common.request.request import Request
from cdds.common.request.metadata_section import MetadataSection


class TestGlobalModelFileInfoIsRelevantForArchiving:
    """Test suite for GlobalModelFileInfo.is_relevant_for_archiving method."""

    def test_is_relevant_for_archiving_with_matching_file(self):
        """Test is_relevant_for_archiving returns True for matching file."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.sub_experiment_id = 'none'
        request.metadata.model_id = 'HadGEM3-GC31-LL'

        variable_dict = {
            'out_var_name': 'tas',
            'mip_table_id': 'Amon'
        }

        nc_file = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is True

    def test_is_relevant_for_archiving_with_mismatched_experiment_id(self):
        """Test is_relevant_for_archiving returns False for mismatched experiment_id."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'piControl'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.sub_experiment_id = 'none'
        request.metadata.model_id = 'HadGEM3-GC31-LL'

        variable_dict = {
            'out_var_name': 'tas',
            'mip_table_id': 'Amon'
        }

        nc_file = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is False

    def test_is_relevant_for_archiving_with_mismatched_variant_label(self):
        """Test is_relevant_for_archiving returns False for mismatched variant_label."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r2i1p1f1'
        request.metadata.sub_experiment_id = 'none'
        request.metadata.model_id = 'HadGEM3-GC31-LL'

        variable_dict = {
            'out_var_name': 'tas',
            'mip_table_id': 'Amon'
        }

        nc_file = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is False

    def test_is_relevant_for_archiving_with_sub_experiment_matching(self):
        """Test is_relevant_for_archiving with sub_experiment_id in variant_label."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.sub_experiment_id = 's1985'
        request.metadata.model_id = 'HadGEM3-GC31-LL'

        variable_dict = {
            'out_var_name': 'tas',
            'mip_table_id': 'Amon'
        }

        nc_file = 'tas_Amon_HadGEM3-GC31-LL_historical_s1985-r1i1p1f1_gn_185001-194912.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is True

    def test_is_relevant_for_archiving_with_sub_experiment_mismatched(self):
        """Test is_relevant_for_archiving returns False for mismatched sub_experiment."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.sub_experiment_id = 's1985'
        request.metadata.model_id = 'HadGEM3-GC31-LL'

        variable_dict = {
            'out_var_name': 'tas',
            'mip_table_id': 'Amon'
        }

        # File has no sub_experiment prefix
        nc_file = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is False

    def test_is_relevant_for_archiving_with_mismatched_model_id(self):
        """Test is_relevant_for_archiving returns False for mismatched model_id."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.sub_experiment_id = 'none'
        request.metadata.model_id = 'HadGEM3-GC31-MM'

        variable_dict = {
            'out_var_name': 'tas',
            'mip_table_id': 'Amon'
        }

        nc_file = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is False

    def test_is_relevant_for_archiving_with_mismatched_variable(self):
        """Test is_relevant_for_archiving returns False for mismatched out_var_name."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.sub_experiment_id = 'none'
        request.metadata.model_id = 'HadGEM3-GC31-LL'

        variable_dict = {
            'out_var_name': 'pr',
            'mip_table_id': 'Amon'
        }

        nc_file = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is False

    def test_is_relevant_for_archiving_with_mismatched_mip_table(self):
        """Test is_relevant_for_archiving returns False for mismatched mip_table_id."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.sub_experiment_id = 'none'
        request.metadata.model_id = 'HadGEM3-GC31-LL'

        variable_dict = {
            'out_var_name': 'tas',
            'mip_table_id': 'day'
        }

        nc_file = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is False

    def test_is_relevant_for_archiving_with_invalid_filename_pattern(self):
        """Test is_relevant_for_archiving returns False for invalid filename pattern."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.sub_experiment_id = 'none'
        request.metadata.model_id = 'HadGEM3-GC31-LL'

        variable_dict = {
            'out_var_name': 'tas',
            'mip_table_id': 'Amon'
        }

        # Invalid filename format
        nc_file = 'invalid_filename.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is False

    def test_is_relevant_for_archiving_with_different_grid_label(self):
        """Test is_relevant_for_archiving matches with different grid labels."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.sub_experiment_id = 'none'
        request.metadata.model_id = 'HadGEM3-GC31-LL'

        variable_dict = {
            'out_var_name': 'tas',
            'mip_table_id': 'Amon'
        }

        # Grid label is 'gr' instead of 'gn', but this should still match
        nc_file = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gr_185001-194912.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is True

    def test_is_relevant_for_archiving_with_climatology_suffix(self):
        """Test is_relevant_for_archiving matches files with -clim suffix."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.sub_experiment_id = 'none'
        request.metadata.model_id = 'HadGEM3-GC31-LL'

        variable_dict = {
            'out_var_name': 'tas',
            'mip_table_id': 'Amon'
        }

        nc_file = 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912-clim.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is True

    def test_is_relevant_for_archiving_with_full_path(self):
        """Test is_relevant_for_archiving works with full file paths."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.experiment_id = 'historical'
        request.metadata.variant_label = 'r1i1p1f1'
        request.metadata.sub_experiment_id = 'none'
        request.metadata.model_id = 'HadGEM3-GC31-LL'

        variable_dict = {
            'out_var_name': 'tas',
            'mip_table_id': 'Amon'
        }

        # Full path - regex uses search() so it should still match
        nc_file = '/path/to/output/tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_185001-194912.nc'

        file_info = GlobalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is True


class TestRegionalModelFileInfoIsRelevantForArchiving:
    """Test suite for RegionalModelFileInfo.is_relevant_for_archiving method."""

    def test_is_relevant_for_archiving_with_matching_file(self):
        """Test is_relevant_for_archiving returns True for matching file."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.model_id = 'HadREM3-GA7-05'
        request.items_global_attributes = {
            'driving_experiment': 'historical'
        }

        variable_dict = {
            'out_var_name': 'tas'
        }

        nc_file = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is True

    def test_is_relevant_for_archiving_with_mismatched_model_id(self):
        """Test is_relevant_for_archiving returns False for mismatched model_id."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.model_id = 'RCA4'
        request.items_global_attributes = {
            'driving_experiment': 'historical'
        }

        variable_dict = {
            'out_var_name': 'tas'
        }

        nc_file = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is False

    def test_is_relevant_for_archiving_with_mismatched_variable(self):
        """Test is_relevant_for_archiving returns False for mismatched out_var_name."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.model_id = 'HadREM3-GA7-05'
        request.items_global_attributes = {
            'driving_experiment': 'historical'
        }

        variable_dict = {
            'out_var_name': 'pr'
        }

        nc_file = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is False

    def test_is_relevant_for_archiving_with_mismatched_driving_experiment(self):
        """Test is_relevant_for_archiving returns False for mismatched driving_experiment."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.model_id = 'HadREM3-GA7-05'
        request.items_global_attributes = {
            'driving_experiment': 'ssp585'
        }

        variable_dict = {
            'out_var_name': 'tas'
        }

        nc_file = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is False

    def test_is_relevant_for_archiving_with_invalid_filename_pattern(self):
        """Test is_relevant_for_archiving returns False for invalid filename pattern."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.model_id = 'HadREM3-GA7-05'
        request.items_global_attributes = {
            'driving_experiment': 'historical'
        }

        variable_dict = {
            'out_var_name': 'tas'
        }

        # Invalid filename format
        nc_file = 'invalid_filename.nc'

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is False

    def test_is_relevant_for_archiving_with_different_domain(self):
        """Test is_relevant_for_archiving matches with different domains."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.model_id = 'HadREM3-GA7-05'
        request.items_global_attributes = {
            'driving_experiment': 'historical'
        }

        variable_dict = {
            'out_var_name': 'tas'
        }

        # Domain is AFR-44 instead of EUR-11
        nc_file = 'tas_AFR-44_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is True

    def test_is_relevant_for_archiving_with_different_driving_model(self):
        """Test is_relevant_for_archiving matches with different driving models."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.model_id = 'HadREM3-GA7-05'
        request.items_global_attributes = {
            'driving_experiment': 'historical'
        }

        variable_dict = {
            'out_var_name': 'tas'
        }

        # Different driving model
        nc_file = 'tas_EUR-11_ECMWF-EC-EARTH_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is True

    def test_is_relevant_for_archiving_with_different_frequency(self):
        """Test is_relevant_for_archiving matches with different frequencies."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.model_id = 'HadREM3-GA7-05'
        request.items_global_attributes = {
            'driving_experiment': 'historical'
        }

        variable_dict = {
            'out_var_name': 'pr'
        }

        # Frequency is 'day' instead of 'mon'
        nc_file = 'pr_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_day_18500101-19491231.nc'

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is True

    def test_is_relevant_for_archiving_with_different_version(self):
        """Test is_relevant_for_archiving matches with different versions."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.model_id = 'HadREM3-GA7-05'
        request.items_global_attributes = {
            'driving_experiment': 'historical'
        }

        variable_dict = {
            'out_var_name': 'tas'
        }

        # Version is 'v2' instead of 'v1'
        nc_file = 'tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v2_mon_185001-194912.nc'

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is True

    def test_is_relevant_for_archiving_with_full_path(self):
        """Test is_relevant_for_archiving works with full file paths."""
        # Arrange
        request = Mock(spec=Request)
        request.metadata = Mock(spec=MetadataSection)
        request.metadata.model_id = 'HadREM3-GA7-05'
        request.items_global_attributes = {
            'driving_experiment': 'historical'
        }

        variable_dict = {
            'out_var_name': 'tas'
        }

        # Full path - regex uses search() so it should still match
        nc_file = '/path/to/output/tas_EUR-11_MOHC-HadGEM3-GC31-LL_historical_r1i1p1f1_MOHC_HadREM3-GA7-05_v1_mon_185001-194912.nc'

        file_info = RegionalModelFileInfo()

        # Act
        result = file_info.is_relevant_for_archiving(request, variable_dict, nc_file)

        # Assert
        assert result is True
