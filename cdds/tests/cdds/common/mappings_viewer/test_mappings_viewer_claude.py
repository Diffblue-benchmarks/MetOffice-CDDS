# (C) British Crown Copyright 2022-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.mappings_viewer.mappings_viewer module.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock, mock_open
from argparse import Namespace

from cdds.common.mappings_viewer.mappings_viewer import (
    get_mappings,
    get_processor_lines,
    get_mapping_lines,
    get_stash_meta_dict,
    format_mapping,
    format_comments,
    format_mapping_link,
    build_table,
    generate_html
)
from cdds.common.mappings_viewer.constants import (
    HEADINGS, TOOLTIP_TEMPLATE, HYPERLINK, GITURL
)


class TestGetMappings:
    """Tests for get_mappings function."""

    def test_get_mappings_with_single_mapping_file(self, tmp_path):
        """Test get_mappings reads a single mapping config file correctly."""
        # Create a test mapping config file
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        cfg_file = mappings_dir / "test_mappings.cfg"
        cfg_content = """[DEFAULT]
common_value = test

[var1]
mip_table_id = Amon
expression = m01s03i236
comment = Test comment
notes = Test notes
dimension = time lat lon
units = K
component = atmos
status = ready
"""
        cfg_file.write_text(cfg_content)

        # Call get_mappings
        result = get_mappings(str(mappings_dir))

        # Verify results
        assert len(result) == 2  # HEADINGS + 1 data row
        assert result[0] == HEADINGS
        assert result[1][0] == 'var1'
        assert result[1][1] == 'Amon'
        assert result[1][2] == 'm01s03i236'
        assert result[1][3] == ('Test comment', 'Test notes')
        assert result[1][4] == 'time lat lon'
        assert result[1][5] == 'K'
        assert result[1][6] == 'atmos'
        assert result[1][7] == 'ready'
        assert result[1][8] == ('var1', 'test_mappings.cfg')

    def test_get_mappings_with_multiple_variables(self, tmp_path):
        """Test get_mappings with multiple variables in one file."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        cfg_file = mappings_dir / "multi_mappings.cfg"
        cfg_content = """[var1]
mip_table_id = Amon
expression = m01s03i236

[var2]
mip_table_id = Lmon
expression = m01s03i237
units = kg m-2 s-1
"""
        cfg_file.write_text(cfg_content)

        result = get_mappings(str(mappings_dir))

        assert len(result) == 3  # HEADINGS + 2 data rows
        assert result[1][0] == 'var1'
        assert result[2][0] == 'var2'
        assert result[2][5] == 'kg m-2 s-1'

    def test_get_mappings_with_missing_optional_fields(self, tmp_path):
        """Test get_mappings handles missing optional fields with defaults."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        cfg_file = mappings_dir / "minimal_mappings.cfg"
        cfg_content = """[minimal_var]
mip_table_id = Amon
"""
        cfg_file.write_text(cfg_content)

        result = get_mappings(str(mappings_dir))

        assert len(result) == 2
        assert result[1][2] == '-'  # expression default
        assert result[1][3] == ('-', '-')  # comment and notes defaults
        assert result[1][4] == '-'  # dimension default
        assert result[1][5] == '-'  # units default

    def test_get_mappings_skips_default_section(self, tmp_path):
        """Test get_mappings skips DEFAULT section."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        cfg_file = mappings_dir / "with_default_mappings.cfg"
        cfg_content = """[DEFAULT]
common = value

[var1]
mip_table_id = Amon
"""
        cfg_file.write_text(cfg_content)

        result = get_mappings(str(mappings_dir))

        # Should only have HEADINGS + var1, not DEFAULT
        assert len(result) == 2
        assert result[1][0] == 'var1'

    def test_get_mappings_skips_common_section(self, tmp_path):
        """Test get_mappings skips COMMON section."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        cfg_file = mappings_dir / "with_common_mappings.cfg"
        cfg_content = """[COMMON]
shared = data

[var1]
mip_table_id = Amon
"""
        cfg_file.write_text(cfg_content)

        result = get_mappings(str(mappings_dir))

        # Should only have HEADINGS + var1, not COMMON
        assert len(result) == 2
        assert result[1][0] == 'var1'

    def test_get_mappings_with_multiple_files(self, tmp_path):
        """Test get_mappings reads from multiple config files."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        # Create first config file
        cfg_file1 = mappings_dir / "file1_mappings.cfg"
        cfg_file1.write_text("""[var1]
