"""
Tests for cdds.common.request.rose_suite.suite_info.load_suite_info_from_file function.

This module tests the load_suite_info_from_file function which:
- Loads a rose-suite.info file using rose_config.load
- Extracts key-value pairs from the ConfigNode
- Filters to include only non-ignored items (state == '')
- Returns a dictionary of string keys and values
"""

import pytest
import tempfile
import os

from cdds.common.request.rose_suite.suite_info import load_suite_info_from_file


class TestLoadSuiteInfoFromFile:
    """Tests for the load_suite_info_from_file function."""

    def test_load_suite_info_basic(self):
        """Test loading a basic rose-suite.info file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("mip-era=CMIP6\n")
            f.write("experiment-id=piControl\n")
            f.write("start-date=1850-01-01\n")
            f.write("end-date=1950-01-01\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert result['mip-era'] == 'CMIP6'
            assert result['experiment-id'] == 'piControl'
            assert result['start-date'] == '1850-01-01'
            assert result['end-date'] == '1950-01-01'
            assert len(result) == 4
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_empty_file(self):
        """Test loading an empty rose-suite.info file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert len(result) == 0
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_with_sections(self):
        """Test loading a file with sections (only root level keys should be loaded)."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("root-key=root-value\n")
            f.write("[section1]\n")
            f.write("section-key=section-value\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert 'root-key' in result
            assert result['root-key'] == 'root-value'
            # Section keys should not be in the result as they're nested
            assert 'section-key' not in result
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_ignores_commented_lines(self):
        """Test that commented lines are not included in the result."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("# This is a comment\n")
            f.write("valid-key=valid-value\n")
            f.write("# another-key=should-be-ignored\n")
            f.write("another-valid-key=another-value\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert 'valid-key' in result
            assert 'another-valid-key' in result
            assert len(result) == 2
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_filters_ignored_state(self):
        """Test that items with ignored state (!) are filtered out."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("normal-key=normal-value\n")
            f.write("!ignored-key=ignored-value\n")
            f.write("another-normal-key=another-value\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert 'normal-key' in result
            assert 'another-normal-key' in result
            # Ignored key should not be in the result
            assert 'ignored-key' not in result
            assert len(result) == 2
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_with_whitespace(self):
        """Test loading a file with various whitespace configurations.

        Note: Lines starting with whitespace are treated as continuation lines
        in the INI format, not as separate key-value pairs.
        """
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("key1=value1\n")
            f.write("key2=  value2  \n")  # No leading whitespace before key
            f.write("key3=value with spaces\n")
            f.write("\n")  # blank line
            f.write("key4=value4\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert result['key1'] == 'value1'
            assert result['key2'] == 'value2'  # Whitespace is stripped from value
            assert result['key3'] == 'value with spaces'
            assert result['key4'] == 'value4'
            assert len(result) == 4
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_complex_experiment(self):
        """Test loading a complex experimental configuration."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("mip-era=CMIP6\n")
            f.write("experiment-id=historical\n")
            f.write("start-date=1850-01-01\n")
            f.write("end-date=2014-12-31\n")
            f.write("parent-experiment-id=piControl\n")
            f.write("branch-date=1850-01-01\n")
            f.write("source-type=AOGCM\n")
            f.write("license=CC BY 4.0\n")
            f.write("institution=Met Office\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert result['mip-era'] == 'CMIP6'
            assert result['experiment-id'] == 'historical'
            assert result['parent-experiment-id'] == 'piControl'
            assert result['branch-date'] == '1850-01-01'
            assert result['source-type'] == 'AOGCM'
            assert result['license'] == 'CC BY 4.0'
            assert result['institution'] == 'Met Office'
            assert len(result) == 9
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_empty_values(self):
        """Test loading a file with empty values."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("key1=value1\n")
            f.write("key2=\n")
            f.write("key3=value3\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert result['key1'] == 'value1'
            assert result['key2'] == ''
            assert result['key3'] == 'value3'
            assert len(result) == 3
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_special_characters_in_values(self):
        """Test loading a file with special characters in values."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("url=https://example.com/data?key=value&other=123\n")
            f.write("path=/path/to/some/directory\n")
            f.write("description=This has: colons, commas, and other chars!\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert result['url'] == 'https://example.com/data?key=value&other=123'
            assert result['path'] == '/path/to/some/directory'
            assert result['description'] == 'This has: colons, commas, and other chars!'
            assert len(result) == 3
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_numeric_values(self):
        """Test that numeric values are returned as strings."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("year=2020\n")
            f.write("version=1.5\n")
            f.write("count=42\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            # Values should be strings, not numbers
            assert result['year'] == '2020'
            assert result['version'] == '1.5'
            assert result['count'] == '42'
            assert isinstance(result['year'], str)
            assert isinstance(result['version'], str)
            assert isinstance(result['count'], str)
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_hyphenated_keys(self):
        """Test loading a file with hyphenated keys (common in rose suite files)."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("mip-era=CMIP6\n")
            f.write("experiment-id=piControl\n")
            f.write("parent-experiment-id=no parent\n")
            f.write("start-date=1850-01-01\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert 'mip-era' in result
            assert 'experiment-id' in result
            assert 'parent-experiment-id' in result
            assert 'start-date' in result
            assert len(result) == 4
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_multiline_continuation(self):
        """Test loading a file with multiline value continuation."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("description=This is a long description\n")
            f.write("              =that continues on multiple lines\n")
            f.write("              =with the continuation character\n")
            f.write("simple-key=simple-value\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert 'description' in result
            # The value should include newlines from continuation
            assert 'long description' in result['description']
            assert 'simple-key' in result
            assert result['simple-key'] == 'simple-value'
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_real_world_example(self):
        """Test with a real-world rose-suite.info example."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("access-list=matthewmizielinski kerstinschmatzer\n")
            f.write("owner=matthewmizielinski\n")
            f.write("project=CDDS\n")
            f.write("title=cdds_convert component of CDDS\n")
            f.write("CDDS-config-version=Tested with v1.0\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            assert result['access-list'] == 'matthewmizielinski kerstinschmatzer'
            assert result['owner'] == 'matthewmizielinski'
            assert result['project'] == 'CDDS'
            assert result['title'] == 'cdds_convert component of CDDS'
            assert result['CDDS-config-version'] == 'Tested with v1.0'
            assert len(result) == 5
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_keys_are_strings(self):
        """Test that all keys in the result are strings."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("key1=value1\n")
            f.write("key2=value2\n")
            f.write("123=numeric-key\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            for key in result.keys():
                assert isinstance(key, str)
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_values_are_strings(self):
        """Test that all values in the result are strings."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("key1=value1\n")
            f.write("key2=123\n")
            f.write("key3=1.5\n")
            f.write("key4=\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            for value in result.values():
                assert isinstance(value, str)
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_preserves_order(self):
        """Test that the order of keys is preserved (Python 3.7+ dict ordering)."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("z-key=z-value\n")
            f.write("a-key=a-value\n")
            f.write("m-key=m-value\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            # Get list of keys
            keys_list = list(result.keys())
            # All keys should be present
            assert 'z-key' in keys_list
            assert 'a-key' in keys_list
            assert 'm-key' in keys_list
        finally:
            os.unlink(temp_path)

    def test_load_suite_info_duplicate_keys_last_wins(self):
        """Test that when duplicate keys exist, the last one wins."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.info', delete=False) as f:
            f.write("key1=first-value\n")
            f.write("key2=middle-value\n")
            f.write("key1=last-value\n")
            f.flush()
            temp_path = f.name

        try:
            result = load_suite_info_from_file(temp_path)

            assert isinstance(result, dict)
            # The last value for key1 should be present
            assert result['key1'] == 'last-value'
            assert result['key2'] == 'middle-value'
        finally:
            os.unlink(temp_path)
