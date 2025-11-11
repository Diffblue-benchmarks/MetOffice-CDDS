# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.common.request.validations.section_validators module
"""
import os
import pytest
import tempfile
from dataclasses import dataclass
from configparser import ConfigParser
from metomi.isodatetime.data import TimePoint
from metomi.isodatetime.parsers import TimePointParser
from typing import Dict, Any

from cdds.common.request.request_section import Section
from cdds.common.request.validations.section_validators import (
    SectionValidator,
    CommonSectionValidator,
    MetadataSectionValidator,
    MiscSectionValidator,
    SectionValidatorFactory
)


# Mock Section classes for testing
@dataclass
class MockCommonSection(Section):
    """Mock common section for testing"""
    external_plugin: str = ''
    external_plugin_location: str = ''
    mode: str = 'relaxed'
    standard_names_dir: str = ''
    root_replacement_coordinates_dir: str = ''
    root_hybrid_heights_dir: str = ''
    root_ancil_dir: str = ''
    mip_table_dir: str = ''
    sites_file: str = None

    @classmethod
    def name(cls) -> str:
        return 'common'

    @property
    def items(self) -> Dict[str, Any]:
        return {}

    @staticmethod
    def from_config(config: ConfigParser) -> 'MockCommonSection':
        pass

    @staticmethod
    def from_rose_suite_info(suite_info, arguments) -> 'MockCommonSection':
        pass

    def add_to_config(self, config: ConfigParser, *args) -> None:
        pass


@dataclass
class MockMetadataSection(Section):
    """Mock metadata section for testing"""
    branch_method: str = 'no parent'
    calendar: str = 'gregorian'
    mip: str = ''
    base_date: str = ''
    mip_era: str = ''
    model_id: str = ''
    variant_label: str = ''
    parent_experiment_id: str = ''
    parent_mip: str = ''
    parent_mip_era: str = ''
    parent_model_id: str = ''
    parent_time_units: str = ''
    branch_date_in_child: str = ''
    branch_date_in_parent: str = ''
    parent_base_date: str = ''
    parent_variant_label: str = ''

    @classmethod
    def name(cls) -> str:
        return 'metadata'

    @property
    def items(self) -> Dict[str, Any]:
        return {}

    @staticmethod
    def from_config(config: ConfigParser) -> 'MockMetadataSection':
        pass

    @staticmethod
    def from_rose_suite_info(suite_info, arguments) -> 'MockMetadataSection':
        pass

    def add_to_config(self, config: ConfigParser, *args) -> None:
        pass


class TestSectionValidator:
    """Tests for SectionValidator base class"""

    def test_section_validator_initialization(self):
        """Test SectionValidator initialization with default values"""
        validator = SectionValidator()
        assert validator.section is None
        assert validator.valid is True
        assert validator.messages == []

    def test_section_validator_with_section(self):
        """Test SectionValidator initialization with a section"""
        section = MockCommonSection()
        validator = SectionValidator(section=section)
        assert validator.section == section
        assert validator.valid is True
        assert validator.messages == []

    def test_manage_results_valid(self):
        """Test _manage_results with valid result"""
        validator = SectionValidator()
        validator._manage_results(True, "This message should not be added")
        assert validator.valid is True
        assert validator.messages == []

    def test_manage_results_invalid(self):
        """Test _manage_results with invalid result"""
        validator = SectionValidator()
        validator._manage_results(False, "Error message")
        assert validator.valid is False
        assert validator.messages == ["Error message"]

    def test_manage_results_multiple_errors(self):
        """Test _manage_results with multiple invalid results"""
        validator = SectionValidator()
        validator._manage_results(False, "First error")
        validator._manage_results(False, "Second error")
        validator._manage_results(True, "This should not be added")
        validator._manage_results(False, "Third error")

        assert validator.valid is False
        assert len(validator.messages) == 3
        assert "First error" in validator.messages
        assert "Second error" in validator.messages
        assert "Third error" in validator.messages
        assert "This should not be added" not in validator.messages


class TestCommonSectionValidator:
    """Tests for CommonSectionValidator"""

    def test_validate_all_valid(self):
        """Test validation with all valid fields"""
        with tempfile.TemporaryDirectory() as tmpdir:
            section = MockCommonSection(
                external_plugin='',
                external_plugin_location='',
                mode='relaxed',
                standard_names_dir=tmpdir,
                root_replacement_coordinates_dir=tmpdir,
                root_hybrid_heights_dir=tmpdir,
                root_ancil_dir=tmpdir,
                mip_table_dir=tmpdir,
                sites_file=None
            )
            validator = CommonSectionValidator(section=section)
            valid, messages = validator.validate()

            assert valid is True
            assert messages == []

    def test_validate_invalid_mode(self):
        """Test validation with invalid mode"""
        with tempfile.TemporaryDirectory() as tmpdir:
            section = MockCommonSection(
                mode='invalid_mode',
                standard_names_dir=tmpdir,
                root_replacement_coordinates_dir=tmpdir,
                root_hybrid_heights_dir=tmpdir,
                root_ancil_dir=tmpdir,
                mip_table_dir=tmpdir
            )
            validator = CommonSectionValidator(section=section)
            valid, messages = validator.validate()

            assert valid is False
            assert len(messages) >= 1
            assert any('mode' in msg for msg in messages)

    def test_validate_strict_mode(self):
        """Test validation with strict mode"""
        with tempfile.TemporaryDirectory() as tmpdir:
            section = MockCommonSection(
                mode='strict',
                standard_names_dir=tmpdir,
                root_replacement_coordinates_dir=tmpdir,
                root_hybrid_heights_dir=tmpdir,
                root_ancil_dir=tmpdir,
                mip_table_dir=tmpdir
            )
            validator = CommonSectionValidator(section=section)
            valid, messages = validator.validate()

            assert valid is True
            assert messages == []

    def test_validate_nonexistent_directory(self):
        """Test validation with non-existent directory"""
        section = MockCommonSection(
            mode='relaxed',
            standard_names_dir='/nonexistent/path/to/dir',
            root_replacement_coordinates_dir='',
            root_hybrid_heights_dir='',
            root_ancil_dir='',
            mip_table_dir=''
        )
        validator = CommonSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is False
        assert len(messages) >= 1
        assert any('standard_names_dir' in msg for msg in messages)

    def test_validate_file_as_directory(self):
        """Test validation with file path instead of directory"""
        with tempfile.NamedTemporaryFile(delete=False) as tmpfile:
            try:
                section = MockCommonSection(
                    mode='relaxed',
                    standard_names_dir=tmpfile.name,
                    root_replacement_coordinates_dir='',
                    root_hybrid_heights_dir='',
                    root_ancil_dir='',
                    mip_table_dir=''
                )
                validator = CommonSectionValidator(section=section)
                valid, messages = validator.validate()

                assert valid is False
                assert len(messages) >= 1
                assert any('directory' in msg.lower() for msg in messages)
            finally:
                os.unlink(tmpfile.name)

    def test_validate_external_plugin_only_name(self):
        """Test validation with external_plugin set but no location"""
        with tempfile.TemporaryDirectory() as tmpdir:
            section = MockCommonSection(
                external_plugin='my_plugin',
                external_plugin_location='',
                mode='relaxed',
                standard_names_dir=tmpdir,
                root_replacement_coordinates_dir=tmpdir,
                root_hybrid_heights_dir=tmpdir,
                root_ancil_dir=tmpdir,
                mip_table_dir=tmpdir
            )
            validator = CommonSectionValidator(section=section)
            valid, messages = validator.validate()

            assert valid is False
            assert any('external_plugin_location' in msg for msg in messages)

    def test_validate_external_plugin_only_location(self):
        """Test validation with external_plugin_location set but no plugin"""
        with tempfile.TemporaryDirectory() as tmpdir:
            section = MockCommonSection(
                external_plugin='',
                external_plugin_location='/some/path',
                mode='relaxed',
                standard_names_dir=tmpdir,
                root_replacement_coordinates_dir=tmpdir,
                root_hybrid_heights_dir=tmpdir,
                root_ancil_dir=tmpdir,
                mip_table_dir=tmpdir
            )
            validator = CommonSectionValidator(section=section)
            valid, messages = validator.validate()

            assert valid is False
            assert any('external_plugin' in msg for msg in messages)

    def test_validate_external_plugin_both_set(self):
        """Test validation with both external_plugin fields set"""
        with tempfile.TemporaryDirectory() as tmpdir:
            section = MockCommonSection(
                external_plugin='my_plugin',
                external_plugin_location='/some/path',
                mode='relaxed',
                standard_names_dir=tmpdir,
                root_replacement_coordinates_dir=tmpdir,
                root_hybrid_heights_dir=tmpdir,
                root_ancil_dir=tmpdir,
                mip_table_dir=tmpdir
            )
            validator = CommonSectionValidator(section=section)
            valid, messages = validator.validate()

            assert valid is True

    def test_validate_sites_file_exists(self):
        """Test validation with existing sites file"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a temporary file
            sites_file_path = os.path.join(tmpdir, 'sites.txt')
            with open(sites_file_path, 'w') as f:
                f.write('test')

            section = MockCommonSection(
                mode='relaxed',
                standard_names_dir=tmpdir,
                root_replacement_coordinates_dir=tmpdir,
                root_hybrid_heights_dir=tmpdir,
                root_ancil_dir=tmpdir,
                mip_table_dir=tmpdir,
                sites_file=sites_file_path
            )
            validator = CommonSectionValidator(section=section)
            valid, messages = validator.validate()

            assert valid is True
            assert messages == []

    def test_validate_sites_file_not_exists(self):
        """Test validation with non-existent sites file"""
        with tempfile.TemporaryDirectory() as tmpdir:
            section = MockCommonSection(
                mode='relaxed',
                standard_names_dir=tmpdir,
                root_replacement_coordinates_dir=tmpdir,
                root_hybrid_heights_dir=tmpdir,
                root_ancil_dir=tmpdir,
                mip_table_dir=tmpdir,
                sites_file='/nonexistent/sites.txt'
            )
            validator = CommonSectionValidator(section=section)
            valid, messages = validator.validate()

            assert valid is False
            assert any('sites_file' in msg for msg in messages)

    def test_validate_sites_file_none(self):
        """Test validation with sites_file set to None"""
        with tempfile.TemporaryDirectory() as tmpdir:
            section = MockCommonSection(
                mode='relaxed',
                standard_names_dir=tmpdir,
                root_replacement_coordinates_dir=tmpdir,
                root_hybrid_heights_dir=tmpdir,
                root_ancil_dir=tmpdir,
                mip_table_dir=tmpdir,
                sites_file=None
            )
            validator = CommonSectionValidator(section=section)
            valid, messages = validator.validate()

            assert valid is True

    def test_validate_multiple_errors(self):
        """Test validation accumulates multiple errors"""
        section = MockCommonSection(
            mode='invalid_mode',
            standard_names_dir='/nonexistent/dir1',
            root_replacement_coordinates_dir='/nonexistent/dir2',
            root_hybrid_heights_dir='',
            root_ancil_dir='',
            mip_table_dir=''
        )
        validator = CommonSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is False
        # Should have at least 3 errors: invalid mode, two non-existent dirs
        assert len(messages) >= 3


