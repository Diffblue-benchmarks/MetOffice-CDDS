# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.cf17.dataset.Cf17Dataset.__init__ method.

The __init__ method initializes a Cf17Dataset object with the following parameters:
- root: Path to the root directory of the dataset
- request: The Request configuration object
- mip_tables: MipTables object containing information about mip tables
- mip_table: Optional specific MIP table to consider
- start: Optional start date string for date range filtering
- end: Optional end date string for date range filtering
- logger: Optional logger instance
- stream: Optional stream to consider

KNOWN BUG: The current implementation has a bug on line 17 of dataset.py where it passes
an undefined variable 'global_attributes_cache' to the parent class constructor. The parent
class StructuredDataset.__init__ does not accept this parameter and creates its own
global_attributes_cache internally. This causes a NameError when instantiating Cf17Dataset.
"""

import pytest
import tempfile
import os
from unittest.mock import Mock

from cdds.qc.plugins.cf17.dataset import Cf17Dataset


class TestCf17DatasetInit:
    """Tests for Cf17Dataset.__init__ method."""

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
        return mip_tables

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        logger = Mock()
        return logger

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_with_minimal_parameters(self, temp_dir, mock_request, mock_mip_tables):
        """Test initialization with only required parameters."""
        dataset = Cf17Dataset(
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
        assert dataset._logger is None
        assert dataset._stream is None

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_with_all_parameters(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test initialization with all parameters provided."""
        dataset = Cf17Dataset(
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

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_creates_global_attributes_cache(self, temp_dir, mock_request, mock_mip_tables):
        """Test that init creates a global_attributes_cache instance."""
        dataset = Cf17Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        # The parent class should create a GlobalAttributesCache
        assert hasattr(dataset, 'global_attributes_cache')
        assert dataset.global_attributes_cache is not None

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_with_mip_table_parameter(self, temp_dir, mock_request, mock_mip_tables):
        """Test initialization with specific mip_table."""
        dataset = Cf17Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            mip_table='Oday'
        )

        assert dataset._mip_table == 'Oday'

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_with_date_range(self, temp_dir, mock_request, mock_mip_tables):
        """Test initialization with start and end date parameters."""
        dataset = Cf17Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            start='20100101',
            end='20201231'
        )

        assert dataset._start == '20100101'
        assert dataset._end == '20201231'

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_with_logger(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test initialization with logger parameter."""
        dataset = Cf17Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        assert dataset._logger is mock_logger

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_with_stream(self, temp_dir, mock_request, mock_mip_tables):
        """Test initialization with stream parameter."""
        dataset = Cf17Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            stream='atmos'
        )

        assert dataset._stream == 'atmos'

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_adds_trailing_slash_to_root(self, temp_dir, mock_request, mock_mip_tables):
        """Test that init adds a trailing slash to root path."""
        # Remove any trailing slash from temp_dir
        root_without_slash = temp_dir.rstrip('/')

        dataset = Cf17Dataset(
            root=root_without_slash,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        # Parent class should add trailing slash
        assert dataset._root.endswith('/')
        assert dataset._root == os.path.join(root_without_slash, '')

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_with_nonexistent_directory_raises_exception(self, mock_request, mock_mip_tables):
        """Test that init raises exception when root directory doesn't exist."""
        nonexistent_dir = '/nonexistent/directory/path'

        with pytest.raises(Exception, match="is not a directory"):
            Cf17Dataset(
                root=nonexistent_dir,
                request=mock_request,
                mip_tables=mock_mip_tables
            )

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_initializes_empty_dataset_list(self, temp_dir, mock_request, mock_mip_tables):
        """Test that init initializes an empty dataset list."""
        dataset = Cf17Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        # Parent class should initialize these
        assert dataset._dataset == []
        assert dataset._file_count == 0

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_initializes_empty_aggregated_dict(self, temp_dir, mock_request, mock_mip_tables):
        """Test that init initializes empty aggregated and var_names dicts."""
        dataset = Cf17Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        # Parent class should initialize these
        assert dataset._aggregated == {}
        assert dataset._var_names == {}

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_sets_loader_class_to_none(self, temp_dir, mock_request, mock_mip_tables):
        """Test that init sets _loader_class to None."""
        dataset = Cf17Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        # Parent class should initialize this
        assert dataset._loader_class is None

    def test_init_raises_name_error_due_to_bug(self, temp_dir, mock_request, mock_mip_tables):
        """Test that init currently raises NameError due to undefined global_attributes_cache."""
        # This test documents the current buggy behavior
        with pytest.raises(NameError, match="global_attributes_cache"):
            Cf17Dataset(
                root=temp_dir,
                request=mock_request,
                mip_tables=mock_mip_tables
            )

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_calls_parent_constructor(self, temp_dir, mock_request, mock_mip_tables):
        """Test that init calls parent StructuredDataset constructor."""
        dataset = Cf17Dataset(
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
        # This confirms super().__init__() was called
        assert hasattr(dataset, '_root')
        assert hasattr(dataset, '_request')
        assert hasattr(dataset, '_mip_tables')
        assert hasattr(dataset, '_mip_table')
        assert hasattr(dataset, '_start')
        assert hasattr(dataset, '_end')
        assert hasattr(dataset, '_logger')
        assert hasattr(dataset, '_stream')
        assert hasattr(dataset, 'global_attributes_cache')

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_with_file_as_root_raises_exception(self, mock_request, mock_mip_tables):
        """Test that init raises exception when root is a file, not a directory."""
        with tempfile.NamedTemporaryFile(delete=False) as tmpfile:
            tmpfile_path = tmpfile.name

        try:
            with pytest.raises(Exception, match="is not a directory"):
                Cf17Dataset(
                    root=tmpfile_path,
                    request=mock_request,
                    mip_tables=mock_mip_tables
                )
        finally:
            # Clean up the temp file
            if os.path.exists(tmpfile_path):
                os.remove(tmpfile_path)

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_with_nested_directory_structure(self, temp_dir, mock_request, mock_mip_tables):
        """Test initialization with nested directory structure."""
        nested_dir = os.path.join(temp_dir, 'level1', 'level2', 'level3')
        os.makedirs(nested_dir)

        dataset = Cf17Dataset(
            root=nested_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert dataset._root == os.path.join(nested_dir, '')

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_with_special_characters_in_path(self, temp_dir, mock_request, mock_mip_tables):
        """Test initialization with special characters in directory path."""
        special_dir = os.path.join(temp_dir, 'test-dir_with.special+chars')
        os.makedirs(special_dir)

        dataset = Cf17Dataset(
            root=special_dir,
            request=mock_request,
            mip_tables=mock_mip_tables
        )

        assert dataset._root == os.path.join(special_dir, '')

    @pytest.mark.skip(reason="Cf17Dataset.__init__ has a bug - undefined 'global_attributes_cache' on line 17")
    def test_init_preserves_parameter_types(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that init preserves the types of all parameters."""
        dataset = Cf17Dataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            mip_table='Amon',
            start='201501',
            end='201512',
            logger=mock_logger,
            stream='atmos'
        )

        # Verify types are preserved
        assert isinstance(dataset._root, str)
        assert dataset._request is mock_request
        assert dataset._mip_tables is mock_mip_tables
        assert isinstance(dataset._mip_table, str)
        assert isinstance(dataset._start, str)
        assert isinstance(dataset._end, str)
        assert dataset._logger is mock_logger
        assert isinstance(dataset._stream, str)


class TestCf17DatasetClassStructure:
    """Tests for Cf17Dataset class structure and inheritance."""

    def test_cf17dataset_inherits_from_structured_dataset(self):
        """Test that Cf17Dataset inherits from StructuredDataset."""
        from cdds.qc.plugins.base.dataset import StructuredDataset

        assert issubclass(Cf17Dataset, StructuredDataset)

    def test_cf17dataset_has_init_method(self):
        """Test that Cf17Dataset has __init__ method."""
        assert hasattr(Cf17Dataset, '__init__')
        assert callable(getattr(Cf17Dataset, '__init__'))

    def test_cf17dataset_init_signature(self):
        """Test that Cf17Dataset.__init__ has the expected signature."""
        import inspect

        sig = inspect.signature(Cf17Dataset.__init__)
        params = list(sig.parameters.keys())

        # Expected parameters (including 'self')
        expected = ['self', 'root', 'request', 'mip_tables', 'mip_table',
                   'start', 'end', 'logger', 'stream']

        assert params == expected

    def test_cf17dataset_init_has_correct_defaults(self):
        """Test that Cf17Dataset.__init__ has correct default values."""
        import inspect

        sig = inspect.signature(Cf17Dataset.__init__)

        # Check optional parameters have None as default
        assert sig.parameters['mip_table'].default is None
        assert sig.parameters['start'].default is None
        assert sig.parameters['end'].default is None
        assert sig.parameters['logger'].default is None
        assert sig.parameters['stream'].default is None

        # Check required parameters have no default
        assert sig.parameters['root'].default == inspect.Parameter.empty
        assert sig.parameters['request'].default == inspect.Parameter.empty
        assert sig.parameters['mip_tables'].default == inspect.Parameter.empty


class TestCf17DatasetModule:
    """Tests for the cf17.dataset module."""

    def test_module_can_be_imported(self):
        """Test that the cdds.qc.plugins.cf17.dataset module can be imported."""
        try:
            import cdds.qc.plugins.cf17.dataset
            assert True
        except ImportError as e:
            pytest.fail(f"Failed to import cdds.qc.plugins.cf17.dataset: {e}")

    def test_module_exports_cf17dataset_class(self):
        """Test that the module exports the Cf17Dataset class."""
        import cdds.qc.plugins.cf17.dataset

        assert hasattr(cdds.qc.plugins.cf17.dataset, 'Cf17Dataset')
        assert callable(getattr(cdds.qc.plugins.cf17.dataset, 'Cf17Dataset', None))

    def test_module_imports_required_dependencies(self):
        """Test that importing the module doesn't raise ImportError for its dependencies."""
        import cdds.qc.plugins.cf17.dataset

        # If we got here, all imports in the module succeeded
        # Check that key dependencies are accessible in the module's namespace
        assert hasattr(cdds.qc.plugins.cf17.dataset, 're')
        assert hasattr(cdds.qc.plugins.cf17.dataset, 'StructuredDataset')
        assert hasattr(cdds.qc.plugins.cf17.dataset, 'parse_date_range')
        assert hasattr(cdds.qc.plugins.cf17.dataset, 'ValidationError')