mip_table_id = Amon
""")

        # Create second config file
        cfg_file2 = mappings_dir / "file2_mappings.cfg"
        cfg_file2.write_text("""[var2]
mip_table_id = Lmon
""")

        result = get_mappings(str(mappings_dir))

        # Should have HEADINGS + var1 + var2
        assert len(result) == 3
        variable_names = [row[0] for row in result[1:]]
        assert 'var1' in variable_names
        assert 'var2' in variable_names

    def test_get_mappings_with_empty_directory(self, tmp_path):
        """Test get_mappings with directory containing no mapping files."""
        mappings_dir = tmp_path / "empty_mappings"
        mappings_dir.mkdir()

        result = get_mappings(str(mappings_dir))

        # Should only return HEADINGS
        assert len(result) == 1
        assert result[0] == HEADINGS

    def test_get_mappings_with_extended_interpolation(self, tmp_path):
        """Test get_mappings handles ConfigParser with ExtendedInterpolation."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        cfg_file = mappings_dir / "interpolation_mappings.cfg"
        cfg_content = """[DEFAULT]
base_units = K

[var1]
mip_table_id = Amon
units = ${base_units}
"""
        cfg_file.write_text(cfg_content)

        result = get_mappings(str(mappings_dir))

        # Extended interpolation should resolve ${base_units} to K
        assert len(result) == 2
        assert result[1][5] == 'K'


class TestGetProcessorLines:
    """Tests for get_processor_lines function."""

    def test_get_processor_lines_single_function(self, tmp_path):
        """Test get_processor_lines extracts single function correctly."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        processors_file = mappings_dir / "processors.py"
        processors_content = """# Some header
import numpy as np

def my_processor(data):
    return data * 2
"""
        processors_file.write_text(processors_content)

        result = get_processor_lines(str(mappings_dir))

        assert 'my_processor' in result
        assert result['my_processor'] == 4  # Line number where 'def my_processor' appears

    def test_get_processor_lines_multiple_functions(self, tmp_path):
        """Test get_processor_lines extracts multiple functions."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        processors_file = mappings_dir / "processors.py"
        processors_content = """import numpy as np

def processor_one(data):
    return data

def processor_two(data):
    return data * 2

def processor_three(data):
    return data + 1
"""
        processors_file.write_text(processors_content)

        result = get_processor_lines(str(mappings_dir))

        assert 'processor_one' in result
        assert 'processor_two' in result
        assert 'processor_three' in result
        assert result['processor_one'] == 3
        assert result['processor_two'] == 6
        assert result['processor_three'] == 9

    def test_get_processor_lines_only_extracts_non_indented_functions(self, tmp_path):
        """Test get_processor_lines only extracts functions starting at column 0."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        processors_file = mappings_dir / "processors.py"
        processors_content = """class MyClass:
    def method_one(self):
        pass

def standalone_func(data):
    return data
"""
        processors_file.write_text(processors_content)

        result = get_processor_lines(str(mappings_dir))

        # re.match only matches from start of line, so indented methods are excluded
        assert 'method_one' not in result
        assert 'standalone_func' in result
        assert result['standalone_func'] == 5

    def test_get_processor_lines_with_decorators(self, tmp_path):
        """Test get_processor_lines handles decorated functions."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        processors_file = mappings_dir / "processors.py"
        processors_content = """@decorator
def decorated_func(data):
    return data

def normal_func(data):
    return data
"""
        processors_file.write_text(processors_content)

        result = get_processor_lines(str(mappings_dir))

        assert 'decorated_func' in result
        assert 'normal_func' in result
        assert result['decorated_func'] == 2  # Line where def appears

    def test_get_processor_lines_with_empty_file(self, tmp_path):
        """Test get_processor_lines with empty processors.py."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        processors_file = mappings_dir / "processors.py"
        processors_file.write_text("")

        result = get_processor_lines(str(mappings_dir))

        assert result == {}

    def test_get_processor_lines_with_comments(self, tmp_path):
        """Test get_processor_lines ignores commented function definitions."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        processors_file = mappings_dir / "processors.py"
        processors_content = """# def commented_func(data):
#     return data

def real_func(data):
    return data
"""
        processors_file.write_text(processors_content)

        result = get_processor_lines(str(mappings_dir))

        assert 'commented_func' not in result
        assert 'real_func' in result


