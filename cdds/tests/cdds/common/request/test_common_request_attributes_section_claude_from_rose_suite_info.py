"""
Tests for cdds.common.request.attributes_section.GlobalAttributesSection.from_rose_suite_info method.

This module tests the staticmethod 'from_rose_suite_info' which loads the global
attributes section from a RoseSuiteInfo and RoseSuiteArguments.

Note: The current implementation returns an empty GlobalAttributesSection regardless
of input parameters. These tests verify this behavior.
"""

import pytest
from metomi.isodatetime.parsers import TimePointParser

from cdds.common.request.attributes_section import GlobalAttributesSection
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo, RoseSuiteArguments


class TestGlobalAttributesSectionFromRoseSuiteInfo:
    """Test suite for GlobalAttributesSection.from_rose_suite_info() staticmethod."""

    def test_from_rose_suite_info_returns_correct_type(self):
        """Test that from_rose_suite_info returns a GlobalAttributesSection instance."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, GlobalAttributesSection)

    def test_from_rose_suite_info_returns_empty_section(self):
        """Test that from_rose_suite_info returns an empty GlobalAttributesSection."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        assert result.attributes == {}
        assert result.items == {}

    def test_from_rose_suite_info_with_empty_suite_info(self):
        """Test from_rose_suite_info with empty RoseSuiteInfo data."""
        suite_info = RoseSuiteInfo(data={})
        arguments = RoseSuiteArguments()

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {}

    def test_from_rose_suite_info_with_populated_suite_info(self):
        """Test from_rose_suite_info with populated RoseSuiteInfo data.

        Note: Current implementation ignores suite_info data and returns empty section.
        """
        suite_info = RoseSuiteInfo(data={
            'title': 'Test Dataset',
            'institution': 'Met Office',
            'start-date': '2020-01-01'
        })
        arguments = RoseSuiteArguments()

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        # Current implementation returns empty regardless of input
        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {}

    def test_from_rose_suite_info_with_empty_arguments(self):
        """Test from_rose_suite_info with default RoseSuiteArguments."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {}

    def test_from_rose_suite_info_with_populated_arguments(self):
        """Test from_rose_suite_info with populated RoseSuiteArguments.

        Note: Current implementation ignores arguments and returns empty section.
        """
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments(
            external_plugin='test_plugin',
            suite='test_suite',
            branch='test_branch',
            streams=['stream1', 'stream2']
        )

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        # Current implementation returns empty regardless of input
        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {}

    def test_from_rose_suite_info_with_dates_in_arguments(self):
        """Test from_rose_suite_info with dates in RoseSuiteArguments.

        Note: Current implementation ignores arguments and returns empty section.
        """
        parser = TimePointParser()
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments(
            start_date=parser.parse('2020-01-01T00:00:00'),
            end_date=parser.parse('2020-12-31T00:00:00')
        )

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        # Current implementation returns empty regardless of input
        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {}

    def test_from_rose_suite_info_is_staticmethod(self):
        """Test that from_rose_suite_info is a staticmethod and callable without instance."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        # Should be callable on the class directly
        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, GlobalAttributesSection)

    def test_from_rose_suite_info_creates_new_instance_each_time(self):
        """Test that from_rose_suite_info creates a new instance on each call."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result1 = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)
        result2 = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        assert result1 is not result2
        assert result1.attributes == result2.attributes

    def test_from_rose_suite_info_does_not_modify_inputs(self):
        """Test that from_rose_suite_info doesn't modify input parameters."""
        initial_data = {'key': 'value'}
        suite_info = RoseSuiteInfo(data=initial_data.copy())
        arguments = RoseSuiteArguments(suite='test')

        # Store initial state
        initial_suite_data = suite_info.data.copy()
        initial_arguments_suite = arguments.suite

        # Call the method
        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        # Verify inputs weren't modified
        assert suite_info.data == initial_suite_data
        assert arguments.suite == initial_arguments_suite

    def test_from_rose_suite_info_with_none_values_in_suite_info(self):
        """Test from_rose_suite_info when suite_info has None values."""
        suite_info = RoseSuiteInfo(data={'key': None, 'other': 'value'})
        arguments = RoseSuiteArguments()

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {}

    def test_from_rose_suite_info_with_empty_strings_in_suite_info(self):
        """Test from_rose_suite_info when suite_info has empty string values."""
        suite_info = RoseSuiteInfo(data={'key': '', 'other': 'value'})
        arguments = RoseSuiteArguments()

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {}

    def test_from_rose_suite_info_return_type_annotation(self):
        """Test that from_rose_suite_info returns the correct type as annotated."""
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        assert type(result) == GlobalAttributesSection
        assert isinstance(result, GlobalAttributesSection)

    def test_from_rose_suite_info_consistency_across_calls(self):
        """Test that from_rose_suite_info returns consistent results with same inputs."""
        suite_info = RoseSuiteInfo(data={'test': 'data'})
        arguments = RoseSuiteArguments(suite='test_suite')

        result1 = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)
        result2 = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)
        result3 = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        # All should return empty sections (current implementation)
        assert result1.attributes == result2.attributes == result3.attributes == {}

    def test_from_rose_suite_info_with_various_suite_info_keys(self):
        """Test from_rose_suite_info with various keys that might be in suite_info.

        Note: Current implementation ignores all suite_info data.
        """
        suite_info = RoseSuiteInfo(data={
            'mip-era': 'CMIP6',
            'institution-id': 'MOHC',
            'license': 'CC-BY-4.0',
            'experiment-id': 'historical',
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })
        arguments = RoseSuiteArguments()

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        # Current implementation returns empty
        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {}

    def test_from_rose_suite_info_with_all_argument_fields_populated(self):
        """Test from_rose_suite_info with all RoseSuiteArguments fields populated.

        Note: Current implementation ignores all arguments.
        """
        parser = TimePointParser()
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments(
            external_plugin='cmip6',
            external_plugin_location='/path/to/plugin',
            suite='u-test',
            branch='main',
            revision='12345',
            package='test_package',
            streams=['ap1', 'ap2'],
            root_proc_dir='/proc',
            root_data_dir='/data',
            mass_data_class='test_class',
            mass_ensemble_member='r1i1p1f1',
            output_dir='/output',
            output_file_name='test.cfg',
            start_date=parser.parse('2020-01-01T00:00:00'),
            end_date=parser.parse('2020-12-31T00:00:00')
        )

        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        # Current implementation returns empty
        assert isinstance(result, GlobalAttributesSection)
        assert result.attributes == {}

    def test_from_rose_suite_info_matches_expected_signature(self):
        """Test that from_rose_suite_info has the expected method signature."""
        # Verify it accepts RoseSuiteInfo and RoseSuiteArguments
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        # Should not raise any errors
        result = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, GlobalAttributesSection)

    def test_from_rose_suite_info_returns_equivalent_to_default_constructor(self):
        """Test that from_rose_suite_info returns same as default constructor.

        This verifies the current implementation behavior.
        """
        suite_info = RoseSuiteInfo()
        arguments = RoseSuiteArguments()

        result_from_method = GlobalAttributesSection.from_rose_suite_info(suite_info, arguments)
        result_from_constructor = GlobalAttributesSection()

        assert result_from_method.attributes == result_from_constructor.attributes
        assert result_from_method.items == result_from_constructor.items
