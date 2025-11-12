# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.organise_files module.
"""
import os
import pytest
import tempfile
import shutil
from configparser import ConfigParser
from unittest import mock

from cdds.convert.organise_files import (
    construct_expected_concat_config,
    transpose_directory_structure,
    move_files,
    identify_files_to_move,
    write_mip_concatenate_cfg,
    organise_files,
)
from cdds.convert.exceptions import (
    OrganiseEnvironmentError,
    OrganiseTransposeError,
)


class TestConstructExpectedConcatConfig:
    """Tests for construct_expected_concat_config function."""

    def test_construct_expected_concat_config_structure(self):
        """Test that construct_expected_concat_config returns expected structure."""
        result = construct_expected_concat_config()

        # Check it's a dictionary
        assert isinstance(result, dict)

        # Check all expected keys are present
        expected_keys = [
            'model_id', 'staging_location', 'output_location',
            'reference_date', 'start_date', 'end_date',
            'recursive', 'output_file', 'calendar', 'json'
        ]
        assert set(result.keys()) == set(expected_keys)

    def test_construct_expected_concat_config_types(self):
        """Test that each entry has correct structure (type, default)."""
        result = construct_expected_concat_config()

        # Check each value is a tuple with 2 elements
        for key, value in result.items():
            assert isinstance(value, tuple), f"Key {key} should have tuple value"
            assert len(value) == 2, f"Key {key} should have 2-element tuple"

    def test_construct_expected_concat_config_defaults(self):
        """Test default values for specific keys."""
        result = construct_expected_concat_config()

        # Check specific defaults
        assert result['calendar'][1] == '360_day'
        assert result['json'][1] is False
        assert result['recursive'][1] is True

        # Check that required fields have None as default
        assert result['model_id'][1] is None
        assert result['staging_location'][1] is None
        assert result['output_location'][1] is None
        assert result['reference_date'][1] is None
        assert result['start_date'][1] is None
        assert result['end_date'][1] is None
        assert result['output_file'][1] is None

    def test_construct_expected_concat_config_type_validators(self):
        """Test that type validators work correctly."""
        result = construct_expected_concat_config()

        # Test string type
        assert result['model_id'][0] == str
        assert result['staging_location'][0] == str

        # Test callable validators
        assert callable(result['recursive'][0])
        assert result['recursive'][0]('True') is True
        assert result['recursive'][0]('False') is False

        assert callable(result['json'][0])
        assert result['json'][0]('True') is True
        assert result['json'][0]('False') is False


class TestWriteMipConcatenateCfg:
    """Tests for write_mip_concatenate_cfg function."""

    def test_write_mip_concatenate_cfg_with_all_required_params(self):
        """Test writing config file with all required parameters."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = os.path.join(tmpdir, 'test_config.cfg')

            params = {
                'model_id': 'test_model',
                'staging_location': '/staging',
                'output_location': '/output',
                'reference_date': '2020-01-01',
                'start_date': '2020-01-01',
                'end_date': '2020-12-31',
                'output_file': '/output/file.db',
            }

            write_mip_concatenate_cfg(config_file, **params)

            # Verify file was created
            assert os.path.exists(config_file)

            # Read and verify contents
            config = ConfigParser(delimiters='=')
            config.read(config_file)

            assert config.has_section('main')
            assert config.get('main', 'model_id') == 'test_model'
            assert config.get('main', 'staging_location') == '/staging'
            assert config.get('main', 'output_location') == '/output'
            assert config.get('main', 'reference_date') == '2020-01-01'
            assert config.get('main', 'start_date') == '2020-01-01'
            assert config.get('main', 'end_date') == '2020-12-31'
            assert config.get('main', 'output_file') == '/output/file.db'

    def test_write_mip_concatenate_cfg_with_default_values(self):
        """Test that default values are used when not specified."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = os.path.join(tmpdir, 'test_config.cfg')

            params = {
                'model_id': 'test_model',
                'staging_location': '/staging',
                'output_location': '/output',
                'reference_date': '2020-01-01',
                'start_date': '2020-01-01',
                'end_date': '2020-12-31',
                'output_file': '/output/file.db',
            }

            write_mip_concatenate_cfg(config_file, **params)

            config = ConfigParser(delimiters='=')
            config.read(config_file)

            # Check default values are set
            assert config.get('main', 'calendar') == '360_day'
            assert config.get('main', 'recursive') == 'True'
            assert config.get('main', 'json') == 'False'

    def test_write_mip_concatenate_cfg_with_custom_optional_params(self):
        """Test writing config with custom optional parameters."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = os.path.join(tmpdir, 'test_config.cfg')

            params = {
                'model_id': 'test_model',
                'staging_location': '/staging',
                'output_location': '/output',
                'reference_date': '2020-01-01',
                'start_date': '2020-01-01',
                'end_date': '2020-12-31',
                'output_file': '/output/file.db',
                'calendar': '365_day',
                'recursive': False,
                'json': True,
            }

            write_mip_concatenate_cfg(config_file, **params)

            config = ConfigParser(delimiters='=')
            config.read(config_file)

            assert config.get('main', 'calendar') == '365_day'
            assert config.get('main', 'recursive') == 'False'
            assert config.get('main', 'json') == 'True'

    def test_write_mip_concatenate_cfg_missing_required_param_raises(self):
        """Test that missing required parameter raises exception."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = os.path.join(tmpdir, 'test_config.cfg')

            # Missing 'model_id'
            params = {
                'staging_location': '/staging',
                'output_location': '/output',
                'reference_date': '2020-01-01',
                'start_date': '2020-01-01',
                'end_date': '2020-12-31',
                'output_file': '/output/file.db',
            }

            with pytest.raises(Exception) as excinfo:
                write_mip_concatenate_cfg(config_file, **params)
            assert 'Required mip concatenate config parameter' in str(excinfo.value)
            assert 'model_id' in str(excinfo.value)

    def test_write_mip_concatenate_cfg_multiple_missing_params(self):
        """Test behavior with multiple missing required parameters."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = os.path.join(tmpdir, 'test_config.cfg')

            # Missing several required params
            params = {
                'model_id': 'test_model',
            }

            # Should raise for first missing required param it encounters
            with pytest.raises(Exception) as excinfo:
                write_mip_concatenate_cfg(config_file, **params)
            assert 'Required mip concatenate config parameter' in str(excinfo.value)