class TestGetMappingLines:
    """Tests for get_mapping_lines function."""

    def test_get_mapping_lines_single_file_single_mapping(self, tmp_path):
        """Test get_mapping_lines with single file and single mapping."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        cfg_file = mappings_dir / "test_mappings.cfg"
        cfg_content = """[DEFAULT]
common = value

[var1]
mip_table_id = Amon
"""
        cfg_file.write_text(cfg_content)

        result = get_mapping_lines(str(mappings_dir))

        assert 'test_mappings.cfg' in result
        assert 'var1' in result['test_mappings.cfg']
        assert result['test_mappings.cfg']['var1'] == 4  # Line number of [var1]

    def test_get_mapping_lines_multiple_mappings(self, tmp_path):
        """Test get_mapping_lines with multiple mappings in one file."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        cfg_file = mappings_dir / "multi_mappings.cfg"
        cfg_content = """[var1]
expression = test1

[var2]
expression = test2

[var3]
expression = test3
"""
        cfg_file.write_text(cfg_content)

        result = get_mapping_lines(str(mappings_dir))

        assert 'var1' in result['multi_mappings.cfg']
        assert 'var2' in result['multi_mappings.cfg']
        assert 'var3' in result['multi_mappings.cfg']
        assert result['multi_mappings.cfg']['var1'] == 1
        assert result['multi_mappings.cfg']['var2'] == 4
        assert result['multi_mappings.cfg']['var3'] == 7

    def test_get_mapping_lines_multiple_files(self, tmp_path):
        """Test get_mapping_lines with multiple config files."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        cfg_file1 = mappings_dir / "file1_mappings.cfg"
        cfg_file1.write_text("""[var1]
expression = test1
""")

        cfg_file2 = mappings_dir / "file2_mappings.cfg"
        cfg_file2.write_text("""[var2]
expression = test2
""")

        result = get_mapping_lines(str(mappings_dir))

        assert 'file1_mappings.cfg' in result
        assert 'file2_mappings.cfg' in result
        assert 'var1' in result['file1_mappings.cfg']
        assert 'var2' in result['file2_mappings.cfg']

    def test_get_mapping_lines_ignores_non_section_brackets(self, tmp_path):
        """Test get_mapping_lines only matches section headers."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        cfg_file = mappings_dir / "test_mappings.cfg"
        cfg_content = """[var1]
expression = test[0]

[var2]
notes = some [bracketed] text
"""
        cfg_file.write_text(cfg_content)

        result = get_mapping_lines(str(mappings_dir))

        # Should only match [var1] and [var2], not [0] or [bracketed]
        assert len(result['test_mappings.cfg']) == 2
        assert 'var1' in result['test_mappings.cfg']
        assert 'var2' in result['test_mappings.cfg']

    def test_get_mapping_lines_with_empty_directory(self, tmp_path):
        """Test get_mapping_lines with empty directory."""
        mappings_dir = tmp_path / "empty"
        mappings_dir.mkdir()

        result = get_mapping_lines(str(mappings_dir))

        assert result == {}

    def test_get_mapping_lines_skips_default_section(self, tmp_path):
        """Test get_mapping_lines includes DEFAULT section in results."""
        mappings_dir = tmp_path / "mappings"
        mappings_dir.mkdir()

        cfg_file = mappings_dir / "with_default_mappings.cfg"
        cfg_content = """[DEFAULT]
common = value

[var1]
expression = test
"""
        cfg_file.write_text(cfg_content)

        result = get_mapping_lines(str(mappings_dir))

        # Function doesn't filter DEFAULT, just extracts line numbers
        assert 'DEFAULT' in result['with_default_mappings.cfg']
        assert 'var1' in result['with_default_mappings.cfg']


