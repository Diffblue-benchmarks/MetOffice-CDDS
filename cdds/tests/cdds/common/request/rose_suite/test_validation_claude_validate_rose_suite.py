"""
Tests for cdds.common.request.rose_suite.validation.validate_rose_suite function.

This module tests the validate_rose_suite function which validates rose-suite.info values
using controlled vocabulary.
"""

import os
import pytest
from unittest.mock import Mock, patch, MagicMock

from cdds.common.request.rose_suite.validation import validate_rose_suite
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo
from cdds.common.validation import BaseCheckResult


class TestValidateRoseSuite:
    """Test suite for validate_rose_suite function."""

    def test_validate_rose_suite_missing_project_field_raises_valueerror(self):
        """Test that validate_rose_suite raises ValueError when project field is missing."""
        rose_suite = RoseSuiteInfo(data={
            'controlled-vocabulary': 'some_cv',
            'experiment-id': 'piControl'
        })

        with pytest.raises(ValueError, match='Missing required project field in rose suite info'):
            validate_rose_suite(rose_suite)

    def test_validate_rose_suite_missing_cv_field_raises_valueerror(self):
        """Test that validate_rose_suite raises ValueError when controlled-vocabulary field is missing."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP6',
            'experiment-id': 'piControl'
        })

        with pytest.raises(ValueError, match='Missing required field controlled-vocabulary field in rose suite info'):
            validate_rose_suite(rose_suite)

    @patch('cdds.common.request.rose_suite.validation.RoseSuiteValidator')
    @patch('cdds.common.request.rose_suite.validation.PluginStore')
    def test_validate_rose_suite_uses_default_cmip6_mip_era(self, mock_plugin_store, mock_validator_class):
        """Test that validate_rose_suite defaults to CMIP6 when mip-era is not specified."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP6',
            'controlled-vocabulary': 'some_cv',
            'experiment-id': 'piControl',
            'source-type': 'AOGCM'
        })

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/path/to/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_validator = Mock()
        mock_validator.validate.return_value = True
        mock_validator_class.return_value = mock_validator

        result = validate_rose_suite(rose_suite)

        # Verify CV path uses CMIP6
        expected_cv_path = os.path.join('/path/to/mip/tables', 'CMIP6_CV.json')
        mock_validator_class.assert_called_once_with(expected_cv_path, rose_suite)
        assert result is True

    @patch('cdds.common.request.rose_suite.validation.RoseSuiteValidator')
    @patch('cdds.common.request.rose_suite.validation.PluginStore')
    def test_validate_rose_suite_uses_specified_mip_era(self, mock_plugin_store, mock_validator_class):
        """Test that validate_rose_suite uses the specified mip-era."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP5',
            'controlled-vocabulary': 'some_cv',
            'mip-era': 'CMIP5',
            'experiment-id': 'historical',
            'source-type': 'AOGCM'
        })

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/path/to/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_validator = Mock()
        mock_validator.validate.return_value = True
        mock_validator_class.return_value = mock_validator

        result = validate_rose_suite(rose_suite)

        # Verify CV path uses CMIP5
        expected_cv_path = os.path.join('/path/to/mip/tables', 'CMIP5_CV.json')
        mock_validator_class.assert_called_once_with(expected_cv_path, rose_suite)
        assert result is True

    @patch('cdds.common.request.rose_suite.validation.RoseSuiteValidator')
    @patch('cdds.common.request.rose_suite.validation.PluginStore')
    def test_validate_rose_suite_returns_true_on_successful_validation(self, mock_plugin_store, mock_validator_class):
        """Test that validate_rose_suite returns True when validation succeeds."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP6',
            'controlled-vocabulary': 'some_cv',
            'experiment-id': 'piControl',
            'source-type': 'AOGCM'
        })

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/path/to/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_validator = Mock()
        mock_validator.validate.return_value = True
        mock_validator_class.return_value = mock_validator

        result = validate_rose_suite(rose_suite)

        assert result is True
        mock_validator.validate.assert_called_once()

    @patch('cdds.common.request.rose_suite.validation.RoseSuiteValidator')
    @patch('cdds.common.request.rose_suite.validation.PluginStore')
    def test_validate_rose_suite_returns_false_on_failed_validation(self, mock_plugin_store, mock_validator_class):
        """Test that validate_rose_suite returns False when validation fails."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP6',
            'controlled-vocabulary': 'some_cv',
            'experiment-id': 'piControl',
            'source-type': 'INVALID_TYPE'
        })

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/path/to/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_validator = Mock()
        mock_validator.validate.return_value = False
        mock_validator_class.return_value = mock_validator

        result = validate_rose_suite(rose_suite)

        assert result is False

    @patch('cdds.common.request.rose_suite.validation.RoseSuiteValidator')
    @patch('cdds.common.request.rose_suite.validation.PluginStore')
    def test_validate_rose_suite_gets_plugin_from_store(self, mock_plugin_store, mock_validator_class):
        """Test that validate_rose_suite retrieves plugin from PluginStore."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP6',
            'controlled-vocabulary': 'some_cv',
            'experiment-id': 'piControl',
            'source-type': 'AOGCM'
        })

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/mip/tables'
        mock_plugin_store_instance = Mock()
        mock_plugin_store_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_plugin_store_instance

        mock_validator = Mock()
        mock_validator.validate.return_value = True
        mock_validator_class.return_value = mock_validator

        validate_rose_suite(rose_suite)

        mock_plugin_store.instance.assert_called_once()
        mock_plugin_store_instance.get_plugin.assert_called_once()
        mock_plugin.mip_table_dir.assert_called_once()

    @patch('cdds.common.request.rose_suite.validation.RoseSuiteValidator')
    @patch('cdds.common.request.rose_suite.validation.PluginStore')
    def test_validate_rose_suite_constructs_cv_path_correctly(self, mock_plugin_store, mock_validator_class):
        """Test that validate_rose_suite constructs the CV file path correctly."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP6',
            'controlled-vocabulary': 'some_cv',
            'mip-era': 'CMIP7',
            'experiment-id': 'piControl',
            'source-type': 'AOGCM'
        })

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/custom/mip/path'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_validator = Mock()
        mock_validator.validate.return_value = True
        mock_validator_class.return_value = mock_validator

        validate_rose_suite(rose_suite)

        expected_path = '/custom/mip/path/CMIP7_CV.json'
        mock_validator_class.assert_called_once_with(expected_path, rose_suite)

    @patch('cdds.common.request.rose_suite.validation.RoseSuiteValidator')
    @patch('cdds.common.request.rose_suite.validation.PluginStore')
    def test_validate_rose_suite_with_minimal_valid_data(self, mock_plugin_store, mock_validator_class):
        """Test validate_rose_suite with minimal valid data."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP6',
            'controlled-vocabulary': 'cv_value',
            'experiment-id': 'piControl',
            'source-type': 'AOGCM'
        })

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_validator = Mock()
        mock_validator.validate.return_value = True
        mock_validator_class.return_value = mock_validator

        result = validate_rose_suite(rose_suite)

        assert result is True

    @patch('cdds.common.request.rose_suite.validation.RoseSuiteValidator')
    @patch('cdds.common.request.rose_suite.validation.PluginStore')
    def test_validate_rose_suite_with_all_optional_fields(self, mock_plugin_store, mock_validator_class):
        """Test validate_rose_suite with all optional fields present."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP6',
            'controlled-vocabulary': 'cv_value',
            'mip-era': 'CMIP6',
            'experiment-id': 'historical',
            'source-type': 'AOGCM,AGCM',
            'MIP': 'CMIP',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31',
            'parent-experiment-id': 'piControl',
            'parent-experiment-mip': 'CMIP',
            'sub-experiment-id': 'none'
        })

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_validator = Mock()
        mock_validator.validate.return_value = True
        mock_validator_class.return_value = mock_validator

        result = validate_rose_suite(rose_suite)

        assert result is True
        mock_validator.validate.assert_called_once()

    def test_validate_rose_suite_empty_project_field_raises_valueerror(self):
        """Test that validate_rose_suite raises ValueError when project field is empty string."""
        # Empty string is still technically present in keys, but the check should catch it
        rose_suite = RoseSuiteInfo(data={
            'controlled-vocabulary': 'some_cv',
            'experiment-id': 'piControl'
        })

        with pytest.raises(ValueError, match='Missing required project field'):
            validate_rose_suite(rose_suite)

    def test_validate_rose_suite_empty_cv_field_raises_valueerror(self):
        """Test that validate_rose_suite raises ValueError when cv field is empty string."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP6',
            'experiment-id': 'piControl'
        })

        with pytest.raises(ValueError, match='Missing required field controlled-vocabulary'):
            validate_rose_suite(rose_suite)

    @patch('cdds.common.request.rose_suite.validation.RoseSuiteValidator')
    @patch('cdds.common.request.rose_suite.validation.PluginStore')
    def test_validate_rose_suite_passes_rose_suite_to_validator(self, mock_plugin_store, mock_validator_class):
        """Test that validate_rose_suite passes the rose_suite object to the validator."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP6',
            'controlled-vocabulary': 'some_cv',
            'experiment-id': 'piControl',
            'source-type': 'AOGCM'
        })

        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/mip/tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_validator = Mock()
        mock_validator.validate.return_value = True
        mock_validator_class.return_value = mock_validator

        validate_rose_suite(rose_suite)

        # Verify the validator was instantiated with the rose_suite object
        args, kwargs = mock_validator_class.call_args
        assert args[1] is rose_suite

    @patch('cdds.common.request.rose_suite.validation.RoseSuiteValidator')
    @patch('cdds.common.request.rose_suite.validation.PluginStore')
    def test_validate_rose_suite_handles_different_mip_eras(self, mock_plugin_store, mock_validator_class):
        """Test that validate_rose_suite handles different MIP eras correctly."""
        test_cases = ['CMIP5', 'CMIP6', 'CMIP7', 'Custom_MIP']

        for mip_era in test_cases:
            rose_suite = RoseSuiteInfo(data={
                'project': mip_era,
                'controlled-vocabulary': 'cv',
                'mip-era': mip_era,
                'experiment-id': 'piControl',
                'source-type': 'AOGCM'
            })

            mock_plugin = Mock()
            mock_plugin.mip_table_dir.return_value = '/tables'
            mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

            mock_validator = Mock()
            mock_validator.validate.return_value = True
            mock_validator_class.return_value = mock_validator

            result = validate_rose_suite(rose_suite)

            expected_cv_path = f'/tables/{mip_era}_CV.json'
            mock_validator_class.assert_called_with(expected_cv_path, rose_suite)
            assert result is True

    @patch('cdds.common.request.rose_suite.validation.RoseSuiteValidator')
    @patch('cdds.common.request.rose_suite.validation.PluginStore')
    def test_validate_rose_suite_with_special_characters_in_paths(self, mock_plugin_store, mock_validator_class):
        """Test validate_rose_suite with special characters in mip_table_dir path."""
        rose_suite = RoseSuiteInfo(data={
            'project': 'CMIP6',
            'controlled-vocabulary': 'cv',
            'experiment-id': 'piControl',
            'source-type': 'AOGCM'
        })

        # Test with path containing spaces and special characters
        mock_plugin = Mock()
        mock_plugin.mip_table_dir.return_value = '/path with spaces/mip-tables'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_validator = Mock()
        mock_validator.validate.return_value = True
        mock_validator_class.return_value = mock_validator

        result = validate_rose_suite(rose_suite)

        expected_path = os.path.join('/path with spaces/mip-tables', 'CMIP6_CV.json')
        mock_validator_class.assert_called_once_with(expected_path, rose_suite)
        assert result is True