class TestIdentifyFilesToMove:
    """Tests for identify_files_to_move function."""

    def test_identify_files_to_move_location_not_exist_raises(self):
        """Test that non-existent location raises OSError."""
        with pytest.raises(OSError) as excinfo:
            identify_files_to_move('/nonexistent/path', '2020-01-01', '2020-12-31')
        assert 'location "/nonexistent/path" not found' in str(excinfo.value)

    def test_identify_files_to_move_empty_directory(self):
        """Test with empty directory returns empty results."""
        with tempfile.TemporaryDirectory() as tmpdir:
            dirs_to_remove, files_to_move = identify_files_to_move(
                tmpdir, '2020-01-01', '2020-12-31'
            )

            assert dirs_to_remove == []
            assert files_to_move == {}

    def test_identify_files_to_move_no_matching_cycle_dirs(self):
        """Test with directory containing no matching cycle directories."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create some non-matching directories
            os.mkdir(os.path.join(tmpdir, 'not_a_date'))
            os.mkdir(os.path.join(tmpdir, '2020'))

            dirs_to_remove, files_to_move = identify_files_to_move(
                tmpdir, '2020-01-01', '2020-12-31'
            )

            assert dirs_to_remove == []
            assert files_to_move == {}

    def test_identify_files_to_move_single_cycle_single_file(self):
        """Test with single cycle directory containing single file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create structure: <location>/<cycle_date>/<component>/<file>
            cycle_dir = os.path.join(tmpdir, '2020-01-15')
            component_dir = os.path.join(cycle_dir, 'atmos')
            os.makedirs(component_dir)

            # Create a test file with naming: <cmorvar>_<miptable>_...nc
            test_file = os.path.join(component_dir, 'tas_Amon_test.nc')
            with open(test_file, 'w') as f:
                f.write('dummy')

            dirs_to_remove, files_to_move = identify_files_to_move(
                tmpdir, '2020-01-01', '2020-12-31'
            )

            # Check directories to remove (component first, then cycle)
            assert component_dir in dirs_to_remove
            assert cycle_dir in dirs_to_remove
            assert dirs_to_remove.index(component_dir) < dirs_to_remove.index(cycle_dir)

            # Check files to move
            assert 'Amon' in files_to_move
            assert 'tas' in files_to_move['Amon']
            assert test_file in files_to_move['Amon']['tas']

    def test_identify_files_to_move_multiple_files_same_variable(self):
        """Test with multiple files for the same variable."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cycle_dir = os.path.join(tmpdir, '2020-01-15')
            component_dir = os.path.join(cycle_dir, 'atmos')
            os.makedirs(component_dir)

            # Create multiple files for same variable
            files = [
                'tas_Amon_test1.nc',
                'tas_Amon_test2.nc',
                'tas_Amon_test3.nc',
            ]
            for fname in files:
                fpath = os.path.join(component_dir, fname)
                with open(fpath, 'w') as f:
                    f.write('dummy')

            dirs_to_remove, files_to_move = identify_files_to_move(
                tmpdir, '2020-01-01', '2020-12-31'
            )

            assert len(files_to_move['Amon']['tas']) == 3

    def test_identify_files_to_move_multiple_variables_and_tables(self):
        """Test with multiple variables and MIP tables."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cycle_dir = os.path.join(tmpdir, '2020-06-15')
            component_dir = os.path.join(cycle_dir, 'atmos')
            os.makedirs(component_dir)

            # Create files for different variables and tables
            test_files = [
                'tas_Amon_test.nc',
                'pr_Amon_test.nc',
                'tos_Omon_test.nc',
                'siconc_SImon_test.nc',
            ]
            for fname in test_files:
                fpath = os.path.join(component_dir, fname)
                with open(fpath, 'w') as f:
                    f.write('dummy')

            dirs_to_remove, files_to_move = identify_files_to_move(
                tmpdir, '2020-01-01', '2020-12-31'
            )

            # Check multiple tables present
            assert 'Amon' in files_to_move
            assert 'Omon' in files_to_move
            assert 'SImon' in files_to_move

            # Check multiple variables in Amon
            assert 'tas' in files_to_move['Amon']
            assert 'pr' in files_to_move['Amon']
            assert 'tos' in files_to_move['Omon']
            assert 'siconc' in files_to_move['SImon']

    def test_identify_files_to_move_date_filtering(self):
        """Test that only cycles within date range are included."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create cycle directories - some in range, some out
            cycles = [
                ('2019-12-31', False),  # Before range
                ('2020-01-01', True),   # Start of range
                ('2020-06-15', True),   # Within range
                ('2020-12-30', True),   # End of range (year matches)
                ('2021-01-01', False),  # After range
            ]

            for cycle_date, should_include in cycles:
                cycle_dir = os.path.join(tmpdir, cycle_date)
                component_dir = os.path.join(cycle_dir, 'atmos')
                os.makedirs(component_dir)

                test_file = os.path.join(component_dir, f'tas_Amon_{cycle_date}.nc')
                with open(test_file, 'w') as f:
                    f.write('dummy')

            dirs_to_remove, files_to_move = identify_files_to_move(
                tmpdir, '2020-01-01', '2020-12-31'
            )

            # Count files - should be 3 (those marked True)
            total_files = sum(
                len(files)
                for table in files_to_move.values()
                for files in table.values()
            )
            assert total_files == 3

    def test_identify_files_to_move_multiple_components(self):
        """Test with multiple component directories in one cycle."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cycle_dir = os.path.join(tmpdir, '2020-06-15')

            # Create multiple components
            components = ['atmos', 'ocean', 'seaice']
            for component in components:
                component_dir = os.path.join(cycle_dir, component)
                os.makedirs(component_dir)

                # Create a file in each
                test_file = os.path.join(component_dir, f'var_{component}_test.nc')
                with open(test_file, 'w') as f:
                    f.write('dummy')

            dirs_to_remove, files_to_move = identify_files_to_move(
                tmpdir, '2020-01-01', '2020-12-31'
            )

            # All component directories should be marked for removal
            assert len([d for d in dirs_to_remove if 'atmos' in d]) == 1
            assert len([d for d in dirs_to_remove if 'ocean' in d]) == 1
            assert len([d for d in dirs_to_remove if 'seaice' in d]) == 1

    def test_identify_files_to_move_multiple_cycles(self):
        """Test with multiple cycle directories."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cycles = ['2020-01-15', '2020-02-15', '2020-03-15']

            for cycle_date in cycles:
                cycle_dir = os.path.join(tmpdir, cycle_date)
                component_dir = os.path.join(cycle_dir, 'atmos')
                os.makedirs(component_dir)

                test_file = os.path.join(component_dir, 'tas_Amon_test.nc')
                with open(test_file, 'w') as f:
                    f.write('dummy')

            dirs_to_remove, files_to_move = identify_files_to_move(
                tmpdir, '2020-01-01', '2020-12-31'
            )

            # Should have 3 files in tas variable
            assert len(files_to_move['Amon']['tas']) == 3

            # Should have 3 cycle dirs + 3 component dirs = 6 dirs to remove
            assert len(dirs_to_remove) == 6

    def test_identify_files_to_move_ignores_non_nc_files(self):
        """Test that non-.nc files are ignored."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cycle_dir = os.path.join(tmpdir, '2020-01-15')
            component_dir = os.path.join(cycle_dir, 'atmos')
            os.makedirs(component_dir)

            # Create .nc and non-.nc files
            nc_file = os.path.join(component_dir, 'tas_Amon_test.nc')
            txt_file = os.path.join(component_dir, 'readme.txt')
            log_file = os.path.join(component_dir, 'tas_Amon_test.log')

            for fpath in [nc_file, txt_file, log_file]:
                with open(fpath, 'w') as f:
                    f.write('dummy')

            dirs_to_remove, files_to_move = identify_files_to_move(
                tmpdir, '2020-01-01', '2020-12-31'
            )

            # Only .nc file should be found
            total_files = sum(
                len(files)
                for table in files_to_move.values()
                for files in table.values()
            )
            assert total_files == 1
            assert nc_file in files_to_move['Amon']['tas']


