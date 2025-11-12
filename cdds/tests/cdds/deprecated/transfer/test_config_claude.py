# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.config module.
"""
import pytest
import tempfile
import os

from cdds.deprecated.transfer.config import Config, ConfigError


class TestConfigInit:
    """Tests for Config.__init__ method"""

    def test_init_with_valid_config_file(self, tmp_path):
        """Test initialization with a valid config file"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
key2 = value2
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        assert config._config_file == str(config_file)
        assert config._cp is not None

    def test_init_with_multiple_config_files(self, tmp_path):
        """Test initialization with multiple config files"""
        config_file1 = tmp_path / "test1.cfg"
        config_file2 = tmp_path / "test2.cfg"

        config_file1.write_text("[section1]\nkey1 = value1\n")
        config_file2.write_text("[section2]\nkey2 = value2\n")

        config_files = [str(config_file1), str(config_file2)]
        config = Config(config_files)

        assert config._config_file == config_files

    def test_init_with_none_config_file(self):
        """Test initialization with None returns empty Config object"""
        config = Config(None)

        assert config._config_file is None
        assert config._cp is not None

    def test_init_with_nonexistent_file(self, tmp_path):
        """Test initialization with nonexistent file raises ConfigError"""
        nonexistent_file = str(tmp_path / "nonexistent.cfg")

        with pytest.raises(ConfigError, match="Error reading config"):
            Config(nonexistent_file)

    def test_init_preserves_case_sensitivity(self, tmp_path):
        """Test that option names are case-sensitive"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
CamelCase = value1
lowercase = value2
UPPERCASE = value3
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        # Verify that optionxform is set to str to preserve case
        assert config._cp.optionxform == str

    def test_init_with_empty_file(self, tmp_path):
        """Test initialization with an empty config file"""
        config_file = tmp_path / "empty.cfg"
        config_file.write_text("")

        # Empty file should still be readable, just with no sections
        config = Config(str(config_file))
        assert config._config_file == str(config_file)

    def test_init_disables_interpolation(self, tmp_path):
        """Test that interpolation is disabled in config parser"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = %(key2)s
key2 = value2
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        # With interpolation disabled, %(key2)s should be literal
        assert config._cp.get('section1', 'key1') == '%(key2)s'


class TestConfigSection:
    """Tests for Config.section method"""

    def test_section_returns_dict_with_items(self, tmp_path):
        """Test section returns a dictionary with all items"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
key2 = value2
key3 = value3
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))
        result = config.section('section1')

        assert isinstance(result, dict)
        assert result == {'key1': 'value1', 'key2': 'value2', 'key3': 'value3'}

    def test_section_with_empty_section(self, tmp_path):
        """Test section returns empty dict for empty section"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))
        result = config.section('section1')

        assert result == {}

    def test_section_with_nonexistent_section(self, tmp_path):
        """Test section raises ConfigError for nonexistent section"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        with pytest.raises(ConfigError, match="missing section nonexistent"):
            config.section('nonexistent')

    def test_section_preserves_case(self, tmp_path):
        """Test section preserves case of keys"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
CamelCase = value1
lowercase = value2
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))
        result = config.section('section1')

        assert 'CamelCase' in result
        assert 'lowercase' in result

    def test_section_with_special_characters(self, tmp_path):
        """Test section handles values with special characters"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
path = /path/to/file
url = http://example.com
equation = x = y + z
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))
        result = config.section('section1')

        assert result['path'] == '/path/to/file'
        assert result['url'] == 'http://example.com'
        assert result['equation'] == 'x = y + z'


class TestConfigAttr:
    """Tests for Config.attr method"""

    def test_attr_returns_value_when_exists(self, tmp_path):
        """Test attr returns value when section and attribute exist"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))
        result = config.attr('section1', 'key1')

        assert result == 'value1'

    def test_attr_raises_error_for_missing_section(self, tmp_path):
        """Test attr raises ConfigError when section doesn't exist"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        with pytest.raises(ConfigError, match="missing section nonexistent"):
            config.attr('nonexistent', 'key1')

    def test_attr_raises_error_for_missing_attribute(self, tmp_path):
        """Test attr raises ConfigError when attribute doesn't exist"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        with pytest.raises(ConfigError, match="missing attribute nonexistent"):
            config.attr('section1', 'nonexistent')

    def test_attr_error_message_includes_details(self, tmp_path):
        """Test attr error message includes section, attribute, and file"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        with pytest.raises(ConfigError) as exc_info:
            config.attr('section1', 'missing_key')

        error_msg = str(exc_info.value)
        assert 'missing_key' in error_msg
        assert 'section1' in error_msg
        assert str(config_file) in error_msg

    def test_attr_with_empty_value(self, tmp_path):
        """Test attr returns empty string for empty value"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 =
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))
        result = config.attr('section1', 'key1')

        assert result == ''

    def test_attr_case_sensitive(self, tmp_path):
        """Test attr is case-sensitive for attribute names"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
CamelCase = value1
camelcase = value2
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        assert config.attr('section1', 'CamelCase') == 'value1'
        assert config.attr('section1', 'camelcase') == 'value2'


class TestConfigOptionalAttr:
    """Tests for Config.optional_attr method"""

    def test_optional_attr_returns_value_when_exists(self, tmp_path):
        """Test optional_attr returns value when it exists"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))
        result = config.optional_attr('section1', 'key1')

        assert result == 'value1'

    def test_optional_attr_returns_none_for_missing_section(self, tmp_path):
        """Test optional_attr returns None when section doesn't exist"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))
        result = config.optional_attr('nonexistent', 'key1')

        assert result is None

    def test_optional_attr_returns_none_for_missing_attribute(self, tmp_path):
        """Test optional_attr returns None when attribute doesn't exist"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))
        result = config.optional_attr('section1', 'nonexistent')

        assert result is None

    def test_optional_attr_with_empty_value(self, tmp_path):
        """Test optional_attr returns empty string for empty value"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 =
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))
        result = config.optional_attr('section1', 'key1')

        assert result == ''

    def test_optional_attr_case_sensitive(self, tmp_path):
        """Test optional_attr is case-sensitive for attribute names"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
