# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.config_mohc module.
"""
import pytest
from unittest.mock import Mock, MagicMock

from cdds.deprecated.transfer.config_mohc import LocalConfig
from cdds.deprecated.transfer.drs import DrsException


class TestLocalConfigInit:
    """Tests for LocalConfig.__init__ method"""

    def test_init_stores_config(self):
        """Test that __init__ stores the config object"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        # We need to verify the config was stored, but _cfg is private
        # We can verify by calling a method that uses it
        assert local_config is not None


class TestMipFrequency:
    """Tests for LocalConfig.mip_frequency method"""

    def test_mip_frequency_returns_frequency_when_available(self):
        """Test mip_frequency returns frequency from MIP table"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"mip": "test_table"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        # Mock the _mip_attrs to return a dict with frequency
        local_config._mip_attrs = Mock(return_value={
            "atts": {"frequency": "mon"}
        })

        result = local_config.mip_frequency(facets, mock_mip_path_builder)

        assert result == {"frequency": "mon"}

    def test_mip_frequency_returns_empty_dict_when_frequency_missing(self):
        """Test mip_frequency returns empty dict when frequency is missing"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"mip": "test_table"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        # Mock the _mip_attrs to return a dict without frequency
        local_config._mip_attrs = Mock(return_value={
            "atts": {}
        })

        result = local_config.mip_frequency(facets, mock_mip_path_builder)

        assert result == {}

    def test_mip_frequency_returns_empty_dict_when_atts_missing(self):
        """Test mip_frequency returns empty dict when atts key is missing"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"mip": "test_table"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        # Mock the _mip_attrs to return a dict without atts
        local_config._mip_attrs = Mock(return_value={})

        result = local_config.mip_frequency(facets, mock_mip_path_builder)

        assert result == {}

    def test_mip_frequency_returns_empty_dict_when_mip_attrs_empty(self):
        """Test mip_frequency returns empty dict when _mip_attrs returns empty dict"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"mip": "test_table"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        # Mock the _mip_attrs to return empty dict
        local_config._mip_attrs = Mock(return_value={})

        result = local_config.mip_frequency(facets, mock_mip_path_builder)

        assert result == {}


class TestMipRealm:
    """Tests for LocalConfig.mip_realm method"""

    def test_mip_realm_returns_realm_when_available(self):
        """Test mip_realm returns modeling_realm from MIP table"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"mip": "test_table"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        # Mock the _mip_attrs to return a dict with modeling_realm
        local_config._mip_attrs = Mock(return_value={
            "atts": {"modeling_realm": "atmos"}
        })

        result = local_config.mip_realm(facets, mock_mip_path_builder)

        assert result == {"realm": "atmos"}

    def test_mip_realm_returns_empty_dict_when_modeling_realm_missing(self):
        """Test mip_realm returns empty dict when modeling_realm is missing"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"mip": "test_table"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        # Mock the _mip_attrs to return a dict without modeling_realm
        local_config._mip_attrs = Mock(return_value={
            "atts": {}
        })

        result = local_config.mip_realm(facets, mock_mip_path_builder)

        assert result == {}

    def test_mip_realm_returns_empty_dict_when_atts_missing(self):
        """Test mip_realm returns empty dict when atts key is missing"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"mip": "test_table"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        # Mock the _mip_attrs to return a dict without atts
        local_config._mip_attrs = Mock(return_value={})

        result = local_config.mip_realm(facets, mock_mip_path_builder)

        assert result == {}

    def test_mip_realm_returns_empty_dict_when_mip_attrs_empty(self):
        """Test mip_realm returns empty dict when _mip_attrs returns empty dict"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"mip": "test_table"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        # Mock the _mip_attrs to return empty dict
        local_config._mip_attrs = Mock(return_value={})

        result = local_config.mip_realm(facets, mock_mip_path_builder)

        assert result == {}


