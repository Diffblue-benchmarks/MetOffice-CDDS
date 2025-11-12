# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.convert.concatenation.concatenation_setup.load_concatenation_setup_config
"""
import os
import pytest
import tempfile

from cdds.convert.concatenation.concatenation_setup import load_concatenation_setup_config
from cdds.convert.exceptions import ArgumentError


class TestLoadConcatenationSetupConfig:
    """Tests for the load_concatenation_setup_config function."""

    def setup_method(self):
        """Set up test fixtures with temporary directory."""
        self.temp_dir = tempfile.mkdtemp()

    def teardown_method(self):
        """Clean up temporary files and directories."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def _create_config_file(self, config_content):
        """Helper to create a temporary config file."""
        config_path = os.path.join(self.temp_dir, 'test_config.conf')
        with open(config_path, 'w') as f:
            f.write(config_content)
        return config_path

    def test_load_concatenation_setup_config_returns_dict(self):
        """Test that function returns a dictionary."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert isinstance(result, dict)

    def test_load_concatenation_setup_config_required_fields(self):
        """Test with all required fields present."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert result['model_id'] == 'HadGEM3-GC31-LL'
        assert result['staging_location'] == '/input'
        assert result['output_location'] == '/output'
        assert result['reference_date'] == '2000-01-01'
        assert result['start_date'] == '2000-01-01'
        assert result['end_date'] == '2010-01-01'
        assert result['output_file'] == 'concat.db'

    def test_load_concatenation_setup_config_missing_required_field_raises_error(self):
        """Test that missing required field raises ArgumentError."""
        config_content = """[main]
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        with pytest.raises(ArgumentError, match='option "model_id" must be specified'):
            load_concatenation_setup_config(config_file)

    def test_load_concatenation_setup_config_recursive_default_true(self):
        """Test that recursive has default value True."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert 'recursive' in result
        assert result['recursive'] is True

    def test_load_concatenation_setup_config_recursive_true(self):
        """Test recursive=True in config."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
recursive=True
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert result['recursive'] is True

    def test_load_concatenation_setup_config_recursive_false(self):
        """Test recursive=False in config."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
recursive=False
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert result['recursive'] is False

    def test_load_concatenation_setup_config_calendar_default(self):
        """Test that calendar has default value '360_day'."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert 'calendar' in result
        assert result['calendar'] == '360_day'

    def test_load_concatenation_setup_config_calendar_custom(self):
        """Test with custom calendar value."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
calendar=gregorian
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert result['calendar'] == 'gregorian'

    def test_load_concatenation_setup_config_preserves_case(self):
        """Test that option names preserve case (optionxform = str)."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        # Keys should preserve case
        assert 'model_id' in result
        assert 'staging_location' in result
        assert 'output_location' in result

    def test_load_concatenation_setup_config_with_paths(self):
        """Test with various path formats."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/path/to/input/directory
output_location=/path/to/output/directory
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=/path/to/concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert result['staging_location'] == '/path/to/input/directory'
        assert result['output_location'] == '/path/to/output/directory'
        assert result['output_file'] == '/path/to/concat.db'

    def test_load_concatenation_setup_config_with_dates(self):
        """Test with various date formats."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=1850-01-01
start_date=2000-06-15
end_date=2100-12-31
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert result['reference_date'] == '1850-01-01'
        assert result['start_date'] == '2000-06-15'
        assert result['end_date'] == '2100-12-31'

    def test_load_concatenation_setup_config_different_model_ids(self):
        """Test with different model IDs."""
        model_ids = ['HadGEM3-GC31-LL', 'HadGEM3-GC31-MM', 'HadGEM3-GC31-HM']

        for model_id in model_ids:
            config_content = f"""[main]