class TestGetStashMetaDict:
    """Tests for get_stash_meta_dict function."""

    @patch('cdds.common.mappings_viewer.mappings_viewer.load_suite_info_from_file')
    def test_get_stash_meta_dict_basic_stash_code(self, mock_load):
        """Test get_stash_meta_dict formats basic stash codes correctly."""
        # Mock the load_suite_info_from_file to return test data
        mock_load.return_value = {
            'item(236)': {
                'description': Mock(value='Temperature'),
                'help': Mock(value='Air temperature at 1.5m')
            }
        }

        result = get_stash_meta_dict('/fake/path/stash.conf')

        assert 'm01s00i236' in result
        assert result['m01s00i236']['description'] == 'Temperature'
        assert result['m01s00i236']['help'] == 'Air temperature at 1.5m'

    @patch('cdds.common.mappings_viewer.mappings_viewer.load_suite_info_from_file')
    def test_get_stash_meta_dict_with_section(self, mock_load):
        """Test get_stash_meta_dict formats stash codes with section."""
        mock_load.return_value = {
            'item(3236)': {
                'description': Mock(value='Surface pressure'),
                'help': Mock(value='Pressure at surface')
            }
        }

        result = get_stash_meta_dict('/fake/path/stash.conf')

        # 3236: item=236, section=3
        assert 'm01s03i236' in result
        assert result['m01s03i236']['description'] == 'Surface pressure'

    @patch('cdds.common.mappings_viewer.mappings_viewer.load_suite_info_from_file')
    def test_get_stash_meta_dict_missing_description(self, mock_load):
        """Test get_stash_meta_dict handles missing description field."""
        mock_load.return_value = {
            'item(100)': {
                'help': Mock(value='Some help text')
            }
        }

        result = get_stash_meta_dict('/fake/path/stash.conf')

        assert result['m01s00i100']['description'] == 'No description available'
        assert result['m01s00i100']['help'] == 'Some help text'

    @patch('cdds.common.mappings_viewer.mappings_viewer.load_suite_info_from_file')
    def test_get_stash_meta_dict_missing_help(self, mock_load):
        """Test get_stash_meta_dict handles missing help field."""
        mock_load.return_value = {
            'item(200)': {
                'description': Mock(value='Some description')
            }
        }

        result = get_stash_meta_dict('/fake/path/stash.conf')

        assert result['m01s00i200']['description'] == 'Some description'
        assert result['m01s00i200']['help'] == 'No help entry available.'

    @patch('cdds.common.mappings_viewer.mappings_viewer.load_suite_info_from_file')
    def test_get_stash_meta_dict_missing_both_fields(self, mock_load):
        """Test get_stash_meta_dict handles missing description and help."""
        mock_load.return_value = {
            'item(300)': {}
        }

        result = get_stash_meta_dict('/fake/path/stash.conf')

        assert result['m01s00i300']['description'] == 'No description available'
        assert result['m01s00i300']['help'] == 'No help entry available.'

    @patch('cdds.common.mappings_viewer.mappings_viewer.load_suite_info_from_file')
    def test_get_stash_meta_dict_no_matching_pattern(self, mock_load):
        """Test get_stash_meta_dict skips entries without item() pattern."""
        mock_load.return_value = {
            'not_an_item': {
                'description': Mock(value='Should be skipped'),
                'help': Mock(value='Should be skipped')
            },
            'item(123)': {
                'description': Mock(value='Valid entry'),
                'help': Mock(value='Valid help')
            }
        }

        result = get_stash_meta_dict('/fake/path/stash.conf')

        assert len(result) == 1
        assert 'm01s00i123' in result
        assert 'not_an_item' not in str(result)

    @patch('cdds.common.mappings_viewer.mappings_viewer.load_suite_info_from_file')
    def test_get_stash_meta_dict_multiple_entries(self, mock_load):
        """Test get_stash_meta_dict handles multiple stash codes."""
        mock_load.return_value = {
            'item(1)': {
                'description': Mock(value='Desc1'),
                'help': Mock(value='Help1')
            },
            'item(2)': {
                'description': Mock(value='Desc2'),
                'help': Mock(value='Help2')
            },
            'item(3)': {
                'description': Mock(value='Desc3'),
                'help': Mock(value='Help3')
            }
        }

        result = get_stash_meta_dict('/fake/path/stash.conf')

        assert len(result) == 3
        # For codes <= 3 chars, section is 00 and item gets the code as-is (no padding)
        assert 'm01s00i1' in result
        assert 'm01s00i2' in result
        assert 'm01s00i3' in result

    @patch('cdds.common.mappings_viewer.mappings_viewer.load_suite_info_from_file')
    def test_get_stash_meta_dict_large_section_number(self, mock_load):
        """Test get_stash_meta_dict with large section numbers."""
        mock_load.return_value = {
            'item(99999)': {
                'description': Mock(value='Large section'),
                'help': Mock(value='Help text')
            }
        }

        result = get_stash_meta_dict('/fake/path/stash.conf')

        # 99999: item=999, section=99
        assert 'm01s99i999' in result


