# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Pytest configuration and fixtures for archive module tests.
"""
import sys
import os
import tempfile
import pytest
from unittest.mock import Mock, MagicMock
from datetime import datetime

# Add the parent directory to the path so imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

# Set required environment variables for testing
if 'CDDS_ETC' not in os.environ:
    os.environ['CDDS_ETC'] = tempfile.gettempdir()


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    temp = tempfile.mkdtemp()
    yield temp
    import shutil
    shutil.rmtree(temp, ignore_errors=True)


@pytest.fixture
def mock_request():
    """Create a mock Request object."""
    request = Mock()

    # Common section
    request.common = Mock()
    request.common.package = 'CMIP6'
    request.common.simulation = False

    # Data section
    request.data = Mock()
    request.data.model_workflow_id = 'test_workflow_123'
    request.data.data_version = 'v20231101'
    request.data.output_mass_root = 'moose:/crum/test'
    request.data.output_mass_suffix = 'suffix'

    # Metadata section
    request.metadata = Mock()
    request.metadata.model_id = 'HadGEM3-GC31-LL'
    request.metadata.variant_label = 'r1i1p1f1'
    request.metadata.sub_experiment_id = 'none'
    request.metadata.experiment_id = 'historical'
    request.metadata.source_id = 'HadGEM3-GC31-LL'

    return request


@pytest.fixture
def sample_variable_dict():
    """Create a sample variable dictionary."""
    return {
        'mip_table_id': 'Amon',
        'variable_id': 'tas',
        'frequency': 'mon',
        'stream': 'stream1',
        'stream_id': 'stream1',
        'output_dir': '/path/to/output/Amon/tas',
        'out_var_name': 'tas',
        'mip_output_files': [
            '/path/to/output/Amon/tas/tas_Amon_model_hist_r1i1p1f1_185001-185012.nc',
            '/path/to/output/Amon/tas/tas_Amon_model_hist_r1i1p1f1_185101-185112.nc'
        ],
        'date_range': (
            datetime(1850, 1, 1),
            datetime(1851, 12, 31)
        )
    }


@pytest.fixture
def sample_approved_variables_content():
    """Create sample approved variables file content."""
    return """# Approved variables
Amon/tas=/path/to/output/Amon/tas
Amon/pr=/path/to/output/Amon/pr
Lmon/mrso=/path/to/output/Lmon/mrso
"""


@pytest.fixture
def sample_requested_variables():
    """Create sample requested variables list."""
    return [
        {
            'label': 'tas',
            'miptable': 'Amon',
            'frequency': 'mon',
            'stream': 'stream1',
            'active': True
        },
        {
            'label': 'pr',
            'miptable': 'Amon',
            'frequency': 'mon',
            'stream': 'stream1',
            'active': True
        },
        {
            'label': 'mrso',
            'miptable': 'Lmon',
            'frequency': 'mon',
            'stream': 'stream2',
            'active': True
        }
    ]


@pytest.fixture
def mock_mass_records():
    """Create mock MASS records."""
    records = {}

    # Create a mock record for embargoed state
    embargoed_record = Mock()
    embargoed_record.is_dir = True
    embargoed_record.path = 'moose:/crum/test/Amon/tas/embargoed'
    embargoed_record.parent = 'moose:/crum/test/Amon/tas'
    records['moose:/crum/test/Amon/tas/embargoed'] = embargoed_record

    # Create a mock datestamp directory
    datestamp_record = Mock()
    datestamp_record.is_dir = True
    datestamp_record.path = 'moose:/crum/test/Amon/tas/embargoed/v20231101'
    datestamp_record.parent = 'moose:/crum/test/Amon/tas/embargoed'
    records['moose:/crum/test/Amon/tas/embargoed/v20231101'] = datestamp_record

    return records


@pytest.fixture
def mock_plugin_store():
    """Mock the PluginStore singleton."""
    from unittest.mock import patch

    mock_plugin = Mock()
    mock_model_file_info = Mock()

    # Mock model_file_info methods
    mock_model_file_info.is_relevant_for_archiving.return_value = True
    mock_model_file_info.get_date_range.return_value = (
        datetime(1850, 1, 1),
        datetime(1851, 12, 31)
    )
    mock_model_file_info.mass_root_location_suffix.return_value = 'path/to/archive'
    mock_model_file_info.mass_location_suffix.return_value = 'path/to/variable'

    mock_plugin.model_file_info.return_value = mock_model_file_info
    mock_plugin.proc_directory.return_value = '/path/to/proc'

    mock_store = Mock()
    mock_store.get_plugin.return_value = mock_plugin

    with patch('cdds.archive.store.PluginStore.instance', return_value=mock_store), \
         patch('cdds.archive.mass.PluginStore.instance', return_value=mock_store), \
         patch('cdds.archive.stored_state_checks.PluginStore.instance', return_value=mock_store):
        yield mock_store


@pytest.fixture
def mock_mass_commands():
    """Mock all MASS command functions."""
    from unittest.mock import patch

    with patch('cdds.archive.mass.mass_mkdir') as mock_mkdir, \
         patch('cdds.archive.mass.mass_put') as mock_put, \
         patch('cdds.archive.mass.mass_move') as mock_move, \
         patch('cdds.archive.mass.mass_rmdir') as mock_rmdir, \
         patch('cdds.archive.mass.mass_isdir') as mock_isdir, \
         patch('cdds.archive.mass.mass_test') as mock_test, \
         patch('cdds.archive.mass.mass_list_records') as mock_list_records, \
         patch('cdds.archive.mass.mass_rm_empty_dirs') as mock_rm_empty:

        mock_isdir.return_value = False
        mock_test.return_value = True
        mock_list_records.return_value = {}
        mock_rm_empty.return_value = []

        yield {
            'mkdir': mock_mkdir,
            'put': mock_put,
            'move': mock_move,
            'rmdir': mock_rmdir,
            'isdir': mock_isdir,
            'test': mock_test,
            'list_records': mock_list_records,
            'rm_empty': mock_rm_empty
        }


@pytest.fixture
def sample_stored_data():
    """Create sample stored data dictionary."""
    return {
        'EMBARGOED': {
            'v20231101': [
                'moose:/crum/test/Amon/tas/embargoed/v20231101/tas_file1.nc',
                'moose:/crum/test/Amon/tas/embargoed/v20231101/tas_file2.nc'
            ]
        }
    }


@pytest.fixture
def sample_stored_data_available():
    """Create sample stored data dictionary with available data."""
    return {
        'AVAILABLE': {
            'v20231001': [
                'moose:/crum/test/Amon/tas/available/v20231001/tas_file1.nc',
                'moose:/crum/test/Amon/tas/available/v20231001/tas_file2.nc'
            ]
        }
    }
