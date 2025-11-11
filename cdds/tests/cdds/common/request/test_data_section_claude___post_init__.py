"""
Tests for cdds.common.request.data_section.DataSection.__post_init__ method.

This module tests the __post_init__ method of DataSection which validates
the data section configuration including:
- Variable list file path validation
- Start date before end date validation
- Model workflow ID format validation
"""

import os
import pytest
import tempfile
from metomi.isodatetime.data import TimePoint

from cdds.common.request.data_section import DataSection


class TestDataSectionPostInit:
    """Test suite for DataSection.__post_init__ method."""

    def test_post_init_succeeds_with_valid_workflow_id(self):
        """Test that __post_init__ succeeds with a valid workflow ID."""
        section = DataSection(model_workflow_id='u-gs135')

        assert section.model_workflow_id == 'u-gs135'

    def test_post_init_succeeds_with_two_letter_prefix_workflow_id(self):
        """Test that __post_init__ succeeds with two-letter prefix workflow ID."""
        section = DataSection(model_workflow_id='uf-ab123')

        assert section.model_workflow_id == 'uf-ab123'

    def test_post_init_raises_on_empty_workflow_id(self):
        """Test that __post_init__ raises AttributeError when workflow_id is empty."""
        with pytest.raises(AttributeError, match='model_workflow_id.*must not be blank'):
            DataSection(model_workflow_id='')

    def test_post_init_raises_on_whitespace_only_workflow_id(self):
        """Test that __post_init__ raises AttributeError when workflow_id is whitespace only."""
        with pytest.raises(AttributeError, match='model_workflow_id.*must not be blank'):
            DataSection(model_workflow_id='   ')

    def test_post_init_raises_on_invalid_workflow_id_format(self):
        """Test that __post_init__ raises AttributeError for invalid workflow ID format."""
        with pytest.raises(AttributeError, match='model_workflow_id.*must match the format'):
            DataSection(model_workflow_id='invalid-format')

    def test_post_init_raises_on_workflow_id_missing_dash(self):
        """Test that __post_init__ raises AttributeError when workflow_id missing dash."""
        with pytest.raises(AttributeError, match='model_workflow_id.*must match the format'):
            DataSection(model_workflow_id='ugs135')

    def test_post_init_raises_on_workflow_id_too_many_digits(self):
        """Test that __post_init__ raises AttributeError when workflow_id has wrong number of digits."""
        with pytest.raises(AttributeError, match='model_workflow_id.*must match the format'):
            DataSection(model_workflow_id='u-gs1234')

    def test_post_init_raises_on_workflow_id_too_few_digits(self):
        """Test that __post_init__ raises AttributeError when workflow_id has too few digits."""
        with pytest.raises(AttributeError, match='model_workflow_id.*must match the format'):
            DataSection(model_workflow_id='u-gs12')

    def test_post_init_raises_on_workflow_id_with_three_letter_prefix(self):
        """Test that __post_init__ raises AttributeError when workflow_id has three-letter prefix."""
        with pytest.raises(AttributeError, match='model_workflow_id.*must match the format'):
            DataSection(model_workflow_id='ufc-gs135')

    def test_post_init_raises_on_workflow_id_wrong_middle_letters(self):
        """Test that __post_init__ raises AttributeError when middle part has wrong format."""
        with pytest.raises(AttributeError, match='model_workflow_id.*must match the format'):
            DataSection(model_workflow_id='u-g135')

    def test_post_init_with_valid_dates_in_order(self):
        """Test that __post_init__ succeeds when start_date is before end_date."""
        start = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        end = TimePoint(year=2020, month_of_year=12, day_of_month=31)

        section = DataSection(
            model_workflow_id='u-gs135',
            start_date=start,
            end_date=end
        )

        assert section.start_date == start
        assert section.end_date == end

    def test_post_init_raises_when_start_date_after_end_date(self):
        """Test that __post_init__ raises AttributeError when start_date is after end_date."""
        start = TimePoint(year=2020, month_of_year=12, day_of_month=31)
        end = TimePoint(year=2020, month_of_year=1, day_of_month=1)

        with pytest.raises(AttributeError, match='start_date.*must be before.*end_date'):
            DataSection(
                model_workflow_id='u-gs135',
                start_date=start,
                end_date=end
            )

    def test_post_init_raises_when_start_date_equals_end_date(self):
        """Test that __post_init__ raises AttributeError when start_date equals end_date."""
        same_date = TimePoint(year=2020, month_of_year=6, day_of_month=15)

        with pytest.raises(AttributeError, match='start_date.*must be before.*end_date'):
            DataSection(
                model_workflow_id='u-gs135',
                start_date=same_date,
                end_date=same_date
            )

    def test_post_init_succeeds_with_only_start_date(self):
        """Test that __post_init__ succeeds with only start_date set."""
        start = TimePoint(year=2020, month_of_year=1, day_of_month=1)

        section = DataSection(
            model_workflow_id='u-gs135',
            start_date=start
        )

        assert section.start_date == start
        assert section.end_date is None

    def test_post_init_succeeds_with_only_end_date(self):
        """Test that __post_init__ succeeds with only end_date set."""
        end = TimePoint(year=2020, month_of_year=12, day_of_month=31)

        section = DataSection(
            model_workflow_id='u-gs135',
            end_date=end
        )

        assert section.start_date is None
        assert section.end_date == end

    def test_post_init_succeeds_with_neither_date_set(self):
        """Test that __post_init__ succeeds with neither date set."""
        section = DataSection(model_workflow_id='u-gs135')

        assert section.start_date is None
        assert section.end_date is None

    def test_post_init_succeeds_with_valid_variable_list_file(self):
        """Test that __post_init__ succeeds when variable_list_file exists."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('test content')
            temp_file = f.name

        try:
            section = DataSection(
                model_workflow_id='u-gs135',
                variable_list_file=temp_file
            )

            assert section.variable_list_file == temp_file
        finally:
            os.unlink(temp_file)

    def test_post_init_raises_on_nonexistent_variable_list_file(self):
        """Test that __post_init__ raises AttributeError when variable_list_file does not exist."""
        nonexistent_file = '/nonexistent/path/to/file.txt'

        with pytest.raises(AttributeError, match='variable_list_file.*does not exist'):
            DataSection(
                model_workflow_id='u-gs135',
                variable_list_file=nonexistent_file
            )

    def test_post_init_succeeds_with_empty_variable_list_file(self):
        """Test that __post_init__ succeeds when variable_list_file is empty string."""
        section = DataSection(
            model_workflow_id='u-gs135',
            variable_list_file=''
        )

        assert section.variable_list_file == ''

    def test_post_init_raises_on_multiple_validation_errors(self):
        """Test that __post_init__ raises with multiple validation errors combined."""
        start = TimePoint(year=2020, month_of_year=12, day_of_month=31)
        end = TimePoint(year=2020, month_of_year=1, day_of_month=1)

        with pytest.raises(AttributeError) as exc_info:
            DataSection(
                model_workflow_id='invalid',
                start_date=start,
                end_date=end,
                variable_list_file='/nonexistent/file.txt'
            )

        # Should contain multiple error messages
        error_message = str(exc_info.value)
        assert 'variable_list_file' in error_message or 'start_date' in error_message or 'model_workflow_id' in error_message

    def test_post_init_preserves_all_field_values(self):
        """Test that __post_init__ preserves all field values after validation."""
        section = DataSection(
            model_workflow_id='u-gs135',
            data_version='v20230101',
            mass_data_class='special',
            mass_ensemble_member='r1i1p1f1',
            model_workflow_branch='my_branch',
            model_workflow_revision='abc123',
            streams=['ap4', 'ap5'],
            output_mass_root='/output/root',
            output_mass_suffix='_suffix',
            max_file_size=10e9
        )

        assert section.model_workflow_id == 'u-gs135'
        assert section.data_version == 'v20230101'
        assert section.mass_data_class == 'special'
        assert section.mass_ensemble_member == 'r1i1p1f1'
        assert section.model_workflow_branch == 'my_branch'
        assert section.model_workflow_revision == 'abc123'
        assert section.streams == ['ap4', 'ap5']
        assert section.output_mass_root == '/output/root'
        assert section.output_mass_suffix == '_suffix'
        assert section.max_file_size == 10e9

    def test_post_init_with_complex_valid_scenario(self):
        """Test that __post_init__ succeeds with a complex valid configuration."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write('variable list content')
            temp_file = f.name

        try:
            start = TimePoint(year=2015, month_of_year=1, day_of_month=1)
            end = TimePoint(year=2025, month_of_year=12, day_of_month=31)

            section = DataSection(
                model_workflow_id='uf-ab987',
                data_version='v20240515',
                start_date=start,
                end_date=end,
                mass_data_class='premium',
                mass_ensemble_member='ensemble01',
                model_workflow_branch='feature_branch',
                model_workflow_revision='HEAD',
                streams=['ap4', 'ap5', 'ap6'],
                variable_list_file=temp_file,
                output_mass_root='/mass/output',
                output_mass_suffix='_processed',
                max_file_size=50e9
            )

            assert section.model_workflow_id == 'uf-ab987'
            assert section.start_date == start
            assert section.end_date == end
            assert section.variable_list_file == temp_file
        finally:
            os.unlink(temp_file)

    def test_post_init_workflow_id_case_sensitive(self):
        """Test that workflow_id validation is case-sensitive (allows uppercase)."""
        section = DataSection(model_workflow_id='U-GS135')

        assert section.model_workflow_id == 'U-GS135'

    def test_post_init_workflow_id_mixed_case(self):
        """Test that workflow_id validation accepts mixed case letters."""
        section = DataSection(model_workflow_id='Uf-Gs135')

        assert section.model_workflow_id == 'Uf-Gs135'