class TestFormatMapping:
    """Tests for format_mapping function."""

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    def test_format_mapping_with_stash_code(self, mock_plugin_store):
        """Test format_mapping replaces STASH codes with tooltips."""
        # Mock the plugin
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        stash_dict = {
            'm01s03i236': {
                'description': 'Temperature',
                'help': 'Air temperature'
            }
        }
        processors = {}
        expression = "m01s03i236"

        result = format_mapping(expression, stash_dict, processors)

        expected = TOOLTIP_TEMPLATE.format('m01s03i236', 'Temperature\nAir temperature')
        assert result == expected

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    def test_format_mapping_with_multiple_stash_codes(self, mock_plugin_store):
        """Test format_mapping handles multiple STASH codes."""
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        stash_dict = {
            'm01s03i236': {
                'description': 'Temp',
                'help': 'Temperature'
            },
            'm01s03i237': {
                'description': 'Pressure',
                'help': 'Air pressure'
            }
        }
        processors = {}
        expression = "m01s03i236 + m01s03i237"

        result = format_mapping(expression, stash_dict, processors)

        assert TOOLTIP_TEMPLATE.format('m01s03i236', 'Temp\nTemperature') in result
        assert TOOLTIP_TEMPLATE.format('m01s03i237', 'Pressure\nAir pressure') in result

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    def test_format_mapping_with_constant(self, mock_plugin_store):
        """Test format_mapping replaces constants with tooltips."""
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {'CONST_A': 'Value A'}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        stash_dict = {}
        processors = {}
        expression = "CONST_A * 2"

        result = format_mapping(expression, stash_dict, processors)

        expected_constant = TOOLTIP_TEMPLATE.format('CONST_A', 'Value A')
        assert expected_constant in result

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    def test_format_mapping_with_processor(self, mock_plugin_store):
        """Test format_mapping replaces processor names with hyperlinks."""
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        stash_dict = {}
        processors = {'my_processor': 42}
        expression = "my_processor(data)"

        result = format_mapping(expression, stash_dict, processors)

        expected_link = HYPERLINK.format(GITURL.format(42), 'my_processor')
        assert expected_link in result

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    def test_format_mapping_with_all_elements(self, mock_plugin_store):
        """Test format_mapping with STASH codes, constants, and processors."""
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {'CONST_X': '3.14'}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        stash_dict = {
            'm01s01i001': {
                'description': 'Variable',
                'help': 'Test variable'
            }
        }
        processors = {'process_func': 100}
        expression = "process_func(m01s01i001 * CONST_X)"

        result = format_mapping(expression, stash_dict, processors)

        # Should contain all three formatted elements
        assert TOOLTIP_TEMPLATE.format('m01s01i001', 'Variable\nTest variable') in result
        assert TOOLTIP_TEMPLATE.format('CONST_X', '3.14') in result
        assert HYPERLINK.format(GITURL.format(100), 'process_func') in result

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    def test_format_mapping_no_matches(self, mock_plugin_store):
        """Test format_mapping returns unchanged expression when no matches."""
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        stash_dict = {}
        processors = {}
        expression = "simple_expression"

        result = format_mapping(expression, stash_dict, processors)

        assert result == "simple_expression"

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    def test_format_mapping_unknown_stash_code(self, mock_plugin_store):
        """Test format_mapping leaves unknown STASH codes unchanged."""
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        stash_dict = {}
        processors = {}
        expression = "m01s99i999"

        result = format_mapping(expression, stash_dict, processors)

        # Unknown STASH code should remain unchanged
        assert result == "m01s99i999"


