"""
Tests for cdds.common.request.rose_suite.validation.RoseSuiteValidator.__init__ method.

This module tests the initialization of the RoseSuiteValidator class, which:
- Takes a cv_location (path to CV JSON file) and rose_suite object
- Creates a CVConfig instance from the cv_location
- Stores the rose_suite for later validation
"""

import pytest
from unittest.mock import Mock, patch, MagicMock

from cdds.common.request.rose_suite.validation import RoseSuiteValidator
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo


class TestRoseSuiteValidatorInit:
    """Test suite for RoseSuiteValidator.__init__ method."""

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_creates_cv_config_with_location(self, mock_cv_config_class):
        """Test that __init__ creates CVConfig with the provided cv_location."""
        cv_location = '/path/to/CMIP6_CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv_instance = Mock()
        mock_cv_config_class.return_value = mock_cv_instance

        validator = RoseSuiteValidator(cv_location, rose_suite)

        mock_cv_config_class.assert_called_once_with(cv_location)
        assert validator._cv is mock_cv_instance

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_stores_rose_suite(self, mock_cv_config_class):
        """Test that __init__ stores the rose_suite object."""
        cv_location = '/path/to/CMIP6_CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        assert validator._rose_suite is rose_suite

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_with_complex_rose_suite_data(self, mock_cv_config_class):
        """Test __init__ with complex rose suite data."""
        cv_location = '/path/to/CMIP6_CV.json'
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'historical',
            'source-type': 'AOGCM,AGCM',
            'MIP': 'CMIP',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31',
            'parent-experiment-id': 'piControl'
        })

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        assert validator._rose_suite is rose_suite
        assert validator._rose_suite.data == rose_suite.data

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_with_minimal_rose_suite_data(self, mock_cv_config_class):
        """Test __init__ with minimal rose suite data."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'test'})

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        assert validator._rose_suite is rose_suite
        assert validator._rose_suite.data == {'experiment-id': 'test'}

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_with_empty_rose_suite_data(self, mock_cv_config_class):
        """Test __init__ with empty rose suite data."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={})

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        assert validator._rose_suite is rose_suite
        assert validator._rose_suite.data == {}

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_with_different_cv_locations(self, mock_cv_config_class):
        """Test __init__ with different CV file locations."""
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})
        mock_cv_config_class.return_value = Mock()

        test_locations = [
            '/path/to/CMIP6_CV.json',
            '/another/path/CMIP5_CV.json',
            '/custom/location/CV.json',
            'relative/path/CV.json'
        ]

        for cv_location in test_locations:
            mock_cv_config_class.reset_mock()

            validator = RoseSuiteValidator(cv_location, rose_suite)

            mock_cv_config_class.assert_called_once_with(cv_location)
            assert validator._rose_suite is rose_suite

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_with_absolute_path(self, mock_cv_config_class):
        """Test __init__ with absolute path to CV file."""
        cv_location = '/absolute/path/to/CMIP6_CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        mock_cv_config_class.assert_called_once_with(cv_location)

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_with_relative_path(self, mock_cv_config_class):
        """Test __init__ with relative path to CV file."""
        cv_location = 'relative/path/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        mock_cv_config_class.assert_called_once_with(cv_location)

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_stores_cv_as_private_attribute(self, mock_cv_config_class):
        """Test that __init__ stores CVConfig as _cv private attribute."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv_instance = Mock()
        mock_cv_config_class.return_value = mock_cv_instance

        validator = RoseSuiteValidator(cv_location, rose_suite)

        # Verify the private attribute is set correctly
        assert hasattr(validator, '_cv')
        assert validator._cv is mock_cv_instance

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_stores_rose_suite_as_private_attribute(self, mock_cv_config_class):
        """Test that __init__ stores rose_suite as _rose_suite private attribute."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        # Verify the private attribute is set correctly
        assert hasattr(validator, '_rose_suite')
        assert validator._rose_suite is rose_suite

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_cv_config_called_before_storing_rose_suite(self, mock_cv_config_class):
        """Test that CVConfig is instantiated (verifying order doesn't matter for correctness)."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv_instance = Mock()
        mock_cv_config_class.return_value = mock_cv_instance

        validator = RoseSuiteValidator(cv_location, rose_suite)

        # Both should be set regardless of order
        assert validator._cv is mock_cv_instance
        assert validator._rose_suite is rose_suite

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_with_special_characters_in_path(self, mock_cv_config_class):
        """Test __init__ with special characters in CV file path."""
        cv_location = '/path with spaces/CMIP6_CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        mock_cv_config_class.assert_called_once_with(cv_location)
        assert validator._rose_suite is rose_suite

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_preserves_rose_suite_reference(self, mock_cv_config_class):
        """Test that __init__ preserves the exact reference to rose_suite object."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        # Verify it's the same object, not a copy
        assert validator._rose_suite is rose_suite
        assert id(validator._rose_suite) == id(rose_suite)

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_with_none_fields_in_rose_suite(self, mock_cv_config_class):
        """Test __init__ with None values in rose suite data."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={
            'experiment-id': 'piControl',
            'parent-experiment-id': None,
            'sub-experiment-id': None
        })

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        assert validator._rose_suite is rose_suite
        assert validator._rose_suite.data['parent-experiment-id'] is None

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_cv_config_instantiation_only_once(self, mock_cv_config_class):
        """Test that CVConfig is instantiated exactly once during __init__."""
        cv_location = '/path/to/CV.json'
        rose_suite = RoseSuiteInfo(data={'experiment-id': 'piControl'})

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        # Verify CVConfig was called exactly once
        assert mock_cv_config_class.call_count == 1

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_does_not_modify_rose_suite(self, mock_cv_config_class):
        """Test that __init__ does not modify the rose_suite data."""
        cv_location = '/path/to/CV.json'
        original_data = {
            'experiment-id': 'piControl',
            'source-type': 'AOGCM'
        }
        rose_suite = RoseSuiteInfo(data=original_data.copy())

        mock_cv_config_class.return_value = Mock()

        validator = RoseSuiteValidator(cv_location, rose_suite)

        # Verify the data hasn't been modified
        assert validator._rose_suite.data == original_data

    @patch('cdds.common.request.rose_suite.validation.CVConfig')
    def test_init_with_multiple_instances(self, mock_cv_config_class):
        """Test creating multiple RoseSuiteValidator instances."""
        cv_location1 = '/path/to/CMIP6_CV.json'
        cv_location2 = '/path/to/CMIP5_CV.json'

        rose_suite1 = RoseSuiteInfo(data={'experiment-id': 'piControl'})
        rose_suite2 = RoseSuiteInfo(data={'experiment-id': 'historical'})

        mock_cv1 = Mock()
        mock_cv2 = Mock()
        mock_cv_config_class.side_effect = [mock_cv1, mock_cv2]

        validator1 = RoseSuiteValidator(cv_location1, rose_suite1)
        validator2 = RoseSuiteValidator(cv_location2, rose_suite2)

        # Verify each instance has its own attributes
        assert validator1._cv is mock_cv1
        assert validator1._rose_suite is rose_suite1
        assert validator2._cv is mock_cv2
        assert validator2._rose_suite is rose_suite2

        # Verify they're different instances
        assert validator1 is not validator2
        assert validator1._cv is not validator2._cv
        assert validator1._rose_suite is not validator2._rose_suite