class TestMoveFiles:
    """Tests for move_files function."""

    def test_move_files_single_file(self):
        """Test moving a single file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Set up source
            src_dir = os.path.join(tmpdir, 'src')
            os.makedirs(src_dir)
            src_file = os.path.join(src_dir, 'tas_Amon_test.nc')
            with open(src_file, 'w') as f:
                f.write('test content')

            # Set up destination
            dest_dir = os.path.join(tmpdir, 'dest')
            os.makedirs(dest_dir)

            files_to_move = {
                'Amon': {
                    'tas': [src_file]
                }
            }

            move_files(files_to_move, dest_dir)

            # Check file was moved
            expected_path = os.path.join(dest_dir, 'Amon', 'tas', 'tas_Amon_test.nc')
            assert os.path.exists(expected_path)
            assert not os.path.exists(src_file)

            # Check content preserved
            with open(expected_path, 'r') as f:
                assert f.read() == 'test content'

    def test_move_files_creates_directories(self):
        """Test that necessary directories are created."""
        with tempfile.TemporaryDirectory() as tmpdir:
            src_file = os.path.join(tmpdir, 'tas_Amon_test.nc')
            with open(src_file, 'w') as f:
                f.write('test')

            dest_dir = os.path.join(tmpdir, 'dest')
            os.makedirs(dest_dir)

            files_to_move = {
                'Amon': {
                    'tas': [src_file]
                }
            }

            move_files(files_to_move, dest_dir)

            # Check directories were created
            assert os.path.isdir(os.path.join(dest_dir, 'Amon'))
            assert os.path.isdir(os.path.join(dest_dir, 'Amon', 'tas'))

    def test_move_files_multiple_variables(self):
        """Test moving files for multiple variables."""
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = os.path.join(tmpdir, 'src')
            os.makedirs(src_dir)

            # Create files for different variables
            src_files = {
                'tas': os.path.join(src_dir, 'tas_Amon_test.nc'),
                'pr': os.path.join(src_dir, 'pr_Amon_test.nc'),
            }
            for fpath in src_files.values():
                with open(fpath, 'w') as f:
                    f.write('test')

            dest_dir = os.path.join(tmpdir, 'dest')
            os.makedirs(dest_dir)

            files_to_move = {
                'Amon': {
                    'tas': [src_files['tas']],
                    'pr': [src_files['pr']],
                }
            }

            move_files(files_to_move, dest_dir)

            # Check both files moved
            assert os.path.exists(os.path.join(dest_dir, 'Amon', 'tas', 'tas_Amon_test.nc'))
            assert os.path.exists(os.path.join(dest_dir, 'Amon', 'pr', 'pr_Amon_test.nc'))

    def test_move_files_multiple_tables(self):
        """Test moving files for multiple MIP tables."""
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = os.path.join(tmpdir, 'src')
            os.makedirs(src_dir)

            src_files = {
                'tas_Amon': os.path.join(src_dir, 'tas_Amon_test.nc'),
                'tos_Omon': os.path.join(src_dir, 'tos_Omon_test.nc'),
            }
            for fpath in src_files.values():
                with open(fpath, 'w') as f:
                    f.write('test')

            dest_dir = os.path.join(tmpdir, 'dest')
            os.makedirs(dest_dir)

            files_to_move = {
                'Amon': {'tas': [src_files['tas_Amon']]},
                'Omon': {'tos': [src_files['tos_Omon']]},
            }

            move_files(files_to_move, dest_dir)

            # Check both tables created
            assert os.path.isdir(os.path.join(dest_dir, 'Amon'))
            assert os.path.isdir(os.path.join(dest_dir, 'Omon'))
            assert os.path.exists(os.path.join(dest_dir, 'Amon', 'tas', 'tas_Amon_test.nc'))
            assert os.path.exists(os.path.join(dest_dir, 'Omon', 'tos', 'tos_Omon_test.nc'))

    def test_move_files_overwrites_existing(self):
        """Test that existing files are overwritten."""
        with tempfile.TemporaryDirectory() as tmpdir:
            src_file = os.path.join(tmpdir, 'src', 'tas_Amon_test.nc')
            os.makedirs(os.path.dirname(src_file))
            with open(src_file, 'w') as f:
                f.write('new content')

            dest_dir = os.path.join(tmpdir, 'dest')
            dest_file = os.path.join(dest_dir, 'Amon', 'tas', 'tas_Amon_test.nc')
            os.makedirs(os.path.dirname(dest_file))
            with open(dest_file, 'w') as f:
                f.write('old content')

            files_to_move = {
                'Amon': {'tas': [src_file]}
            }

            move_files(files_to_move, dest_dir)

            # Check file was overwritten
            with open(dest_file, 'r') as f:
                assert f.read() == 'new content'

    def test_move_files_multiple_files_same_variable(self):
        """Test moving multiple files for the same variable."""
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = os.path.join(tmpdir, 'src')
            os.makedirs(src_dir)

            src_files = [
                os.path.join(src_dir, 'tas_Amon_test1.nc'),
                os.path.join(src_dir, 'tas_Amon_test2.nc'),
                os.path.join(src_dir, 'tas_Amon_test3.nc'),
            ]
            for fpath in src_files:
                with open(fpath, 'w') as f:
                    f.write('test')

            dest_dir = os.path.join(tmpdir, 'dest')
            os.makedirs(dest_dir)

            files_to_move = {
                'Amon': {'tas': src_files}
            }

            move_files(files_to_move, dest_dir)

            # Check all files moved
            for fname in ['tas_Amon_test1.nc', 'tas_Amon_test2.nc', 'tas_Amon_test3.nc']:
                assert os.path.exists(os.path.join(dest_dir, 'Amon', 'tas', fname))

    def test_move_files_empty_dict(self):
        """Test moving with empty dictionary does nothing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            dest_dir = os.path.join(tmpdir, 'dest')
            os.makedirs(dest_dir)

            files_to_move = {}

            # Should not raise
            move_files(files_to_move, dest_dir)

            # Dest dir should still be empty
            assert os.listdir(dest_dir) == []