class TestFormatComments:
    """Tests for format_comments function."""

    def test_format_comments_with_both_fields(self):
        """Test format_comments with both comment and note."""
        comments = ('This is a comment', 'This is a note')

        result = format_comments(comments)

        assert TOOLTIP_TEMPLATE.format('comment', 'This is a comment') in result
        assert TOOLTIP_TEMPLATE.format('note', 'This is a note') in result

    def test_format_comments_with_only_comment(self):
        """Test format_comments with only comment field."""
        comments = ('This is a comment', '-')

        result = format_comments(comments)

        assert TOOLTIP_TEMPLATE.format('comment', 'This is a comment') in result
        assert 'note' not in result

    def test_format_comments_with_only_note(self):
        """Test format_comments with only note field."""
        comments = ('-', 'This is a note')

        result = format_comments(comments)

        assert TOOLTIP_TEMPLATE.format('note', 'This is a note') in result
        assert 'comment' not in result

    def test_format_comments_with_neither_field(self):
        """Test format_comments with no comment or note."""
        comments = ('-', '-')

        result = format_comments(comments)

        assert result == ''

    def test_format_comments_empty_strings(self):
        """Test format_comments treats empty strings as missing."""
        comments = ('', '')

        result = format_comments(comments)

        # Empty strings are not '-', so they should be included
        assert TOOLTIP_TEMPLATE.format('comment', '') in result
        assert TOOLTIP_TEMPLATE.format('note', '') in result

    def test_format_comments_with_newline_separation(self):
        """Test format_comments adds newline between comment and note."""
        comments = ('Comment text', 'Note text')

        result = format_comments(comments)

        # Check that there's a newline between the two tooltips
        assert '\n' in result


class TestFormatMappingLink:
    """Tests for format_mapping_link function."""

    def test_format_mapping_link_valid_entry(self):
        """Test format_mapping_link creates hyperlink for valid mapping."""
        entry = ('var1', 'test_mappings.cfg')
        line_mappings = {
            'test_mappings.cfg': {
                'var1': 42
            }
        }

        result = format_mapping_link(entry, line_mappings)

        # Should create a hyperlink
        assert '<a href=' in result
        assert 'test_mappings.cfg' in result
        assert '#L42' in result

    def test_format_mapping_link_missing_variable(self):
        """Test format_mapping_link returns plain filename for missing variable."""
        entry = ('var_missing', 'test_mappings.cfg')
        line_mappings = {
            'test_mappings.cfg': {
                'var1': 42
            }
        }

        result = format_mapping_link(entry, line_mappings)

        # Should return just the filename without hyperlink
        assert result == 'test_mappings.cfg'
        assert '<a href=' not in result

    def test_format_mapping_link_missing_file(self):
        """Test format_mapping_link handles missing cfg file in line_mappings."""
        entry = ('var1', 'missing.cfg')
        line_mappings = {
            'test_mappings.cfg': {
                'var1': 42
            }
        }

        # This should raise KeyError if the cfg file is not in line_mappings
        with pytest.raises(KeyError):
            format_mapping_link(entry, line_mappings)

    def test_format_mapping_link_multiple_variables(self):
        """Test format_mapping_link with multiple variables in same file."""
        entry = ('var2', 'multi_mappings.cfg')
        line_mappings = {
            'multi_mappings.cfg': {
                'var1': 10,
                'var2': 20,
                'var3': 30
            }
        }

        result = format_mapping_link(entry, line_mappings)

        assert '<a href=' in result
        assert '#L20' in result
        assert 'multi_mappings.cfg' in result


