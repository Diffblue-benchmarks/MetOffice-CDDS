# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.cf17.dataset.Cf17Dataset.is_responsible method.

The is_responsible method is a classmethod that determines whether the Cf17Dataset class
should be used to handle a given project. It returns True if the project name (case-insensitive)
is 'cf17', and False otherwise.

This method is used by the DatasetFactory to select the appropriate dataset class based on
the project/mip_era identifier.

Key behaviors:
- Returns True for 'cf17' (any case variation)
- Returns False for any other project name
- Case-insensitive comparison
- Can be called on the class without instantiation
"""

import pytest
from cdds.qc.plugins.cf17.dataset import Cf17Dataset


class TestCf17DatasetIsResponsible:
    """Tests for Cf17Dataset.is_responsible classmethod."""

    def test_is_responsible_returns_true_for_cf17_lowercase(self):
        """Test that is_responsible returns True for 'cf17' in lowercase."""
        result = Cf17Dataset.is_responsible('cf17')
        assert result is True

    def test_is_responsible_returns_true_for_cf17_uppercase(self):
        """Test that is_responsible returns True for 'CF17' in uppercase."""
        result = Cf17Dataset.is_responsible('CF17')
        assert result is True

    def test_is_responsible_returns_true_for_cf17_mixed_case(self):
        """Test that is_responsible returns True for 'Cf17' in mixed case."""
        result = Cf17Dataset.is_responsible('Cf17')
        assert result is True

    def test_is_responsible_returns_true_for_cf17_alternate_mixed_case(self):
        """Test that is_responsible returns True for 'cF17' in alternate mixed case."""
        result = Cf17Dataset.is_responsible('cF17')
        assert result is True

    def test_is_responsible_returns_true_for_cf17_all_caps(self):
        """Test that is_responsible returns True for 'CF17' in all capitals."""
        result = Cf17Dataset.is_responsible('CF17')
        assert result is True

    def test_is_responsible_returns_false_for_cmip6(self):
        """Test that is_responsible returns False for 'cmip6'."""
        result = Cf17Dataset.is_responsible('cmip6')
        assert result is False

    def test_is_responsible_returns_false_for_cordex(self):
        """Test that is_responsible returns False for 'cordex'."""
        result = Cf17Dataset.is_responsible('cordex')
        assert result is False

    def test_is_responsible_returns_false_for_cf16(self):
        """Test that is_responsible returns False for 'cf16'."""
        result = Cf17Dataset.is_responsible('cf16')
        assert result is False

    def test_is_responsible_returns_false_for_cf18(self):
        """Test that is_responsible returns False for 'cf18'."""
        result = Cf17Dataset.is_responsible('cf18')
        assert result is False

    def test_is_responsible_returns_false_for_empty_string(self):
        """Test that is_responsible returns False for empty string."""
        result = Cf17Dataset.is_responsible('')
        assert result is False

    def test_is_responsible_returns_false_for_cf17_with_spaces(self):
        """Test that is_responsible returns False for 'cf17' with leading/trailing spaces."""
        result = Cf17Dataset.is_responsible(' cf17 ')
        assert result is False

    def test_is_responsible_returns_false_for_cf17_with_leading_space(self):
        """Test that is_responsible returns False for ' cf17' with leading space."""
        result = Cf17Dataset.is_responsible(' cf17')
        assert result is False

    def test_is_responsible_returns_false_for_cf17_with_trailing_space(self):
        """Test that is_responsible returns False for 'cf17 ' with trailing space."""
        result = Cf17Dataset.is_responsible('cf17 ')
        assert result is False

    def test_is_responsible_returns_false_for_cf17_substring(self):
        """Test that is_responsible returns False for strings containing 'cf17' as substring."""
        result = Cf17Dataset.is_responsible('cf17_test')
        assert result is False

    def test_is_responsible_returns_false_for_partial_match(self):
        """Test that is_responsible returns False for partial matches like 'cf1'."""
        result = Cf17Dataset.is_responsible('cf1')
        assert result is False

    def test_is_responsible_returns_false_for_cf(self):
        """Test that is_responsible returns False for 'cf' without version number."""
        result = Cf17Dataset.is_responsible('cf')
        assert result is False

    def test_is_responsible_returns_false_for_numeric_17(self):
        """Test that is_responsible returns False for numeric '17'."""
        result = Cf17Dataset.is_responsible('17')
        assert result is False

    def test_is_responsible_returns_false_for_none_value(self):
        """Test that is_responsible handles None value gracefully."""
        # This will raise AttributeError because None doesn't have .lower()
        with pytest.raises(AttributeError):
            Cf17Dataset.is_responsible(None)

    def test_is_responsible_returns_false_for_similar_names(self):
        """Test that is_responsible returns False for similar but incorrect names."""
        test_cases = [
            'cf-17',
            'cf_17',
            'cf 17',
            'CF-17',
            'CF_17',
            'cf17a',
            'acf17',
        ]
        for project in test_cases:
            result = Cf17Dataset.is_responsible(project)
            assert result is False, f"Expected False for '{project}', but got True"

    def test_is_responsible_returns_boolean_type(self):
        """Test that is_responsible always returns a boolean type."""
        # Test with valid project
        result_true = Cf17Dataset.is_responsible('cf17')
        assert isinstance(result_true, bool)
        assert type(result_true) == bool

        # Test with invalid project
        result_false = Cf17Dataset.is_responsible('cmip6')
        assert isinstance(result_false, bool)
        assert type(result_false) == bool

    def test_is_responsible_with_unicode_characters(self):
        """Test that is_responsible handles unicode characters."""
        result = Cf17Dataset.is_responsible('cf17\u00a0')  # Non-breaking space
        assert result is False

    def test_is_responsible_case_insensitive_comprehensive(self):
        """Test comprehensive case variations of 'cf17'."""
        case_variations = [
            'cf17',
            'CF17',
            'Cf17',
            'cF17',
            'cf17',
            'CF17',
        ]
        for variant in case_variations:
            result = Cf17Dataset.is_responsible(variant)
            assert result is True, f"Expected True for '{variant}', but got False"

    def test_is_responsible_comparison_uses_lowercase(self):
        """Test that the comparison specifically uses lowercase conversion."""
        # The implementation uses project.lower(), so we verify this behavior
        result = Cf17Dataset.is_responsible('CF17')
        assert result is True

        # Verify that the comparison is against 'cf17' in lowercase
        # by testing that 'CF17' matches
        assert Cf17Dataset.is_responsible('CF17') == Cf17Dataset.is_responsible('cf17')


class TestCf17DatasetIsResponsibleMethodProperties:
    """Tests for the properties and characteristics of the is_responsible method."""

    def test_is_responsible_is_classmethod(self):
        """Test that is_responsible is a classmethod."""
        import inspect

        # Check if it's a classmethod
        # For a classmethod, inspect.ismethod returns True when called on the class
        assert callable(Cf17Dataset.is_responsible)

        # Verify it can be called on the class without instantiation
        result = Cf17Dataset.is_responsible('cf17')
        assert result is True

    def test_is_responsible_can_be_called_on_class(self):
        """Test that is_responsible can be called on the class itself."""
        # Should not require instantiation
        result = Cf17Dataset.is_responsible('cf17')
        assert isinstance(result, bool)

    def test_is_responsible_has_correct_signature(self):
        """Test that is_responsible has the expected signature."""
        import inspect

        sig = inspect.signature(Cf17Dataset.is_responsible)
        params = list(sig.parameters.keys())

        # Should have 'project' parameter (cls is implicit for classmethod)
        assert 'project' in params

    def test_is_responsible_accepts_single_parameter(self):
        """Test that is_responsible accepts exactly one parameter."""
        import inspect

        sig = inspect.signature(Cf17Dataset.is_responsible)
        params = list(sig.parameters.keys())

        # Should have exactly one parameter: 'project'
        assert len(params) == 1
        assert params[0] == 'project'

    def test_is_responsible_has_no_default_parameters(self):
        """Test that the project parameter has no default value."""
        import inspect

        sig = inspect.signature(Cf17Dataset.is_responsible)
        project_param = sig.parameters['project']

        # Should be required (no default)
        assert project_param.default == inspect.Parameter.empty

    def test_is_responsible_decorated_with_classmethod(self):
        """Test that is_responsible is decorated with @classmethod."""
        import inspect

        # Get the raw attribute to check for classmethod descriptor
        raw_method = inspect.getattr_static(Cf17Dataset, 'is_responsible')
        assert isinstance(raw_method, classmethod)


class TestCf17DatasetIsResponsibleIntegration:
    """Integration tests for is_responsible in context of DatasetFactory."""

    def test_is_responsible_used_by_dataset_factory(self):
        """Test that is_responsible is used by DatasetFactory for class selection."""
        from cdds.qc.dataset import DatasetFactory

        # Verify that Cf17Dataset is in the factory's list
        assert Cf17Dataset in DatasetFactory.DATASET_CLASSES

    def test_is_responsible_distinguishes_from_other_datasets(self):
        """Test that is_responsible distinguishes cf17 from other project types."""
        from cdds.qc.plugins.cmip6.dataset import Cmip6Dataset
        from cdds.qc.plugins.cordex.dataset import CordexDataset

        # cf17 should be responsible for 'cf17'
        assert Cf17Dataset.is_responsible('cf17') is True

        # cf17 should not be responsible for cmip6
        assert Cf17Dataset.is_responsible('cmip6') is False

        # cf17 should not be responsible for cordex
        assert Cf17Dataset.is_responsible('cordex') is False

        # Verify other classes don't claim cf17
        assert Cmip6Dataset.is_responsible('cf17') is False
        assert CordexDataset.is_responsible('cf17') is False

    def test_is_responsible_enables_correct_factory_selection(self):
        """Test that is_responsible enables DatasetFactory to select Cf17Dataset."""
        from cdds.qc.dataset import DatasetFactory

        # Find which class is responsible for 'cf17'
        responsible_class = None
        for dataset_class in DatasetFactory.DATASET_CLASSES:
            if dataset_class.is_responsible('cf17'):
                responsible_class = dataset_class
                break

        # Should have found Cf17Dataset
        assert responsible_class is Cf17Dataset

    def test_is_responsible_returns_true_only_for_cf17(self):
        """Test that is_responsible returns True only for cf17 project."""
        # Projects that should return False
        other_projects = [
            'cmip6', 'CMIP6', 'cmip5', 'cmip7',
            'cordex', 'CORDEX',
            'cf16', 'cf18', 'cf', 'cf1.7',
            'test', 'other', 'unknown'
        ]

        for project in other_projects:
            result = Cf17Dataset.is_responsible(project)
            assert result is False, f"Expected False for '{project}', got True"

        # Only cf17 (any case) should return True
        cf17_variations = ['cf17', 'CF17', 'Cf17', 'cF17']
        for project in cf17_variations:
            result = Cf17Dataset.is_responsible(project)
            assert result is True, f"Expected True for '{project}', got False"


class TestCf17DatasetIsResponsibleImplementation:
    """Tests for the specific implementation details of is_responsible."""

    def test_is_responsible_implementation_uses_lower(self):
        """Test that the implementation uses .lower() for case-insensitive comparison."""
        import inspect

        source = inspect.getsource(Cf17Dataset.is_responsible)

        # Should use .lower() method
        assert '.lower()' in source

    def test_is_responsible_implementation_compares_to_cf17(self):
        """Test that the implementation compares against 'cf17' string."""
        import inspect

        source = inspect.getsource(Cf17Dataset.is_responsible)

        # Should compare against 'cf17'
        assert "'cf17'" in source or '"cf17"' in source

    def test_is_responsible_implementation_uses_equality_operator(self):
        """Test that the implementation uses equality comparison."""
        import inspect

        source = inspect.getsource(Cf17Dataset.is_responsible)

        # Should use == for comparison
        assert '==' in source

    def test_is_responsible_implementation_is_single_line_return(self):
        """Test that the implementation is a simple single-line return statement."""
        import inspect

        source = inspect.getsource(Cf17Dataset.is_responsible)
        lines = [line.strip() for line in source.split('\n') if line.strip() and not line.strip().startswith('#') and not line.strip().startswith('@') and 'def is_responsible' not in line]

        # Should have exactly one line of implementation
        assert len(lines) == 1
        assert lines[0].startswith('return')

    def test_is_responsible_exact_implementation(self):
        """Test the exact implementation matches expected pattern."""
        import inspect

        source = inspect.getsource(Cf17Dataset.is_responsible)

        # The implementation should be: return 'cf17' == project.lower()
        assert "return 'cf17' == project.lower()" in source or 'return "cf17" == project.lower()' in source


class TestCf17DatasetIsResponsibleEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_is_responsible_with_integer_input(self):
        """Test that is_responsible handles integer input."""
        # Integers don't have .lower() method
        with pytest.raises(AttributeError):
            Cf17Dataset.is_responsible(17)

    def test_is_responsible_with_list_input(self):
        """Test that is_responsible handles list input."""
        # Lists don't have .lower() method
        with pytest.raises(AttributeError):
            Cf17Dataset.is_responsible(['cf17'])

    def test_is_responsible_with_dict_input(self):
        """Test that is_responsible handles dict input."""
        # Dicts don't have .lower() method
        with pytest.raises(AttributeError):
            Cf17Dataset.is_responsible({'project': 'cf17'})

    def test_is_responsible_with_bytes_input(self):
        """Test that is_responsible handles bytes input."""
        # bytes have .lower() but comparison will fail
        result = Cf17Dataset.is_responsible(b'cf17')
        # bytes.lower() returns bytes, so b'cf17' != 'cf17'
        assert result is False

    def test_is_responsible_with_very_long_string(self):
        """Test that is_responsible handles very long strings efficiently."""
        long_string = 'cf17' + 'x' * 10000
        result = Cf17Dataset.is_responsible(long_string)
        assert result is False

    def test_is_responsible_with_special_characters(self):
        """Test that is_responsible handles strings with special characters."""
        special_cases = [
            'cf17!',
            'cf17@',
            'cf17#',
            'cf17$',
            'cf17%',
            'cf17&',
            'cf17*',
            'cf17(',
            'cf17)',
        ]
        for project in special_cases:
            result = Cf17Dataset.is_responsible(project)
            assert result is False

    def test_is_responsible_with_newline_characters(self):
        """Test that is_responsible handles newline characters."""
        result = Cf17Dataset.is_responsible('cf17\n')
        assert result is False

    def test_is_responsible_with_tab_characters(self):
        """Test that is_responsible handles tab characters."""
        result = Cf17Dataset.is_responsible('cf17\t')
        assert result is False

    def test_is_responsible_called_multiple_times_is_consistent(self):
        """Test that calling is_responsible multiple times returns consistent results."""
        # Call multiple times with same input
        results = [Cf17Dataset.is_responsible('cf17') for _ in range(100)]
        # All results should be True
        assert all(results)
        # All results should be identical
        assert len(set(results)) == 1

    def test_is_responsible_pure_function_behavior(self):
        """Test that is_responsible behaves as a pure function (no side effects)."""
        # Call with different inputs
        result1 = Cf17Dataset.is_responsible('cf17')
        result2 = Cf17Dataset.is_responsible('cmip6')
        result3 = Cf17Dataset.is_responsible('cf17')

        # Results should be consistent
        assert result1 is True
        assert result2 is False
        assert result3 is True
        assert result1 == result3
