# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.convert.concatenation.concatenation_setup.concatenation_setup
"""
import os
import pytest
import tempfile
from unittest.mock import Mock, patch, call

from cdds.convert.concatenation.concatenation_setup import concatenation_setup


class TestConcatenationSetup:
    """Tests for the concatenation_setup function."""

    def setup_method(self):
        """Set up test fixtures with temporary directory."""
        self.temp_dir = tempfile.mkdtemp()

    def teardown_method(self):
        """Clean up temporary files and directories."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def _create_config_file(self, config_content):
        """Helper to create a temporary config file."""
        config_path = os.path.join(self.temp_dir, 'test_config.conf')
        with open(config_path, 'w') as f:
            f.write(config_content)
        return config_path

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_calls_configure_logger(
        self, mock_configure_logger, mock_list_files, mock_build_work, mock_write_db
    ):
        """
        Test that configure_logger is called with correct parameters.

        Since concatenation_setup is a high-level orchestration function that
        coordinates multiple subsystems (logging, config, file operations, database),
        we need to mock these dependencies. There is no way to test this function
        without mocking because it requires:
        1. Filesystem access for config and CMOR files
        2. Logger configuration
        3. NetCDF file reading
        4. Database operations

        The core logic being tested is:
        - Proper orchestration of subsystem calls
        - Correct parameter passing between components
        - Proper sequencing of operations
        """
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)
        log_file = os.path.join(self.temp_dir, 'test.log')

        mock_list_files.return_value = []
        mock_build_work.return_value = {}

        concatenation_setup(config_file, log_file, append_log=False)

        mock_configure_logger.assert_called_once_with(log_file, 0, append_log=False)

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_with_append_log_true(
        self, mock_configure_logger, mock_list_files, mock_build_work, mock_write_db
    ):
        """Test that append_log parameter is passed to configure_logger."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)
        log_file = os.path.join(self.temp_dir, 'test.log')

        mock_list_files.return_value = []
        mock_build_work.return_value = {}

        concatenation_setup(config_file, log_file, append_log=True)

        mock_configure_logger.assert_called_once_with(log_file, 0, append_log=True)

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.Calendar')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_sets_calendar_mode(
        self, mock_configure_logger, mock_calendar_class, mock_list_files, mock_build_work, mock_write_db
    ):
        """Test that Calendar mode is set from config."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
calendar=gregorian
"""
        config_file = self._create_config_file(config_content)
        log_file = os.path.join(self.temp_dir, 'test.log')

        mock_calendar = Mock()
        mock_calendar_class.default.return_value = mock_calendar
        mock_list_files.return_value = []
        mock_build_work.return_value = {}

        concatenation_setup(config_file, log_file, append_log=False)

        mock_calendar.set_mode.assert_called_once_with('gregorian')

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_calls_list_cmor_files(
        self, mock_configure_logger, mock_list_files, mock_build_work, mock_write_db
    ):
        """Test that list_cmor_files is called with staging_location and recursive."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/custom/input/path
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
recursive=True
"""
        config_file = self._create_config_file(config_content)
        log_file = os.path.join(self.temp_dir, 'test.log')

        mock_list_files.return_value = []
        mock_build_work.return_value = {}

        concatenation_setup(config_file, log_file, append_log=False)

        mock_list_files.assert_called_once_with('/custom/input/path', '*', recursive=True)

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_extracts_variable_tuples(
        self, mock_configure_logger, mock_list_files, mock_build_work, mock_write_db
    ):
        """Test that variable tuples are extracted from filenames."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)
        log_file = os.path.join(self.temp_dir, 'test.log')

        mock_list_files.return_value = [
            '/input/Amon/tas/tas_Amon_model_exp_r1_20000101-20091231.nc',
            '/input/Omon/tos/tos_Omon_model_exp_r1_20000101-20091231.nc'
        ]
        mock_build_work.return_value = {}

        concatenation_setup(config_file, log_file, append_log=False)

        # Check that build_concatenation_work_dict was called with extracted variables
        call_args = mock_build_work.call_args
        available_variables = call_args[0][0]

        # Should have extracted ('tas', 'Amon', 'model', 'exp', 'r1') and similar
        assert isinstance(available_variables, set)
        assert len(available_variables) == 2

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_calls_build_concatenation_work_dict(
        self, mock_configure_logger, mock_list_files, mock_build_work, mock_write_db
    ):
        """Test that build_concatenation_work_dict is called with correct parameters."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)
        log_file = os.path.join(self.temp_dir, 'test.log')

        mock_list_files.return_value = []
        mock_build_work.return_value = {}

        concatenation_setup(config_file, log_file, append_log=False)

        # Verify build_concatenation_work_dict was called
        assert mock_build_work.called
        call_args = mock_build_work.call_args

        # Check config parameter (index 1)
        config_arg = call_args[0][1]
        assert config_arg['model_id'] == 'HadGEM3-GC31-LL'
        assert config_arg['staging_location'] == '/input'
        assert config_arg['output_location'] == '/output'

        # Check model_id (index 5)
        model_id_arg = call_args[0][5]
        assert model_id_arg == 'HadGEM3-GC31-LL'

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_calls_write_concatenation_work_db(
        self, mock_configure_logger, mock_list_files, mock_build_work, mock_write_db
    ):
        """Test that write_concatenation_work_db is called with work dict and output_file."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=/path/to/concat.db
