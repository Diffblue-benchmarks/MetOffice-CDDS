# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.cmip6.dataset.Cmip6Dataset class.

The Cmip6Dataset class is a representation of a directory containing a netCDF dataset
for CMIP6 data. It extends StructuredDataset and provides CMIP6-specific functionality
for filename validation and file aggregation.

Methods tested:
- __init__: Initializes the dataset with root, request, mip_tables, and optional parameters
- load_dataset: Loads the dataset by walking directory and aggregating files
- is_responsible: Classmethod that determines if this class handles 'cmip6' projects
- check_filename: Validates CMIP6 filename convention against CV and file attributes
- _aggregate_files: Aggregates files by their facets and variable names
"""

import pytest
import tempfile
import os
from unittest.mock import Mock, MagicMock, patch
from cdds.qc.plugins.cmip6.dataset import Cmip6Dataset
from cdds.qc.plugins.cmip6.validators import ValidationError


class TestCmip6DatasetInit:
    """Tests for Cmip6Dataset.__init__ method."""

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
        request.data.max_file_size = 1000000000
        return request

    @pytest.fixture
    def mock_mip_tables(self):
        """Create a mock mip_tables object."""
        mip_tables = Mock()
        mip_tables.tables = {'Amon': {}, 'Oday': {}}
        mip_tables.get_variables = Mock(return_value=['tas', 'pr'])
        return mip_tables

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        return Mock()

    def test_init_with_minimal_parameters(self, temp_dir, mock_request, mock_mip_tables):
        """Test initialization with only required parameters."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert dataset._root == os.path.join(temp_dir, '')
        assert dataset._request is mock_request
        assert dataset._mip_tables is mock_mip_tables
        assert dataset._mip_table is None
        assert dataset._start is None
        assert dataset._end is None
        assert dataset._stream is None

    def test_init_with_all_parameters(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test initialization with all parameters provided."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            mip_table='Amon',
            start='201501',
            end='201512',
            logger=mock_logger,
            stream='test_stream'
        )

        assert dataset._root == os.path.join(temp_dir, '')
        assert dataset._request is mock_request
        assert dataset._mip_tables is mock_mip_tables
        assert dataset._mip_table == 'Amon'
        assert dataset._start == '201501'
        assert dataset._end == '201512'
        assert dataset._logger is mock_logger
        assert dataset._stream == 'test_stream'

    def test_init_creates_global_attributes_cache(self, temp_dir, mock_request, mock_mip_tables):
        """Test that init creates a global_attributes_cache instance."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert hasattr(dataset, 'global_attributes_cache')
        assert dataset.global_attributes_cache is not None

    def test_init_with_nonexistent_directory_raises_exception(self, mock_request, mock_mip_tables):
        """Test that init raises exception when root directory doesn't exist."""
        nonexistent_dir = '/nonexistent/directory/path'

        with pytest.raises(Exception, match="is not a directory"):
            Cmip6Dataset(
                root=nonexistent_dir,
                request=mock_request,
                mip_tables=mock_mip_tables
            )

    def test_init_calls_parent_constructor(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that init calls parent StructuredDataset constructor."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            mip_table='Amon',
            start='201501',
            end='201512',
            logger=mock_logger,
            stream='test_stream'
        )

        # Verify that parent class attributes are set correctly
        assert hasattr(dataset, '_root')
        assert hasattr(dataset, '_request')
        assert hasattr(dataset, '_mip_tables')
        assert hasattr(dataset, 'global_attributes_cache')