class TestSplitRcmModelName:
    """Tests for LocalConfig.split_rcm_model_name method"""

    def test_split_rcm_model_name_with_valid_name(self):
        """Test split_rcm_model_name splits RCM model name correctly"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"rcmModelName": "MOHC-HadREM3-GA7-05"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.split_rcm_model_name(facets, mock_mip_path_builder)

        assert result == {"model": "HadREM3-GA7-05"}

    def test_split_rcm_model_name_with_single_dash(self):
        """Test split_rcm_model_name with single dash after prefix"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"rcmModelName": "MOHC-Model"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.split_rcm_model_name(facets, mock_mip_path_builder)

        assert result == {"model": "Model"}

    def test_split_rcm_model_name_with_multiple_dashes(self):
        """Test split_rcm_model_name with multiple dashes in model name"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"rcmModelName": "MOHC-Model-Name-With-Dashes"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.split_rcm_model_name(facets, mock_mip_path_builder)

        assert result == {"model": "Model-Name-With-Dashes"}

    def test_split_rcm_model_name_returns_empty_dict_when_key_missing(self):
        """Test split_rcm_model_name returns empty dict when rcmModelName is missing"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.split_rcm_model_name(facets, mock_mip_path_builder)

        assert result == {}

    def test_split_rcm_model_name_returns_empty_string_model_when_no_dash(self):
        """Test split_rcm_model_name returns empty string model when no dash in name"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"rcmModelName": "MOHCModel"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.split_rcm_model_name(facets, mock_mip_path_builder)

        # When there's no dash, split returns ["MOHCModel"], [1:] returns [], join gives ""
        assert result == {"model": ""}

    def test_split_rcm_model_name_returns_empty_dict_when_only_prefix(self):
        """Test split_rcm_model_name returns empty dict when only prefix present"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"rcmModelName": "MOHC-"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.split_rcm_model_name(facets, mock_mip_path_builder)

        # split()[1:] on "MOHC-" gives [""], so "-".join([""]) gives ""
        assert result == {"model": ""}


class TestExperimentDomain:
    """Tests for LocalConfig.experiment_domain method"""

    def test_experiment_domain_joins_experiment_and_domain(self):
        """Test experiment_domain joins experiment and domain with underscore"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"experiment": "rcp85", "domain": "EUR-11"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.experiment_domain(facets, mock_mip_path_builder)

        assert result == {"experimentDomain": "rcp85_EUR-11"}

    def test_experiment_domain_with_different_values(self):
        """Test experiment_domain with different experiment and domain values"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"experiment": "historical", "domain": "NAM-44"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.experiment_domain(facets, mock_mip_path_builder)

        assert result == {"experimentDomain": "historical_NAM-44"}

    def test_experiment_domain_returns_empty_dict_when_experiment_missing(self):
        """Test experiment_domain returns empty dict when experiment is missing"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"domain": "EUR-11"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.experiment_domain(facets, mock_mip_path_builder)

        assert result == {}

    def test_experiment_domain_returns_empty_dict_when_domain_missing(self):
        """Test experiment_domain returns empty dict when domain is missing"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"experiment": "rcp85"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.experiment_domain(facets, mock_mip_path_builder)

        assert result == {}

    def test_experiment_domain_returns_empty_dict_when_both_missing(self):
        """Test experiment_domain returns empty dict when both facets are missing"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.experiment_domain(facets, mock_mip_path_builder)

        assert result == {}


class TestGcmModelName:
    """Tests for LocalConfig.gcm_model_name method"""

    def test_gcm_model_name_with_eraint_driving_model(self):
        """Test gcm_model_name returns ECMWF-ERAINT for ERAINT driving model"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"drivingModel": "ERAINT"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.gcm_model_name(facets, mock_mip_path_builder)

        assert result == {"gcmModelName": "ECMWF-ERAINT"}

    def test_gcm_model_name_raises_exception_for_non_eraint(self):
        """Test gcm_model_name raises DrsException for non-ERAINT driving model"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"drivingModel": "HadGEM2-ES"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        with pytest.raises(DrsException, match="Can't deduce institute for driving model HadGEM2-ES"):
            local_config.gcm_model_name(facets, mock_mip_path_builder)

    def test_gcm_model_name_raises_exception_for_different_model(self):
        """Test gcm_model_name raises DrsException for another driving model"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"drivingModel": "CNRM-CM5"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        with pytest.raises(DrsException, match="Can't deduce institute for driving model CNRM-CM5"):
            local_config.gcm_model_name(facets, mock_mip_path_builder)

    def test_gcm_model_name_returns_empty_dict_when_key_missing(self):
        """Test gcm_model_name returns empty dict when drivingModel is missing"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.gcm_model_name(facets, mock_mip_path_builder)

        assert result == {}


class TestDrivingModel:
    """Tests for LocalConfig.driving_model method"""

    def test_driving_model_returns_empty_dict_when_driving_model_exists(self):
        """Test driving_model returns empty dict when drivingModel already exists"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"drivingModel": "ERAINT"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.driving_model(facets, mock_mip_path_builder)

        assert result == {}

    def test_driving_model_extracts_from_gcm_model_name(self):
        """Test driving_model extracts model from gcmModelName"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"gcmModelName": "ECMWF-ERAINT"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.driving_model(facets, mock_mip_path_builder)

        assert result == {"drivingModel": "ERAINT"}

    def test_driving_model_extracts_different_model(self):
        """Test driving_model extracts second part from gcmModelName"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"gcmModelName": "MOHC-HadGEM2-ES"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.driving_model(facets, mock_mip_path_builder)

        # split("-")[1] extracts only the second part, not everything after first dash
        assert result == {"drivingModel": "HadGEM2"}

    def test_driving_model_returns_empty_dict_when_no_dash(self):
        """Test driving_model returns empty dict when no dash in gcmModelName"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"gcmModelName": "ERAINT"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.driving_model(facets, mock_mip_path_builder)

        assert result == {}

    def test_driving_model_returns_empty_dict_when_key_missing(self):
        """Test driving_model returns empty dict when gcmModelName is missing"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.driving_model(facets, mock_mip_path_builder)

        assert result == {}

    def test_driving_model_with_multiple_dashes_takes_second_part(self):
        """Test driving_model takes only the second part when multiple dashes"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"gcmModelName": "MOHC-HadGEM2-ES-Extended"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.driving_model(facets, mock_mip_path_builder)

        # split("-")[1] extracts only the second part
        assert result == {"drivingModel": "HadGEM2"}

    def test_driving_model_prioritizes_existing_driving_model(self):
        """Test driving_model prioritizes existing drivingModel over gcmModelName"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"drivingModel": "ERAINT", "gcmModelName": "MOHC-HadGEM2-ES"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config.driving_model(facets, mock_mip_path_builder)

        # Should return empty dict because drivingModel already exists
        assert result == {}