class TestBuildTable:
    """Tests for build_table function."""

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_stash_meta_dict')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_processor_lines')
    def test_build_table_basic(self, mock_get_processors, mock_get_stash, mock_plugin_store):
        """Test build_table creates basic HTML table."""
        # Mock the plugin
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_stash.return_value = {}
        mock_get_processors.return_value = {}

        table_data = [
            HEADINGS,
            ['var1', 'Amon', 'expr1', ('-', '-'), 'dim1', 'K', 'atmos', 'ready', ('var1', 'file.cfg')]
        ]

        result = build_table(table_data, '/mappings', '/stash.conf')

        # Check it returns HTML table
        assert '<table' in result
        assert '</table>' in result
        assert 'var1' in result
        assert 'Amon' in result

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_stash_meta_dict')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_processor_lines')
    @patch('cdds.common.mappings_viewer.mappings_viewer.format_mapping')
    def test_build_table_formats_expression(self, mock_format, mock_get_processors, mock_get_stash, mock_plugin_store):
        """Test build_table calls format_mapping for expression column."""
        # Mock the plugin (even though format_mapping is mocked, build_table might call it)
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_stash.return_value = {'m01s01i001': {'description': 'Test', 'help': 'Help'}}
        mock_get_processors.return_value = {'proc': 10}
        mock_format.return_value = '<formatted>'

        table_data = [
            HEADINGS,
            ['var1', 'Amon', 'm01s01i001', ('-', '-'), 'dim1', 'K', 'atmos', 'ready', ('var1', 'file.cfg')]
        ]

        result = build_table(table_data, '/mappings', '/stash.conf')

        # Verify format_mapping was called
        mock_format.assert_called_once()
        assert '<formatted>' in result

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_stash_meta_dict')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_processor_lines')
    @patch('cdds.common.mappings_viewer.mappings_viewer.format_comments')
    def test_build_table_formats_comments(self, mock_format_comments, mock_get_processors, mock_get_stash, mock_plugin_store):
        """Test build_table calls format_comments for comments column."""
        # Mock the plugin
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_stash.return_value = {}
        mock_get_processors.return_value = {}
        mock_format_comments.return_value = '<comment_html>'

        table_data = [
            HEADINGS,
            ['var1', 'Amon', 'expr', ('comment', 'note'), 'dim1', 'K', 'atmos', 'ready', ('var1', 'file.cfg')]
        ]

        result = build_table(table_data, '/mappings', '/stash.conf')

        # Verify format_comments was called
        mock_format_comments.assert_called_once_with(('comment', 'note'))
        assert '<comment_html>' in result

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_stash_meta_dict')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_processor_lines')
    def test_build_table_handles_file_column(self, mock_get_processors, mock_get_stash, mock_plugin_store):
        """Test build_table extracts filename from tuple in file column."""
        # Mock the plugin
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_stash.return_value = {}
        mock_get_processors.return_value = {}

        table_data = [
            HEADINGS,
            ['var1', 'Amon', 'expr', ('-', '-'), 'dim1', 'K', 'atmos', 'ready', ('var1', 'myfile.cfg')]
        ]

        result = build_table(table_data, '/mappings', '/stash.conf')

        # Should show only the filename, not the tuple
        assert 'myfile.cfg' in result
        assert "('var1', 'myfile.cfg')" not in result

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_stash_meta_dict')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_processor_lines')
    def test_build_table_alternating_row_colors(self, mock_get_processors, mock_get_stash, mock_plugin_store):
        """Test build_table uses alternating background colors."""
        # Mock the plugin
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_stash.return_value = {}
        mock_get_processors.return_value = {}

        table_data = [
            HEADINGS,
            ['var1', 'Amon', 'expr1', ('-', '-'), 'dim1', 'K', 'atmos', 'ready', ('var1', 'file1.cfg')],
            ['var2', 'Lmon', 'expr2', ('-', '-'), 'dim2', 'm', 'ocean', 'ready', ('var2', 'file2.cfg')]
        ]

        result = build_table(table_data, '/mappings', '/stash.conf')

        # Check for alternating colors
        assert '#E0EEFF' in result
        assert '#FFFFFF' in result

    @patch('cdds.common.mappings_viewer.mappings_viewer.MappingPluginStore')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_stash_meta_dict')
    @patch('cdds.common.mappings_viewer.mappings_viewer.get_processor_lines')
    def test_build_table_header_row(self, mock_get_processors, mock_get_stash, mock_plugin_store):
        """Test build_table creates proper header row with th elements."""
        # Mock the plugin
        mock_plugin = Mock()
        mock_plugin.constants.return_value = {}
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_get_stash.return_value = {}
        mock_get_processors.return_value = {}

        table_data = [
            HEADINGS,
            ['var1', 'Amon', 'expr', ('-', '-'), 'dim1', 'K', 'atmos', 'ready', ('var1', 'file.cfg')]
        ]

        result = build_table(table_data, '/mappings', '/stash.conf')

        # Check for table header elements
        assert '<thead>' in result
        assert '<th>' in result
        for heading in HEADINGS:
            assert heading in result