CamelCase = value1
camelcase = value2
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        assert config.optional_attr('section1', 'CamelCase') == 'value1'
        assert config.optional_attr('section1', 'camelcase') == 'value2'
        assert config.optional_attr('section1', 'CAMELCASE') is None


class TestConfigCheckSection:
    """Tests for Config._check_section method"""

    def test_check_section_with_existing_section(self, tmp_path):
        """Test _check_section doesn't raise error for existing section"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        # Should not raise any exception
        config._check_section('section1')

    def test_check_section_with_nonexistent_section(self, tmp_path):
        """Test _check_section raises ConfigError for nonexistent section"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        with pytest.raises(ConfigError, match="missing section nonexistent"):
            config._check_section('nonexistent')

    def test_check_section_error_includes_file_path(self, tmp_path):
        """Test _check_section error includes config file path"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
key1 = value1
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        with pytest.raises(ConfigError) as exc_info:
            config._check_section('nonexistent')

        error_msg = str(exc_info.value)
        assert str(config_file) in error_msg


class TestConfigIntegration:
    """Integration tests for Config class"""

    def test_multiple_sections_and_attributes(self, tmp_path):
        """Test Config with multiple sections and attributes"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[database]
host = localhost
port = 5432
username = admin
password = secret

[api]
endpoint = http://example.com/api
timeout = 30
retries = 3

[logging]
level = INFO
file = /var/log/app.log
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        # Test sections
        db_section = config.section('database')
        assert db_section['host'] == 'localhost'
        assert db_section['port'] == '5432'

        api_section = config.section('api')
        assert len(api_section) == 3

        # Test attributes
        assert config.attr('database', 'host') == 'localhost'
        assert config.attr('api', 'timeout') == '30'
        assert config.attr('logging', 'level') == 'INFO'

        # Test optional attributes
        assert config.optional_attr('database', 'host') == 'localhost'
        assert config.optional_attr('database', 'missing') is None
        assert config.optional_attr('missing_section', 'key') is None

    def test_multiple_config_files_merge(self, tmp_path):
        """Test Config with multiple files merges configurations"""
        config_file1 = tmp_path / "base.cfg"
        config_file2 = tmp_path / "override.cfg"

        config_file1.write_text("""
[section1]
key1 = value1
key2 = value2
""")

        config_file2.write_text("""
[section1]
key2 = overridden
key3 = value3

[section2]
key4 = value4
""")

        config = Config([str(config_file1), str(config_file2)])

        # key1 should be from file1
        assert config.attr('section1', 'key1') == 'value1'
        # key2 should be overridden by file2
        assert config.attr('section1', 'key2') == 'overridden'
        # key3 should be from file2
        assert config.attr('section1', 'key3') == 'value3'
        # section2 should exist from file2
        assert config.attr('section2', 'key4') == 'value4'

    def test_config_with_multiline_values(self, tmp_path):
        """Test Config handles multiline values"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[section1]
description = This is a long
    multiline
    description
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))
        result = config.attr('section1', 'description')

        # ConfigParser should handle multiline values
        assert 'multiline' in result

    def test_empty_config_object(self):
        """Test operations on empty Config object (initialized with None)"""
        config = Config(None)

        # Trying to access any section should raise ConfigError
        with pytest.raises(ConfigError):
            config.section('any_section')

        with pytest.raises(ConfigError):
            config.attr('any_section', 'any_key')

        # optional_attr should return None
        assert config.optional_attr('any_section', 'any_key') is None

    def test_config_with_special_characters_in_values(self, tmp_path):
        """Test Config handles special characters in values"""
        config_file = tmp_path / "test.cfg"
        config_content = """
[paths]
windows = C:\\Users\\Admin\\Documents
unix = /home/user/documents
url = http://example.com?param=value&other=123
regex = ^[a-zA-Z0-9]+$
"""
        config_file.write_text(config_content)

        config = Config(str(config_file))

        assert config.attr('paths', 'windows') == 'C:\\Users\\Admin\\Documents'
        assert config.attr('paths', 'unix') == '/home/user/documents'
        assert config.attr('paths', 'url') == 'http://example.com?param=value&other=123'
        assert config.attr('paths', 'regex') == '^[a-zA-Z0-9]+$'


class TestConfigError:
    """Tests for ConfigError exception"""

    def test_config_error_is_exception(self):
        """Test ConfigError is an Exception subclass"""
        assert issubclass(ConfigError, Exception)

    def test_config_error_can_be_raised(self):
        """Test ConfigError can be raised with a message"""
        with pytest.raises(ConfigError, match="test error"):
            raise ConfigError("test error")

    def test_config_error_can_be_caught(self):
        """Test ConfigError can be caught as Exception"""
        try:
            raise ConfigError("test error")
        except Exception as e:
            assert isinstance(e, ConfigError)
            assert str(e) == "test error"