class TestTransposeDirectoryStructure:
    """Tests for transpose_directory_structure function."""

    def test_transpose_directory_structure_success(self):
        """Test successful transposition of directory structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create source structure
            src_dir = os.path.join(tmpdir, 'src')
            cycle_dir = os.path.join(src_dir, '2020-06-15')
            component_dir = os.path.join(cycle_dir, 'atmos')
            os.makedirs(component_dir)

            src_file = os.path.join(component_dir, 'tas_Amon_test.nc')
            with open(src_file, 'w') as f:
                f.write('test')

            # Create staging dir
            staging_dir = os.path.join(tmpdir, 'staging')
            os.makedirs(staging_dir)

            result = transpose_directory_structure(
                src_dir, staging_dir, '2020-01-01', '2020-12-31'
            )

            assert result is True

            # Check file was moved to new structure
            expected_path = os.path.join(staging_dir, 'Amon', 'tas', 'tas_Amon_test.nc')
            assert os.path.exists(expected_path)

            # Check old directories were removed
            assert not os.path.exists(component_dir)
            assert not os.path.exists(cycle_dir)

    def test_transpose_directory_structure_nonexistent_source(self):
        """Test with nonexistent source directory returns False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            staging_dir = os.path.join(tmpdir, 'staging')
            os.makedirs(staging_dir)

            result = transpose_directory_structure(
                '/nonexistent/path', staging_dir, '2020-01-01', '2020-12-31'
            )

            assert result is False

    def test_transpose_directory_structure_handles_move_failure(self):
        """Test that move failures are caught and return False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = os.path.join(tmpdir, 'src')
            cycle_dir = os.path.join(src_dir, '2020-06-15')
            component_dir = os.path.join(cycle_dir, 'atmos')
            os.makedirs(component_dir)

            src_file = os.path.join(component_dir, 'tas_Amon_test.nc')
            with open(src_file, 'w') as f:
                f.write('test')

            # Use a read-only staging dir to cause failure
            staging_dir = os.path.join(tmpdir, 'staging')
            os.makedirs(staging_dir)
            os.chmod(staging_dir, 0o444)

            try:
                result = transpose_directory_structure(
                    src_dir, staging_dir, '2020-01-01', '2020-12-31'
                )

                assert result is False
            finally:
                # Restore permissions for cleanup
                os.chmod(staging_dir, 0o755)

    def test_transpose_directory_structure_handles_rmdir_failure_limit(self):
        """Test that multiple rmdir failures cause function to return False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = os.path.join(tmpdir, 'src')
            staging_dir = os.path.join(tmpdir, 'staging')
            os.makedirs(staging_dir)

            # Create multiple cycle directories
            for i in range(5):
                cycle_dir = os.path.join(src_dir, f'2020-0{i+1}-15')
                component_dir = os.path.join(cycle_dir, 'atmos')
                os.makedirs(component_dir)

                src_file = os.path.join(component_dir, 'tas_Amon_test.nc')
                with open(src_file, 'w') as f:
                    f.write('test')

            # Mock os.rmdir to always fail
            with mock.patch('os.rmdir', side_effect=OSError('Mock rmdir failure')):
                result = transpose_directory_structure(
                    src_dir, staging_dir, '2020-01-01', '2020-12-31'
                )

                # Should return False after 3 failures
                assert result is False

    def test_transpose_directory_structure_tolerates_some_rmdir_failures(self):
        """Test that function tolerates up to 2 rmdir failures."""
        with tempfile.TemporaryDirectory() as tmpdir:
            src_dir = os.path.join(tmpdir, 'src')
            staging_dir = os.path.join(tmpdir, 'staging')
            os.makedirs(staging_dir)

            cycle_dir = os.path.join(src_dir, '2020-06-15')
            component_dir = os.path.join(cycle_dir, 'atmos')
            os.makedirs(component_dir)

            src_file = os.path.join(component_dir, 'tas_Amon_test.nc')
            with open(src_file, 'w') as f:
                f.write('test')

            # Track call count
            call_count = [0]
            original_rmdir = os.rmdir

            def mock_rmdir_fail_twice(path):
                call_count[0] += 1
                if call_count[0] <= 2:
                    raise OSError('Mock failure')
                return original_rmdir(path)

            with mock.patch('os.rmdir', side_effect=mock_rmdir_fail_twice):
                result = transpose_directory_structure(
                    src_dir, staging_dir, '2020-01-01', '2020-12-31'
                )

                # Should still succeed with 2 failures
                assert result is True