model_id={model_id}
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
            config_file = self._create_config_file(config_content)

            result = load_concatenation_setup_config(config_file)

            assert result['model_id'] == model_id

    def test_load_concatenation_setup_config_missing_staging_location(self):
        """Test that missing staging_location raises ArgumentError."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        with pytest.raises(ArgumentError, match='option "staging_location" must be specified'):
            load_concatenation_setup_config(config_file)

    def test_load_concatenation_setup_config_missing_output_location(self):
        """Test that missing output_location raises ArgumentError."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        with pytest.raises(ArgumentError, match='option "output_location" must be specified'):
            load_concatenation_setup_config(config_file)

    def test_load_concatenation_setup_config_missing_reference_date(self):
        """Test that missing reference_date raises ArgumentError."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        with pytest.raises(ArgumentError, match='option "reference_date" must be specified'):
            load_concatenation_setup_config(config_file)

    def test_load_concatenation_setup_config_missing_start_date(self):
        """Test that missing start_date raises ArgumentError."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        with pytest.raises(ArgumentError, match='option "start_date" must be specified'):
            load_concatenation_setup_config(config_file)

    def test_load_concatenation_setup_config_missing_end_date(self):
        """Test that missing end_date raises ArgumentError."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        with pytest.raises(ArgumentError, match='option "end_date" must be specified'):
            load_concatenation_setup_config(config_file)

    def test_load_concatenation_setup_config_missing_output_file(self):
        """Test that missing output_file raises ArgumentError."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
"""
        config_file = self._create_config_file(config_content)

        with pytest.raises(ArgumentError, match='option "output_file" must be specified'):
            load_concatenation_setup_config(config_file)

    def test_load_concatenation_setup_config_all_fields_explicit(self):
        """Test with all fields explicitly set."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
recursive=True
output_file=concat.db
calendar=gregorian
json=True
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert len(result) == 10
        assert result['model_id'] == 'HadGEM3-GC31-LL'
        assert result['staging_location'] == '/input'
        assert result['output_location'] == '/output'
        assert result['reference_date'] == '2000-01-01'
        assert result['start_date'] == '2000-01-01'
        assert result['end_date'] == '2010-01-01'
        assert result['recursive'] is True
        assert result['output_file'] == 'concat.db'
        assert result['calendar'] == 'gregorian'
        assert result['json'] is True

    def test_load_concatenation_setup_config_with_comments(self):
        """Test that comments in config file are handled."""
        config_content = """[main]
# This is a comment
model_id=HadGEM3-GC31-LL
staging_location=/input  # inline comment
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert result['model_id'] == 'HadGEM3-GC31-LL'
        assert result['staging_location'] == '/input  # inline comment'

    def test_load_concatenation_setup_config_with_whitespace(self):
        """Test that whitespace is handled correctly."""
        config_content = """[main]
model_id = HadGEM3-GC31-LL
staging_location = /input
output_location = /output
reference_date = 2000-01-01
start_date = 2000-01-01
end_date = 2010-01-01
output_file = concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert result['model_id'] == 'HadGEM3-GC31-LL'
        assert result['staging_location'] == '/input'

    def test_load_concatenation_setup_config_relative_paths(self):
        """Test with relative paths."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=./input
output_location=../output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=./concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert result['staging_location'] == './input'
        assert result['output_location'] == '../output'
        assert result['output_file'] == './concat.db'

    def test_load_concatenation_setup_config_different_calendars(self):
        """Test with different calendar types."""
        calendars = ['gregorian', '360_day', '365_day', 'julian', 'noleap']

        for calendar in calendars:
            config_content = f"""[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
calendar={calendar}
"""
            config_file = self._create_config_file(config_content)

            result = load_concatenation_setup_config(config_file)

            assert result['calendar'] == calendar

    def test_load_concatenation_setup_config_json_default_false(self):
        """Test that json has default value False."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert 'json' in result
        assert result['json'] is False

    def test_load_concatenation_setup_config_json_true(self):
        """Test json=True in config."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
json=True
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert result['json'] is True

    def test_load_concatenation_setup_config_json_false(self):
        """Test json=False in config."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
json=False
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert result['json'] is False

    def test_load_concatenation_setup_config_values_are_strings(self):
        """Test that most values are returned as strings."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)

        result = load_concatenation_setup_config(config_file)

        assert isinstance(result['model_id'], str)
        assert isinstance(result['staging_location'], str)
        assert isinstance(result['output_location'], str)
        assert isinstance(result['reference_date'], str)
        assert isinstance(result['start_date'], str)
        assert isinstance(result['end_date'], str)
        assert isinstance(result['output_file'], str)
        assert isinstance(result['calendar'], str)
        assert isinstance(result['recursive'], bool)
        assert isinstance(result['json'], bool)