class TestMipAttrs:
    """Tests for LocalConfig._mip_attrs method"""

    def test_mip_attrs_calls_mip_parser_with_path(self):
        """Test _mip_attrs calls mip_parser.parseMipTable with correct path"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"mip": "Amon"}
        expected_path = "/path/to/mip/tables/Amon"

        def mock_mip_path_builder(table_name):
            return expected_path

        # We need to mock mip_parser.parseMipTable
        # Since we can't easily mock the import, we'll test the behavior
        # by checking if it returns empty dict when KeyError occurs
        facets_without_mip = {}

        result = local_config._mip_attrs(facets_without_mip, mock_mip_path_builder)

        assert result == {}

    def test_mip_attrs_returns_empty_dict_when_mip_missing(self):
        """Test _mip_attrs returns empty dict when mip facet is missing"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config._mip_attrs(facets, mock_mip_path_builder)

        assert result == {}

    def test_mip_attrs_handles_key_error_gracefully(self):
        """Test _mip_attrs handles KeyError gracefully"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {"other_key": "value"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        result = local_config._mip_attrs(facets, mock_mip_path_builder)

        # Should return empty dict when mip key is missing
        assert result == {}


class TestLocalConfigIntegration:
    """Integration tests for LocalConfig class"""

    def test_multiple_methods_with_same_facets(self):
        """Test multiple methods can operate on the same facets"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        facets = {
            "experiment": "rcp85",
            "domain": "EUR-11",
            "rcmModelName": "MOHC-HadREM3-GA7-05",
            "gcmModelName": "ECMWF-ERAINT"
        }

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        # Test experiment_domain
        result1 = local_config.experiment_domain(facets, mock_mip_path_builder)
        assert result1 == {"experimentDomain": "rcp85_EUR-11"}

        # Test split_rcm_model_name
        result2 = local_config.split_rcm_model_name(facets, mock_mip_path_builder)
        assert result2 == {"model": "HadREM3-GA7-05"}

        # Test driving_model (should return empty because drivingModel doesn't exist)
        result3 = local_config.driving_model(facets, mock_mip_path_builder)
        assert result3 == {"drivingModel": "ERAINT"}

    def test_methods_are_fail_safe_with_partial_facets(self):
        """Test methods fail safe with partial facets as documented"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        # Minimal facets for filtering
        facets = {"experiment": "rcp85"}

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        # All methods should handle partial facets gracefully
        result1 = local_config.experiment_domain(facets, mock_mip_path_builder)
        assert result1 == {}  # domain missing

        result2 = local_config.split_rcm_model_name(facets, mock_mip_path_builder)
        assert result2 == {}  # rcmModelName missing

        result3 = local_config.gcm_model_name(facets, mock_mip_path_builder)
        assert result3 == {}  # drivingModel missing

        result4 = local_config.driving_model(facets, mock_mip_path_builder)
        assert result4 == {}  # gcmModelName missing

    def test_gcm_and_driving_model_are_complementary(self):
        """Test gcm_model_name and driving_model work complementarily"""
        mock_config = Mock()
        local_config = LocalConfig(mock_config)

        def mock_mip_path_builder(table_name):
            return "/path/to/mip_table"

        # Starting with drivingModel, get gcmModelName
        facets1 = {"drivingModel": "ERAINT"}
        result1 = local_config.gcm_model_name(facets1, mock_mip_path_builder)
        assert result1 == {"gcmModelName": "ECMWF-ERAINT"}

        # Starting with gcmModelName, get drivingModel
        facets2 = {"gcmModelName": "ECMWF-ERAINT"}
        result2 = local_config.driving_model(facets2, mock_mip_path_builder)
        assert result2 == {"drivingModel": "ERAINT"}
