# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.inventory_search.command_line module.
"""
import pytest
from unittest.mock import patch, MagicMock, call
import argparse
from cdds.inventory.inventory_search.command_line import (
    check_user_input,
    populate_facets_dict,
    parse_args,
    main_user_search,
    MASS_PRODUCTION_LOCATION
)
from cdds.common.constants import INVENTORY_FACET_LIST


class TestCheckUserInput:
    """Tests for check_user_input function."""

    def test_check_user_input_with_valid_9_facets(self):
        """Test check_user_input with valid 9 facets."""
        input_string = "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn"

        result = check_user_input(input_string)

        assert len(result) == 9
        assert result == ["CMIP6", "CMIP", "MOHC", "HadGEM3-GC31-LL", "historical",
                         "r1i1p1f3", "Amon", "tas", "gn"]

    def test_check_user_input_with_wildcards(self):
        """Test check_user_input with wildcards."""
        input_string = "CMIP6.*.MOHC.*.historical.*.Amon.tas.*"

        result = check_user_input(input_string)

        assert len(result) == 9
        assert result[1] == "*"
        assert result[3] == "*"
        assert result[5] == "*"
        assert result[8] == "*"

    def test_check_user_input_splits_on_dots(self):
        """Test check_user_input correctly splits on dots."""
        input_string = "a.b.c.d.e.f.g.h.i"

        result = check_user_input(input_string)

        assert result == ["a", "b", "c", "d", "e", "f", "g", "h", "i"]

    def test_check_user_input_raises_error_with_too_few_arguments(self):
        """Test check_user_input raises RuntimeError when too few arguments."""
        input_string = "CMIP6.CMIP.MOHC"

        with pytest.raises(RuntimeError) as exc_info:
            check_user_input(input_string)

        assert "Incorrect number of arguments" in str(exc_info.value)
        assert "3 given 9 required" in str(exc_info.value)

    def test_check_user_input_raises_error_with_too_many_arguments(self):
        """Test check_user_input raises RuntimeError when too many arguments."""
        input_string = "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f3.Amon.tas.gn.extra1.extra2"

        with pytest.raises(RuntimeError) as exc_info:
            check_user_input(input_string)

        assert "Incorrect number of arguments" in str(exc_info.value)
        assert "11 given 9 required" in str(exc_info.value)

    def test_check_user_input_raises_error_with_empty_field_at_start(self):
        """Test check_user_input raises RuntimeError with empty field at start."""
        input_string = ".CMIP.MOHC.HadGEM3.historical.r1i1p1f3.Amon.tas.gn"

        with pytest.raises(RuntimeError) as exc_info:
            check_user_input(input_string)

        assert "Empty argument given in position(s)" in str(exc_info.value)
        assert "1" in str(exc_info.value)

    def test_check_user_input_raises_error_with_empty_field_at_end(self):
        """Test check_user_input raises RuntimeError with empty field at end."""
        input_string = "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f3.Amon.tas."

        with pytest.raises(RuntimeError) as exc_info:
            check_user_input(input_string)

        assert "Empty argument given in position(s)" in str(exc_info.value)
        assert "9" in str(exc_info.value)

    def test_check_user_input_raises_error_with_empty_field_in_middle(self):
        """Test check_user_input raises RuntimeError with empty field in middle."""
        input_string = "CMIP6.CMIP.MOHC..historical.r1i1p1f3.Amon.tas.gn"

        with pytest.raises(RuntimeError) as exc_info:
            check_user_input(input_string)

        assert "Empty argument given in position(s)" in str(exc_info.value)
        assert "4" in str(exc_info.value)

    def test_check_user_input_raises_error_with_multiple_empty_fields(self):
        """Test check_user_input raises RuntimeError with multiple empty fields."""
        input_string = ".CMIP..HadGEM3.historical..Amon.tas."

        with pytest.raises(RuntimeError) as exc_info:
            check_user_input(input_string)

        error_msg = str(exc_info.value)
        assert "Empty argument given in position(s)" in error_msg
        # Should list all empty positions: 1, 3, 6, 9
        assert "1" in error_msg
        assert "3" in error_msg
        assert "6" in error_msg
        assert "9" in error_msg

    def test_check_user_input_with_single_character_values(self):
        """Test check_user_input with single character values."""
        input_string = "a.b.c.d.e.f.g.h.i"

        result = check_user_input(input_string)

        assert len(result) == 9
        assert all(len(val) == 1 for val in result)

    def test_check_user_input_with_long_values(self):
        """Test check_user_input with long values."""
        input_string = "very-long-mip-era.mip.institution-name-very-long.model-id-long.experiment-long.variant.table.variable-name-long.grid"

        result = check_user_input(input_string)

        assert len(result) == 9
        assert result[0] == "very-long-mip-era"
        assert result[2] == "institution-name-very-long"

    def test_check_user_input_with_special_characters(self):
        """Test check_user_input handles special characters in facets."""
        input_string = "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.ssp585.r1i1p1f3.Amon.tas_var.gn"

        result = check_user_input(input_string)

        assert result[3] == "HadGEM3-GC31-LL"
        assert result[4] == "ssp585"
        assert result[7] == "tas_var"

    def test_check_user_input_with_numeric_values(self):
        """Test check_user_input handles numeric values."""
        input_string = "6.1.2.3.4.5.6.7.8"

        result = check_user_input(input_string)

        assert result == ["6", "1", "2", "3", "4", "5", "6", "7", "8"]

    def test_check_user_input_returns_list(self):
        """Test check_user_input returns a list."""
        input_string = "a.b.c.d.e.f.g.h.i"

        result = check_user_input(input_string)

        assert isinstance(result, list)

    def test_check_user_input_with_zero_arguments(self):
        """Test check_user_input with empty string (0 arguments after split)."""
        input_string = ""

        with pytest.raises(RuntimeError) as exc_info:
            check_user_input(input_string)

        assert "Incorrect number of arguments" in str(exc_info.value)
        assert "1 given 9 required" in str(exc_info.value)

    def test_check_user_input_preserves_case(self):
        """Test check_user_input preserves case of input."""
        input_string = "CMIP6.cmip.MoHc.HadGEM3.Historical.R1I1P1F3.amon.TAS.GN"

        result = check_user_input(input_string)

        assert result[0] == "CMIP6"
        assert result[1] == "cmip"
        assert result[2] == "MoHc"
        assert result[4] == "Historical"
        assert result[5] == "R1I1P1F3"
        assert result[6] == "amon"
        assert result[7] == "TAS"
        assert result[8] == "GN"


class TestPopulateFacetsDict:
    """Tests for populate_facets_dict function."""

    def test_populate_facets_dict_excludes_wildcards(self):
        """Test populate_facets_dict excludes wildcard values."""
        values = ["CMIP6", "*", "MOHC", "HadGEM3-GC31-LL", "historical",
                  "r1i1p1f3", "Amon", "*", "gn"]

        result = populate_facets_dict(values)

        # INVENTORY_FACET_LIST has 11 items but we only pass 9
        # The function zips the lists so will only create pairs up to the shorter list length
        # Wildcards should be excluded
        assert "mip" not in result  # values[1] is "*"
        assert "variable" not in result  # values[7] is "*"
        assert result["mip_era"] == "CMIP6"
        assert result["institution"] == "MOHC"

    def test_populate_facets_dict_with_no_wildcards(self):
        """Test populate_facets_dict with no wildcards."""
        values = ["CMIP6", "CMIP", "MOHC", "HadGEM3-GC31-LL", "historical",
                  "r1i1p1f3", "Amon", "tas", "gn"]

        result = populate_facets_dict(values)

        # All 9 values should be in the result
        assert len(result) == 9
        assert result["mip_era"] == "CMIP6"
        assert result["mip"] == "CMIP"
        assert result["institution"] == "MOHC"
        assert result["model"] == "HadGEM3-GC31-LL"
        assert result["experiment"] == "historical"
        assert result["variant"] == "r1i1p1f3"
        assert result["mip_table"] == "Amon"
        assert result["variable"] == "tas"
        assert result["grid"] == "gn"

    def test_populate_facets_dict_with_all_wildcards(self):
        """Test populate_facets_dict with all wildcards."""
        values = ["*", "*", "*", "*", "*", "*", "*", "*", "*"]

        result = populate_facets_dict(values)

        assert result == {}
        assert len(result) == 0

    def test_populate_facets_dict_zips_with_inventory_facet_list(self):
        """Test populate_facets_dict correctly zips with INVENTORY_FACET_LIST."""
        # INVENTORY_FACET_LIST: ["mip_era", "mip", "institution", "model", "experiment",
        #                        "variant", "mip_table", "variable", "grid", "status", "timestamp"]
        values = ["val0", "val1", "val2", "val3", "val4", "val5", "val6", "val7", "val8"]

        result = populate_facets_dict(values)

        assert result["mip_era"] == "val0"
        assert result["mip"] == "val1"
        assert result["institution"] == "val2"
        assert result["model"] == "val3"
        assert result["experiment"] == "val4"
        assert result["variant"] == "val5"
        assert result["mip_table"] == "val6"
        assert result["variable"] == "val7"
        assert result["grid"] == "val8"

    def test_populate_facets_dict_with_wildcard_at_start(self):
        """Test populate_facets_dict with wildcard at start."""
        values = ["*", "CMIP", "MOHC", "HadGEM3", "historical", "r1i1p1f3", "Amon", "tas", "gn"]

        result = populate_facets_dict(values)

        assert "mip_era" not in result
        assert result["mip"] == "CMIP"
        assert len(result) == 8

    def test_populate_facets_dict_with_wildcard_at_end(self):
        """Test populate_facets_dict with wildcard at end."""
        values = ["CMIP6", "CMIP", "MOHC", "HadGEM3", "historical", "r1i1p1f3", "Amon", "tas", "*"]

        result = populate_facets_dict(values)

        assert "grid" not in result
        assert result["variable"] == "tas"
        assert len(result) == 8

    def test_populate_facets_dict_with_wildcard_in_middle(self):
        """Test populate_facets_dict with wildcard in middle."""
        values = ["CMIP6", "CMIP", "MOHC", "HadGEM3", "*", "r1i1p1f3", "Amon", "tas", "gn"]

        result = populate_facets_dict(values)

        assert "experiment" not in result
        assert result["model"] == "HadGEM3"
        assert result["variant"] == "r1i1p1f3"
        assert len(result) == 8

    def test_populate_facets_dict_with_multiple_wildcards(self):
        """Test populate_facets_dict with multiple wildcards."""
        values = ["*", "CMIP", "*", "HadGEM3", "historical", "*", "Amon", "*", "gn"]

        result = populate_facets_dict(values)

        assert "mip_era" not in result
        assert "institution" not in result
        assert "variant" not in result
        assert "variable" not in result
        assert result["mip"] == "CMIP"
        assert result["model"] == "HadGEM3"
        assert result["experiment"] == "historical"
        assert result["mip_table"] == "Amon"
        assert result["grid"] == "gn"
        assert len(result) == 5

    def test_populate_facets_dict_returns_dictionary(self):
        """Test populate_facets_dict returns a dictionary."""
        values = ["a", "b", "c", "d", "e", "f", "g", "h", "i"]

        result = populate_facets_dict(values)

        assert isinstance(result, dict)

    def test_populate_facets_dict_with_empty_list(self):
        """Test populate_facets_dict with empty list."""
        values = []

        result = populate_facets_dict(values)

        assert result == {}

    def test_populate_facets_dict_preserves_case(self):
        """Test populate_facets_dict preserves case of values."""
        values = ["CMIP6", "cmip", "MoHc", "HadGEM3", "Historical", "R1I1P1F3", "amon", "TAS", "GN"]

        result = populate_facets_dict(values)

        assert result["mip_era"] == "CMIP6"
        assert result["mip"] == "cmip"
        assert result["institution"] == "MoHc"
        assert result["experiment"] == "Historical"
        assert result["variant"] == "R1I1P1F3"
        assert result["mip_table"] == "amon"
        assert result["variable"] == "TAS"
        assert result["grid"] == "GN"

    def test_populate_facets_dict_with_special_characters(self):
        """Test populate_facets_dict handles special characters."""
        values = ["CMIP6", "CMIP", "MOHC", "HadGEM3-GC31-LL", "ssp585",
                  "r1i1p1f3", "Amon", "tas_var", "gn"]

        result = populate_facets_dict(values)

        assert result["model"] == "HadGEM3-GC31-LL"
        assert result["experiment"] == "ssp585"
        assert result["variable"] == "tas_var"

    def test_populate_facets_dict_uses_dictionary_comprehension_correctly(self):
        """Test populate_facets_dict uses dict comprehension with zip correctly."""
        values = ["v0", "v1", "v2", "v3", "v4", "v5", "v6", "v7", "v8"]

        result = populate_facets_dict(values)

        # Verify the keys come from INVENTORY_FACET_LIST
        expected_keys = INVENTORY_FACET_LIST[:9]  # First 9 items
        assert set(result.keys()) == set(expected_keys)

        # Verify values match
        for i, key in enumerate(expected_keys):
            assert result[key] == values[i]


class TestParseArgs:
    """Tests for parse_args function."""

    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser.parse_args')
    def test_parse_args_with_minimal_arguments(self, mock_parse_args):
        """Test parse_args with minimal required arguments."""
        # Setup mock
        mock_args = MagicMock()
        mock_args.facet_pattern = "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f3.Amon.tas.gn"
        mock_args.show_location = False
        mock_args.directories_only = False
        mock_args.inventory_path = "/default/path/inventory.db"
        mock_args.mass_location = MASS_PRODUCTION_LOCATION
        mock_parse_args.return_value = mock_args

        result = parse_args()

        assert result.facet_pattern == "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f3.Amon.tas.gn"
        assert result.show_location is False
        assert result.directories_only is False

    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser.parse_args')
    def test_parse_args_with_show_location_flag(self, mock_parse_args):
        """Test parse_args with show_location flag set."""
        mock_args = MagicMock()
        mock_args.show_location = True
        mock_parse_args.return_value = mock_args

        result = parse_args()

        assert result.show_location is True

    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser.parse_args')
    def test_parse_args_with_directories_only_flag(self, mock_parse_args):
        """Test parse_args with directories_only flag set."""
        mock_args = MagicMock()
        mock_args.directories_only = True
        mock_parse_args.return_value = mock_args

        result = parse_args()

        assert result.directories_only is True

    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser.parse_args')
    def test_parse_args_with_custom_inventory_path(self, mock_parse_args):
        """Test parse_args with custom inventory path."""
        mock_args = MagicMock()
        mock_args.inventory_path = "/custom/path/to/inventory.db"
        mock_parse_args.return_value = mock_args

        result = parse_args()

        assert result.inventory_path == "/custom/path/to/inventory.db"

    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser.parse_args')
    def test_parse_args_with_custom_mass_location(self, mock_parse_args):
        """Test parse_args with custom MASS location."""
        mock_args = MagicMock()
        mock_args.mass_location = "moose:/custom/path/"
        mock_parse_args.return_value = mock_args

        result = parse_args()

        assert result.mass_location == "moose:/custom/path/"

    @patch('cdds.inventory.inventory_search.command_line.os.path.join')
    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser')
    def test_parse_args_creates_default_inventory_path(self, mock_parser_class, mock_join):
        """Test parse_args creates default inventory path correctly."""
        mock_join.return_value = "/expected/default/inventory.db"
        mock_parser = MagicMock()
        mock_parser_class.return_value = mock_parser

        parse_args()

        # Verify os.path.join was called to construct default path
        mock_join.assert_called_once()

    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser')
    def test_parse_args_adds_facet_pattern_argument(self, mock_parser_class):
        """Test parse_args adds facet_pattern positional argument."""
        mock_parser = MagicMock()
        mock_parser_class.return_value = mock_parser
        mock_parser.parse_args.return_value = MagicMock()

        parse_args()

        # Verify facet_pattern was added as positional argument
        calls = mock_parser.add_argument.call_args_list
        assert any('facet_pattern' in str(call) for call in calls)

    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser')
    def test_parse_args_adds_show_location_flag(self, mock_parser_class):
        """Test parse_args adds show_location flag."""
        mock_parser = MagicMock()
        mock_parser_class.return_value = mock_parser
        mock_parser.parse_args.return_value = MagicMock()

        parse_args()

        # Verify -s/--show_location was added
        calls = [str(call) for call in mock_parser.add_argument.call_args_list]
        assert any('show_location' in call for call in calls)

    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser')
    def test_parse_args_adds_directories_only_flag(self, mock_parser_class):
        """Test parse_args adds directories_only flag."""
        mock_parser = MagicMock()
        mock_parser_class.return_value = mock_parser
        mock_parser.parse_args.return_value = MagicMock()

        parse_args()

        # Verify -d/--directories_only was added
        calls = [str(call) for call in mock_parser.add_argument.call_args_list]
        assert any('directories_only' in call for call in calls)

    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser')
    def test_parse_args_adds_inventory_path_option(self, mock_parser_class):
        """Test parse_args adds inventory_path option."""
        mock_parser = MagicMock()
        mock_parser_class.return_value = mock_parser
        mock_parser.parse_args.return_value = MagicMock()

        parse_args()

        # Verify -i/--inventory_path was added
        calls = [str(call) for call in mock_parser.add_argument.call_args_list]
        assert any('inventory_path' in call for call in calls)

    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser')
    def test_parse_args_adds_mass_location_option(self, mock_parser_class):
        """Test parse_args adds mass_location option."""
        mock_parser = MagicMock()
        mock_parser_class.return_value = mock_parser
        mock_parser.parse_args.return_value = MagicMock()

        parse_args()

        # Verify -l/--mass_location was added
        calls = [str(call) for call in mock_parser.add_argument.call_args_list]
        assert any('mass_location' in call for call in calls)

    @patch('cdds.inventory.inventory_search.command_line.argparse.ArgumentParser.parse_args')
    def test_parse_args_returns_namespace(self, mock_parse_args):
        """Test parse_args returns argparse.Namespace."""
        mock_args = argparse.Namespace(
            facet_pattern="test",
            show_location=False,
            directories_only=False,
            inventory_path="/path",
            mass_location="location"
        )
        mock_parse_args.return_value = mock_args

        result = parse_args()

        assert isinstance(result, argparse.Namespace)


class TestMainUserSearch:
    """Tests for main_user_search function."""

    @patch('cdds.inventory.inventory_search.command_line.perform_user_query')
    @patch('cdds.inventory.inventory_search.command_line.populate_facets_dict')
    @patch('cdds.inventory.inventory_search.command_line.check_user_input')
    @patch('cdds.inventory.inventory_search.command_line.parse_args')
    def test_main_user_search_calls_all_functions(self, mock_parse_args,
                                                   mock_check_input,
                                                   mock_populate,
                                                   mock_perform_query):
        """Test main_user_search calls all required functions in order."""
        # Setup mocks
        mock_args = MagicMock()
        mock_args.facet_pattern = "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f3.Amon.tas.gn"
        mock_parse_args.return_value = mock_args

        mock_search_pattern = ["CMIP6", "CMIP", "MOHC", "HadGEM3", "historical",
                              "r1i1p1f3", "Amon", "tas", "gn"]
        mock_check_input.return_value = mock_search_pattern

        mock_facets_dict = {"mip_era": "CMIP6", "mip": "CMIP"}
        mock_populate.return_value = mock_facets_dict

        # Execute
        main_user_search()

        # Verify all functions were called
        mock_parse_args.assert_called_once()
        mock_check_input.assert_called_once_with(mock_args.facet_pattern)
        mock_populate.assert_called_once_with(mock_search_pattern)
        mock_perform_query.assert_called_once_with(mock_facets_dict, mock_args)

    @patch('cdds.inventory.inventory_search.command_line.perform_user_query')
    @patch('cdds.inventory.inventory_search.command_line.populate_facets_dict')
    @patch('cdds.inventory.inventory_search.command_line.check_user_input')
    @patch('cdds.inventory.inventory_search.command_line.parse_args')
    def test_main_user_search_passes_facet_pattern_to_check_user_input(self,
                                                                       mock_parse_args,
                                                                       mock_check_input,
                                                                       mock_populate,
                                                                       mock_perform_query):
        """Test main_user_search passes facet_pattern from args to check_user_input."""
        # Setup mocks
        mock_args = MagicMock()
        mock_args.facet_pattern = "test.pattern.string.a.b.c.d.e.f"
        mock_parse_args.return_value = mock_args
        mock_check_input.return_value = ["test", "pattern", "string", "a", "b", "c", "d", "e", "f"]
        mock_populate.return_value = {}

        # Execute
        main_user_search()

        # Verify
        mock_check_input.assert_called_once_with("test.pattern.string.a.b.c.d.e.f")

    @patch('cdds.inventory.inventory_search.command_line.perform_user_query')
    @patch('cdds.inventory.inventory_search.command_line.populate_facets_dict')
    @patch('cdds.inventory.inventory_search.command_line.check_user_input')
    @patch('cdds.inventory.inventory_search.command_line.parse_args')
    def test_main_user_search_passes_search_pattern_to_populate_facets_dict(self,
                                                                            mock_parse_args,
                                                                            mock_check_input,
                                                                            mock_populate,
                                                                            mock_perform_query):
        """Test main_user_search passes search_pattern to populate_facets_dict."""
        # Setup mocks
        mock_args = MagicMock()
        mock_parse_args.return_value = mock_args

        mock_search_pattern = ["a", "b", "c", "d", "e", "f", "g", "h", "i"]
        mock_check_input.return_value = mock_search_pattern
        mock_populate.return_value = {}

        # Execute
        main_user_search()

        # Verify
        mock_populate.assert_called_once_with(mock_search_pattern)

    @patch('cdds.inventory.inventory_search.command_line.perform_user_query')
    @patch('cdds.inventory.inventory_search.command_line.populate_facets_dict')
    @patch('cdds.inventory.inventory_search.command_line.check_user_input')
    @patch('cdds.inventory.inventory_search.command_line.parse_args')
    def test_main_user_search_passes_facets_dict_and_args_to_perform_query(self,
                                                                           mock_parse_args,
                                                                           mock_check_input,
                                                                           mock_populate,
                                                                           mock_perform_query):
        """Test main_user_search passes facets_dict and arguments to perform_user_query."""
        # Setup mocks
        mock_args = MagicMock()
        mock_parse_args.return_value = mock_args
        mock_check_input.return_value = ["x"] * 9

        mock_facets_dict = {"facet1": "value1", "facet2": "value2"}
        mock_populate.return_value = mock_facets_dict

        # Execute
        main_user_search()

        # Verify
        mock_perform_query.assert_called_once_with(mock_facets_dict, mock_args)

    @patch('cdds.inventory.inventory_search.command_line.perform_user_query')
    @patch('cdds.inventory.inventory_search.command_line.populate_facets_dict')
    @patch('cdds.inventory.inventory_search.command_line.check_user_input')
    @patch('cdds.inventory.inventory_search.command_line.parse_args')
    def test_main_user_search_with_wildcards_in_pattern(self, mock_parse_args,
                                                        mock_check_input,
                                                        mock_populate,
                                                        mock_perform_query):
        """Test main_user_search handles wildcards in search pattern."""
        # Setup mocks
        mock_args = MagicMock()
        mock_args.facet_pattern = "CMIP6.*.*.*.historical.*.Amon.tas.*"
        mock_parse_args.return_value = mock_args

        mock_search_pattern = ["CMIP6", "*", "*", "*", "historical", "*", "Amon", "tas", "*"]
        mock_check_input.return_value = mock_search_pattern

        mock_facets_dict = {"mip_era": "CMIP6", "experiment": "historical",
                           "mip_table": "Amon", "variable": "tas"}
        mock_populate.return_value = mock_facets_dict

        # Execute
        main_user_search()

        # Verify wildcards are handled through populate_facets_dict
        mock_populate.assert_called_once_with(mock_search_pattern)
        mock_perform_query.assert_called_once_with(mock_facets_dict, mock_args)

    @patch('cdds.inventory.inventory_search.command_line.perform_user_query')
    @patch('cdds.inventory.inventory_search.command_line.populate_facets_dict')
    @patch('cdds.inventory.inventory_search.command_line.check_user_input')
    @patch('cdds.inventory.inventory_search.command_line.parse_args')
    def test_main_user_search_propagates_runtime_error_from_check_user_input(self,
                                                                             mock_parse_args,
                                                                             mock_check_input,
                                                                             mock_populate,
                                                                             mock_perform_query):
        """Test main_user_search propagates RuntimeError from check_user_input."""
        # Setup mocks
        mock_args = MagicMock()
        mock_args.facet_pattern = "too.few.args"
        mock_parse_args.return_value = mock_args

        mock_check_input.side_effect = RuntimeError("Incorrect number of arguments")

        # Execute and verify exception is propagated
        with pytest.raises(RuntimeError) as exc_info:
            main_user_search()

        assert "Incorrect number of arguments" in str(exc_info.value)
        # populate_facets_dict and perform_user_query should not be called
        mock_populate.assert_not_called()
        mock_perform_query.assert_not_called()