class TestMetadataSectionValidator:
    """Tests for MetadataSectionValidator"""

    def test_validate_all_valid_no_parent(self):
        """Test validation with all required fields for 'no parent' branch method"""
        section = MockMetadataSection(
            branch_method='no parent',
            calendar='gregorian',
            mip='CMIP6',
            base_date='1850-01-01',
            mip_era='CMIP6',
            model_id='HadGEM3',
            variant_label='r1i1p1f1'
        )
        validator = MetadataSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is True
        assert messages == []

    def test_validate_invalid_branch_method(self):
        """Test validation with invalid branch method"""
        section = MockMetadataSection(
            branch_method='invalid_method',
            calendar='gregorian',
            mip='CMIP6',
            base_date='1850-01-01',
            mip_era='CMIP6',
            model_id='HadGEM3',
            variant_label='r1i1p1f1'
        )
        validator = MetadataSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is False
        assert any('branch_method' in msg for msg in messages)

    def test_validate_invalid_calendar(self):
        """Test validation with invalid calendar"""
        section = MockMetadataSection(
            branch_method='no parent',
            calendar='invalid_calendar',
            mip='CMIP6',
            base_date='1850-01-01',
            mip_era='CMIP6',
            model_id='HadGEM3',
            variant_label='r1i1p1f1'
        )
        validator = MetadataSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is False
        assert any('calendar' in msg for msg in messages)

    def test_validate_all_calendars(self):
        """Test validation with all valid calendar types"""
        for calendar in ['360_day', 'gregorian', '365_day']:
            section = MockMetadataSection(
                branch_method='no parent',
                calendar=calendar,
                mip='CMIP6',
                base_date='1850-01-01',
                mip_era='CMIP6',
                model_id='HadGEM3',
                variant_label='r1i1p1f1'
            )
            validator = MetadataSectionValidator(section=section)
            valid, messages = validator.validate()

            assert valid is True, f"Calendar {calendar} should be valid"

    def test_validate_missing_required_field(self):
        """Test validation with missing required field"""
        section = MockMetadataSection(
            branch_method='no parent',
            calendar='gregorian',
            mip='',  # Missing
            base_date='1850-01-01',
            mip_era='CMIP6',
            model_id='HadGEM3',
            variant_label='r1i1p1f1'
        )
        validator = MetadataSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is False
        assert any('mip' in msg for msg in messages)

    def test_validate_standard_branch_method_all_valid(self):
        """Test validation with 'standard' branch method and all parent fields set"""
        section = MockMetadataSection(
            branch_method='standard',
            calendar='gregorian',
            mip='CMIP6',
            base_date='1850-01-01',
            mip_era='CMIP6',
            model_id='HadGEM3',
            variant_label='r1i1p1f1',
            parent_experiment_id='piControl',
            parent_mip='CMIP',
            parent_mip_era='CMIP6',
            parent_model_id='HadGEM3',
            parent_time_units='days since 1850-01-01',
            branch_date_in_child='1850-01-01',
            branch_date_in_parent='1850-01-01',
            parent_base_date='1850-01-01',
            parent_variant_label='r1i1p1f1'
        )
        validator = MetadataSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is True
        assert messages == []

    def test_validate_standard_branch_method_missing_parent_field(self):
        """Test validation with 'standard' branch method but missing parent field"""
        section = MockMetadataSection(
            branch_method='standard',
            calendar='gregorian',
            mip='CMIP6',
            base_date='1850-01-01',
            mip_era='CMIP6',
            model_id='HadGEM3',
            variant_label='r1i1p1f1',
            parent_experiment_id='',  # Missing
            parent_mip='CMIP',
            parent_mip_era='CMIP6',
            parent_model_id='HadGEM3',
            parent_time_units='days since 1850-01-01',
            branch_date_in_child='1850-01-01',
            branch_date_in_parent='1850-01-01',
            parent_base_date='1850-01-01',
            parent_variant_label='r1i1p1f1'
        )
        validator = MetadataSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is False
        assert any('parent_experiment_id' in msg for msg in messages)

    def test_validate_no_parent_with_parent_fields_set(self):
        """Test validation with 'no parent' branch method but parent fields set"""
        section = MockMetadataSection(
            branch_method='no parent',
            calendar='gregorian',
            mip='CMIP6',
            base_date='1850-01-01',
            mip_era='CMIP6',
            model_id='HadGEM3',
            variant_label='r1i1p1f1',
            parent_experiment_id='piControl',  # Should not be set
            parent_mip='',
            parent_mip_era='',
            parent_model_id='',
            parent_time_units='',
            branch_date_in_child='',
            branch_date_in_parent='',
            parent_base_date='',
            parent_variant_label=''
        )
        validator = MetadataSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is False
        assert any('parent_experiment_id' in msg for msg in messages)

    def test_validate_whitespace_only_value(self):
        """Test validation with whitespace-only value"""
        section = MockMetadataSection(
            branch_method='no parent',
            calendar='gregorian',
            mip='   ',  # Whitespace only
            base_date='1850-01-01',
            mip_era='CMIP6',
            model_id='HadGEM3',
            variant_label='r1i1p1f1'
        )
        validator = MetadataSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is False
        assert any('mip' in msg for msg in messages)

    def test_validate_multiple_missing_fields(self):
        """Test validation accumulates multiple missing field errors"""
        section = MockMetadataSection(
            branch_method='no parent',
            calendar='gregorian',
            mip='',
            base_date='',
            mip_era='',
            model_id='HadGEM3',
            variant_label='r1i1p1f1'
        )
        validator = MetadataSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is False
        # Should have errors for mip, base_date, and mip_era
        assert len(messages) >= 3


