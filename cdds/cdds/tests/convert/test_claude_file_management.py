# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.convert.mip_convert_wrapper.file_management module
"""
import os
import pytest
from unittest.mock import Mock, patch, MagicMock, call

from metomi.isodatetime.data import TimePoint
from metomi.isodatetime.parsers import TimePointParser

from cdds.convert.mip_convert_wrapper.file_management import (
    filter_streams, get_paths, find_stream_prefix, copy_to_staging_dir,
    link_data, _setup_symlink_directory, _create_symlinks, _assemble_file_dicts
)


class TestFilterStreams:
    """Tests for filter_streams function"""

    def test_filter_atmospheric_stream(self):
        """Test filtering atmospheric stream files"""
        files = [
            'ab123a.pm2010jan.pp',
            'ab123a.ps2010jan.pp',
            'ab123a.pm2010feb.pp',
            'other_file.nc'
        ]

        result = filter_streams(files, 'apm')

        assert len(result) == 2
        assert 'ab123a.pm2010jan.pp' in result
        assert 'ab123a.pm2010feb.pp' in result

    def test_filter_ocean_stream(self):
        """Test filtering ocean stream files"""
        files = [
            'nemo_ab123o_1m_20100101-20100131_grid-T.nc',
            'medusa_ab123o_1m_20100101-20100131_grid-T.nc',
            'cice_ab123i_1m_20100101-20100131.nc',
        ]

        result = filter_streams(files, 'onm')

        assert len(result) == 2
        assert any('nemo' in f for f in result)
        assert any('medusa' in f for f in result)

    def test_filter_ice_stream(self):
        """Test filtering sea ice stream files"""
        files = [
            'cice_ab123i_1m_20100101-20100131.nc',
            'cice_ab123i_1d_20100101-20100131.nc',
            'nemo_ab123o_1m_20100101-20100131_grid-T.nc',
        ]

        result = filter_streams(files, 'inm')

        assert len(result) == 1
        assert 'cice_ab123i_1m_20100101-20100131.nc' in result

    def test_filter_streams_no_matches(self):
        """Test filtering with no matching files"""
        files = [
            'other_file.txt',
            'data.dat'
        ]

        result = filter_streams(files, 'apm')

        assert len(result) == 0

    def test_filter_streams_with_variant_id(self):
        """Test filtering files with variant IDs"""
        files = [
            'ab123-r1i1p1f1a.pm2010jan.pp',
            'ab123-r2i1p1f1a.pm2010jan.pp',
        ]

        result = filter_streams(files, 'apm')

        assert len(result) == 2


class TestFindStreamPrefix:
    """Tests for find_stream_prefix function"""

    @patch('cdds.convert.mip_convert_wrapper.file_management.PluginStore')
    def test_find_stream_prefix_monthly_atmos(self, mock_plugin_store):
        """Test finding stream prefix for monthly atmospheric data"""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_info = Mock()
        mock_frequency = Mock()
        mock_frequency.frequency = 'monthly'
        mock_stream_info.file_frequencies = {'apm': mock_frequency}
        mock_model_params.stream_file_info.return_value = mock_stream_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = find_stream_prefix('ukesm1-0-ll', 'apm')

        assert result == 'ap'

    @patch('cdds.convert.mip_convert_wrapper.file_management.PluginStore')
    def test_find_stream_prefix_daily_atmos(self, mock_plugin_store):
        """Test finding stream prefix for daily atmospheric data"""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_info = Mock()
        mock_frequency = Mock()
        mock_frequency.frequency = 'daily'
        mock_stream_info.file_frequencies = {'apd': mock_frequency}
        mock_model_params.stream_file_info.return_value = mock_stream_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = find_stream_prefix('ukesm1-0-ll', 'apd')

        assert result == 'ap_daily'

    @patch('cdds.convert.mip_convert_wrapper.file_management.PluginStore')
    def test_find_stream_prefix_hourly_atmos(self, mock_plugin_store):
        """Test finding stream prefix for hourly atmospheric data"""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_info = Mock()
        mock_frequency = Mock()
        mock_frequency.frequency = 'hourly'
        mock_stream_info.file_frequencies = {'aph': mock_frequency}
        mock_model_params.stream_file_info.return_value = mock_stream_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = find_stream_prefix('ukesm1-0-ll', 'aph')

        assert result == 'ap_hourly'

    @patch('cdds.convert.mip_convert_wrapper.file_management.PluginStore')
    def test_find_stream_prefix_10day_atmos(self, mock_plugin_store):
        """Test finding stream prefix for 10-day atmospheric data"""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_info = Mock()
        mock_frequency = Mock()
        mock_frequency.frequency = '10 day'
        mock_stream_info.file_frequencies = {'aps': mock_frequency}
        mock_model_params.stream_file_info.return_value = mock_stream_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        result = find_stream_prefix('ukesm1-0-ll', 'aps')

        assert result == 'ap_submonthly'

    def test_find_stream_prefix_ocean(self):
        """Test finding stream prefix for ocean data"""
        result = find_stream_prefix('ukesm1-0-ll', 'onm')

        assert result == 'on'

    def test_find_stream_prefix_ice(self):
        """Test finding stream prefix for sea ice data"""
        result = find_stream_prefix('ukesm1-0-ll', 'inm')

        assert result == 'in'

    def test_find_stream_prefix_invalid_stream(self):
        """Test that invalid stream raises RuntimeError"""
        with pytest.raises(RuntimeError) as exc_info:
            find_stream_prefix('ukesm1-0-ll', 'xyz')

        assert 'not recognised' in str(exc_info.value)


class TestCopyToStagingDir:
    """Tests for copy_to_staging_dir function"""

    @patch('cdds.convert.mip_convert_wrapper.file_management.shutil.copy')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.makedirs')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.exists')
    def test_copy_to_staging_dir_success(self, mock_exists, mock_makedirs, mock_copy):
        """Test successful copying to staging directory"""
        mock_exists.return_value = False

        expected_files = [
            {'filename': 'file1.pp'},
            {'filename': 'file2.pp'}
        ]

        result = copy_to_staging_dir(expected_files, '/old/dir', '/new/dir')

        assert result == 2
        assert mock_copy.call_count == 2
        mock_makedirs.assert_called_once_with('/new/dir')

    @patch('cdds.convert.mip_convert_wrapper.file_management.shutil.copy')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.exists')
    def test_copy_to_staging_dir_existing(self, mock_exists, mock_copy):
        """Test copying when directory already exists"""
        mock_exists.return_value = True

        expected_files = [{'filename': 'file1.pp'}]

        result = copy_to_staging_dir(expected_files, '/old/dir', '/new/dir')

        assert result == 1
        mock_copy.assert_called_once()

    @patch('cdds.convert.mip_convert_wrapper.file_management.shutil.copy')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.makedirs')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.exists')
    def test_copy_to_staging_dir_retry_on_failure(self, mock_exists, mock_makedirs, mock_copy):
        """Test retry mechanism when copy fails"""
        mock_exists.return_value = False

        # Fail twice, then succeed
        mock_copy.side_effect = [IOError('Error'), IOError('Error'), None]

        expected_files = [{'filename': 'file1.pp'}]

        result = copy_to_staging_dir(expected_files, '/old/dir', '/new/dir')

        assert result == 1
        assert mock_copy.call_count == 3

    @patch('cdds.convert.mip_convert_wrapper.file_management.shutil.copy')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.makedirs')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.exists')
    def test_copy_to_staging_dir_fails_after_retries(self, mock_exists, mock_makedirs, mock_copy):
        """Test that RuntimeError is raised after all retries fail"""
        mock_exists.return_value = False
        mock_copy.side_effect = IOError('Persistent error')

        expected_files = [{'filename': 'file1.pp'}]

        with pytest.raises(RuntimeError) as exc_info:
            copy_to_staging_dir(expected_files, '/old/dir', '/new/dir')

        assert 'Failed to copy' in str(exc_info.value)

    @patch('cdds.convert.mip_convert_wrapper.file_management.shutil.copy')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.makedirs')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.exists')
    def test_copy_to_staging_dir_empty_list(self, mock_exists, mock_makedirs, mock_copy):
        """Test copying with empty file list"""
        mock_exists.return_value = False

        result = copy_to_staging_dir([], '/old/dir', '/new/dir')

        assert result == 0
        mock_copy.assert_not_called()


class TestLinkData:
    """Tests for link_data function"""

    @patch('cdds.convert.mip_convert_wrapper.file_management._create_symlinks')
    @patch('cdds.convert.mip_convert_wrapper.file_management._setup_symlink_directory')
    def test_link_data_success(self, mock_setup, mock_create):
        """Test successful symlink creation"""
        mock_create.return_value = 3

        expected_files = [
            {'filename': 'file1.pp'},
            {'filename': 'file2.pp'},
            {'filename': 'file3.pp'}
        ]

        num_links, location = link_data(expected_files, '/old/dir', '/new/dir')

        assert num_links == 3
        assert location == '/new/dir'
        mock_setup.assert_called_once_with('/new/dir')
        mock_create.assert_called_once_with(expected_files, '/old/dir', '/new/dir')


class TestSetupSymlinkDirectory:
    """Tests for _setup_symlink_directory function"""

    @patch('cdds.convert.mip_convert_wrapper.file_management.os.makedirs')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.exists')
    def test_setup_symlink_directory_creates_dir(self, mock_exists, mock_makedirs):
        """Test creating symlink directory"""
        mock_exists.return_value = False

        _setup_symlink_directory('/new/dir')

        mock_makedirs.assert_called_once_with('/new/dir')

    @patch('cdds.convert.mip_convert_wrapper.file_management.os.unlink')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.islink')
    @patch('cdds.convert.mip_convert_wrapper.file_management.glob.glob')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.exists')
    def test_setup_symlink_directory_clears_existing_links(self, mock_exists, mock_glob,
                                                           mock_islink, mock_unlink):
        """Test clearing existing symlinks"""
        mock_exists.return_value = True
        mock_glob.return_value = ['/new/dir/link1', '/new/dir/link2']
        mock_islink.return_value = True

        _setup_symlink_directory('/new/dir')

        assert mock_unlink.call_count == 2


class TestCreateSymlinks:
    """Tests for _create_symlinks function"""

    @patch('cdds.convert.mip_convert_wrapper.file_management.os.symlink')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.exists')
    def test_create_symlinks_success(self, mock_exists, mock_symlink):
        """Test successful symlink creation"""
        mock_exists.return_value = True

        expected_files = [
            {'filename': 'file1.pp'},
            {'filename': 'file2.pp'}
        ]

        result = _create_symlinks(expected_files, '/old/dir', '/new/dir')

        assert result == 2
        assert mock_symlink.call_count == 2

    @patch('cdds.convert.mip_convert_wrapper.file_management.os.symlink')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.remove')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.exists')
    def test_create_symlinks_removes_existing(self, mock_exists, mock_remove, mock_symlink):
        """Test that existing symlinks are removed before creation"""
        # File exists in old location, link exists in new location
        def exists_side_effect(path):
            return True

        mock_exists.side_effect = exists_side_effect

        expected_files = [{'filename': 'file1.pp'}]

        result = _create_symlinks(expected_files, '/old/dir', '/new/dir')

        assert result == 1
        mock_remove.assert_called_once()
        mock_symlink.assert_called_once()

    @patch('cdds.convert.mip_convert_wrapper.file_management.os.symlink')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.exists')
    def test_create_symlinks_skips_missing_files(self, mock_exists, mock_symlink):
        """Test that missing files are skipped"""
        def exists_side_effect(path):
            # Link doesn't exist, source file doesn't exist
            return False

        mock_exists.side_effect = exists_side_effect

        expected_files = [{'filename': 'file1.pp'}]

        result = _create_symlinks(expected_files, '/old/dir', '/new/dir')

        assert result == 0
        mock_symlink.assert_not_called()

    @patch('cdds.convert.mip_convert_wrapper.file_management.os.symlink')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.path.exists')
    def test_create_symlinks_with_cycle_dirs(self, mock_exists, mock_symlink):
        """Test symlink creation with cycle directories (Jasmin style)"""
        mock_exists.return_value = True

        expected_files = [
            {'filename': 'file1.pp', 'cycle': '20100101T0000Z'},
            {'filename': 'file2.pp', 'cycle': '20100102T0000Z'}
        ]

        result = _create_symlinks(expected_files, '/old/dir', '/new/dir')

        assert result == 2
        # Check that cycle directories are used in source paths
        call_args_list = mock_symlink.call_args_list
        assert '20100101T0000Z' in call_args_list[0][0][0]
        assert '20100102T0000Z' in call_args_list[1][0][0]


class TestGetPaths:
    """Tests for get_paths function"""

    @patch('cdds.convert.mip_convert_wrapper.file_management._assemble_file_dicts')
    @patch('cdds.convert.mip_convert_wrapper.file_management.construct_processors_dict')
    @patch('cdds.convert.mip_convert_wrapper.file_management.find_stream_prefix')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.listdir')
    def test_get_paths_metoffice_structure(self, mock_listdir, mock_find_prefix,
                                          mock_construct_processors, mock_assemble):
        """Test get_paths with Met Office file structure"""
        mock_listdir.return_value = ['ab123a.pm2010jan.pp', 'ab123a.pm2010feb.pp']
        mock_find_prefix.return_value = 'ap'
        mock_construct_processors.return_value = {'ap': Mock()}
        mock_assemble.return_value = [
            {'filename': 'ab123a.pm2010jan.pp', 'start': TimePointParser().parse('20100101'),
             'end': TimePointParser().parse('20100131')}
        ]

        start_date = TimePointParser().parse('20100101')
        end_date = TimePointParser().parse('20100228')

        files, old_dir, new_dir = get_paths('test_suite', 'ukesm1-0-ll', 'apm', '',
                                           start_date, end_date, '/input', '/work',
                                           filepath_type='METOFFICE')

        assert len(files) == 1
        assert '/input/test_suite/apm' in old_dir
        assert '/work/test_suite/apm' in new_dir

    @patch('cdds.convert.mip_convert_wrapper.file_management._assemble_file_dicts')
    @patch('cdds.convert.mip_convert_wrapper.file_management.construct_processors_dict')
    @patch('cdds.convert.mip_convert_wrapper.file_management.find_stream_prefix')
    @patch('cdds.convert.mip_convert_wrapper.file_management.filter_streams')
    @patch('cdds.convert.mip_convert_wrapper.file_management.os.listdir')
    def test_get_paths_jasmin_structure(self, mock_listdir, mock_filter, mock_find_prefix,
                                       mock_construct_processors, mock_assemble):
        """Test get_paths with JASMIN file structure (with cycle directories)"""
        # Mock cycle directories
        mock_listdir.side_effect = [
            ['20100101T0000Z', '20100201T0000Z'],  # First call returns cycle dirs
            ['ab123a.pm2010jan.pp'],  # Second call returns files in first cycle
            ['ab123a.pm2010feb.pp']   # Third call returns files in second cycle
        ]
        mock_filter.return_value = ['ab123a.pm2010jan.pp']
        mock_find_prefix.return_value = 'ap'
        mock_construct_processors.return_value = {'ap': Mock()}
        mock_assemble.return_value = [
            {'filename': 'ab123a.pm2010jan.pp', 'cycle': '20100101T0000Z'}
        ]

        start_date = TimePointParser().parse('20100101')
        end_date = TimePointParser().parse('20100228')

        files, old_dir, new_dir = get_paths('test_suite', 'ukesm1-0-ll', 'apm', '',
                                           start_date, end_date, '/input', '/work',
                                           filepath_type='ARCHER')

        assert len(files) == 1
        mock_filter.assert_called()


class TestAssembleFileDicts:
    """Tests for _assemble_file_dicts function"""

    def test_assemble_file_dicts_metoffice(self):
        """Test assembling file dictionaries for Met Office structure"""
        import re
        from cdds.convert.mip_convert_wrapper.file_processors import parse_atmos_monthly_filename

        all_files = ['ab123a.pm2010jan.pp', 'ab123a.pm2010feb.pp']
        cycle_dirs = []
        file_pattern = re.compile(r'.*\.pp')
        start = TimePointParser().parse('20100101')
        end = TimePointParser().parse('20100228')

        result = _assemble_file_dicts(all_files, cycle_dirs, parse_atmos_monthly_filename,
                                      'apm', '', file_pattern, start, end, 'ukesm1-0-ll')

        assert len(result) == 2

    def test_assemble_file_dicts_with_substream(self):
        """Test filtering by substream"""
        import re
        from cdds.convert.mip_convert_wrapper.file_processors import parse_atmos_monthly_filename

        all_files = ['ab123a.pm2010jan.pp', 'ab123a.ps2010jan.pp']
        cycle_dirs = []
        file_pattern = re.compile(r'.*\.pp')
        start = TimePointParser().parse('20100101')
        end = TimePointParser().parse('20100131')

        # Filter for 'pm' substream
        result = _assemble_file_dicts(all_files, cycle_dirs, parse_atmos_monthly_filename,
                                      'apm', 'pm', file_pattern, start, end, 'ukesm1-0-ll')

        # Should only include pm files
        assert all('pm' in f['filename'] for f in result)

    def test_assemble_file_dicts_date_filtering(self):
        """Test that files outside date range are excluded"""
        import re
        from cdds.convert.mip_convert_wrapper.file_processors import parse_atmos_monthly_filename

        all_files = ['ab123a.pm2009dec.pp', 'ab123a.pm2010jan.pp', 'ab123a.pm2010mar.pp']
        cycle_dirs = []
        file_pattern = re.compile(r'.*\.pp')
        start = TimePointParser().parse('20100101')
        end = TimePointParser().parse('20100228')  # Jan-Feb only

        result = _assemble_file_dicts(all_files, cycle_dirs, parse_atmos_monthly_filename,
                                      'apm', '', file_pattern, start, end, 'ukesm1-0-ll')

        # Should only include Jan file (2009 Dec is before start, Mar is after end)
        assert len(result) == 1
        assert '2010jan' in result[0]['filename']
