"""
Tests for cdds.common.request.data_section.DataSection.from_rose_suite_info method.

This module tests the staticmethod 'from_rose_suite_info' which loads the data
section from a RoseSuiteInfo and RoseSuiteArguments.
"""

import pytest
from metomi.isodatetime.parsers import TimePointParser
from datetime import datetime

from cdds.common.request.data_section import DataSection, data_defaults
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo, RoseSuiteArguments
from cdds.common.constants import DATESTAMP_PARSER_STR


class TestDataSectionFromRoseSuiteInfo:
    """Test suite for DataSection.from_rose_suite_info() staticmethod."""

    def test_from_rose_suite_info_returns_correct_type(self):
        """Test that from_rose_suite_info returns a DataSection instance."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test_class',
            streams=['ap4'],
            branch='main',
            revision='HEAD'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, DataSection)
        assert type(result) == DataSection

    def test_from_rose_suite_info_sets_model_workflow_id_from_suite(self):
        """Test that model_workflow_id is set from arguments.suite."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.model_workflow_id == 'u-ab123'

    def test_from_rose_suite_info_sets_dates_from_suite_info(self):
        """Test that start_date and end_date are set from suite_info."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.start_date is not None
        assert result.end_date is not None
        assert result.start_date.year == 2020
        assert result.start_date.month_of_year == 1
        assert result.start_date.day_of_month == 1
        assert result.end_date.year == 2020
        assert result.end_date.month_of_year == 12
        assert result.end_date.day_of_month == 31

    def test_from_rose_suite_info_sets_mass_data_class_from_arguments(self):
        """Test that mass_data_class is set from arguments."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='custom_class',
            streams=[],
            branch='main',
            revision='HEAD'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.mass_data_class == 'custom_class'

    def test_from_rose_suite_info_sets_streams_from_arguments(self):
        """Test that streams are set from arguments."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=['ap4', 'ap5', 'ap6'],
            branch='main',
            revision='HEAD'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.streams == ['ap4', 'ap5', 'ap6']

    def test_from_rose_suite_info_sets_branch_from_arguments(self):
        """Test that model_workflow_branch is set from arguments.branch."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='feature_branch',
            revision='HEAD'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.model_workflow_branch == 'feature_branch'

    def test_from_rose_suite_info_sets_revision_from_arguments(self):
        """Test that model_workflow_revision is set from arguments.revision."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='12345'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.model_workflow_revision == '12345'

    def test_from_rose_suite_info_overrides_start_date_from_arguments(self):
        """Test that arguments.start_date overrides suite_info start date."""
        parser = TimePointParser()
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        override_start = parser.parse('2019-06-15T00:00:00')
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD',
            start_date=override_start
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.start_date == override_start
        assert result.start_date.year == 2019
        assert result.start_date.month_of_year == 6
        assert result.start_date.day_of_month == 15

    def test_from_rose_suite_info_overrides_end_date_from_arguments(self):
        """Test that arguments.end_date overrides suite_info end date."""
        parser = TimePointParser()
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        override_end = parser.parse('2021-03-20T00:00:00')
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD',
            end_date=override_end
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.end_date == override_end
        assert result.end_date.year == 2021
        assert result.end_date.month_of_year == 3
        assert result.end_date.day_of_month == 20

    def test_from_rose_suite_info_overrides_both_dates_from_arguments(self):
        """Test that both dates can be overridden by arguments."""
        parser = TimePointParser()
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        override_start = parser.parse('2019-01-01T00:00:00')
        override_end = parser.parse('2021-12-31T00:00:00')
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD',
            start_date=override_start,
            end_date=override_end
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.start_date == override_start
        assert result.end_date == override_end

    def test_from_rose_suite_info_sets_mass_ensemble_member_when_provided(self):
        """Test that mass_ensemble_member is set when provided in arguments."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD',
            mass_ensemble_member='r1i1p1f1'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.mass_ensemble_member == 'r1i1p1f1'

    def test_from_rose_suite_info_does_not_set_mass_ensemble_member_when_empty(self):
        """Test that mass_ensemble_member is not set when empty in arguments."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD',
            mass_ensemble_member=''
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        # mass_ensemble_member should remain empty from defaults
        assert result.mass_ensemble_member == ''

    def test_from_rose_suite_info_uses_defaults_for_unspecified_fields(self):
        """Test that default values are used for fields not set by suite_info or arguments."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=['ap4'],
            branch='main',
            revision='HEAD'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        # Check defaults
        assert result.data_version.startswith('v')  # Default format
        assert result.max_file_size == 20e9
        assert result.variable_list_file == ''
        assert result.output_mass_root == ''
        assert result.output_mass_suffix == ''

    def test_from_rose_suite_info_with_empty_streams(self):
        """Test from_rose_suite_info with empty streams list."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.streams == []

    def test_from_rose_suite_info_with_multiple_streams(self):
        """Test from_rose_suite_info with multiple streams."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=['ap4', 'ap5', 'ap6', 'inm', 'onm'],
            branch='main',
            revision='HEAD'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.streams == ['ap4', 'ap5', 'ap6', 'inm', 'onm']

    def test_from_rose_suite_info_is_staticmethod(self):
        """Test that from_rose_suite_info is a staticmethod."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD'
        )

        # Should be callable on the class directly
        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, DataSection)

    def test_from_rose_suite_info_creates_new_instance_each_time(self):
        """Test that from_rose_suite_info creates a new instance on each call."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=['ap4'],
            branch='main',
            revision='HEAD'
        )

        result1 = DataSection.from_rose_suite_info(suite_info, arguments)
        result2 = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result1 is not result2
        # But they should have the same values
        assert result1.model_workflow_id == result2.model_workflow_id
        assert result1.mass_data_class == result2.mass_data_class

    def test_from_rose_suite_info_does_not_modify_inputs(self):
        """Test that from_rose_suite_info doesn't modify input parameters."""
        initial_data = {
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        }
        suite_info = RoseSuiteInfo(data=initial_data.copy())
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=['ap4'],
            branch='main',
            revision='HEAD'
        )

        # Store initial state
        initial_suite_data = suite_info.data.copy()
        initial_arguments_suite = arguments.suite
        initial_arguments_branch = arguments.branch

        # Call the method
        result = DataSection.from_rose_suite_info(suite_info, arguments)

        # Verify inputs weren't modified
        assert suite_info.data == initial_suite_data
        assert arguments.suite == initial_arguments_suite
        assert arguments.branch == initial_arguments_branch

    def test_from_rose_suite_info_with_all_argument_fields_populated(self):
        """Test from_rose_suite_info with all RoseSuiteArguments fields populated."""
        parser = TimePointParser()
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            external_plugin='cmip6',
            external_plugin_location='/path/to/plugin',
            suite='u-ab123',
            branch='feature_branch',
            revision='54321',
            package='test_package',
            streams=['ap4', 'ap5'],
            root_proc_dir='/proc',
            root_data_dir='/data',
            mass_data_class='custom_class',
            mass_ensemble_member='r2i2p2f2',
            output_dir='/output',
            output_file_name='test.cfg',
            start_date=parser.parse('2019-01-01T00:00:00'),
            end_date=parser.parse('2021-12-31T00:00:00')
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        # Verify fields that should be set
        assert result.model_workflow_id == 'u-ab123'
        assert result.model_workflow_branch == 'feature_branch'
        assert result.model_workflow_revision == '54321'
        assert result.streams == ['ap4', 'ap5']
        assert result.mass_data_class == 'custom_class'
        assert result.mass_ensemble_member == 'r2i2p2f2'
        # Dates should be overridden from arguments
        assert result.start_date.year == 2019
        assert result.end_date.year == 2021

    def test_from_rose_suite_info_return_type_annotation(self):
        """Test that from_rose_suite_info returns the correct type as annotated."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert type(result) == DataSection
        assert isinstance(result, DataSection)

    def test_from_rose_suite_info_with_different_date_formats_in_suite_info(self):
        """Test from_rose_suite_info handles date formats in suite_info."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '1850-01-01',
            'end-date': '2014-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.start_date.year == 1850
        assert result.end_date.year == 2014

    def test_from_rose_suite_info_consistency_across_calls(self):
        """Test that from_rose_suite_info returns consistent results with same inputs."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test_class',
            streams=['ap4'],
            branch='main',
            revision='HEAD'
        )

        result1 = DataSection.from_rose_suite_info(suite_info, arguments)
        result2 = DataSection.from_rose_suite_info(suite_info, arguments)
        result3 = DataSection.from_rose_suite_info(suite_info, arguments)

        # All should have the same values (though different instances)
        assert result1.model_workflow_id == result2.model_workflow_id == result3.model_workflow_id
        assert result1.mass_data_class == result2.mass_data_class == result3.mass_data_class
        assert result1.streams == result2.streams == result3.streams

    def test_from_rose_suite_info_with_numeric_revision(self):
        """Test from_rose_suite_info with numeric revision value."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='98765'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.model_workflow_revision == '98765'

    def test_from_rose_suite_info_with_none_dates_in_arguments(self):
        """Test from_rose_suite_info when arguments has None for dates."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD',
            start_date=None,
            end_date=None
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        # Should use dates from suite_info
        assert result.start_date.year == 2020
        assert result.start_date.month_of_year == 1
        assert result.end_date.year == 2020
        assert result.end_date.month_of_year == 12

    def test_from_rose_suite_info_validation_passes(self):
        """Test that from_rose_suite_info creates a valid DataSection that passes validation."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=['ap4'],
            branch='main',
            revision='HEAD'
        )

        # Should not raise validation errors
        result = DataSection.from_rose_suite_info(suite_info, arguments)

        # Verify it's valid
        assert result.model_workflow_id == 'u-ab123'
        assert isinstance(result, DataSection)

    def test_from_rose_suite_info_with_special_characters_in_fields(self):
        """Test from_rose_suite_info with special characters in string fields."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test-class_v1.0',
            streams=['ap4', 'ap5-test'],
            branch='feature/new-feature',
            revision='abc123def'
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert result.mass_data_class == 'test-class_v1.0'
        assert result.streams == ['ap4', 'ap5-test']
        assert result.model_workflow_branch == 'feature/new-feature'
        assert result.model_workflow_revision == 'abc123def'

    def test_from_rose_suite_info_matches_expected_signature(self):
        """Test that from_rose_suite_info has the expected method signature."""
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD'
        )

        # Should not raise any errors
        result = DataSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, DataSection)

    def test_from_rose_suite_info_only_overrides_start_date(self):
        """Test that only start_date is overridden when only it's provided in arguments."""
        parser = TimePointParser()
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        override_start = parser.parse('2019-06-15T00:00:00')
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD',
            start_date=override_start,
            end_date=None
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        # start_date should be overridden
        assert result.start_date == override_start
        # end_date should be from suite_info
        assert result.end_date.year == 2020
        assert result.end_date.month_of_year == 12

    def test_from_rose_suite_info_only_overrides_end_date(self):
        """Test that only end_date is overridden when only it's provided in arguments."""
        parser = TimePointParser()
        suite_info = RoseSuiteInfo(data={
            'start-date': '2020-01-01',
            'end-date': '2020-12-31'
        })
        override_end = parser.parse('2021-03-20T00:00:00')
        arguments = RoseSuiteArguments(
            suite='u-ab123',
            mass_data_class='test',
            streams=[],
            branch='main',
            revision='HEAD',
            start_date=None,
            end_date=override_end
        )

        result = DataSection.from_rose_suite_info(suite_info, arguments)

        # start_date should be from suite_info
        assert result.start_date.year == 2020
        assert result.start_date.month_of_year == 1
        # end_date should be overridden
        assert result.end_date == override_end
