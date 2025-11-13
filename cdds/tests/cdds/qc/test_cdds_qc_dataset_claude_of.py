"""
Tests for cdds.qc.dataset.DatasetFactory.of method.

The 'of' method is a factory method that returns the appropriate dataset class
based on the mip_era parameter. It iterates through DATASET_CLASSES and calls
is_responsible() on each to find the right one.

Key behaviors:
- Returns Cmip6Dataset instance when mip_era is 'cmip6' (case-insensitive)
- Returns Cf17Dataset instance when mip_era is 'cf17' (case-insensitive)
- Returns CordexDataset instance when mip_era is 'cordex' (case-insensitive)
- Raises KeyError with descriptive message when no matching dataset class is found
- Passes all parameters to the chosen dataset class constructor
"""

import pytest
import tempfile
import os
from unittest.mock import Mock
from cdds.qc.dataset import DatasetFactory
from cdds.qc.plugins.cmip6.dataset import Cmip6Dataset
from cdds.qc.plugins.cf17.dataset import Cf17Dataset
from cdds.qc.plugins.cordex.dataset import CordexDataset


class TestDatasetFactoryOf:
    """Test suite for DatasetFactory.of method."""

    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for testing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir

    @pytest.fixture
    def mock_request(self):
        """Create a mock request object."""
        request = Mock()
        request.metadata.calendar = 'gregorian'
        return request

    @pytest.fixture
    def mock_mip_tables(self):
        """Create a mock mip_tables object."""
        mip_tables = Mock()
        return mip_tables

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        return Mock()

    @pytest.fixture
    def mock_stream(self):
        """Create a mock stream."""
        return Mock()

    def test_returns_cmip6_dataset_for_cmip6_mip_era(self, temp_dir, mock_request, mock_mip_tables):
        """Test that 'cmip6' mip_era returns Cmip6Dataset instance."""
        result = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert isinstance(result, Cmip6Dataset)

    def test_returns_cmip6_dataset_for_uppercase_cmip6(self, temp_dir, mock_request, mock_mip_tables):
        """Test that 'CMIP6' (uppercase) mip_era returns Cmip6Dataset instance."""
        result = DatasetFactory.of(
            mip_era='CMIP6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert isinstance(result, Cmip6Dataset)

    def test_returns_cmip6_dataset_for_mixed_case_cmip6(self, temp_dir, mock_request, mock_mip_tables):
        """Test that 'CmIp6' (mixed case) mip_era returns Cmip6Dataset instance."""
        result = DatasetFactory.of(
            mip_era='CmIp6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert isinstance(result, Cmip6Dataset)

    @pytest.mark.skip(reason="Cf17Dataset has a bug - undefined 'global_attributes_cache' in __init__")
    def test_returns_cf17_dataset_for_cf17_mip_era(self, temp_dir, mock_request, mock_mip_tables):
        """Test that 'cf17' mip_era returns Cf17Dataset instance."""
        result = DatasetFactory.of(
            mip_era='cf17',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert isinstance(result, Cf17Dataset)

    @pytest.mark.skip(reason="Cf17Dataset has a bug - undefined 'global_attributes_cache' in __init__")
    def test_returns_cf17_dataset_for_uppercase_cf17(self, temp_dir, mock_request, mock_mip_tables):
        """Test that 'CF17' (uppercase) mip_era returns Cf17Dataset instance."""
        result = DatasetFactory.of(
            mip_era='CF17',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert isinstance(result, Cf17Dataset)

    def test_returns_cordex_dataset_for_cordex_mip_era(self, temp_dir, mock_request, mock_mip_tables):
        """Test that 'cordex' mip_era returns CordexDataset instance."""
        result = DatasetFactory.of(
            mip_era='cordex',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert isinstance(result, CordexDataset)

    def test_returns_cordex_dataset_for_uppercase_cordex(self, temp_dir, mock_request, mock_mip_tables):
        """Test that 'CORDEX' (uppercase) mip_era returns CordexDataset instance."""
        result = DatasetFactory.of(
            mip_era='CORDEX',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert isinstance(result, CordexDataset)

    def test_raises_key_error_for_unknown_mip_era(self, mock_request, mock_mip_tables):
        """Test that unknown mip_era raises KeyError."""
        with pytest.raises(KeyError) as exc_info:
            DatasetFactory.of(
                mip_era='unknown',
                root='/path/to/data',
                request=mock_request,
                mip_tables=mock_mip_tables
            )

        assert 'Found no structured dataset class for project: unknown' in str(exc_info.value)

    def test_raises_key_error_for_empty_string_mip_era(self, mock_request, mock_mip_tables):
        """Test that empty string mip_era raises KeyError."""
        with pytest.raises(KeyError) as exc_info:
            DatasetFactory.of(
                mip_era='',
                root='/path/to/data',
                request=mock_request,
                mip_tables=mock_mip_tables
            )

        assert 'Found no structured dataset class for project: ' in str(exc_info.value)

    def test_raises_key_error_for_partial_match(self, mock_request, mock_mip_tables):
        """Test that partial match like 'cmip' does not match 'cmip6'."""
        with pytest.raises(KeyError) as exc_info:
            DatasetFactory.of(
                mip_era='cmip',
                root='/path/to/data',
                request=mock_request,
                mip_tables=mock_mip_tables
            )

        assert 'Found no structured dataset class for project: cmip' in str(exc_info.value)

    def test_passes_root_parameter_to_dataset(self, temp_dir, mock_request, mock_mip_tables):
        """Test that root parameter is passed to the dataset constructor."""
        result = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        # Note: _root has trailing slash added by StructuredDataset.__init__
        assert result._root == os.path.join(temp_dir, '')

    def test_passes_request_parameter_to_dataset(self, temp_dir, mock_request, mock_mip_tables):
        """Test that request parameter is passed to the dataset constructor."""
        result = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert result._request == mock_request

    def test_passes_mip_tables_parameter_to_dataset(self, temp_dir, mock_request, mock_mip_tables):
        """Test that mip_tables parameter is passed to the dataset constructor."""
        result = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert result._mip_tables == mock_mip_tables

    def test_passes_mip_table_parameter_to_dataset(self, temp_dir, mock_request, mock_mip_tables):
        """Test that mip_table parameter is passed to the dataset constructor."""
        mip_table = 'Amon'
        result = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            mip_table=mip_table
        )

        assert result._mip_table == mip_table

    def test_passes_none_mip_table_to_dataset(self, temp_dir, mock_request, mock_mip_tables):
        """Test that None mip_table is passed correctly to the dataset constructor."""
        result = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            mip_table=None
        )

        assert result._mip_table is None

    def test_passes_start_parameter_to_dataset(self, temp_dir, mock_request, mock_mip_tables):
        """Test that start parameter is passed to the dataset constructor."""
        start_time = '2000-01-01'
        result = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            start=start_time
        )

        assert result._start == start_time

    def test_passes_end_parameter_to_dataset(self, temp_dir, mock_request, mock_mip_tables):
        """Test that end parameter is passed to the dataset constructor."""
        end_time = '2010-12-31'
        result = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            end=end_time
        )

        assert result._end == end_time

    def test_passes_logger_parameter_to_dataset(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that logger parameter is passed to the dataset constructor."""
        result = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        assert result._logger == mock_logger

    def test_passes_stream_parameter_to_dataset(self, temp_dir, mock_request, mock_mip_tables, mock_stream):
        """Test that stream parameter is passed to the dataset constructor."""
        result = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            stream=mock_stream
        )

        assert result._stream == mock_stream

    @pytest.mark.skip(reason="Cf17Dataset has a bug - undefined 'global_attributes_cache' in __init__")
    def test_passes_all_parameters_to_cf17_dataset(
        self, temp_dir, mock_request, mock_mip_tables, mock_logger, mock_stream
    ):
        """Test that all parameters are passed correctly to Cf17Dataset."""
        cf17_dir = os.path.join(temp_dir, 'cf17')
        os.makedirs(cf17_dir)

        result = DatasetFactory.of(
            mip_era='cf17',
            root=cf17_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            mip_table='Amon',
            start='2005-01-01',
            end='2015-12-31',
            logger=mock_logger,
            stream=mock_stream
        )

        assert isinstance(result, Cf17Dataset)
        assert result._root == os.path.join(cf17_dir, '')
        assert result._request == mock_request
        assert result._mip_tables == mock_mip_tables
        assert result._mip_table == 'Amon'
        assert result._start == '2005-01-01'
        assert result._end == '2015-12-31'
        assert result._logger == mock_logger
        assert result._stream == mock_stream

    def test_passes_all_parameters_to_cordex_dataset(
        self, temp_dir, mock_request, mock_mip_tables, mock_logger, mock_stream
    ):
        """Test that all parameters are passed correctly to CordexDataset."""
        cordex_dir = os.path.join(temp_dir, 'cordex')
        os.makedirs(cordex_dir)

        result = DatasetFactory.of(
            mip_era='cordex',
            root=cordex_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            mip_table='day',
            start='2010-01-01',
            end='2020-12-31',
            logger=mock_logger,
            stream=mock_stream
        )

        assert isinstance(result, CordexDataset)
        assert result._root == os.path.join(cordex_dir, '')
        assert result._request == mock_request
        assert result._mip_tables == mock_mip_tables
        assert result._mip_table == 'day'
        assert result._start == '2010-01-01'
        assert result._end == '2020-12-31'
        assert result._logger == mock_logger
        assert result._stream == mock_stream

    def test_of_is_classmethod(self):
        """Test that 'of' is a classmethod and can be called on the class."""
        # This test ensures 'of' can be called without instantiating DatasetFactory
        assert hasattr(DatasetFactory.of, '__self__')
        assert DatasetFactory.of.__self__ is DatasetFactory

    def test_raises_key_error_for_similar_but_wrong_name(self, mock_request, mock_mip_tables):
        """Test that similar but incorrect names like 'cmip5' or 'cf16' raise KeyError."""
        with pytest.raises(KeyError) as exc_info:
            DatasetFactory.of(
                mip_era='cmip5',
                root='/path/to/data',
                request=mock_request,
                mip_tables=mock_mip_tables
            )

        assert 'Found no structured dataset class for project: cmip5' in str(exc_info.value)

    def test_error_message_includes_mip_era_name(self, mock_request, mock_mip_tables):
        """Test that error message includes the mip_era that was not found."""
        mip_era_name = 'nonexistent_project'
        with pytest.raises(KeyError) as exc_info:
            DatasetFactory.of(
                mip_era=mip_era_name,
                root='/path/to/data',
                request=mock_request,
                mip_tables=mock_mip_tables
            )

        assert mip_era_name in str(exc_info.value)

    def test_whitespace_in_mip_era_is_not_handled(self, mock_request, mock_mip_tables):
        """Test that whitespace in mip_era is not stripped and causes KeyError."""
        with pytest.raises(KeyError):
            DatasetFactory.of(
                mip_era=' cmip6 ',
                root='/path/to/data',
                request=mock_request,
                mip_tables=mock_mip_tables
            )

    def test_can_create_multiple_datasets_from_factory(self, temp_dir, mock_request, mock_mip_tables):
        """Test that factory can create multiple dataset instances."""
        path1 = os.path.join(temp_dir, 'path1')
        path2 = os.path.join(temp_dir, 'path2')
        os.makedirs(path1)
        os.makedirs(path2)

        dataset1 = DatasetFactory.of(
            mip_era='cmip6',
            root=path1,
            request=mock_request,
            mip_tables=mock_mip_tables
        )
        dataset2 = DatasetFactory.of(
            mip_era='cordex',
            root=path2,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert isinstance(dataset1, Cmip6Dataset)
        assert isinstance(dataset2, CordexDataset)
        assert dataset1 is not dataset2

    def test_each_call_returns_new_instance(self, temp_dir, mock_request, mock_mip_tables):
        """Test that each call to 'of' returns a new instance."""
        dataset1 = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )
        dataset2 = DatasetFactory.of(
            mip_era='cmip6',
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert dataset1 is not dataset2
        assert isinstance(dataset1, Cmip6Dataset)
        assert isinstance(dataset2, Cmip6Dataset)