class TestCmip6DatasetIsResponsible:
    """Tests for Cmip6Dataset.is_responsible classmethod."""

    def test_is_responsible_returns_true_for_cmip6_lowercase(self):
        """Test that is_responsible returns True for 'cmip6' in lowercase."""
        result = Cmip6Dataset.is_responsible('cmip6')
        assert result is True

    def test_is_responsible_returns_true_for_cmip6_uppercase(self):
        """Test that is_responsible returns True for 'CMIP6' in uppercase."""
        result = Cmip6Dataset.is_responsible('CMIP6')
        assert result is True

    def test_is_responsible_returns_true_for_cmip6_mixed_case(self):
        """Test that is_responsible returns True for 'Cmip6' in mixed case."""
        result = Cmip6Dataset.is_responsible('Cmip6')
        assert result is True

    def test_is_responsible_returns_false_for_cf17(self):
        """Test that is_responsible returns False for 'cf17'."""
        result = Cmip6Dataset.is_responsible('cf17')
        assert result is False

    def test_is_responsible_returns_false_for_cordex(self):
        """Test that is_responsible returns False for 'cordex'."""
        result = Cmip6Dataset.is_responsible('cordex')
        assert result is False

    def test_is_responsible_returns_false_for_empty_string(self):
        """Test that is_responsible returns False for empty string."""
        result = Cmip6Dataset.is_responsible('')
        assert result is False

    def test_is_responsible_returns_boolean_type(self):
        """Test that is_responsible always returns a boolean type."""
        result_true = Cmip6Dataset.is_responsible('cmip6')
        assert isinstance(result_true, bool)

        result_false = Cmip6Dataset.is_responsible('cf17')
        assert isinstance(result_false, bool)

    def test_is_responsible_is_classmethod(self):
        """Test that is_responsible can be called on the class without instantiation."""
        result = Cmip6Dataset.is_responsible('cmip6')
        assert isinstance(result, bool)