"""
        config_file = self._create_config_file(config_content)
        log_file = os.path.join(self.temp_dir, 'test.log')

        mock_list_files.return_value = []
        expected_work = {'/output/file.nc': ['/input/file.nc']}
        mock_build_work.return_value = expected_work

        concatenation_setup(config_file, log_file, append_log=False)

        mock_write_db.assert_called_once_with(expected_work, '/path/to/concat.db')

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_date_parsing(
        self, mock_configure_logger, mock_list_files, mock_build_work, mock_write_db
    ):
        """Test that dates are parsed correctly and TimePoints created."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=1850-06-15
start_date=2000-03-20
end_date=2010-09-10
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)
        log_file = os.path.join(self.temp_dir, 'test.log')

        mock_list_files.return_value = []
        mock_build_work.return_value = {}

        concatenation_setup(config_file, log_file, append_log=False)

        # Check that dates were passed to build_concatenation_work_dict
        call_args = mock_build_work.call_args
        reference_date = call_args[0][2]
        start_date = call_args[0][3]
        end_date = call_args[0][4]

        # Should use year only and set to January 1st
        assert reference_date.year == 1850
        assert reference_date.month_of_year == 1
        assert reference_date.day_of_month == 1

        assert start_date.year == 2000
        assert start_date.month_of_year == 1
        assert start_date.day_of_month == 1

        # End date gets +1 year
        assert end_date.year == 2011
        assert end_date.month_of_year == 1
        assert end_date.day_of_month == 1

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_no_files_found(
        self, mock_configure_logger, mock_list_files, mock_build_work, mock_write_db
    ):
        """Test behavior when no CMOR files are found."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)
        log_file = os.path.join(self.temp_dir, 'test.log')

        mock_list_files.return_value = []
        mock_build_work.return_value = {}

        concatenation_setup(config_file, log_file, append_log=False)

        # Should call build_concatenation_work_dict with empty set
        call_args = mock_build_work.call_args
        available_variables = call_args[0][0]
        assert len(available_variables) == 0

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_multiple_files_same_variable(
        self, mock_configure_logger, mock_list_files, mock_build_work, mock_write_db
    ):
        """Test that multiple files for same variable result in single tuple."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
"""
        config_file = self._create_config_file(config_content)
        log_file = os.path.join(self.temp_dir, 'test.log')

        mock_list_files.return_value = [
            '/input/tas_Amon_model_exp_r1_20000101-20041231.nc',
            '/input/tas_Amon_model_exp_r1_20050101-20091231.nc'
        ]
        mock_build_work.return_value = {}

        concatenation_setup(config_file, log_file, append_log=False)

        # Should have only one unique variable tuple
        call_args = mock_build_work.call_args
        available_variables = call_args[0][0]
        assert len(available_variables) == 1

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_integration_flow(
        self, mock_configure_logger, mock_list_files, mock_build_work, mock_write_db
    ):
        """Test the complete integration flow."""
        config_content = """[main]
model_id=HadGEM3-GC31-LL
staging_location=/data/input
output_location=/data/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2020-01-01
output_file=/data/concat.db
calendar=gregorian
recursive=True
"""
        config_file = self._create_config_file(config_content)
        log_file = os.path.join(self.temp_dir, 'test.log')

        mock_list_files.return_value = [
            '/data/input/Amon/tas/tas_Amon_model_exp_r1_20000101-20091231.nc',
            '/data/input/Omon/tos/tos_Omon_model_exp_r1_20000101-20091231.nc'
        ]
        expected_work = {
            '/data/output/Amon/tas/output1.nc': ['/data/input/Amon/tas/file1.nc'],
            '/data/output/Omon/tos/output2.nc': ['/data/input/Omon/tos/file2.nc']
        }
        mock_build_work.return_value = expected_work

        concatenation_setup(config_file, log_file, append_log=False)

        # Verify complete flow
        mock_configure_logger.assert_called_once()
        mock_list_files.assert_called_once()
        mock_build_work.assert_called_once()
        mock_write_db.assert_called_once_with(expected_work, '/data/concat.db')

    @patch('cdds.convert.concatenation.concatenation_setup.write_concatenation_work_db')
    @patch('cdds.convert.concatenation.concatenation_setup.build_concatenation_work_dict')
    @patch('cdds.convert.concatenation.concatenation_setup.list_cmor_files')
    @patch('cdds.convert.concatenation.concatenation_setup.configure_logger')
    def test_concatenation_setup_different_calendars(
        self, mock_configure_logger, mock_list_files, mock_build_work, mock_write_db
    ):
        """Test with different calendar configurations."""
        calendars = ['gregorian', '360_day', '365_day']

        for calendar in calendars:
            config_content = f"""[main]
model_id=HadGEM3-GC31-LL
staging_location=/input
output_location=/output
reference_date=2000-01-01
start_date=2000-01-01
end_date=2010-01-01
output_file=concat.db
calendar={calendar}
"""
            config_file = self._create_config_file(config_content)
            log_file = os.path.join(self.temp_dir, f'test_{calendar}.log')

            mock_list_files.return_value = []
            mock_build_work.return_value = {}

            concatenation_setup(config_file, log_file, append_log=False)

            # Verify it completed without error
            assert mock_write_db.called