class TestGenerateHtml:
    """Tests for generate_html function."""

    def test_generate_html_creates_file(self, tmp_path):
        """Test generate_html creates HTML file with correct content."""
        args = Namespace(output_directory=str(tmp_path))
        table = '<table>test</table>'
        model = 'test_model'
        mappings_dir = '/test/mappings'

        generate_html(table, model, mappings_dir, args)

        # Check file was created
        output_file = tmp_path / 'mappings_view_test_model.html'
        assert output_file.exists()

        # Check content
        content = output_file.read_text()
        assert '<table>test</table>' in content
        assert 'test_model' in content
        assert '/test/mappings' in content

    def test_generate_html_uses_default_output_directory(self, tmp_path, monkeypatch):
        """Test generate_html uses CDDS_DIR when output_directory is None."""
        # Set CDDS_DIR environment variable
        cdds_dir = tmp_path / "cdds"
        cdds_dir.mkdir()
        docs_dir = cdds_dir / "docs" / "mappings_viewer"
        docs_dir.mkdir(parents=True)

        monkeypatch.setenv('CDDS_DIR', str(cdds_dir))

        args = Namespace(output_directory=None)
        table = '<table>default</table>'
        model = 'default_model'
        mappings_dir = '/mappings'

        generate_html(table, model, mappings_dir, args)

        # Check file was created in default location
        output_file = docs_dir / 'mappings_view_default_model.html'
        assert output_file.exists()

    def test_generate_html_includes_header_and_footer(self, tmp_path):
        """Test generate_html includes HEADER and FOOTER constants."""
        args = Namespace(output_directory=str(tmp_path))
        table = '<table>content</table>'
        model = 'model1'
        mappings_dir = '/mappings'

        generate_html(table, model, mappings_dir, args)

        output_file = tmp_path / 'mappings_view_model1.html'
        content = output_file.read_text()

        # Check for HTML structure
        assert '<html>' in content
        assert '</html>' in content
        assert '<head>' in content
        assert '<body>' in content

    def test_generate_html_includes_cdds_version(self, tmp_path):
        """Test generate_html includes CDDS version in output."""
        args = Namespace(output_directory=str(tmp_path))
        table = '<table>version</table>'
        model = 'version_model'
        mappings_dir = '/mappings'

        generate_html(table, model, mappings_dir, args)

        output_file = tmp_path / 'mappings_view_version_model.html'
        content = output_file.read_text()

        # Check for version reference (from cdds._NUMERICAL_VERSION)
        assert 'CDDS v' in content

    def test_generate_html_includes_search_instructions(self, tmp_path):
        """Test generate_html includes search box instructions."""
        args = Namespace(output_directory=str(tmp_path))
        table = '<table>search</table>'
        model = 'search_model'
        mappings_dir = '/mappings'

        generate_html(table, model, mappings_dir, args)

        output_file = tmp_path / 'mappings_view_search_model.html'
        content = output_file.read_text()

        assert 'Use the search box' in content or 'search' in content.lower()

    def test_generate_html_filename_format(self, tmp_path):
        """Test generate_html creates file with correct naming format."""
        args = Namespace(output_directory=str(tmp_path))
        table = '<table>name</table>'
        model = 'my_custom_model'
        mappings_dir = '/mappings'

        generate_html(table, model, mappings_dir, args)

        # Check specific filename format
        expected_file = tmp_path / 'mappings_view_my_custom_model.html'
        assert expected_file.exists()

    def test_generate_html_overwrites_existing_file(self, tmp_path):
        """Test generate_html overwrites existing HTML file."""
        args = Namespace(output_directory=str(tmp_path))
        model = 'overwrite_model'
        mappings_dir = '/mappings'

        output_file = tmp_path / 'mappings_view_overwrite_model.html'
        output_file.write_text('<html>old content</html>')

        table = '<table>new content</table>'
        generate_html(table, model, mappings_dir, args)

        # Check file was overwritten
        content = output_file.read_text()
        assert 'new content' in content
        assert 'old content' not in content
