# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import subprocess
from unittest.mock import patch
from cdds.common.mass import mass_list_files_recursively


class TestMassListFilesRecursively:
    """Tests for mass_list_files_recursively function"""

    def test_simulation_mode_returns_empty_list(self, caplog):
        """Test that simulation mode returns empty list and logs command"""
        import logging
        caplog.set_level(logging.INFO)

        mass_path = "moose:/test/path"

        result = mass_list_files_recursively(mass_path, simulation=True)

        assert result == []
        assert "simulating mass command: moo ls -Rl moose:/test/path" in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_execution_with_no_files(self, mock_run_mass_command):
        """Test successful execution with no files returns empty dict"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = "D moose:/test/path/dir1\nD moose:/test/path/dir2"

        result = mass_list_files_recursively(mass_path, simulation=False)

        assert result == {}
        mock_run_mass_command.assert_called_once_with(['moo', 'ls', '-Rl', mass_path])

    @patch('cdds.common.mass.run_mass_command')
    def test_successful_execution_with_cmip6_nc_file(self, mock_run_mass_command):
        """Test successful execution with a CMIP6 .nc file"""
        mass_path = "moose:/test/path"
        # Path split by '/' needs exactly 17 components: ['', 'moose:', part1, part2, part3, part4, CMIP6, mip, institution, model, experiment, variant, mip_table, variable, grid, status, timestamp, filename]
        # Code does: elems[8].split('/')[6:] to extract [CMIP6, mip, institution, model, experiment, variant, mip_table, variable, grid, status, timestamp, filename] but only unpacks the last 11
        # Actually looking at line 246, it creates dataset_id starting with 'CMIP6', so mip variable contains the activity (ScenarioMIP)
        # elems needs at least 9 elements (0-8)
        file_line = "F f1 f2 f3 12345 f5 f6 f7 moose:/crum/a/b/c/CMIP6/ScenarioMIP/MOHC/HadGEM3-GC31-LL/ssp585/r1i1p1f3/Amon/tas/gn/latest/v20191207/tas_Amon_HadGEM3-GC31-LL_ssp585_r1i1p1f3_gn_201501-204912.nc"
        mock_run_mass_command.return_value = file_line

        result = mass_list_files_recursively(mass_path, simulation=False)

        # Should create a dataset entry
        dataset_id = "CMIP6.ScenarioMIP.MOHC.HadGEM3-GC31-LL.ssp585.r1i1p1f3.Amon.tas.gn"
        assert dataset_id in result
        assert result[dataset_id]['status'] == 'latest'
        assert result[dataset_id]['timestamp'] == 'v20191207'
        assert len(result[dataset_id]['files']) == 1
        assert result[dataset_id]['files'][0]['filename'] == 'tas_Amon_HadGEM3-GC31-LL_ssp585_r1i1p1f3_gn_201501-204912.nc'
        assert result[dataset_id]['files'][0]['filesize'] == '12345'

    @patch('cdds.common.mass.run_mass_command')
    def test_filters_non_nc_files(self, mock_run_mass_command):
        """Test that non-.nc files are filtered out"""
        mass_path = "moose:/test/path"
        # File without .nc extension
        file_line = "F f1 f2 f3 12345 f5 f6 f7 moose:/crum/a/b/c/CMIP6/ScenarioMIP/MOHC/HadGEM3-GC31-LL/ssp585/r1i1p1f3/Amon/tas/gn/latest/v20191207/tas_Amon_HadGEM3-GC31-LL_ssp585_r1i1p1f3_gn_201501-204912.txt"
        mock_run_mass_command.return_value = file_line

        result = mass_list_files_recursively(mass_path, simulation=False)

        # Should not create any dataset entries for non-.nc files
        assert result == {}

    @patch('cdds.common.mass.run_mass_command')
    def test_filters_non_file_records(self, mock_run_mass_command):
        """Test that non-file records (directories) are filtered out"""
        mass_path = "moose:/test/path"
        # Directory line (starts with 'D', not 'F')
        dir_line = "D moose:/test/path/CMIP6/ScenarioMIP/MOHC/HadGEM3-GC31-LL/ssp585/r1i1p1f3/Amon/tas/gn/latest/v20191207"
        mock_run_mass_command.return_value = dir_line

        result = mass_list_files_recursively(mass_path, simulation=False)

        assert result == {}

    @patch('cdds.common.mass.run_mass_command')
    def test_multiple_files_same_dataset(self, mock_run_mass_command):
        """Test multiple files belonging to the same dataset"""
        mass_path = "moose:/test/path"
        file1 = "F f1 f2 f3 10000 f5 f6 f7 moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/tas/gn/latest/v20200101/tas_Amon_HadGEM3_historical_r1i1p1f1_gn_185001-189912.nc"
        file2 = "F f1 f2 f3 20000 f5 f6 f7 moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/tas/gn/latest/v20200101/tas_Amon_HadGEM3_historical_r1i1p1f1_gn_190001-194912.nc"
        mock_run_mass_command.return_value = f"{file1}\n{file2}"

        result = mass_list_files_recursively(mass_path, simulation=False)

        dataset_id = "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f1.Amon.tas.gn"
        assert dataset_id in result
        assert len(result[dataset_id]['files']) == 2
        assert result[dataset_id]['files'][0]['filesize'] == '10000'
        assert result[dataset_id]['files'][1]['filesize'] == '20000'

    @patch('cdds.common.mass.run_mass_command')
    def test_multiple_datasets(self, mock_run_mass_command):
        """Test multiple files belonging to different datasets"""
        mass_path = "moose:/test/path"
        file1 = "F f1 f2 f3 10000 f5 f6 f7 moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/tas/gn/latest/v20200101/tas_Amon_HadGEM3_historical_r1i1p1f1_gn_185001-189912.nc"
        file2 = "F f1 f2 f3 20000 f5 f6 f7 moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/pr/gn/latest/v20200101/pr_Amon_HadGEM3_historical_r1i1p1f1_gn_185001-189912.nc"
        mock_run_mass_command.return_value = f"{file1}\n{file2}"

        result = mass_list_files_recursively(mass_path, simulation=False)

        dataset_id1 = "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f1.Amon.tas.gn"
        dataset_id2 = "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f1.Amon.pr.gn"
        assert dataset_id1 in result
        assert dataset_id2 in result
        assert len(result[dataset_id1]['files']) == 1
        assert len(result[dataset_id2]['files']) == 1

    @patch('cdds.common.mass.run_mass_command')
    def test_called_process_error_returns_empty_dict(self, mock_run_mass_command, caplog):
        """Test that CalledProcessError returns empty dict and logs critical"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        mock_run_mass_command.side_effect = subprocess.CalledProcessError(1, 'moo ls -Rl')

        result = mass_list_files_recursively(mass_path, simulation=False)

        assert result == {}
        assert "Error getting listing of a directory in MASS." in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_runtime_error_is_reraised(self, mock_run_mass_command, caplog):
        """Test that RuntimeError is logged and re-raised"""
        import logging
        caplog.set_level(logging.CRITICAL)

        mass_path = "moose:/test/path"
        error_message = "MASS system unavailable"
        mock_run_mass_command.side_effect = RuntimeError(error_message)

        with pytest.raises(RuntimeError) as excinfo:
            mass_list_files_recursively(mass_path, simulation=False)

        assert str(excinfo.value) == error_message
        assert error_message in caplog.text

    @patch('cdds.common.mass.run_mass_command')
    def test_empty_stdout_returns_empty_dict(self, mock_run_mass_command):
        """Test that empty stdout returns empty dict"""
        mass_path = "moose:/test/path"
        mock_run_mass_command.return_value = ""

        result = mass_list_files_recursively(mass_path, simulation=False)

        assert result == {}

    @patch('cdds.common.mass.run_mass_command')
    def test_parses_filesize_correctly(self, mock_run_mass_command):
        """Test that filesize is extracted from the correct position"""
        mass_path = "moose:/test/path"
        # The filesize should be at index 4 in the split line
        file_line = "F field1 field2 field3 999999 field5 field6 field7 moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/tas/gn/latest/v20200101/tas_file.nc"
        mock_run_mass_command.return_value = file_line

        result = mass_list_files_recursively(mass_path, simulation=False)

        dataset_id = "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f1.Amon.tas.gn"
        assert result[dataset_id]['files'][0]['filesize'] == '999999'

    @patch('cdds.common.mass.run_mass_command')
    def test_parses_mass_path_correctly(self, mock_run_mass_command):
        """Test that mass_path is extracted correctly"""
        mass_path = "moose:/test/path"
        full_path = "moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/tas/gn/latest/v20200101/tas_file.nc"
        file_line = f"F f1 f2 f3 12345 f5 f6 f7 {full_path}"
        mock_run_mass_command.return_value = file_line

        result = mass_list_files_recursively(mass_path, simulation=False)

        dataset_id = "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f1.Amon.tas.gn"
        assert result[dataset_id]['files'][0]['mass_path'] == full_path

    @patch('cdds.common.mass.run_mass_command')
    def test_mixed_file_and_directory_output(self, mock_run_mass_command):
        """Test output with mixed file and directory records"""
        mass_path = "moose:/test/path"
        output = """D moose:/crum/a/b/c/CMIP6/CMIP/MOHC
F f1 f2 f3 12345 f5 f6 f7 moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/tas/gn/latest/v20200101/tas_file.nc
D moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3
F f1 f2 f3 54321 f5 f6 f7 moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/pr/gn/latest/v20200101/pr_file.nc"""
        mock_run_mass_command.return_value = output

        result = mass_list_files_recursively(mass_path, simulation=False)

        # Should only process F records
        assert len(result) == 2
        assert "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f1.Amon.tas.gn" in result
        assert "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f1.Amon.pr.gn" in result

    @patch('cdds.common.mass.run_mass_command')
    def test_path_splitting_extracts_correct_components(self, mock_run_mass_command):
        """Test that path components are extracted correctly from index 6 onwards"""
        mass_path = "moose:/test/path"
        # Path structure: need exactly 17 parts: ['', 'moose:', prefix3, prefix4, prefix5, prefix6, CMIP6, mip, institution, model, experiment, variant, mip_table, variable, grid, status, timestamp, filename]
        file_line = "F f1 f2 f3 12345 f5 f6 f7 moose:/prefix/part/more/parts/CMIP6/ScenarioMIP/NOAA/GFDL-ESM4/ssp245/r2i1p1f1/day/pr/gr1/v2/v20230101/pr_day_GFDL-ESM4_ssp245_r2i1p1f1_gr1_20500101-21001231.nc"
        mock_run_mass_command.return_value = file_line

        result = mass_list_files_recursively(mass_path, simulation=False)

        dataset_id = "CMIP6.ScenarioMIP.NOAA.GFDL-ESM4.ssp245.r2i1p1f1.day.pr.gr1"
        assert dataset_id in result
        assert result[dataset_id]['status'] == 'v2'
        assert result[dataset_id]['timestamp'] == 'v20230101'

    @patch('cdds.common.mass.run_mass_command')
    def test_empty_lines_are_filtered(self, mock_run_mass_command):
        """Test that empty lines in output are filtered out"""
        mass_path = "moose:/test/path"
        output = """F f1 f2 f3 12345 f5 f6 f7 moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/tas/gn/latest/v20200101/tas_file.nc

F f1 f2 f3 54321 f5 f6 f7 moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/pr/gn/latest/v20200101/pr_file.nc
"""
        mock_run_mass_command.return_value = output

        result = mass_list_files_recursively(mass_path, simulation=False)

        # Should process both F records despite empty lines
        assert len(result) == 2

    @patch('cdds.common.mass.run_mass_command')
    def test_dataset_metadata_preserved_across_files(self, mock_run_mass_command):
        """Test that when multiple files are added to same dataset, status and timestamp are preserved"""
        mass_path = "moose:/test/path"
        file1 = "F f1 f2 f3 10000 f5 f6 f7 moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/tas/gn/latest/v20200101/tas_file1.nc"
        file2 = "F f1 f2 f3 20000 f5 f6 f7 moose:/crum/a/b/c/CMIP6/CMIP/MOHC/HadGEM3/historical/r1i1p1f1/Amon/tas/gn/latest/v20200101/tas_file2.nc"
        mock_run_mass_command.return_value = f"{file1}\n{file2}"

        result = mass_list_files_recursively(mass_path, simulation=False)

        dataset_id = "CMIP6.CMIP.MOHC.HadGEM3.historical.r1i1p1f1.Amon.tas.gn"
        # Status and timestamp should be from the first file (not overwritten)
        assert result[dataset_id]['status'] == 'latest'
        assert result[dataset_id]['timestamp'] == 'v20200101'
        assert len(result[dataset_id]['files']) == 2