class TestMiscSectionValidator:
    """Tests for MiscSectionValidator"""

    def test_validate_always_returns_valid(self):
        """Test that MiscSectionValidator always returns valid"""
        section = MockCommonSection()  # Using any section
        validator = MiscSectionValidator(section=section)
        valid, messages = validator.validate()

        assert valid is True
        assert messages == []

    def test_validate_with_none_section(self):
        """Test MiscSectionValidator with None section"""
        validator = MiscSectionValidator(section=None)
        valid, messages = validator.validate()

        assert valid is True
        assert messages == []


class TestSectionValidatorFactory:
    """Tests for SectionValidatorFactory"""

    def test_allowed_values_validator_valid(self):
        """Test allowed_values_validator with valid value"""
        validator = SectionValidatorFactory.allowed_values_validator()
        valid, message = validator('relaxed', ['relaxed', 'strict'], 'mode')

        assert valid is True
        assert message == ''

    def test_allowed_values_validator_invalid(self):
        """Test allowed_values_validator with invalid value"""
        validator = SectionValidatorFactory.allowed_values_validator()
        valid, message = validator('invalid', ['relaxed', 'strict'], 'mode')

        assert valid is False
        assert 'mode' in message
        assert 'relaxed' in message
        assert 'strict' in message

    def test_directory_validator_valid(self):
        """Test directory_validator with valid directory"""
        with tempfile.TemporaryDirectory() as tmpdir:
            validator = SectionValidatorFactory.directory_validator()
            valid, message = validator(tmpdir, 'test_dir')

            assert valid is True
            assert message == ''

    def test_directory_validator_nonexistent(self):
        """Test directory_validator with non-existent directory"""
        validator = SectionValidatorFactory.directory_validator()
        valid, message = validator('/nonexistent/path', 'test_dir')

        assert valid is False
        assert 'test_dir' in message
        assert 'not exist' in message

    def test_directory_validator_file_path(self):
        """Test directory_validator with file path instead of directory"""
        with tempfile.NamedTemporaryFile(delete=False) as tmpfile:
            try:
                validator = SectionValidatorFactory.directory_validator()
                valid, message = validator(tmpfile.name, 'test_dir')

                assert valid is False
                assert 'test_dir' in message
                assert 'directory' in message
            finally:
                os.unlink(tmpfile.name)

    def test_directory_validator_empty_path(self):
        """Test directory_validator with empty path"""
        validator = SectionValidatorFactory.directory_validator()
        valid, message = validator('', 'test_dir')

        assert valid is True
        assert message == ''

    def test_directory_validator_none_path(self):
        """Test directory_validator with None path"""
        validator = SectionValidatorFactory.directory_validator()
        valid, message = validator(None, 'test_dir')

        assert valid is True
        assert message == ''

    def test_file_validator_valid(self):
        """Test file_validator with valid file"""
        with tempfile.NamedTemporaryFile(delete=False) as tmpfile:
            try:
                validator = SectionValidatorFactory.file_validator()
                valid, message = validator(tmpfile.name, 'test_file')

                assert valid is True
                assert message == ''
            finally:
                os.unlink(tmpfile.name)

    def test_file_validator_nonexistent(self):
        """Test file_validator with non-existent file"""
        validator = SectionValidatorFactory.file_validator()
        valid, message = validator('/nonexistent/file.txt', 'test_file')

        assert valid is False
        assert 'test_file' in message
        assert 'not exist' in message

    def test_file_validator_directory_path(self):
        """Test file_validator with directory path instead of file"""
        with tempfile.TemporaryDirectory() as tmpdir:
            validator = SectionValidatorFactory.file_validator()
            valid, message = validator(tmpdir, 'test_file')

            assert valid is False
            assert 'test_file' in message
            assert 'file' in message

    def test_file_validator_empty_path(self):
        """Test file_validator with empty path"""
        validator = SectionValidatorFactory.file_validator()
        valid, message = validator('', 'test_file')

        assert valid is True
        assert message == ''

    def test_file_validator_none_path(self):
        """Test file_validator with None path"""
        validator = SectionValidatorFactory.file_validator()
        valid, message = validator(None, 'test_file')

        assert valid is True
        assert message == ''

    def test_external_plugin_validator_both_set(self):
        """Test external_plugin_validator with both values set"""
        validator = SectionValidatorFactory.external_plugin_validator()
        valid, message = validator('my_plugin', '/path/to/plugin')

        assert valid is True
        assert message == ''

    def test_external_plugin_validator_both_empty(self):
        """Test external_plugin_validator with both values empty"""
        validator = SectionValidatorFactory.external_plugin_validator()
        valid, message = validator('', '')

        assert valid is True
        assert message == ''

    def test_external_plugin_validator_only_plugin(self):
        """Test external_plugin_validator with only plugin set"""
        validator = SectionValidatorFactory.external_plugin_validator()
        valid, message = validator('my_plugin', '')

        assert valid is False
        assert 'external_plugin_location' in message

    def test_external_plugin_validator_only_location(self):
        """Test external_plugin_validator with only location set"""
        validator = SectionValidatorFactory.external_plugin_validator()
        valid, message = validator('', '/path/to/plugin')

        assert valid is False
        assert 'external_plugin' in message

    def test_external_plugin_validator_none_values(self):
        """Test external_plugin_validator with None values"""
        validator = SectionValidatorFactory.external_plugin_validator()
        valid, message = validator(None, None)

        assert valid is True
        assert message == ''

    def test_start_before_end_validator_valid(self):
        """Test start_before_end_validator with start before end"""
        parser = TimePointParser()
        start = parser.parse('2020-01-01T00:00:00Z')
        end = parser.parse('2020-12-31T00:00:00Z')

        validator = SectionValidatorFactory.start_before_end_validator()
        valid, message = validator(start, end, 'start_date', 'end_date')

        assert valid is True
        assert message == ''

    def test_start_before_end_validator_invalid_equal(self):
        """Test start_before_end_validator with equal dates"""
        parser = TimePointParser()
        start = parser.parse('2020-01-01T00:00:00Z')
        end = parser.parse('2020-01-01T00:00:00Z')

        validator = SectionValidatorFactory.start_before_end_validator()
        valid, message = validator(start, end, 'start_date', 'end_date')

        assert valid is False
        assert 'start_date' in message
        assert 'end_date' in message
        assert 'before' in message

    def test_start_before_end_validator_invalid_after(self):
        """Test start_before_end_validator with start after end"""
        parser = TimePointParser()
        start = parser.parse('2020-12-31T00:00:00Z')
        end = parser.parse('2020-01-01T00:00:00Z')

        validator = SectionValidatorFactory.start_before_end_validator()
        valid, message = validator(start, end, 'start_date', 'end_date')

        assert valid is False
        assert 'start_date' in message
        assert 'end_date' in message

    def test_workflow_id_validator_valid_single_letter(self):
        """Test workflow_id_validator with valid single letter prefix"""
        validator = SectionValidatorFactory.workflow_id_validator()
        valid, message = validator('u-gs135', 'workflow_id')

        assert valid is True
        assert message == ''

    def test_workflow_id_validator_valid_double_letter(self):
        """Test workflow_id_validator with valid double letter prefix"""
        validator = SectionValidatorFactory.workflow_id_validator()
        valid, message = validator('uf-gs135', 'workflow_id')

        assert valid is True
        assert message == ''

    def test_workflow_id_validator_with_whitespace(self):
        """Test workflow_id_validator with whitespace around valid value"""
        validator = SectionValidatorFactory.workflow_id_validator()
        valid, message = validator('  u-gs135  ', 'workflow_id')

        assert valid is True
        assert message == ''

    def test_workflow_id_validator_blank(self):
        """Test workflow_id_validator with blank value"""
        validator = SectionValidatorFactory.workflow_id_validator()
        valid, message = validator('', 'workflow_id')

        assert valid is False
        assert 'workflow_id' in message
        assert 'blank' in message

    def test_workflow_id_validator_whitespace_only(self):
        """Test workflow_id_validator with whitespace-only value"""
        validator = SectionValidatorFactory.workflow_id_validator()
        valid, message = validator('   ', 'workflow_id')

        assert valid is False
        assert 'workflow_id' in message
        assert 'blank' in message

    def test_workflow_id_validator_none(self):
        """Test workflow_id_validator with None value"""
        validator = SectionValidatorFactory.workflow_id_validator()
        valid, message = validator(None, 'workflow_id')

        assert valid is False
        assert 'workflow_id' in message

    def test_workflow_id_validator_invalid_format_no_dash(self):
        """Test workflow_id_validator with invalid format (no dash)"""
        validator = SectionValidatorFactory.workflow_id_validator()
        valid, message = validator('ugs135', 'workflow_id')

        assert valid is False
        assert 'workflow_id' in message
        assert 'format' in message

    def test_workflow_id_validator_invalid_format_too_many_digits(self):
        """Test workflow_id_validator with invalid format (too many digits)"""
        validator = SectionValidatorFactory.workflow_id_validator()
        valid, message = validator('u-gs1356', 'workflow_id')

        assert valid is False
        assert 'format' in message

    def test_workflow_id_validator_invalid_format_too_few_digits(self):
        """Test workflow_id_validator with invalid format (too few digits)"""
        validator = SectionValidatorFactory.workflow_id_validator()
        valid, message = validator('u-gs13', 'workflow_id')

        assert valid is False
        assert 'format' in message

    def test_workflow_id_validator_invalid_format_three_letter_prefix(self):
        """Test workflow_id_validator with invalid format (three letter prefix)"""
        validator = SectionValidatorFactory.workflow_id_validator()
        valid, message = validator('ufa-gs135', 'workflow_id')

        assert valid is False
        assert 'format' in message

    def test_workflow_id_validator_invalid_format_wrong_middle_letters(self):
        """Test workflow_id_validator with invalid format (wrong number of middle letters)"""
        validator = SectionValidatorFactory.workflow_id_validator()
        valid, message = validator('u-g135', 'workflow_id')

        assert valid is False
        assert 'format' in message

    def test_exist_validator_valid(self):
        """Test exist_validator with valid non-empty value"""
        validator = SectionValidatorFactory.exist_validator()
        valid, message = validator('some_value', 'test_property')

        assert valid is True
        assert message == ''

    def test_exist_validator_empty_string(self):
        """Test exist_validator with empty string"""
        validator = SectionValidatorFactory.exist_validator()
        valid, message = validator('', 'test_property')

        assert valid is False
        assert 'test_property' in message
        assert 'must be set' in message

    def test_exist_validator_whitespace_only(self):
        """Test exist_validator with whitespace-only string"""
        validator = SectionValidatorFactory.exist_validator()
        valid, message = validator('   ', 'test_property')

        assert valid is False
        assert 'test_property' in message
        assert 'must be set' in message

    def test_exist_validator_none(self):
        """Test exist_validator with None value"""
        validator = SectionValidatorFactory.exist_validator()
        valid, message = validator(None, 'test_property')

        assert valid is False
        assert 'test_property' in message

    def test_exist_validator_zero(self):
        """Test exist_validator with zero (should be valid as it's truthy in context)"""
        validator = SectionValidatorFactory.exist_validator()
        valid, message = validator(0, 'test_property')

        # 0 is falsy, so should fail
        assert valid is False

    def test_exist_validator_false_bool(self):
        """Test exist_validator with False boolean"""
        validator = SectionValidatorFactory.exist_validator()
        valid, message = validator(False, 'test_property')

        # False is falsy, so should fail
        assert valid is False

    def test_exist_validator_true_bool(self):
        """Test exist_validator with True boolean"""
        validator = SectionValidatorFactory.exist_validator()
        valid, message = validator(True, 'test_property')

        assert valid is True

    def test_exist_validator_non_string(self):
        """Test exist_validator with non-string value"""
        validator = SectionValidatorFactory.exist_validator()
        valid, message = validator(123, 'test_property')

        assert valid is True

    def test_not_exits_validator_empty(self):
        """Test not_exits_validator with empty value"""
        validator = SectionValidatorFactory.not_exits_validator()
        valid, message = validator('', 'test_property')

        assert valid is True
        assert message == ''

    def test_not_exits_validator_none(self):
        """Test not_exits_validator with None value"""
        validator = SectionValidatorFactory.not_exits_validator()
        valid, message = validator(None, 'test_property')

        assert valid is True
        assert message == ''

    def test_not_exits_validator_set_value(self):
        """Test not_exits_validator with set value"""
        validator = SectionValidatorFactory.not_exits_validator()
        valid, message = validator('some_value', 'test_property')

        assert valid is False
        assert 'test_property' in message
        assert 'unset' in message

    def test_not_exits_validator_whitespace(self):
        """Test not_exits_validator with whitespace value"""
        validator = SectionValidatorFactory.not_exits_validator()
        valid, message = validator('   ', 'test_property')

        # Whitespace is still a value, so should fail
        assert valid is False
        assert 'test_property' in message

    def test_not_exits_validator_zero(self):
        """Test not_exits_validator with zero"""
        validator = SectionValidatorFactory.not_exits_validator()
        valid, message = validator(0, 'test_property')

        # 0 is falsy, so should pass
        assert valid is True

    def test_not_exits_validator_false_bool(self):
        """Test not_exits_validator with False boolean"""
        validator = SectionValidatorFactory.not_exits_validator()
        valid, message = validator(False, 'test_property')

        # False is falsy, so should pass
        assert valid is True
