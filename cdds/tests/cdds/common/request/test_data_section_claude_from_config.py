"""
Tests for cdds.common.request.data_section.DataSection.from_config method.

This module tests the staticmethod 'from_config' which loads the data
section from a ConfigParser instance.
"""

import pytest
from configparser import ConfigParser
from unittest.mock import patch, MagicMock
from datetime import datetime
import os
from metomi.isodatetime.parsers import TimePointParser

from cdds.common.request.data_section import DataSection, data_defaults
from cdds.common.constants import DATESTAMP_PARSER_STR


class TestDataSectionFromConfig:
    """Test suite for DataSection.from_config() staticmethod."""

    def test_from_config_without_section_uses_defaults(self):
        """Test from_config returns defaults when section doesn't exist."""
        config = ConfigParser()

        # DataSection requires model_workflow_id to pass validation
        # When no section exists, it uses defaults but will fail validation if model_workflow_id is empty
        # So this test needs to handle the validation error
        with pytest.raises(AttributeError, match='model_workflow_id.*must not be blank'):
            result = DataSection.from_config(config)

    def test_from_config_returns_correct_type(self):
        """Test that from_config returns a DataSection instance."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert isinstance(result, DataSection)
        assert type(result) == DataSection

    def test_from_config_with_empty_section(self):
        """Test from_config when section exists but has no values."""
        config = ConfigParser()
        config.add_section('data')

        # Empty section will fail validation because model_workflow_id is required
        with pytest.raises(AttributeError, match='model_workflow_id.*must not be blank'):
            result = DataSection.from_config(config)

    def test_from_config_with_string_values(self):
        """Test from_config correctly handles string values."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'mass_data_class', 'test_class')
        config.set('data', 'mass_ensemble_member', 'member001')
        config.set('data', 'model_workflow_id', 'u-ab123')
        config.set('data', 'model_workflow_branch', 'test_branch')
        config.set('data', 'model_workflow_revision', 'test_rev')

        result = DataSection.from_config(config)

        assert result.mass_data_class == 'test_class'
        assert result.mass_ensemble_member == 'member001'
        assert result.model_workflow_id == 'u-ab123'
        assert result.model_workflow_branch == 'test_branch'
        assert result.model_workflow_revision == 'test_rev'

    def test_from_config_with_list_value_streams(self):
        """Test from_config correctly parses streams as a list."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'streams', 'ap4 ap5 ap6')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.streams == ['ap4', 'ap5', 'ap6']
        assert isinstance(result.streams, list)

    def test_from_config_with_empty_streams(self):
        """Test from_config handles empty streams correctly."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'streams', '')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.streams == []

    def test_from_config_with_single_stream(self):
        """Test from_config with a single stream value."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'streams', 'ap4')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.streams == ['ap4']

    def test_from_config_with_float_max_file_size(self):
        """Test from_config correctly parses max_file_size as float."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'max_file_size', '30000000000.0')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.max_file_size == 30000000000.0
        assert isinstance(result.max_file_size, float)

    def test_from_config_with_scientific_notation_max_file_size(self):
        """Test from_config handles scientific notation for max_file_size."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'max_file_size', '3e10')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.max_file_size == 3e10
        assert isinstance(result.max_file_size, float)

    def test_from_config_with_date_values(self):
        """Test from_config correctly parses date values as TimePoint."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'start_date', '2020-01-01T00:00:00Z')
        config.set('data', 'end_date', '2021-01-01T00:00:00Z')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.start_date is not None
        assert result.end_date is not None
        # Verify they are TimePoint objects
        assert hasattr(result.start_date, 'year')
        assert hasattr(result.end_date, 'year')

    def test_from_config_with_workflow_revision_integer(self):
        """Test from_config handles numeric model_workflow_revision.

        Note: When model_workflow_revision is set to a numeric string like '12345',
        the load_types function will parse it as an integer. This is the actual behavior.
        """
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'model_workflow_revision', '12345')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        # Numeric strings are parsed as integers by load_types
        assert result.model_workflow_revision == 12345
        assert isinstance(result.model_workflow_revision, int)

    def test_from_config_expands_variable_list_file_path(self):
        """Test from_config expands paths for variable_list_file.

        Note: File validation happens in __post_init__, so non-existent files will fail.
        """
        import tempfile
        # Create a temporary file for testing
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tf:
            temp_file = tf.name
            tf.write('test content')

        try:
            # Use relative path to the temp file
            rel_path = os.path.relpath(temp_file)

            config = ConfigParser()
            config.add_section('data')
            config.set('data', 'variable_list_file', rel_path)
            config.set('data', 'model_workflow_id', 'u-ab123')

            result = DataSection.from_config(config)

            # The path should be absolute after expansion
            assert os.path.isabs(result.variable_list_file)
            assert temp_file == result.variable_list_file
        finally:
            # Cleanup
            if os.path.exists(temp_file):
                os.unlink(temp_file)

    def test_from_config_expands_tilde_in_path(self):
        """Test from_config expands ~ in variable_list_file path."""
        import tempfile
        # Create a temp file in home directory
        home = os.path.expanduser('~')
        with tempfile.NamedTemporaryFile(mode='w', dir=home, suffix='.txt', delete=False) as tf:
            temp_file = tf.name
            tf.write('test content')

        try:
            # Get the relative path from home using ~
            rel_from_home = '~/' + os.path.basename(temp_file)

            config = ConfigParser()
            config.add_section('data')
            config.set('data', 'variable_list_file', rel_from_home)
            config.set('data', 'model_workflow_id', 'u-ab123')

            result = DataSection.from_config(config)

            # Tilde should be expanded
            assert '~' not in result.variable_list_file
            assert os.path.isabs(result.variable_list_file)
            assert result.variable_list_file == temp_file
        finally:
            # Cleanup
            if os.path.exists(temp_file):
                os.unlink(temp_file)

    def test_from_config_expands_env_vars_in_path(self):
        """Test from_config expands environment variables in paths."""
        import tempfile
        # Create a temporary directory and file
        with tempfile.TemporaryDirectory() as tmpdir:
            temp_file = os.path.join(tmpdir, 'file.txt')
            with open(temp_file, 'w') as f:
                f.write('test content')

            # Set a test environment variable
            os.environ['TEST_VAR'] = tmpdir

            try:
                config = ConfigParser()
                config.add_section('data')
                config.set('data', 'variable_list_file', '$TEST_VAR/file.txt')
                config.set('data', 'model_workflow_id', 'u-ab123')

                result = DataSection.from_config(config)

                # Environment variable should be expanded
                assert '$TEST_VAR' not in result.variable_list_file
                assert tmpdir in result.variable_list_file
            finally:
                # Cleanup
                del os.environ['TEST_VAR']

    def test_from_config_with_all_fields(self):
        """Test from_config with all possible fields set."""
        import tempfile
        # Create a temp file for variable_list_file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tf:
            temp_file = tf.name
            tf.write('test content')

        try:
            config = ConfigParser()
            config.add_section('data')
            config.set('data', 'data_version', 'v20230101')
            config.set('data', 'start_date', '2020-01-01T00:00:00Z')
            config.set('data', 'end_date', '2021-01-01T00:00:00Z')
            config.set('data', 'mass_data_class', 'test_class')
            config.set('data', 'mass_ensemble_member', 'r1i1p1f1')
            config.set('data', 'model_workflow_id', 'u-ab123')
            config.set('data', 'model_workflow_branch', 'feature_branch')
            config.set('data', 'model_workflow_revision', '54321')
            config.set('data', 'streams', 'ap4 ap5')
            config.set('data', 'variable_list_file', temp_file)
            config.set('data', 'output_mass_root', '/mass/root')
            config.set('data', 'output_mass_suffix', 'suffix')
            config.set('data', 'max_file_size', '50000000000')

            result = DataSection.from_config(config)

            assert result.data_version == 'v20230101'
            assert result.mass_data_class == 'test_class'
            assert result.mass_ensemble_member == 'r1i1p1f1'
            assert result.model_workflow_id == 'u-ab123'
            assert result.model_workflow_branch == 'feature_branch'
            # Numeric strings are parsed as integers by load_types
            assert result.model_workflow_revision == 54321
            assert result.streams == ['ap4', 'ap5']
            assert result.output_mass_root == '/mass/root'
            assert result.output_mass_suffix == 'suffix'
            assert result.max_file_size == 50000000000.0
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)

    @patch('cdds.common.request.data_section.do_pre_validations')
    def test_from_config_calls_pre_validations_when_section_exists(self, mock_validations):
        """Test from_config calls do_pre_validations when data section exists."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        mock_validations.assert_called_once_with(config, DataSection)

    @patch('cdds.common.request.data_section.do_pre_validations')
    def test_from_config_does_not_call_pre_validations_when_no_section(self, mock_validations):
        """Test from_config doesn't call pre_validations when section doesn't exist."""
        config = ConfigParser()

        # This will fail validation in __post_init__, so we need to catch that
        with pytest.raises(AttributeError):
            result = DataSection.from_config(config)

        mock_validations.assert_not_called()

    def test_from_config_merges_config_with_defaults(self):
        """Test from_config merges config values with defaults."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'mass_data_class', 'custom_class')
        config.set('data', 'model_workflow_id', 'u-ab123')
        # Don't set other values, they should come from defaults

        result = DataSection.from_config(config)

        assert result.mass_data_class == 'custom_class'  # From config
        assert result.model_workflow_branch == 'cdds'  # From defaults
        assert result.model_workflow_revision == 'HEAD'  # From defaults
        assert result.max_file_size == 20e9  # From defaults

    def test_from_config_uses_correct_section_name(self):
        """Test from_config uses the name() method to get the section name."""
        config = ConfigParser()
        section_name = DataSection.name()
        config.add_section(section_name)
        config.set(section_name, 'mass_data_class', 'test_value')
        config.set(section_name, 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.mass_data_class == 'test_value'

    def test_from_config_with_wrong_section_name_returns_defaults(self):
        """Test that from_config returns defaults if wrong section name is used."""
        config = ConfigParser()
        config.add_section('wrong_section_name')
        config.set('wrong_section_name', 'mass_data_class', 'test_value')

        # Without the 'data' section, defaults are used but validation will fail
        with pytest.raises(AttributeError, match='model_workflow_id.*must not be blank'):
            result = DataSection.from_config(config)

    def test_from_config_is_staticmethod(self):
        """Test that from_config is a staticmethod."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'model_workflow_id', 'u-ab123')

        # Should be callable without an instance
        result = DataSection.from_config(config)

        assert isinstance(result, DataSection)

    def test_from_config_creates_new_instance_each_time(self):
        """Test that from_config creates a new instance each time it's called."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'mass_data_class', 'test_class')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result1 = DataSection.from_config(config)
        result2 = DataSection.from_config(config)

        assert result1 is not result2
        assert result1.mass_data_class == result2.mass_data_class

    def test_from_config_does_not_modify_input_config(self):
        """Test that from_config doesn't modify the input ConfigParser."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'mass_data_class', 'test_class')
        config.set('data', 'model_workflow_id', 'u-ab123')

        # Get initial state
        initial_sections = config.sections()
        initial_items = dict(config.items('data'))

        # Call from_config
        result = DataSection.from_config(config)

        # Verify config wasn't modified
        assert config.sections() == initial_sections
        assert dict(config.items('data')) == initial_items

    def test_from_config_with_output_mass_fields(self):
        """Test from_config handles output_mass_root and output_mass_suffix."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'output_mass_root', '/mass/output/root')
        config.set('data', 'output_mass_suffix', 'suffix_value')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.output_mass_root == '/mass/output/root'
        assert result.output_mass_suffix == 'suffix_value'

    def test_from_config_roundtrip_with_add_to_config(self):
        """Test that from_config can load what add_to_config saves."""
        import tempfile
        # Create a temp file for variable_list_file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tf:
            temp_file = tf.name
            tf.write('test content')

        try:
            # Create a section with some values
            original = DataSection(
                data_version='v20230101',
                mass_data_class='test_class',
                mass_ensemble_member='r1i1p1f1',
                model_workflow_id='u-ab123',
                model_workflow_branch='test_branch',
                model_workflow_revision='12345',
                streams=['ap4', 'ap5'],
                variable_list_file=temp_file,
                output_mass_root='/mass/root',
                output_mass_suffix='suffix',
                max_file_size=30e9
            )

            # Save to config
            config = ConfigParser()
            original.add_to_config(config)

            # Load from config
            loaded = DataSection.from_config(config)

            assert loaded.data_version == original.data_version
            assert loaded.mass_data_class == original.mass_data_class
            assert loaded.mass_ensemble_member == original.mass_ensemble_member
            assert loaded.model_workflow_id == original.model_workflow_id
            assert loaded.model_workflow_branch == original.model_workflow_branch
            # Note: model_workflow_revision '12345' is stored as string in original
            # but loaded as int 12345 from config due to load_types parsing
            assert str(loaded.model_workflow_revision) == original.model_workflow_revision
            assert loaded.streams == original.streams
            assert loaded.output_mass_root == original.output_mass_root
            assert loaded.output_mass_suffix == original.output_mass_suffix
            assert loaded.max_file_size == original.max_file_size
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)

    def test_from_config_with_multiple_sections_present(self):
        """Test from_config when multiple sections exist in config."""
        config = ConfigParser()
        config.add_section('section1')
        config.set('section1', 'key1', 'value1')
        config.add_section('data')
        config.set('data', 'mass_data_class', 'test_class')
        config.set('data', 'model_workflow_id', 'u-ab123')
        config.add_section('section2')
        config.set('section2', 'key2', 'value2')

        result = DataSection.from_config(config)

        assert result.mass_data_class == 'test_class'

    def test_from_config_data_version_uses_default_format(self):
        """Test from_config uses default data_version with correct format when not specified."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        # Default data_version should be in format 'vYYYYMMDD'
        assert result.data_version.startswith('v')
        assert len(result.data_version) == 9  # 'v' + 8 digits
        assert result.data_version[1:].isdigit()

    def test_from_config_with_custom_data_version(self):
        """Test from_config accepts custom data_version format."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'data_version', 'v20200101')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.data_version == 'v20200101'

    def test_from_config_ignores_other_sections(self):
        """Test that from_config only loads from the data section."""
        config = ConfigParser()
        config.add_section('other_section')
        config.set('other_section', 'mass_data_class', 'wrong_value')
        config.add_section('data')
        config.set('data', 'mass_data_class', 'correct_value')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.mass_data_class == 'correct_value'

    def test_from_config_with_empty_string_values(self):
        """Test from_config handles empty string values correctly."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'mass_ensemble_member', '')
        config.set('data', 'output_mass_root', '')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.mass_ensemble_member == ''
        assert result.output_mass_root == ''

    def test_from_config_preserves_whitespace_in_streams(self):
        """Test from_config handles multiple spaces between stream values.

        Note: The load_types function uses value.split(' ') which creates empty strings
        when there are multiple consecutive spaces. This is a known behavior.
        """
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'streams', 'ap4   ap5    ap6')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        # Multiple spaces create empty strings in the list due to split(' ')
        assert 'ap4' in result.streams
        assert 'ap5' in result.streams
        assert 'ap6' in result.streams
        # Empty strings WILL be in the list due to split(' ') behavior
        # This is the actual behavior, not the ideal behavior
        assert '' in result.streams

    def test_from_config_with_only_required_field(self):
        """Test from_config with only model_workflow_id (required for validation)."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert result.model_workflow_id == 'u-ab123'
        # All other fields should have defaults
        assert result.mass_data_class == 'crum'
        assert result.model_workflow_branch == 'cdds'

    def test_from_config_return_type_annotation(self):
        """Test that from_config returns the correct type as annotated."""
        config = ConfigParser()
        config.add_section('data')
        config.set('data', 'model_workflow_id', 'u-ab123')

        result = DataSection.from_config(config)

        assert type(result) == DataSection
        assert isinstance(result, DataSection)
