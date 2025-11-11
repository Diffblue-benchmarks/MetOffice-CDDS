"""
Tests for cdds.common.request.data_section.DataSection.add_to_config method.

This module tests the 'add_to_config' method which adds the data
section to a ConfigParser instance.
"""

import pytest
from configparser import ConfigParser
from metomi.isodatetime.parsers import TimePointParser
import tempfile
import os

from cdds.common.request.data_section import DataSection


class TestDataSectionAddToConfig:
    """Test suite for DataSection.add_to_config() method."""

    def test_add_to_config_creates_section(self):
        """Test that add_to_config creates the data section."""
        section = DataSection(model_workflow_id='u-ab123')
        config = ConfigParser()

        section.add_to_config(config)

        assert config.has_section('data')

    def test_add_to_config_returns_none(self):
        """Test that add_to_config returns None."""
        section = DataSection(model_workflow_id='u-ab123')
        config = ConfigParser()

        result = section.add_to_config(config)

        assert result is None

    def test_add_to_config_uses_correct_section_name(self):
        """Test that add_to_config uses the section name from name() method."""
        section = DataSection(model_workflow_id='u-ab123')
        config = ConfigParser()

        section.add_to_config(config)

        expected_section = DataSection.name()
        assert config.has_section(expected_section)
        assert expected_section == 'data'

    def test_add_to_config_with_minimal_data(self):
        """Test add_to_config with minimal required data."""
        section = DataSection(model_workflow_id='u-ab123')
        config = ConfigParser()

        section.add_to_config(config)

        assert config.has_section('data')
        assert config.get('data', 'model_workflow_id') == 'u-ab123'

    def test_add_to_config_with_all_string_fields(self):
        """Test add_to_config with all string fields set."""
        # Create a temp file for variable_list_file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tf:
            temp_file = tf.name
            tf.write('test content')

        try:
            section = DataSection(
                data_version='v20230101',
                mass_data_class='test_class',
                mass_ensemble_member='r1i1p1f1',
                model_workflow_id='u-ab123',
                model_workflow_branch='feature_branch',
                model_workflow_revision='12345',
                variable_list_file=temp_file,
                output_mass_root='/mass/root',
                output_mass_suffix='suffix'
            )
            config = ConfigParser()

            section.add_to_config(config)

            assert config.get('data', 'data_version') == 'v20230101'
            assert config.get('data', 'mass_data_class') == 'test_class'
            assert config.get('data', 'mass_ensemble_member') == 'r1i1p1f1'
            assert config.get('data', 'model_workflow_id') == 'u-ab123'
            assert config.get('data', 'model_workflow_branch') == 'feature_branch'
            assert config.get('data', 'model_workflow_revision') == '12345'
            assert config.get('data', 'variable_list_file') == temp_file
            assert config.get('data', 'output_mass_root') == '/mass/root'
            assert config.get('data', 'output_mass_suffix') == 'suffix'
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)

    def test_add_to_config_with_streams_list(self):
        """Test add_to_config converts streams list to space-separated string."""
        section = DataSection(
            model_workflow_id='u-ab123',
            streams=['ap4', 'ap5', 'ap6']
        )
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('data', 'streams') == 'ap4 ap5 ap6'

    def test_add_to_config_with_empty_streams(self):
        """Test add_to_config handles empty streams list.

        Note: Empty streams list is falsy, so defaults are used.
        """
        section = DataSection(
            model_workflow_id='u-ab123',
            streams=[]
        )
        config = ConfigParser()

        section.add_to_config(config)

        # Empty list is falsy, so default should be used
        assert config.get('data', 'streams') == 'ap4 ap5 ap6 inm onm'

    def test_add_to_config_with_single_stream(self):
        """Test add_to_config with single stream in list."""
        section = DataSection(
            model_workflow_id='u-ab123',
            streams=['ap4']
        )
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('data', 'streams') == 'ap4'

    def test_add_to_config_with_float_max_file_size(self):
        """Test add_to_config converts float max_file_size to string."""
        section = DataSection(
            model_workflow_id='u-ab123',
            max_file_size=30e9
        )
        config = ConfigParser()

        section.add_to_config(config)

        # Float should be converted to string
        value = config.get('data', 'max_file_size')
        assert value == '30000000000.0'

    def test_add_to_config_with_dates(self):
        """Test add_to_config converts TimePoint dates to strings."""
        parser = TimePointParser()
        section = DataSection(
            model_workflow_id='u-ab123',
            start_date=parser.parse('2020-01-01T00:00:00Z'),
            end_date=parser.parse('2020-12-31T00:00:00Z')
        )
        config = ConfigParser()

        section.add_to_config(config)

        # TimePoint objects should be converted to strings
        start = config.get('data', 'start_date')
        end = config.get('data', 'end_date')
        assert '2020' in start
        assert '2020' in end

    def test_add_to_config_with_none_dates(self):
        """Test add_to_config handles None dates."""
        section = DataSection(
            model_workflow_id='u-ab123',
            start_date=None,
            end_date=None
        )
        config = ConfigParser()

        section.add_to_config(config)

        # None dates should be converted to empty strings
        assert config.get('data', 'start_date') == ''
        assert config.get('data', 'end_date') == ''

    def test_add_to_config_with_empty_string_values(self):
        """Test add_to_config handles empty string values."""
        section = DataSection(
            model_workflow_id='u-ab123',
            mass_ensemble_member='',
            output_mass_root='',
            variable_list_file=''
        )
        config = ConfigParser()

        section.add_to_config(config)

        # Empty strings should use defaults if available
        # mass_ensemble_member has no default, so it should be empty
        assert config.get('data', 'mass_ensemble_member') == ''
        assert config.get('data', 'output_mass_root') == ''
        assert config.get('data', 'variable_list_file') == ''

    def test_add_to_config_uses_defaults_for_empty_values(self):
        """Test that add_to_config uses defaults for empty values."""
        section = DataSection(
            model_workflow_id='u-ab123',
            mass_data_class='',  # Empty, should use default
            model_workflow_branch='',  # Empty, should use default
            model_workflow_revision='',  # Empty, should use default
            max_file_size=0  # Zero is falsy, should use default
        )
        config = ConfigParser()

        section.add_to_config(config)

        # Empty values should be replaced with defaults
        assert config.get('data', 'mass_data_class') == 'crum'
        assert config.get('data', 'model_workflow_branch') == 'cdds'
        assert config.get('data', 'model_workflow_revision') == 'HEAD'
        # Zero max_file_size is falsy, so default should be used
        assert config.get('data', 'max_file_size') == '20000000000.0'

    def test_add_to_config_modifies_config_in_place(self):
        """Test that add_to_config modifies the provided config in place."""
        section = DataSection(model_workflow_id='u-ab123')
        config = ConfigParser()

        # Config initially has no sections
        assert len(config.sections()) == 0

        section.add_to_config(config)

        # Config now has the section
        assert len(config.sections()) == 1
        assert 'data' in config.sections()

    def test_add_to_config_with_existing_other_sections(self):
        """Test add_to_config when config already has other sections."""
        section = DataSection(model_workflow_id='u-ab123')
        config = ConfigParser()
        config.add_section('other_section')
        config.set('other_section', 'key', 'value')

        section.add_to_config(config)

        # Both sections should exist
        assert config.has_section('other_section')
        assert config.has_section('data')
        assert config.get('other_section', 'key') == 'value'
        assert config.get('data', 'model_workflow_id') == 'u-ab123'

    def test_add_to_config_raises_error_if_section_exists(self):
        """Test add_to_config raises error if data section already exists."""
        section = DataSection(model_workflow_id='u-ab123')
        config = ConfigParser()
        config.add_section('data')

        # Should raise DuplicateSectionError
        with pytest.raises(Exception):
            section.add_to_config(config)

    def test_add_to_config_roundtrip_with_from_config(self):
        """Test roundtrip: add_to_config then from_config returns same values."""
        # Create temp file for variable_list_file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tf:
            temp_file = tf.name
            tf.write('test content')

        try:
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
            config = ConfigParser()

            # Add to config
            original.add_to_config(config)

            # Load from config
            loaded = DataSection.from_config(config)

            assert loaded.data_version == original.data_version
            assert loaded.mass_data_class == original.mass_data_class
            assert loaded.mass_ensemble_member == original.mass_ensemble_member
            assert loaded.model_workflow_id == original.model_workflow_id
            assert loaded.model_workflow_branch == original.model_workflow_branch
            # Note: string '12345' may be loaded as int 12345
            assert str(loaded.model_workflow_revision) == original.model_workflow_revision
            assert loaded.streams == original.streams
            assert loaded.max_file_size == original.max_file_size
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)

    def test_add_to_config_with_numeric_revision(self):
        """Test add_to_config with numeric model_workflow_revision."""
        section = DataSection(
            model_workflow_id='u-ab123',
            model_workflow_revision='98765'
        )
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('data', 'model_workflow_revision') == '98765'

    def test_add_to_config_with_integer_revision(self):
        """Test add_to_config with integer model_workflow_revision (converts to string)."""
        section = DataSection(
            model_workflow_id='u-ab123',
            model_workflow_revision=12345
        )
        config = ConfigParser()

        section.add_to_config(config)

        # Integer should be converted to string
        assert config.get('data', 'model_workflow_revision') == '12345'

    def test_add_to_config_can_be_called_on_instance_only(self):
        """Test that add_to_config is an instance method, not a class method."""
        config = ConfigParser()

        # Should not be callable on the class
        with pytest.raises(TypeError):
            DataSection.add_to_config(config)

    def test_add_to_config_does_not_modify_section(self):
        """Test that add_to_config doesn't modify the section's attributes."""
        original_workflow_id = 'u-ab123'
        original_streams = ['ap4', 'ap5']
        section = DataSection(
            model_workflow_id=original_workflow_id,
            streams=original_streams.copy()
        )
        config = ConfigParser()

        section.add_to_config(config)

        # Attributes should remain unchanged
        assert section.model_workflow_id == original_workflow_id
        assert section.streams == original_streams

    def test_add_to_config_with_all_fields_set(self):
        """Test add_to_config with all DataSection fields populated."""
        # Create a temp file for variable_list_file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tf:
            temp_file = tf.name
            tf.write('test content')

        try:
            parser = TimePointParser()
            section = DataSection(
                data_version='v20230101',
                start_date=parser.parse('2020-01-01T00:00:00Z'),
                end_date=parser.parse('2020-12-31T00:00:00Z'),
                mass_data_class='custom_class',
                mass_ensemble_member='r2i2p2f2',
                model_workflow_id='u-ab123',
                model_workflow_branch='feature',
                model_workflow_revision='54321',
                streams=['ap4', 'ap5', 'ap6'],
                variable_list_file=temp_file,
                output_mass_root='/mass/output',
                output_mass_suffix='suffix',
                max_file_size=50e9
            )
            config = ConfigParser()

            section.add_to_config(config)

            # Verify all fields are in config
            assert config.has_option('data', 'data_version')
            assert config.has_option('data', 'start_date')
            assert config.has_option('data', 'end_date')
            assert config.has_option('data', 'mass_data_class')
            assert config.has_option('data', 'mass_ensemble_member')
            assert config.has_option('data', 'model_workflow_id')
            assert config.has_option('data', 'model_workflow_branch')
            assert config.has_option('data', 'model_workflow_revision')
            assert config.has_option('data', 'streams')
            assert config.has_option('data', 'variable_list_file')
            assert config.has_option('data', 'output_mass_root')
            assert config.has_option('data', 'output_mass_suffix')
            assert config.has_option('data', 'max_file_size')
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)

    def test_add_to_config_with_special_characters_in_values(self):
        """Test add_to_config handles values with special characters."""
        section = DataSection(
            model_workflow_id='u-ab123',
            variable_list_file='',  # Use empty to avoid validation
            output_mass_root='/mass/root/with-dashes',
            model_workflow_branch='feature/new-feature'
        )
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('data', 'output_mass_root') == '/mass/root/with-dashes'
        assert config.get('data', 'model_workflow_branch') == 'feature/new-feature'

    def test_add_to_config_with_streams_containing_spaces(self):
        """Test add_to_config with streams list creates space-separated string."""
        section = DataSection(
            model_workflow_id='u-ab123',
            streams=['stream1', 'stream2', 'stream3']
        )
        config = ConfigParser()

        section.add_to_config(config)

        # Streams should be space-separated
        assert config.get('data', 'streams') == 'stream1 stream2 stream3'

    def test_add_to_config_preserves_field_order(self):
        """Test that add_to_config includes all fields in the config."""
        section = DataSection(
            model_workflow_id='u-ab123',
            mass_data_class='test',
            streams=['ap4']
        )
        config = ConfigParser()

        section.add_to_config(config)

        # All fields from DataSection should be present
        options = config.options('data')
        assert 'model_workflow_id' in options
        assert 'mass_data_class' in options
        assert 'streams' in options
        assert 'max_file_size' in options  # Should have default

    def test_add_to_config_with_default_data_version(self):
        """Test add_to_config with default data_version format."""
        section = DataSection(model_workflow_id='u-ab123')
        config = ConfigParser()

        section.add_to_config(config)

        # data_version should be in format 'vYYYYMMDD'
        data_version = config.get('data', 'data_version')
        assert data_version.startswith('v')
        assert len(data_version) == 9

    def test_add_to_config_multiple_times_fails(self):
        """Test that calling add_to_config twice on same config fails."""
        section1 = DataSection(model_workflow_id='u-ab123')
        section2 = DataSection(model_workflow_id='u-cd456')
        config = ConfigParser()

        # First call succeeds
        section1.add_to_config(config)

        # Second call should fail because section already exists
        with pytest.raises(Exception):
            section2.add_to_config(config)

    def test_add_to_config_with_long_stream_list(self):
        """Test add_to_config with many streams."""
        section = DataSection(
            model_workflow_id='u-ab123',
            streams=['ap4', 'ap5', 'ap6', 'inm', 'onm', 'apm', 'aps']
        )
        config = ConfigParser()

        section.add_to_config(config)

        streams_str = config.get('data', 'streams')
        assert streams_str == 'ap4 ap5 ap6 inm onm apm aps'
        # Verify all streams are present
        for stream in section.streams:
            assert stream in streams_str

    def test_add_to_config_with_scientific_notation_max_file_size(self):
        """Test add_to_config converts scientific notation to string correctly."""
        section = DataSection(
            model_workflow_id='u-ab123',
            max_file_size=2e10
        )
        config = ConfigParser()

        section.add_to_config(config)

        value = config.get('data', 'max_file_size')
        # Should be converted to string representation
        assert '2' in value
        assert float(value) == 2e10

    def test_add_to_config_consistency_across_calls(self):
        """Test that add_to_config produces consistent output."""
        section = DataSection(
            model_workflow_id='u-ab123',
            mass_data_class='test_class',
            streams=['ap4', 'ap5']
        )

        config1 = ConfigParser()
        section.add_to_config(config1)

        config2 = ConfigParser()
        section.add_to_config(config2)

        # Both configs should have identical content
        assert config1.get('data', 'model_workflow_id') == config2.get('data', 'model_workflow_id')
        assert config1.get('data', 'mass_data_class') == config2.get('data', 'mass_data_class')
        assert config1.get('data', 'streams') == config2.get('data', 'streams')

    def test_add_to_config_with_head_revision(self):
        """Test add_to_config with HEAD as revision."""
        section = DataSection(
            model_workflow_id='u-ab123',
            model_workflow_revision='HEAD'
        )
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('data', 'model_workflow_revision') == 'HEAD'

    def test_add_to_config_includes_all_dataclass_fields(self):
        """Test that add_to_config includes all dataclass fields."""
        section = DataSection(model_workflow_id='u-ab123')
        config = ConfigParser()

        section.add_to_config(config)

        # Check that all expected fields are present
        expected_fields = [
            'data_version', 'end_date', 'mass_data_class', 'mass_ensemble_member',
            'start_date', 'model_workflow_id', 'model_workflow_branch',
            'model_workflow_revision', 'streams', 'variable_list_file',
            'output_mass_root', 'output_mass_suffix', 'max_file_size'
        ]

        for field in expected_fields:
            assert config.has_option('data', field), f"Field {field} is missing"