class TestOrganiseFiles:
    """Tests for organise_files function."""

    def test_organise_files_missing_env_var_raises(self):
        """Test that missing environment variable raises OrganiseEnvironmentError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_dir = os.path.join(tmpdir, 'log')
            os.makedirs(log_dir)

            # Set only PROC_DIR to allow logger to work, but omit other required vars
            env_backup = os.environ.copy()
            try:
                # Clear environment and set only PROC_DIR
                for var in ['START_DATE', 'END_DATE', 'REF_DATE', 'MIP_CONVERT_OUT_DIR',
                           'MODEL_ID', 'STAGING_DIR', 'OUTPUT_DIR',
                           'STREAM', 'TASK_DB_PATH', 'CONCAT_CFG_PATH', 'CALENDAR']:
                    os.environ.pop(var, None)

                os.environ['PROC_DIR'] = tmpdir

                with pytest.raises(OrganiseEnvironmentError) as excinfo:
                    organise_files()
                assert 'Required environment variable not found' in str(excinfo.value)
            finally:
                os.environ.clear()
                os.environ.update(env_backup)

    def test_organise_files_transpose_failure_raises(self):
        """Test that transpose failure raises OrganiseTransposeError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_dir = os.path.join(tmpdir, 'log')
            os.makedirs(log_dir)

            env_vars = {
                'PROC_DIR': tmpdir,
                'START_DATE': '2020-01-01',
                'END_DATE': '2020-12-31',
                'REF_DATE': '2020-01-01',
                'MIP_CONVERT_OUT_DIR': '/nonexistent',
                'MODEL_ID': 'test_model',
                'STAGING_DIR': os.path.join(tmpdir, 'staging'),
                'OUTPUT_DIR': os.path.join(tmpdir, 'output'),
                'STREAM': 'test_stream',
                'TASK_DB_PATH': os.path.join(tmpdir, 'tasks.db'),
                'CONCAT_CFG_PATH': os.path.join(tmpdir, 'concat.cfg'),
                'CALENDAR': '360_day',
            }

            env_backup = os.environ.copy()
            try:
                os.environ.update(env_vars)

                with pytest.raises(OrganiseTransposeError) as excinfo:
                    organise_files()
                assert 'Transpose of data files failed' in str(excinfo.value)
            finally:
                os.environ.clear()
                os.environ.update(env_backup)

    def test_organise_files_success(self):
        """Test successful execution of organise_files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Set up directory structure
            log_dir = os.path.join(tmpdir, 'log')
            os.makedirs(log_dir)

            src_dir = os.path.join(tmpdir, 'src')
            cycle_dir = os.path.join(src_dir, '2020-06-15')
            component_dir = os.path.join(cycle_dir, 'atmos')
            os.makedirs(component_dir)

            src_file = os.path.join(component_dir, 'tas_Amon_test.nc')
            with open(src_file, 'w') as f:
                f.write('test')

            staging_dir = os.path.join(tmpdir, 'staging')
            os.makedirs(staging_dir)

            output_dir = os.path.join(tmpdir, 'output')
            os.makedirs(output_dir)

            config_path = os.path.join(tmpdir, 'concat.cfg')
            task_db_path = os.path.join(tmpdir, 'tasks.db')

            env_vars = {
                'PROC_DIR': tmpdir,
                'START_DATE': '2020-01-01',
                'END_DATE': '2020-12-30',  # Use day 30 to work with 360_day calendar
                'REF_DATE': '2020-01-01',
                'MIP_CONVERT_OUT_DIR': src_dir,
                'MODEL_ID': 'test_model',
                'STAGING_DIR': staging_dir,
                'OUTPUT_DIR': output_dir,
                'STREAM': 'test_stream',
                'TASK_DB_PATH': task_db_path,
                'CONCAT_CFG_PATH': config_path,
                'CALENDAR': '360_day',
            }

            env_backup = os.environ.copy()
            try:
                os.environ.update(env_vars)

                organise_files()

                # Check config file was created
                assert os.path.exists(config_path)

                # Check config file contents
                config = ConfigParser(delimiters='=')
                config.read(config_path)
                assert config.get('main', 'model_id') == 'test_model'
                assert config.get('main', 'staging_location') == staging_dir
                assert config.get('main', 'output_location') == output_dir
                assert config.get('main', 'calendar') == '360_day'
                assert config.get('main', 'start_date') == '2020-01-01'
                assert config.get('main', 'end_date') == '2020-12-30'

                # Check file was transposed
                expected_file = os.path.join(staging_dir, 'Amon', 'tas', 'tas_Amon_test.nc')
                assert os.path.exists(expected_file)

            finally:
                os.environ.clear()
                os.environ.update(env_backup)

    def test_organise_files_sets_calendar_mode(self):
        """Test that organise_files sets the calendar mode."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_dir = os.path.join(tmpdir, 'log')
            os.makedirs(log_dir)

            src_dir = os.path.join(tmpdir, 'src')
            os.makedirs(src_dir)

            staging_dir = os.path.join(tmpdir, 'staging')
            os.makedirs(staging_dir)

            output_dir = os.path.join(tmpdir, 'output')
            os.makedirs(output_dir)

            env_vars = {
                'PROC_DIR': tmpdir,
                'START_DATE': '2020-01-01',
                'END_DATE': '2020-12-30',  # Use day 30 to work with all calendar modes
                'REF_DATE': '2020-01-01',
                'MIP_CONVERT_OUT_DIR': src_dir,
                'MODEL_ID': 'test_model',
                'STAGING_DIR': staging_dir,
                'OUTPUT_DIR': output_dir,
                'STREAM': 'test_stream',
                'TASK_DB_PATH': os.path.join(tmpdir, 'tasks.db'),
                'CONCAT_CFG_PATH': os.path.join(tmpdir, 'concat.cfg'),
                'CALENDAR': '360_day',  # Use 360_day to avoid date validation issues
            }

            env_backup = os.environ.copy()
            try:
                os.environ.update(env_vars)

                # Mock Calendar.default().set_mode to verify it's called
                with mock.patch('metomi.isodatetime.data.Calendar.default') as mock_calendar:
                    mock_calendar_instance = mock.MagicMock()
                    mock_calendar.return_value = mock_calendar_instance

                    organise_files()

                    # Verify calendar mode was set
                    mock_calendar_instance.set_mode.assert_called_once_with('360_day')

            finally:
                os.environ.clear()
                os.environ.update(env_backup)
