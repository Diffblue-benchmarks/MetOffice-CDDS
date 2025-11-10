# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.common.pp module.
"""
import pytest
from unittest.mock import Mock, patch

# Try to import iris, skip all tests if not available
try:
    from cdds.common.pp import stash_to_int
    IRIS_AVAILABLE = True
except ImportError:
    IRIS_AVAILABLE = False

pytestmark = pytest.mark.skipif(not IRIS_AVAILABLE, reason="iris library not available")


class TestStashToInt:
    """Tests for stash_to_int function."""

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_valid_stash_code(self, mock_stash):
        """Test converting valid STASH code to integer."""
        # Mock STASH object
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 1
        mock_stash_instance.item = 234
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('m01s01i234')

        assert result == 1234

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_section_with_leading_zero(self, mock_stash):
        """Test STASH code with section that needs leading zero."""
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 3
        mock_stash_instance.item = 456
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('m01s03i456')

        assert result == 3456

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_item_with_leading_zeros(self, mock_stash):
        """Test STASH code with item that needs leading zeros."""
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 16
        mock_stash_instance.item = 4
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('m01s16i004')

        assert result == 16004

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_small_numbers(self, mock_stash):
        """Test STASH code with small section and item numbers."""
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 0
        mock_stash_instance.item = 1
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('m01s00i001')

        assert result == 1

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_large_section(self, mock_stash):
        """Test STASH code with large section number."""
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 30
        mock_stash_instance.item = 123
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('m01s30i123')

        assert result == 30123

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_large_item(self, mock_stash):
        """Test STASH code with large item number."""
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 5
        mock_stash_instance.item = 999
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('m01s05i999')

        assert result == 5999

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_invalid_stash_code(self, mock_stash):
        """Test that invalid STASH code returns None."""
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = False
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('invalid')

        assert result is None

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_zero_values(self, mock_stash):
        """Test STASH code with zero section and item."""
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 0
        mock_stash_instance.item = 0
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('m01s00i000')

        assert result == 0

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_typical_atmospheric_variable(self, mock_stash):
        """Test typical atmospheric variable STASH code."""
        # Temperature (m01s16i004)
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 16
        mock_stash_instance.item = 4
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('m01s16i004')

        assert result == 16004

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_typical_surface_variable(self, mock_stash):
        """Test typical surface variable STASH code."""
        # Surface temperature (m01s00i024)
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 0
        mock_stash_instance.item = 24
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('m01s00i024')

        assert result == 24

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_formatting_consistency(self, mock_stash):
        """Test that formatting is consistent (5-digit integer)."""
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 2
        mock_stash_instance.item = 261
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('m01s02i261')

        # Result should be 02261 (but as integer 2261)
        assert result == 2261
        # Check it formats correctly with leading zeros if needed
        assert f'{result:05d}' == '02261'


class TestPPConstants:
    """Tests for PP constants imported in the module."""

    def test_pp_code_hybrid_height_constant(self):
        """Test PP_CODE_HYBRID_HEIGHT constant is accessible."""
        from cdds.common.constants import PP_CODE_HYBRID_HEIGHT
        assert PP_CODE_HYBRID_HEIGHT == 65

    def test_pp_code_hybrid_pressure_constant(self):
        """Test PP_CODE_HYBRID_PRESSURE constant is accessible."""
        from cdds.common.constants import PP_CODE_HYBRID_PRESSURE
        assert PP_CODE_HYBRID_PRESSURE == 9

    def test_pp_code_soil_constant(self):
        """Test PP_CODE_SOIL constant is accessible."""
        from cdds.common.constants import PP_CODE_SOIL
        assert PP_CODE_SOIL == 6

    def test_pp_header_corrections_constant_exists(self):
        """Test PP_HEADER_CORRECTIONS constant exists and is a dict."""
        from cdds.common.constants import PP_HEADER_CORRECTIONS
        assert isinstance(PP_HEADER_CORRECTIONS, dict)

    def test_pp_header_corrections_has_entries(self):
        """Test PP_HEADER_CORRECTIONS contains expected entries."""
        from cdds.common.constants import PP_HEADER_CORRECTIONS
        # Check for some known STASH codes that have corrections
        assert (2261,) in PP_HEADER_CORRECTIONS
        assert (8223, 8225) in PP_HEADER_CORRECTIONS


class TestStashToIntEdgeCases:
    """Tests for edge cases in stash_to_int function."""

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_max_section(self, mock_stash):
        """Test with maximum reasonable section number (99)."""
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 99
        mock_stash_instance.item = 999
        mock_stash.from_msi.return_value = mock_stash_instance

        result = stash_to_int('m01s99i999')

        assert result == 99999

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_called_with_from_msi(self, mock_stash):
        """Test that STASH.from_msi is called with the input string."""
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 1
        mock_stash_instance.item = 1
        mock_stash.from_msi.return_value = mock_stash_instance

        stash_to_int('test_stash')

        mock_stash.from_msi.assert_called_with('test_stash')

    @patch('cdds.common.pp.STASH')
    def test_stash_to_int_multiple_calls(self, mock_stash):
        """Test that function can be called multiple times."""
        mock_stash_instance = Mock()
        mock_stash_instance.is_valid = True
        mock_stash_instance.section = 1
        mock_stash_instance.item = 1
        mock_stash.from_msi.return_value = mock_stash_instance

        result1 = stash_to_int('m01s01i001')
        result2 = stash_to_int('m01s01i001')

        assert result1 == result2
        assert mock_stash.from_msi.call_count == 2
