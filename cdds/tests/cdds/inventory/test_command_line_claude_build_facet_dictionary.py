# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.command_line.build_facet_dictionary function.
"""
import pytest
from cdds.inventory.command_line import build_facet_dictionary
from cdds.common.constants import INVENTORY_FACET_LIST


class TestBuildFacetDictionary:
    """Tests for build_facet_dictionary function."""

    def test_build_facet_dictionary_with_inventory_facet_list(self):
        """Test build_facet_dictionary with INVENTORY_FACET_LIST."""
        # INVENTORY_FACET_LIST: ["mip_era", "mip", "institution", "model", "experiment",
        #                        "variant", "mip_table", "variable", "grid", "status", "timestamp"]
        dataset_facets = ['CMIP6', 'CMIP', 'MOHC', 'HadGEM3-GC31-LL', 'historical',
                          'r1i1p1f3', 'Amon', 'tas', 'gn', 'available', 'v20191218']

        result = build_facet_dictionary(dataset_facets, INVENTORY_FACET_LIST)

        # Verify excluded facets are not in result
        assert 'variant' not in result
        assert 'status' not in result
        assert 'timestamp' not in result

        # Verify included facets are present with correct values
        assert result['mip_era'] == 'CMIP6'
        assert result['mip'] == 'CMIP'
        assert result['institution'] == 'MOHC'
        assert result['model'] == 'HadGEM3-GC31-LL'
        assert result['experiment'] == 'historical'
        assert result['mip_table'] == 'Amon'
        assert result['variable'] == 'tas'
        assert result['grid'] == 'gn'

        # Verify total count (11 facets - 3 excluded = 8)
        assert len(result) == 8

    def test_build_facet_dictionary_excludes_variant(self):
        """Test build_facet_dictionary excludes 'variant' facet."""
        dataset_facets = ['val0', 'val1', 'val2', 'val3', 'val4', 'VARIANT_VALUE', 'val6']
        facet_list = ['facet0', 'facet1', 'facet2', 'facet3', 'facet4', 'variant', 'facet6']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert 'variant' not in result
        assert 'facet0' in result
        assert 'facet6' in result

    def test_build_facet_dictionary_excludes_status(self):
        """Test build_facet_dictionary excludes 'status' facet."""
        dataset_facets = ['val0', 'val1', 'STATUS_VALUE', 'val3']
        facet_list = ['facet0', 'facet1', 'status', 'facet3']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert 'status' not in result
        assert 'facet0' in result
        assert 'facet1' in result
        assert 'facet3' in result

    def test_build_facet_dictionary_excludes_timestamp(self):
        """Test build_facet_dictionary excludes 'timestamp' facet."""
        dataset_facets = ['val0', 'val1', 'val2', 'TIMESTAMP_VALUE']
        facet_list = ['facet0', 'facet1', 'facet2', 'timestamp']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert 'timestamp' not in result
        assert len(result) == 3

    def test_build_facet_dictionary_excludes_all_three_special_facets(self):
        """Test build_facet_dictionary excludes all three special facets."""
        dataset_facets = ['val0', 'VARIANT', 'val2', 'STATUS', 'TIMESTAMP']
        facet_list = ['facet0', 'variant', 'facet2', 'status', 'timestamp']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert 'variant' not in result
        assert 'status' not in result
        assert 'timestamp' not in result
        assert result == {'facet0': 'val0', 'facet2': 'val2'}

    def test_build_facet_dictionary_with_simple_case(self):
        """Test build_facet_dictionary with simple case."""
        dataset_facets = ['value1', 'value2', 'value3']
        facet_list = ['name1', 'name2', 'name3']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result == {'name1': 'value1', 'name2': 'value2', 'name3': 'value3'}

    def test_build_facet_dictionary_maintains_index_alignment(self):
        """Test build_facet_dictionary correctly aligns facet names with values by index."""
        dataset_facets = ['A', 'B', 'C', 'D', 'E']
        facet_list = ['first', 'second', 'third', 'fourth', 'fifth']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result['first'] == 'A'
        assert result['second'] == 'B'
        assert result['third'] == 'C'
        assert result['fourth'] == 'D'
        assert result['fifth'] == 'E'

    def test_build_facet_dictionary_with_empty_lists(self):
        """Test build_facet_dictionary with empty lists."""
        dataset_facets = []
        facet_list = []

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result == {}

    def test_build_facet_dictionary_with_single_element(self):
        """Test build_facet_dictionary with single element lists."""
        dataset_facets = ['only_value']
        facet_list = ['only_name']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result == {'only_name': 'only_value'}

    def test_build_facet_dictionary_returns_dictionary_type(self):
        """Test build_facet_dictionary returns a dictionary."""
        dataset_facets = ['val1', 'val2']
        facet_list = ['name1', 'name2']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert isinstance(result, dict)

    def test_build_facet_dictionary_with_excluded_facet_at_start(self):
        """Test build_facet_dictionary with excluded facet at the beginning."""
        dataset_facets = ['VARIANT_VAL', 'val1', 'val2']
        facet_list = ['variant', 'name1', 'name2']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result == {'name1': 'val1', 'name2': 'val2'}
        assert 'variant' not in result

    def test_build_facet_dictionary_with_excluded_facet_at_end(self):
        """Test build_facet_dictionary with excluded facet at the end."""
        dataset_facets = ['val1', 'val2', 'TIMESTAMP_VAL']
        facet_list = ['name1', 'name2', 'timestamp']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result == {'name1': 'val1', 'name2': 'val2'}
        assert 'timestamp' not in result

    def test_build_facet_dictionary_with_excluded_facet_in_middle(self):
        """Test build_facet_dictionary with excluded facet in the middle."""
        dataset_facets = ['val1', 'STATUS_VAL', 'val3']
        facet_list = ['name1', 'status', 'name3']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result == {'name1': 'val1', 'name3': 'val3'}
        assert 'status' not in result

    def test_build_facet_dictionary_with_numeric_values(self):
        """Test build_facet_dictionary handles numeric string values."""
        dataset_facets = ['123', '456', '789']
        facet_list = ['num1', 'num2', 'num3']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result == {'num1': '123', 'num2': '456', 'num3': '789'}

    def test_build_facet_dictionary_with_special_characters(self):
        """Test build_facet_dictionary handles special characters in values."""
        dataset_facets = ['val-with-dashes', 'val_with_underscores', 'val.with.dots']
        facet_list = ['facet1', 'facet2', 'facet3']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result['facet1'] == 'val-with-dashes'
        assert result['facet2'] == 'val_with_underscores'
        assert result['facet3'] == 'val.with.dots'

    def test_build_facet_dictionary_preserves_value_case(self):
        """Test build_facet_dictionary preserves case of values."""
        dataset_facets = ['MixedCase', 'UPPERCASE', 'lowercase']
        facet_list = ['facet1', 'facet2', 'facet3']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result['facet1'] == 'MixedCase'
        assert result['facet2'] == 'UPPERCASE'
        assert result['facet3'] == 'lowercase'

    def test_build_facet_dictionary_with_only_excluded_facets(self):
        """Test build_facet_dictionary with only excluded facets."""
        dataset_facets = ['VARIANT_VAL', 'STATUS_VAL', 'TIMESTAMP_VAL']
        facet_list = ['variant', 'status', 'timestamp']

        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result == {}
        assert len(result) == 0

    def test_build_facet_dictionary_with_realistic_cmip6_data(self):
        """Test build_facet_dictionary with realistic CMIP6 dataset facets."""
        # Realistic CMIP6 dataset: CMIP6.ScenarioMIP.MOHC.HadGEM3-GC31-LL.ssp585.r1i1p1f3.Amon.tas.gn.available.v20191207
        dataset_facets = [
            'CMIP6',           # mip_era
            'ScenarioMIP',     # mip
            'MOHC',            # institution
            'HadGEM3-GC31-LL', # model
            'ssp585',          # experiment
            'r1i1p1f3',        # variant (excluded)
            'Amon',            # mip_table
            'tas',             # variable
            'gn',              # grid
            'available',       # status (excluded)
            'v20191207'        # timestamp (excluded)
        ]

        result = build_facet_dictionary(dataset_facets, INVENTORY_FACET_LIST)

        # Should have 8 facets (11 total - 3 excluded)
        assert len(result) == 8
        assert result['mip_era'] == 'CMIP6'
        assert result['mip'] == 'ScenarioMIP'
        assert result['institution'] == 'MOHC'
        assert result['model'] == 'HadGEM3-GC31-LL'
        assert result['experiment'] == 'ssp585'
        assert result['mip_table'] == 'Amon'
        assert result['variable'] == 'tas'
        assert result['grid'] == 'gn'

    def test_build_facet_dictionary_uses_enumerate_correctly(self):
        """Test build_facet_dictionary uses enumerate to match indices correctly."""
        # When we skip an excluded facet, the index should still match the position in dataset_facets
        dataset_facets = ['val0', 'val1', 'val2_variant', 'val3', 'val4']
        facet_list = ['facet0', 'facet1', 'variant', 'facet3', 'facet4']

        result = build_facet_dictionary(dataset_facets, facet_list)

        # facet0 should map to index 0 (val0)
        # facet1 should map to index 1 (val1)
        # variant is skipped (index 2)
        # facet3 should map to index 3 (val3)
        # facet4 should map to index 4 (val4)
        assert result['facet0'] == 'val0'
        assert result['facet1'] == 'val1'
        assert result['facet3'] == 'val3'
        assert result['facet4'] == 'val4'

    def test_build_facet_dictionary_with_insufficient_dataset_facets_raises_index_error(self):
        """Test build_facet_dictionary raises IndexError when dataset_facets is too short."""
        dataset_facets = ['val1', 'val2']  # Only 2 values
        facet_list = ['facet1', 'facet2', 'facet3', 'facet4']  # 4 facets

        with pytest.raises(IndexError):
            build_facet_dictionary(dataset_facets, facet_list)

    def test_build_facet_dictionary_with_more_dataset_facets_than_needed(self):
        """Test build_facet_dictionary handles extra dataset_facets gracefully."""
        dataset_facets = ['val1', 'val2', 'val3', 'val4', 'extra1', 'extra2']
        facet_list = ['facet1', 'facet2', 'facet3', 'facet4']

        # Should only use the first 4 values
        result = build_facet_dictionary(dataset_facets, facet_list)

        assert result == {'facet1': 'val1', 'facet2': 'val2', 'facet3': 'val3', 'facet4': 'val4'}
        assert len(result) == 4
