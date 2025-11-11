"""
Tests for cdds.common.plugins.file_info.output_file_template property.

This module tests the output_file_template property for:
- GlobalModelFileInfo class
- RegionalModelFileInfo class
"""

import pytest
from cdds.common.plugins.file_info import GlobalModelFileInfo, RegionalModelFileInfo


class TestGlobalModelFileInfoOutputFileTemplate:
    """Test suite for GlobalModelFileInfo.output_file_template property."""

    def test_output_file_template_returns_string(self):
        """Test that output_file_template returns a string."""
        file_info = GlobalModelFileInfo()
        result = file_info.output_file_template
        assert isinstance(result, str)

    def test_output_file_template_returns_empty_string(self):
        """Test that output_file_template returns an empty string for global models."""
        file_info = GlobalModelFileInfo()
        result = file_info.output_file_template
        assert result == ''

    def test_output_file_template_is_consistent(self):
        """Test that output_file_template returns the same value on multiple calls."""
        file_info = GlobalModelFileInfo()
        result1 = file_info.output_file_template
        result2 = file_info.output_file_template
        assert result1 == result2

    def test_output_file_template_multiple_instances(self):
        """Test that output_file_template returns the same value across different instances."""
        file_info1 = GlobalModelFileInfo()
        file_info2 = GlobalModelFileInfo()
        assert file_info1.output_file_template == file_info2.output_file_template


class TestRegionalModelFileInfoOutputFileTemplate:
    """Test suite for RegionalModelFileInfo.output_file_template property."""

    def test_output_file_template_returns_string(self):
        """Test that output_file_template returns a string."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert isinstance(result, str)

    def test_output_file_template_is_not_empty(self):
        """Test that output_file_template returns a non-empty string for regional models."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert result != ''
        assert len(result) > 0

    def test_output_file_template_contains_variable_id(self):
        """Test that output_file_template contains variable_id placeholder."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert '<variable_id>' in result

    def test_output_file_template_contains_domain_id(self):
        """Test that output_file_template contains domain_id placeholder."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert '<domain_id>' in result

    def test_output_file_template_contains_driving_source_id(self):
        """Test that output_file_template contains driving_source_id placeholder."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert '<driving_source_id>' in result

    def test_output_file_template_contains_driving_experiment_id(self):
        """Test that output_file_template contains driving_experiment_id placeholder."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert '<driving_experiment_id>' in result

    def test_output_file_template_contains_driving_variant_label(self):
        """Test that output_file_template contains driving_variant_label placeholder."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert '<driving_variant_label>' in result

    def test_output_file_template_contains_institution_id(self):
        """Test that output_file_template contains institution_id placeholder."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert '<institution_id>' in result

    def test_output_file_template_contains_source_id(self):
        """Test that output_file_template contains source_id placeholder."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert '<source_id>' in result

    def test_output_file_template_contains_version_realization(self):
        """Test that output_file_template contains version_realization placeholder."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert '<version_realization>' in result

    def test_output_file_template_contains_frequency(self):
        """Test that output_file_template contains frequency placeholder."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert '<frequency>' in result

    def test_output_file_template_has_expected_value(self):
        """Test that output_file_template has the expected complete template string."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        expected = ('<variable_id><domain_id><driving_source_id><driving_experiment_id><driving_variant_label>'
                   '<institution_id><source_id><version_realization><frequency>')
        assert result == expected

    def test_output_file_template_is_consistent(self):
        """Test that output_file_template returns the same value on multiple calls."""
        file_info = RegionalModelFileInfo()
        result1 = file_info.output_file_template
        result2 = file_info.output_file_template
        assert result1 == result2

    def test_output_file_template_multiple_instances(self):
        """Test that output_file_template returns the same value across different instances."""
        file_info1 = RegionalModelFileInfo()
        file_info2 = RegionalModelFileInfo()
        assert file_info1.output_file_template == file_info2.output_file_template

    def test_output_file_template_placeholder_count(self):
        """Test that output_file_template contains exactly 9 placeholders."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        # Count occurrences of '<' which indicates start of placeholders
        placeholder_count = result.count('<')
        assert placeholder_count == 9

    def test_output_file_template_placeholder_order(self):
        """Test that placeholders appear in the expected order."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template

        # Extract placeholder positions
        variable_id_pos = result.find('<variable_id>')
        domain_id_pos = result.find('<domain_id>')
        driving_source_id_pos = result.find('<driving_source_id>')
        driving_experiment_id_pos = result.find('<driving_experiment_id>')
        driving_variant_label_pos = result.find('<driving_variant_label>')
        institution_id_pos = result.find('<institution_id>')
        source_id_pos = result.find('<source_id>')
        version_realization_pos = result.find('<version_realization>')
        frequency_pos = result.find('<frequency>')

        # Verify order
        assert variable_id_pos < domain_id_pos
        assert domain_id_pos < driving_source_id_pos
        assert driving_source_id_pos < driving_experiment_id_pos
        assert driving_experiment_id_pos < driving_variant_label_pos
        assert driving_variant_label_pos < institution_id_pos
        assert institution_id_pos < source_id_pos
        assert source_id_pos < version_realization_pos
        assert version_realization_pos < frequency_pos

    def test_output_file_template_no_whitespace(self):
        """Test that output_file_template contains no whitespace characters."""
        file_info = RegionalModelFileInfo()
        result = file_info.output_file_template
        assert ' ' not in result
        assert '\t' not in result
        assert '\n' not in result
        assert '\r' not in result
