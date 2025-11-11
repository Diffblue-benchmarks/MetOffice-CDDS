# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
from cdds.common.pp import stash_to_int


class TestStashToInt:
    """Tests for stash_to_int function"""

    def test_valid_stash_string_single_digit_section_single_digit_item(self):
        """Test valid STASH code with single digit section and item"""
        # m01s00i033 means section=0, item=33
        result = stash_to_int('m01s00i033')
        assert result == 33

    def test_valid_stash_string_single_digit_section_multi_digit_item(self):
        """Test valid STASH code with single digit section and multi-digit item"""
        # m01s01i505 means section=1, item=505
        result = stash_to_int('m01s01i505')
        assert result == 1505

    def test_valid_stash_string_double_digit_section(self):
        """Test valid STASH code with double digit section"""
        # m01s30i310 means section=30, item=310
        result = stash_to_int('m01s30i310')
        assert result == 30310

    def test_valid_stash_string_zero_section_zero_item(self):
        """Test STASH code with section 0 and item 0 - returns None (invalid)"""
        # m01s00i000 means section=0, item=0, but this is considered invalid
        result = stash_to_int('m01s00i000')
        assert result is None

    def test_valid_stash_string_section_02_item_261(self):
        """Test valid STASH code m01s02i261"""
        # m01s02i261 means section=2, item=261
        result = stash_to_int('m01s02i261')
        assert result == 2261

    def test_valid_stash_string_section_02_item_321(self):
        """Test valid STASH code m01s02i321 used in PP_HEADER_CORRECTIONS"""
        # m01s02i321 means section=2, item=321
        result = stash_to_int('m01s02i321')
        assert result == 2321

    def test_valid_stash_string_section_02_item_344(self):
        """Test valid STASH code m01s02i344 used in PP_HEADER_CORRECTIONS"""
        # m01s02i344 means section=2, item=344
        result = stash_to_int('m01s02i344')
        assert result == 2344

    def test_valid_stash_string_section_08_item_223(self):
        """Test valid STASH code m01s08i223 used in PP_HEADER_CORRECTIONS"""
        # m01s08i223 means section=8, item=223
        result = stash_to_int('m01s08i223')
        assert result == 8223

    def test_valid_stash_string_section_08_item_225(self):
        """Test valid STASH code m01s08i225 used in PP_HEADER_CORRECTIONS"""
        # m01s08i225 means section=8, item=225
        result = stash_to_int('m01s08i225')
        assert result == 8225

    def test_valid_stash_string_section_30_item_455(self):
        """Test valid STASH code m01s30i455 used in PP_HEADER_CORRECTIONS"""
        # m01s30i455 means section=30, item=455
        result = stash_to_int('m01s30i455')
        assert result == 30455

    def test_valid_stash_string_max_section(self):
        """Test valid STASH code with high section and item numbers"""
        # m01s99i999 means section=99, item=999
        result = stash_to_int('m01s99i999')
        assert result == 99999

    def test_invalid_stash_string_empty(self):
        """Test invalid STASH code - empty string raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('')

    def test_invalid_stash_string_wrong_format_no_m(self):
        """Test invalid STASH code - missing 'm' prefix raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('01s02i261')

    def test_invalid_stash_string_wrong_format_no_s(self):
        """Test invalid STASH code - missing 's' separator raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('m0102i261')

    def test_invalid_stash_string_wrong_format_no_i(self):
        """Test invalid STASH code - missing 'i' separator raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('m01s02261')

    def test_invalid_stash_string_arbitrary_text(self):
        """Test invalid STASH code - arbitrary text raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('invalid')

    def test_invalid_stash_string_none(self):
        """Test invalid STASH code - None input"""
        # This may raise an exception depending on STASH.from_msi implementation
        with pytest.raises(Exception):
            stash_to_int(None)

    def test_valid_stash_string_different_model_number(self):
        """Test STASH code with different model number - format is valid"""
        # STASH.from_msi accepts any model number, it's just format validation
        result = stash_to_int('m02s02i261')
        assert result == 2261

    def test_invalid_stash_string_negative_section(self):
        """Test invalid STASH code - negative section number raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('m01s-1i100')

    def test_invalid_stash_string_negative_item(self):
        """Test invalid STASH code - negative item number raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('m01s02i-100')

    def test_invalid_stash_string_letters_in_section(self):
        """Test invalid STASH code - letters in section number raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('m01sABi261')

    def test_invalid_stash_string_letters_in_item(self):
        """Test invalid STASH code - letters in item number raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('m01s02iABC')

    def test_valid_stash_string_leading_zeros_preserved(self):
        """Test that leading zeros in section are handled correctly"""
        # m01s00i008 means section=0, item=8
        result = stash_to_int('m01s00i008')
        assert result == 8

    def test_valid_stash_string_section_01_item_001(self):
        """Test valid STASH code with section 1 and item 1"""
        # m01s01i001 means section=1, item=1
        result = stash_to_int('m01s01i001')
        assert result == 1001

    def test_valid_stash_string_formatting_section_padding(self):
        """Test that section is zero-padded to 2 digits in output"""
        # m01s05i123 means section=5, item=123, should format as 05123
        result = stash_to_int('m01s05i123')
        assert result == 5123
        # Verify it's formatted with leading zero for section
        assert str(result).zfill(5) == '05123'

    def test_valid_stash_string_formatting_item_padding(self):
        """Test that item is zero-padded to 3 digits in output"""
        # m01s12i045 means section=12, item=45, should format as 12045
        result = stash_to_int('m01s12i045')
        assert result == 12045
        # Verify it's formatted with leading zeros
        assert str(result).zfill(5) == '12045'

    def test_invalid_stash_string_extra_characters(self):
        """Test invalid STASH code - extra characters at the end raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('m01s02i261xyz')

    def test_invalid_stash_string_extra_characters_at_start(self):
        """Test invalid STASH code - extra characters at the start raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('xyzm01s02i261')

    def test_valid_stash_string_case_insensitive(self):
        """Test that STASH codes are case-insensitive"""
        # Upper case M, S, I are accepted by STASH.from_msi
        result = stash_to_int('M01S02I261')
        assert result == 2261

    def test_invalid_stash_string_spaces(self):
        """Test invalid STASH code - contains spaces raises ValueError"""
        with pytest.raises(ValueError):
            stash_to_int('m01s02 i261')

    def test_valid_stash_string_with_spaces_around(self):
        """Test STASH code with leading/trailing spaces - accepted by STASH.from_msi"""
        # STASH.from_msi allows whitespace around the string
        result = stash_to_int(' m01s02i261 ')
        assert result == 2261

    def test_valid_stash_string_ancil_variable_soil(self):
        """Test valid STASH code for soil (m01s00i008) from ANCIL_VARIABLES"""
        result = stash_to_int('m01s00i008')
        assert result == 8

    def test_valid_stash_string_ancil_variable_vol_smc_wilting(self):
        """Test valid STASH code m01s00i040 from ANCIL_VARIABLES"""
        result = stash_to_int('m01s00i040')
        assert result == 40

    def test_valid_stash_string_ancil_variable_soil_carbon(self):
        """Test valid STASH code m01s00i223 from ANCIL_VARIABLES"""
        result = stash_to_int('m01s00i223')
        assert result == 223

    def test_valid_stash_string_boundary_section_99_item_000(self):
        """Test boundary case: section 99 with item 0 - invalid (item can't be 0)"""
        # Section 99 with item 0 is invalid (returns is_valid=False)
        result = stash_to_int('m01s99i000')
        assert result is None

    def test_valid_stash_string_boundary_section_00_item_999(self):
        """Test boundary case: min section with max item"""
        result = stash_to_int('m01s00i999')
        assert result == 999
