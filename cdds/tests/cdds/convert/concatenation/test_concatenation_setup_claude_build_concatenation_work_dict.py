# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict
"""
import pytest
from unittest.mock import Mock, patch
from metomi.isodatetime.data import TimePoint, Calendar

from cdds.convert.concatenation.concatenation_setup import build_concatenation_work_dict


class TestBuildConcatenationWorkDict:
    """Tests for the build_concatenation_work_dict function."""

    def setup_method(self):
        """Set up test fixtures."""
        Calendar.default().set_mode('gregorian')

    def _create_mock_functions(self, file_lists, reinit_period, concat_work_dicts):
        """
        Helper to create mock functions for the dependencies.

        Since build_concatenation_work_dict orchestrates calls to multiple
        other functions (list_cmor_files, get_reinitialisation_period,
        organise_concatenations), we need to mock these dependencies.
        There is no way to test this orchestration function without mocking
        because it requires:
        1. Filesystem access to list files
        2. NetCDF file reading for reinitialisation period
        3. Complex date-based file organization

        The core logic being tested is:
        - Iterating over available variables
        - Creating correct filename patterns
        - Calling dependencies with correct parameters
        - Merging results from multiple variables
        """
        return file_lists, reinit_period, concat_work_dicts

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_returns_dict(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test that function returns a dictionary."""
        available_variables = {('Amon', 'tas')}
        config = {'staging_location': '/input', 'output_location': '/output', 'recursive': False}
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        model_id = 'model1'

        mock_list_files.return_value = ['/input/Amon_tas_file1.nc']
        mock_get_reinit.return_value = 10.0
        mock_organise.return_value = {'/output/file1.nc': ['/input/file1.nc']}

        result = build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )

        assert isinstance(result, dict)

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_single_variable(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test with a single variable."""
        available_variables = {('Amon', 'tas')}
        config = {'staging_location': '/input', 'output_location': '/output', 'recursive': False}
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        model_id = 'model1'

        mock_list_files.return_value = ['/input/Amon_tas_file1.nc']
        mock_get_reinit.return_value = 10.0
        expected_work = {'/output/Amon/tas/output.nc': ['/input/Amon_tas_file1.nc']}
        mock_organise.return_value = expected_work

        result = build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )

        assert result == expected_work

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_multiple_variables(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test with multiple variables."""
        available_variables = {('Amon', 'tas'), ('Omon', 'tos')}
        config = {'staging_location': '/input', 'output_location': '/output', 'recursive': False}
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        model_id = 'model1'

        # Different files for each variable
        def list_files_side_effect(location, pattern, recursive):
            if 'Amon_tas' in pattern:
                return ['/input/Amon_tas_file1.nc']
            elif 'Omon_tos' in pattern:
                return ['/input/Omon_tos_file1.nc']
            return []

        mock_list_files.side_effect = list_files_side_effect
        mock_get_reinit.return_value = 10.0

        # Different work for each variable
        def organise_side_effect(ref_date, start, end, reinit, files, output_dir):
            if 'tas' in files[0]:
                return {'/output/Amon/tas/output.nc': files}
            elif 'tos' in files[0]:
                return {'/output/Omon/tos/output.nc': files}
            return {}

        mock_organise.side_effect = organise_side_effect

        result = build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )

        # Should have work for both variables
        assert len(result) == 2
        assert '/output/Amon/tas/output.nc' in result
        assert '/output/Omon/tos/output.nc' in result

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_calls_list_cmor_files(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test that list_cmor_files is called with correct parameters."""
        available_variables = {('Amon', 'tas')}
        config = {'staging_location': '/input', 'output_location': '/output', 'recursive': True}
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        model_id = 'model1'

        mock_list_files.return_value = ['/input/Amon_tas_file1.nc']
        mock_get_reinit.return_value = 10.0
        mock_organise.return_value = {}

        build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )

        mock_list_files.assert_called_once_with('/input', 'Amon_tas_*', recursive=True)

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_creates_correct_pattern(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test that filename pattern is created correctly from variable facets."""
        test_cases = [
            (('Amon', 'tas'), 'Amon_tas_*'),
            (('Omon', 'tos'), 'Omon_tos_*'),
            (('day', 'pr'), 'day_pr_*'),
            (('6hrLev', 'psl'), '6hrLev_psl_*'),
        ]

        for variable_facets, expected_pattern in test_cases:
            mock_list_files.reset_mock()
            mock_list_files.return_value = ['/input/file.nc']
            mock_get_reinit.return_value = 10.0
            mock_organise.return_value = {}

            available_variables = {variable_facets}
            config = {'staging_location': '/input', 'output_location': '/output', 'recursive': False}
            reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
            start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
            end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)

            build_concatenation_work_dict(
                available_variables, config, reference_date, start_date, end_date, 'model1'
            )

            mock_list_files.assert_called_once_with('/input', expected_pattern, recursive=False)

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_calls_get_reinitialisation_period(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test that get_reinitialisation_period is called with first file and model_id."""
        available_variables = {('Amon', 'tas')}
        config = {'staging_location': '/input', 'output_location': '/output', 'recursive': False}
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        model_id = 'HadGEM3-GC31-LL'

        first_file = '/input/Amon_tas_file1.nc'
        mock_list_files.return_value = [first_file, '/input/Amon_tas_file2.nc']
        mock_get_reinit.return_value = 10.0
        mock_organise.return_value = {}

        build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )

        mock_get_reinit.assert_called_once_with(first_file, model_id)

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_calls_organise_concatenations(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test that organise_concatenations is called with correct parameters."""
        available_variables = {('Amon', 'tas')}
        config = {'staging_location': '/input', 'output_location': '/output', 'recursive': False}
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2005, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        model_id = 'model1'

        files = ['/input/file1.nc', '/input/file2.nc']
        mock_list_files.return_value = files
        mock_get_reinit.return_value = 5.0
        mock_organise.return_value = {}

        build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )

        mock_organise.assert_called_once_with(
            reference_date, start_date, end_date, 5.0, files, '/output'
        )

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_merges_work_from_multiple_variables(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test that work from multiple variables is merged correctly."""
        available_variables = {('Amon', 'tas'), ('Amon', 'pr'), ('Omon', 'tos')}
        config = {'staging_location': '/input', 'output_location': '/output', 'recursive': False}
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        model_id = 'model1'

        mock_list_files.return_value = ['/input/file.nc']
        mock_get_reinit.return_value = 10.0

        # Each variable produces different work
        work_items = [
            {'/output/tas_output.nc': ['/input/tas_file.nc']},
            {'/output/pr_output.nc': ['/input/pr_file.nc']},
            {'/output/tos_output.nc': ['/input/tos_file.nc']},
        ]
        mock_organise.side_effect = work_items

        result = build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )

        # All work should be merged
        assert len(result) == 3
        assert '/output/tas_output.nc' in result
        assert '/output/pr_output.nc' in result
        assert '/output/tos_output.nc' in result

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_empty_variables_set(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test with empty available_variables set."""
        available_variables = set()
        config = {'staging_location': '/input', 'output_location': '/output', 'recursive': False}
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        model_id = 'model1'

        result = build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )

        assert result == {}
        mock_list_files.assert_not_called()
        mock_get_reinit.assert_not_called()
        mock_organise.assert_not_called()

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_uses_config_recursive(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test that recursive parameter from config is passed correctly."""
        available_variables = {('Amon', 'tas')}
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        model_id = 'model1'

        mock_list_files.return_value = ['/input/file.nc']
        mock_get_reinit.return_value = 10.0
        mock_organise.return_value = {}

        # Test with recursive=True
        config = {'staging_location': '/input', 'output_location': '/output', 'recursive': True}
        build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )
        assert mock_list_files.call_args[1]['recursive'] is True

        # Test with recursive=False
        mock_list_files.reset_mock()
        config = {'staging_location': '/input', 'output_location': '/output', 'recursive': False}
        build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )
        assert mock_list_files.call_args[1]['recursive'] is False

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_uses_config_locations(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test that staging_location and output_location from config are used."""
        available_variables = {('Amon', 'tas')}
        config = {
            'staging_location': '/custom/input/path',
            'output_location': '/custom/output/path',
            'recursive': False
        }
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2010, month_of_year=1, day_of_month=1)
        model_id = 'model1'

        mock_list_files.return_value = ['/input/file.nc']
        mock_get_reinit.return_value = 10.0
        mock_organise.return_value = {}

        build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )

        # Check staging_location used in list_cmor_files
        assert mock_list_files.call_args[0][0] == '/custom/input/path'
        # Check output_location used in organise_concatenations
        assert mock_organise.call_args[0][5] == '/custom/output/path'

    @patch('cdds.convert.concatenation.concatenation_setup.organise_concatenations')
    @patch('cdds.convert.concatenation.concatenation_setup.get_reinitialisation_period')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    def test_build_concatenation_work_dict_integration_flow(
        self, mock_list_files, mock_get_reinit, mock_organise
    ):
        """Test the complete integration flow."""
        available_variables = {('Amon', 'tas'), ('Omon', 'tos')}
        config = {
            'staging_location': '/data/input',
            'output_location': '/data/output',
            'recursive': True
        }
        reference_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        start_date = TimePoint(year=2000, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        model_id = 'HadGEM3-GC31-LL'

        # Setup mocks for complete flow
        def list_files_side_effect(location, pattern, recursive):
            if 'tas' in pattern:
                return ['/data/input/Amon/tas/file1.nc', '/data/input/Amon/tas/file2.nc']
            else:
                return ['/data/input/Omon/tos/file1.nc']

        mock_list_files.side_effect = list_files_side_effect
        mock_get_reinit.return_value = 10.0

        def organise_side_effect(ref_date, start, end, reinit, files, output_dir):
            if 'tas' in files[0]:
                return {
                    '/data/output/Amon/tas/tas_output1.nc': files[:1],
                    '/data/output/Amon/tas/tas_output2.nc': files[1:]
                }
            else:
                return {'/data/output/Omon/tos/tos_output.nc': files}

        mock_organise.side_effect = organise_side_effect

        result = build_concatenation_work_dict(
            available_variables, config, reference_date, start_date, end_date, model_id
        )

        # Verify complete flow
        assert len(result) == 3
        assert '/data/output/Amon/tas/tas_output1.nc' in result
        assert '/data/output/Amon/tas/tas_output2.nc' in result
        assert '/data/output/Omon/tos/tos_output.nc' in result
        assert mock_list_files.call_count == 2
        assert mock_get_reinit.call_count == 2
        assert mock_organise.call_count == 2
