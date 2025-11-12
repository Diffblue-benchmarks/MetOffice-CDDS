# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.process.memory module.
"""
import pytest

from cdds.convert.process.memory import scale_memory


class TestScaleMemory:
    """Tests for scale_memory function."""

    def test_scale_memory_basic_scaling_down(self):
        """Test scale_memory with scaling factor less than 1."""
        result = scale_memory("1G", 0.5)
        assert result == "512M"

    def test_scale_memory_no_scaling(self):
        """Test scale_memory with scaling factor of 1.0 (no change)."""
        result = scale_memory("2G", 1.0)
        assert result == "2048M"

    def test_scale_memory_scaling_up(self):
        """Test scale_memory with scaling factor greater than 1."""
        result = scale_memory("1G", 2.0)
        assert result == "2048M"

    def test_scale_memory_fractional_scaling(self):
        """Test scale_memory with fractional scaling factor."""
        result = scale_memory("4G", 0.75)
        assert result == "3072M"

    def test_scale_memory_small_memory_limit(self):
        """Test scale_memory with small memory limit."""
        result = scale_memory("1G", 0.25)
        assert result == "256M"

    def test_scale_memory_large_memory_limit(self):
        """Test scale_memory with large memory limit."""
        result = scale_memory("100G", 0.5)
        assert result == "51200M"

    def test_scale_memory_truncates_to_integer(self):
        """Test scale_memory truncates result to integer (not rounding)."""
        # 1024 MB * 0.3 = 307.2, should truncate to 307
        result = scale_memory("1G", 0.3)
        assert result == "307M"

    def test_scale_memory_zero_scaling_factor(self):
        """Test scale_memory with scaling factor of 0."""
        result = scale_memory("10G", 0.0)
        assert result == "0M"

    def test_scale_memory_very_small_scaling_factor(self):
        """Test scale_memory with very small scaling factor."""
        result = scale_memory("1G", 0.001)
        assert result == "1M"

    def test_scale_memory_large_scaling_factor(self):
        """Test scale_memory with large scaling factor."""
        result = scale_memory("1G", 10.0)
        assert result == "10240M"

    def test_scale_memory_preserves_format(self):
        """Test scale_memory returns string with 'M' suffix."""
        result = scale_memory("5G", 0.5)
        assert isinstance(result, str)
        assert result.endswith("M")

    def test_scale_memory_multiple_digit_memory_limit(self):
        """Test scale_memory with multi-digit memory limit."""
        result = scale_memory("16G", 0.5)
        assert result == "8192M"

    def test_scale_memory_converts_gb_to_mb_correctly(self):
        """Test scale_memory converts GB to MB using factor of 1024."""
        # 1G = 1024M, with scaling factor 1.0 should return 1024M
        result = scale_memory("1G", 1.0)
        assert result == "1024M"

        # 2G = 2048M, with scaling factor 1.0 should return 2048M
        result = scale_memory("2G", 1.0)
        assert result == "2048M"

    def test_scale_memory_with_decimal_input(self):
        """Test scale_memory with decimal-like memory limit values."""
        # Testing with 10G to see clear results
        result = scale_memory("10G", 0.1)
        assert result == "1024M"

    def test_scale_memory_scaling_results_in_truncation(self):
        """Test scale_memory truncation behavior with specific values."""
        # 3G = 3072M, 3072 * 0.33 = 1013.76, should truncate to 1013
        result = scale_memory("3G", 0.33)
        assert result == "1013M"

        # 5G = 5120M, 5120 * 0.7 = 3584.0, exact integer
        result = scale_memory("5G", 0.7)
        assert result == "3584M"