class TestCmip6DatasetLoadDataset:
    """Tests for Cmip6Dataset.load_dataset method."""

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
        request.data.max_file_size = 1000000000
        return request

    @pytest.fixture
    def mock_mip_tables(self):
        """Create a mock mip_tables object."""
        mip_tables = Mock()
        mip_tables.tables = {'Amon': {}}
        return mip_tables

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        logger = Mock()
        return logger

    def test_load_dataset_sets_loader_class(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that load_dataset sets the _loader_class attribute."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_loader = Mock()
        dataset.walk_directory = Mock(return_value=[])
        dataset._aggregate_files = Mock(return_value=({}, {}))

        dataset.load_dataset(mock_loader)

        assert dataset._loader_class is mock_loader

    def test_load_dataset_calls_walk_directory(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that load_dataset calls walk_directory."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_loader = Mock()
        dataset.walk_directory = Mock(return_value=[])
        dataset._aggregate_files = Mock(return_value=({}, {}))

        dataset.load_dataset(mock_loader)

        dataset.walk_directory.assert_called_once()

    def test_load_dataset_calls_aggregate_files(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that load_dataset calls _aggregate_files."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_loader = Mock()
        dataset.walk_directory = Mock(return_value=['/path/file1.nc'])
        dataset._aggregate_files = Mock(return_value=({'key': ['/path/file1.nc']}, {'key': 'tas'}))

        dataset.load_dataset(mock_loader)

        dataset._aggregate_files.assert_called_once()

    def test_load_dataset_sets_aggregated_and_var_names(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that load_dataset sets _aggregated and _var_names."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_loader = Mock()
        aggregated_dict = {'key': ['/path/file1.nc']}
        var_names_dict = {'key': 'tas'}

        dataset.walk_directory = Mock(return_value=['/path/file1.nc'])
        dataset._aggregate_files = Mock(return_value=(aggregated_dict, var_names_dict))

        dataset.load_dataset(mock_loader)

        assert dataset._aggregated == aggregated_dict
        assert dataset._var_names == var_names_dict


class TestCmip6DatasetCheckFilename:
    """Tests for Cmip6Dataset.check_filename method."""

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
        mip_tables.tables = {'Amon': {}}
        mip_tables.get_variables = Mock(return_value=['tas', 'pr'])
        return mip_tables

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        return Mock()

    def test_check_filename_valid_filename_without_date_range(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename with valid filename without date range."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        # getncattr can take 3 args: attr, ds, check_existence (optional)
        def getncattr_side_effect(attr, ds, check_existence=False):
            attrs = {
                'table_id': 'Amon',
                'source_id': 'model',
                'experiment_id': 'historical',
                'grid_label': 'gn',
                'variant_label': 'r1i1p1f1',
                'sub_experiment_id': 'none'
            }
            if check_existence and attr not in attrs:
                return None
            return attrs.get(attr)

        dataset.global_attributes_cache.getncattr = Mock(side_effect=getncattr_side_effect)

        filename = 'tas_Amon_model_historical_r1i1p1f1_gn.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is True
        assert len(messages) == 0

    def test_check_filename_valid_filename_with_date_range(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename with valid filename with date range."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        def getncattr_side_effect(attr, ds, check_existence=False):
            attrs = {
                'table_id': 'Amon',
                'source_id': 'model',
                'experiment_id': 'historical',
                'grid_label': 'gn',
                'variant_label': 'r1i1p1f1',
                'sub_experiment_id': 'none',
                'frequency': 'mon'
            }
            if check_existence and attr not in attrs:
                return None
            return attrs.get(attr)

        dataset.global_attributes_cache.getncattr = Mock(side_effect=getncattr_side_effect)

        filename = 'tas_Amon_model_historical_r1i1p1f1_gn_201501-201512.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is True
        assert len(messages) == 0

    def test_check_filename_table_id_mismatch(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when table_id doesn't match filename."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        def getncattr_side_effect(attr, ds, check_existence=False):
            attrs = {
                'table_id': 'Oday',  # Mismatch
                'source_id': 'model',
                'experiment_id': 'historical',
                'grid_label': 'gn',
                'variant_label': 'r1i1p1f1',
                'sub_experiment_id': 'none'
            }
            if check_existence and attr not in attrs:
                return None
            return attrs.get(attr)

        dataset.global_attributes_cache.getncattr = Mock(side_effect=getncattr_side_effect)

        filename = 'tas_Amon_model_historical_r1i1p1f1_gn.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        assert any("table_id" in msg for msg in messages)

    def test_check_filename_invalid_variant_label_format(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename with invalid variant_label format."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        def getncattr_side_effect(attr, ds, check_existence=False):
            attrs = {
                'table_id': 'Amon',
                'source_id': 'model',
                'experiment_id': 'historical',
                'grid_label': 'gn',
                'variant_label': 'invalid',
                'sub_experiment_id': 'none'
            }
            if check_existence and attr not in attrs:
                return None
            return attrs.get(attr)

        dataset.global_attributes_cache.getncattr = Mock(side_effect=getncattr_side_effect)

        filename = 'tas_Amon_model_historical_invalid_gn.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        assert any("variant_label" in msg for msg in messages)

    def test_check_filename_invalid_variable_not_in_table(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when variable is not in MIP table."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        def getncattr_side_effect(attr, ds, check_existence=False):
            attrs = {
                'table_id': 'Amon',
                'source_id': 'model',
                'experiment_id': 'historical',
                'grid_label': 'gn',
                'variant_label': 'r1i1p1f1',
                'sub_experiment_id': 'none'
            }
            if check_existence and attr not in attrs:
                return None
            return attrs.get(attr)

        dataset.global_attributes_cache.getncattr = Mock(side_effect=getncattr_side_effect)

        filename = 'invalid_var_Amon_model_historical_r1i1p1f1_gn.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        # The error message says "Invalid variable invalid_var in the filename..."
        assert any("invalid_var" in msg for msg in messages)

    def test_check_filename_invalid_table(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename with invalid MIP table."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        def getncattr_side_effect(attr, ds, check_existence=False):
            attrs = {
                'table_id': 'InvalidTable',
                'source_id': 'model',
                'experiment_id': 'historical',
                'grid_label': 'gn',
                'variant_label': 'r1i1p1f1',
                'sub_experiment_id': 'none'
            }
            if check_existence and attr not in attrs:
                return None
            return attrs.get(attr)

        dataset.global_attributes_cache.getncattr = Mock(side_effect=getncattr_side_effect)

        filename = 'tas_InvalidTable_model_historical_r1i1p1f1_gn.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        assert any("Invalid MIP table" in msg for msg in messages)

    def test_check_filename_with_sub_experiment_id_in_filename(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when sub_experiment_id is present in filename."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        dataset.global_attributes_cache.getncattr = Mock(side_effect=lambda attr, ds: {
            'table_id': 'Amon',
            'source_id': 'model',
            'experiment_id': 'historical',
            'grid_label': 'gn',
            'variant_label': 'r1i1p1f1',
            'sub_experiment_id': 's2000'
        }.get(attr))

        filename = 'tas_Amon_model_historical_s2000-r1i1p1f1_gn.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is True
        assert len(messages) == 0

    def test_check_filename_missing_attribute(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when required attribute (table_id) is missing from file."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        def getncattr_side_effect(attr, ds, check_existence=False):
            # When check_existence is True, return None instead of raising
            if check_existence:
                return None
            # table_id is accessed in the template_dict loop with try-except
            if attr == 'table_id':
                raise AttributeError("Missing attribute")
            # Provide other attributes that are needed
            attrs = {
                'source_id': 'model',
                'experiment_id': 'historical',
                'grid_label': 'gn',
                'variant_label': 'r1i1p1f1',
                'sub_experiment_id': 'none'
            }
            return attrs.get(attr)

        dataset.global_attributes_cache.getncattr = Mock(side_effect=getncattr_side_effect)

        filename = 'tas_Amon_model_historical_r1i1p1f1_gn.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        # Should have a message about missing table_id attribute
        assert any("table_id" in msg and "missing" in msg for msg in messages)

    def test_check_filename_returns_tuple(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that check_filename returns a tuple of (bool, list)."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        def getncattr_side_effect(attr, ds, check_existence=False):
            attrs = {
                'table_id': 'Amon',
                'source_id': 'model',
                'experiment_id': 'historical',
                'grid_label': 'gn',
                'variant_label': 'r1i1p1f1',
                'sub_experiment_id': 'none'
            }
            if check_existence and attr not in attrs:
                return None
            return attrs.get(attr)

        dataset.global_attributes_cache.getncattr = Mock(side_effect=getncattr_side_effect)

        filename = 'tas_Amon_model_historical_r1i1p1f1_gn.nc'
        result = dataset.check_filename(mock_ds, filename)

        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], bool)
        assert isinstance(result[1], list)


class TestCmip6DatasetAggregateFiles:
    """Tests for Cmip6Dataset._aggregate_files method."""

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
        return Mock()

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        return Mock()

    def test_aggregate_files_returns_tuple_of_two_dicts(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that _aggregate_files returns a tuple of two dictionaries."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        dataset._dataset = []
        dataset._loader_class = Mock()

        result = dataset._aggregate_files()

        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], dict)
        assert isinstance(result[1], dict)

    def test_aggregate_files_returns_empty_dicts_for_empty_dataset(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that _aggregate_files returns empty dicts when no files."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        dataset._dataset = []
        dataset._loader_class = Mock()

        aggregated, var_names = dataset._aggregate_files()

        assert aggregated == {}
        assert var_names == {}

    def test_aggregate_files_groups_files_by_facets(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that _aggregate_files groups files with same facets."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        dataset._dataset = ['file1.nc', 'file2.nc']

        mock_ds = Mock()
        mock_ds.__enter__ = Mock(return_value=mock_ds)
        mock_ds.__exit__ = Mock(return_value=False)
        dataset._loader_class = Mock(return_value=mock_ds)

        # Same facets for both files
        dataset.global_attributes_cache.getncattr = Mock(side_effect=lambda attr, ds: {
            'mip_era': 'CMIP6',
            'source_id': 'model',
            'experiment_id': 'exp',
            'sub_experiment_id': 'none',
            'table_id': 'Amon',
            'variant_label': 'r1i1p1f1',
            'variable_id': 'tas',
            'grid_label': 'gn',
            'variable_name': 'air_temperature'
        }.get(attr))

        aggregated, var_names = dataset._aggregate_files()

        # Both files should be in same group
        assert len(aggregated) == 1
        file_index = list(aggregated.keys())[0]
        assert len(aggregated[file_index]) == 2

    def test_aggregate_files_creates_separate_groups_for_different_facets(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that _aggregate_files creates separate groups for different facets."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        dataset._dataset = ['file1.nc', 'file2.nc']

        mock_ds = Mock()
        mock_ds.__enter__ = Mock(return_value=mock_ds)
        mock_ds.__exit__ = Mock(return_value=False)
        dataset._loader_class = Mock(return_value=mock_ds)

        # Different variable_id for each file
        call_count = [0]

        def getncattr_side_effect(attr, ds):
            file_num = call_count[0] // 9
            call_count[0] += 1

            base_attrs = {
                'mip_era': 'CMIP6',
                'source_id': 'model',
                'experiment_id': 'exp',
                'sub_experiment_id': 'none',
                'table_id': 'Amon',
                'variant_label': 'r1i1p1f1',
                'grid_label': 'gn',
            }

            if file_num == 0:
                base_attrs.update({'variable_id': 'tas', 'variable_name': 'air_temperature'})
            else:
                base_attrs.update({'variable_id': 'pr', 'variable_name': 'precipitation'})

            return base_attrs.get(attr)

        dataset.global_attributes_cache.getncattr = Mock(side_effect=getncattr_side_effect)

        aggregated, var_names = dataset._aggregate_files()

        # Should have two separate groups
        assert len(aggregated) == 2

    def test_aggregate_files_uses_variable_id_when_variable_name_missing(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test fallback to variable_id when variable_name is missing."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        dataset._dataset = ['file1.nc']

        mock_ds = Mock()
        mock_ds.__enter__ = Mock(return_value=mock_ds)
        mock_ds.__exit__ = Mock(return_value=False)
        dataset._loader_class = Mock(return_value=mock_ds)

        # Simulate variable_name missing
        def getncattr_side_effect(attr, ds):
            if attr == 'variable_name':
                raise AttributeError("variable_name not found")
            return {
                'mip_era': 'CMIP6',
                'source_id': 'model',
                'experiment_id': 'exp',
                'sub_experiment_id': 'none',
                'table_id': 'Amon',
                'variant_label': 'r1i1p1f1',
                'variable_id': 'tas',
                'grid_label': 'gn',
            }.get(attr)

        dataset.global_attributes_cache.getncattr = Mock(side_effect=getncattr_side_effect)

        aggregated, var_names = dataset._aggregate_files()

        # Should use variable_id as var_name
        file_index = list(var_names.keys())[0]
        assert var_names[file_index] == 'tas'

    def test_aggregate_files_logs_error_on_attribute_error(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that _aggregate_files logs error when AttributeError occurs."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        dataset._dataset = ['file1.nc']

        mock_ds = Mock()
        mock_ds.__enter__ = Mock(return_value=mock_ds)
        mock_ds.__exit__ = Mock(return_value=False)
        dataset._loader_class = Mock(return_value=mock_ds)

        # Simulate AttributeError when getting facets
        dataset.global_attributes_cache.getncattr = Mock(side_effect=AttributeError("Missing attribute"))

        aggregated, var_names = dataset._aggregate_files()

        # Should have logged error
        assert mock_logger.error.called
        assert 'file1.nc' in str(mock_logger.error.call_args)

    def test_aggregate_files_logs_info_message(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that _aggregate_files logs info message."""
        dataset = Cmip6Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        dataset._dataset = []
        dataset._loader_class = Mock()

        dataset._aggregate_files()

        # Should have logged info message
        assert mock_logger.info.called
        assert 'Aggregating files' in str(mock_logger.info.call_args)


class TestCmip6DatasetClassStructure:
    """Tests for Cmip6Dataset class structure and inheritance."""

    def test_cmip6dataset_inherits_from_structured_dataset(self):
        """Test that Cmip6Dataset inherits from StructuredDataset."""
        from cdds.qc.plugins.base.dataset import StructuredDataset

        assert issubclass(Cmip6Dataset, StructuredDataset)

    def test_cmip6dataset_has_all_required_methods(self):
        """Test that Cmip6Dataset has all required methods."""
        required_methods = ['__init__', 'load_dataset', 'is_responsible',
                           'check_filename', '_aggregate_files']

        for method in required_methods:
            assert hasattr(Cmip6Dataset, method)
            assert callable(getattr(Cmip6Dataset, method))


class TestCmip6DatasetModule:
    """Tests for the cmip6.dataset module."""

    def test_module_can_be_imported(self):
        """Test that the cdds.qc.plugins.cmip6.dataset module can be imported."""
        try:
            import cdds.qc.plugins.cmip6.dataset
            assert True
        except ImportError as e:
            pytest.fail(f"Failed to import cdds.qc.plugins.cmip6.dataset: {e}")

    def test_module_exports_cmip6dataset_class(self):
        """Test that the module exports the Cmip6Dataset class."""
        import cdds.qc.plugins.cmip6.dataset

        assert hasattr(cdds.qc.plugins.cmip6.dataset, 'Cmip6Dataset')
        assert callable(getattr(cdds.qc.plugins.cmip6.dataset, 'Cmip6Dataset', None))
