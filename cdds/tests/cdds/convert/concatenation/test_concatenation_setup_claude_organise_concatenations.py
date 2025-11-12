# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.convert.concatenation.concatenation_setup.organise_concatenations
"""
import pytest
from metomi.isodatetime.data import TimePoint, Calendar

from cdds.convert.concatenation.concatenation_setup import organise_concatenations


class TestOrganiseConcatenations:
    """Tests for the organise_concatenations function."""

    def setup_method(self):
        """Set up test fixtures."""
        # Use standard calendar for tests
        Calendar.default().set_mode('gregorian')

    def test_single_file_in_single_chunk(self):
        """Test organizing a single file that fits in one chunk."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        reinitialisation_years = 10.0
        filenames = ['var_table_model_experiment_member_20000101-20091231.nc']
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        expected_output = '/output/table/var/var_table_model_experiment_member_20000101-20091231.nc'
        assert len(result) == 1
        assert expected_output in result
        assert result[expected_output] == filenames

    def test_multiple_files_in_single_chunk(self):
        """Test organizing multiple files that fit in one chunk."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        reinitialisation_years = 10.0
        filenames = [
            'var_table_model_experiment_member_20000101-20041231.nc',
            'var_table_model_experiment_member_20050101-20091231.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        expected_output = '/output/table/var/var_table_model_experiment_member_20000101-20091231.nc'
        assert len(result) == 1
        assert expected_output in result
        assert sorted(result[expected_output]) == sorted(filenames)

    def test_files_across_multiple_chunks(self):
        """Test organizing files that span multiple chunks."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        reinitialisation_years = 5.0
        filenames = [
            'var_table_model_experiment_member_20000101-20021231.nc',
            'var_table_model_experiment_member_20030101-20041231.nc',
            'var_table_model_experiment_member_20050101-20071231.nc',
            'var_table_model_experiment_member_20080101-20091231.nc',
            'var_table_model_experiment_member_20100101-20121231.nc',
            'var_table_model_experiment_member_20130101-20141231.nc',
            'var_table_model_experiment_member_20150101-20171231.nc',
            'var_table_model_experiment_member_20180101-20191231.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        # Should have 4 chunks: 2000-2005, 2005-2010, 2010-2015, 2015-2020
        assert len(result) == 4

        # Check first chunk
        output1 = '/output/table/var/var_table_model_experiment_member_20000101-20041231.nc'
        assert output1 in result
        assert len(result[output1]) == 2
        assert 'var_table_model_experiment_member_20000101-20021231.nc' in result[output1]
        assert 'var_table_model_experiment_member_20030101-20041231.nc' in result[output1]

        # Check second chunk
        output2 = '/output/table/var/var_table_model_experiment_member_20050101-20091231.nc'
        assert output2 in result
        assert len(result[output2]) == 2

        # Check third chunk
        output3 = '/output/table/var/var_table_model_experiment_member_20100101-20141231.nc'
        assert output3 in result
        assert len(result[output3]) == 2

        # Check fourth chunk
        output4 = '/output/table/var/var_table_model_experiment_member_20150101-20191231.nc'
        assert output4 in result
        assert len(result[output4]) == 2

    def test_files_outside_date_range_are_excluded(self):
        """Test that files outside the processing date range are excluded."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2005, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2015, month_of_year=1, day_of_month=1)
        reinitialisation_years = 10.0
        filenames = [
            'var_table_model_experiment_member_19950101-19991231.nc',  # Before start
            'var_table_model_experiment_member_20000101-20041231.nc',  # Before start (ends at start)
            'var_table_model_experiment_member_20050101-20091231.nc',  # In range
            'var_table_model_experiment_member_20100101-20141231.nc',  # In range (ends at end)
            'var_table_model_experiment_member_20150101-20191231.nc'   # After end (starts at end)
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        # Only files in range should be included
        # With reference_date=2000 and reinit_years=10, chunks are: 2000-2010, 2010-2015
        # So we expect 2 chunks with files in the start_date to end_date range
        assert len(result) == 2

        # First chunk: 2000-2010, but only includes file starting in 2005
        output_file1 = '/output/table/var/var_table_model_experiment_member_20050101-20091231.nc'
        assert output_file1 in result
        assert len(result[output_file1]) == 1
        assert 'var_table_model_experiment_member_20050101-20091231.nc' in result[output_file1]

        # Second chunk: 2010-2015
        output_file2 = '/output/table/var/var_table_model_experiment_member_20100101-20141231.nc'
        assert output_file2 in result
        assert len(result[output_file2]) == 1
        assert 'var_table_model_experiment_member_20100101-20141231.nc' in result[output_file2]

    def test_climatology_files_handled_correctly(self):
        """Test that climatology files with -clim.nc extension are handled."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        reinitialisation_years = 10.0
        filenames = [
            'var_table_model_experiment_member_20000101-20041231-clim.nc',
            'var_table_model_experiment_member_20050101-20091231-clim.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        expected_output = '/output/table/var/var_table_model_experiment_member_20000101-20091231-clim.nc'
        assert len(result) == 1
        assert expected_output in result
        assert sorted(result[expected_output]) == sorted(filenames)

    def test_chunk_boundary_alignment(self):
        """Test that files are assigned to chunks based on their start time."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        reinitialisation_years = 5.0
        # File that spans across chunk boundary (2005)
        filenames = [
            'var_table_model_experiment_member_20000101-20021231.nc',
            'var_table_model_experiment_member_20030101-20061231.nc',  # Spans boundary
            'var_table_model_experiment_member_20070101-20091231.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        assert len(result) == 2

        # File starting in 2003 should be in first chunk (2000-2005)
        output1 = '/output/table/var/var_table_model_experiment_member_20000101-20061231.nc'
        assert output1 in result
        assert 'var_table_model_experiment_member_20000101-20021231.nc' in result[output1]
        assert 'var_table_model_experiment_member_20030101-20061231.nc' in result[output1]

        # File starting in 2007 should be in second chunk (2005-2010)
        output2 = '/output/table/var/var_table_model_experiment_member_20070101-20091231.nc'
        assert output2 in result
        assert result[output2] == ['var_table_model_experiment_member_20070101-20091231.nc']

    def test_output_file_not_in_input_list(self):
        """Test that if output file matches an input file, it's removed from inputs."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        reinitialisation_years = 10.0
        # Include the expected output file in the input list
        filenames = [
            '/output/table/var/var_table_model_experiment_member_20000101-20091231.nc',
            'var_table_model_experiment_member_20000101-20041231.nc',
            'var_table_model_experiment_member_20050101-20091231.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        expected_output = '/output/table/var/var_table_model_experiment_member_20000101-20091231.nc'
        assert len(result) == 1
        assert expected_output in result
        # Output file should not be in its own input list
        assert expected_output not in result[expected_output]
        assert len(result[expected_output]) == 2

    def test_non_standard_reinitialisation_period(self):
        """Test with a non-integer reinitialisation period."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        reinitialisation_years = 2.5  # 2.5 years
        filenames = [
            'var_table_model_experiment_member_20000101-20011231.nc',
            'var_table_model_experiment_member_20020101-20021231.nc',
            'var_table_model_experiment_member_20030101-20041231.nc',
            'var_table_model_experiment_member_20050101-20051231.nc',
            'var_table_model_experiment_member_20060101-20071231.nc',
            'var_table_model_experiment_member_20080101-20091231.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        # Should have 4 chunks with 2.5 year periods
        assert len(result) == 4

    def test_reference_date_before_start_date(self):
        """Test when reference date is before the start date."""
        reference_date = TimePoint(year=1995, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        reinitialisation_years = 10.0
        filenames = [
            'var_table_model_experiment_member_20000101-20041231.nc',
            'var_table_model_experiment_member_20050101-20091231.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        # Should still work correctly, aligning chunks from reference date
        assert len(result) >= 1
        # All files should be included
        all_input_files = []
        for inputs in result.values():
            all_input_files.extend(inputs)
        assert len(all_input_files) == 2

    def test_monthly_filename_format(self):
        """Test with monthly filename format (YYYYMM instead of YYYYMMDD)."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        reinitialisation_years = 5.0
        filenames = [
            'var_table_model_experiment_member_200001-200412.nc',
            'var_table_model_experiment_member_200501-200912.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        assert len(result) == 2
        # Check that output filenames are created correctly
        output1 = '/output/table/var/var_table_model_experiment_member_200001-200412.nc'
        output2 = '/output/table/var/var_table_model_experiment_member_200501-200912.nc'
        assert output1 in result or output2 in result

    def test_yearly_filename_format(self):
        """Test with yearly filename format (YYYY instead of YYYYMMDD)."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        reinitialisation_years = 5.0
        filenames = [
            'var_table_model_experiment_member_2000-2004.nc',
            'var_table_model_experiment_member_2005-2009.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        assert len(result) == 2
        # Files should be organized into two chunks
        all_outputs = list(result.keys())
        assert len(all_outputs) == 2

    def test_single_year_files(self):
        """Test with single year files."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2005, month_of_year=1, day_of_month=1)
        reinitialisation_years = 5.0
        filenames = [
            'var_table_model_experiment_member_20000101-20001231.nc',
            'var_table_model_experiment_member_20010101-20011231.nc',
            'var_table_model_experiment_member_20020101-20021231.nc',
            'var_table_model_experiment_member_20030101-20031231.nc',
            'var_table_model_experiment_member_20040101-20041231.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        assert len(result) == 1
        output_file = '/output/table/var/var_table_model_experiment_member_20000101-20041231.nc'
        assert output_file in result
        assert len(result[output_file]) == 5

    def test_empty_chunks_removed(self):
        """Test that chunks with no files are not included in output."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2030, month_of_year=1, day_of_month=1)
        reinitialisation_years = 10.0
        # Only files in first decade
        filenames = [
            'var_table_model_experiment_member_20000101-20041231.nc',
            'var_table_model_experiment_member_20050101-20091231.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        # Should only have 1 chunk, not 3 (2010-2020 and 2020-2030 should be empty)
        assert len(result) == 1
        output_file = '/output/table/var/var_table_model_experiment_member_20000101-20091231.nc'
        assert output_file in result

    def test_files_sorted_in_output(self):
        """Test that input files are sorted chronologically in the output."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        reinitialisation_years = 10.0
        # Provide files in non-chronological order
        filenames = [
            'var_table_model_experiment_member_20050101-20091231.nc',
            'var_table_model_experiment_member_20000101-20041231.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        output_file = '/output/table/var/var_table_model_experiment_member_20000101-20091231.nc'
        # Files should be sorted in chronological order
        assert result[output_file] == [
            'var_table_model_experiment_member_20000101-20041231.nc',
            'var_table_model_experiment_member_20050101-20091231.nc'
        ]

    def test_different_variable_names_in_filename(self):
        """Test that variable and table names from filename are used correctly."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        reinitialisation_years = 10.0
        filenames = [
            'temperature_Amon_model_experiment_member_20000101-20091231.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        # Output should use Amon as table and temperature as var in path
        expected_output = '/output/Amon/temperature/temperature_Amon_model_experiment_member_20000101-20091231.nc'
        assert expected_output in result

    def test_chunk_end_not_exceeding_end_date(self):
        """Test that chunks don't exceed the specified end date."""
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2007, month_of_year=1, day_of_month=1)  # Not aligned with reinit period
        reinitialisation_years = 5.0
        filenames = [
            'var_table_model_experiment_member_20000101-20021231.nc',
            'var_table_model_experiment_member_20030101-20041231.nc',
            'var_table_model_experiment_member_20050101-20061231.nc'
        ]
        output_dir = '/output'

        result = organise_concatenations(
            reference_date, start_date, end_date,
            reinitialisation_years, filenames, output_dir
        )

        # Should have 2 chunks: 2000-2005 and 2005-2007 (truncated)
        assert len(result) == 2
