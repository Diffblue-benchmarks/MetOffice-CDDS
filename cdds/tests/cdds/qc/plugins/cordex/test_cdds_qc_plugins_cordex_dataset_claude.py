# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.cordex.dataset.CordexDataset class.

The CordexDataset class is a representation of a directory containing a netCDF dataset
for CORDEX data. It extends StructuredDataset and provides CORDEX-specific functionality
for filename validation and file aggregation.

Methods tested:
- __init__: Initializes the dataset with root, request, mip_tables, and optional parameters
- load_dataset: Loads the dataset by walking directory and aggregating files
- is_responsible: Classmethod that determines if this class handles 'cordex' projects
- check_filename: Validates CORDEX filename convention against CV and file attributes
- _aggregate_files: Aggregates files by their facets and variable names
"""

import pytest
import tempfile
import os
from unittest.mock import Mock, MagicMock, patch
from cdds.qc.plugins.cordex.dataset import CordexDataset
from cdds.qc.plugins.cmip6.validators import ValidationError


class TestCordexDatasetInit:
    """Tests for CordexDataset.__init__ method."""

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
        mip_tables.tables = {'day': {}, 'mon': {}}
        mip_tables.get_variables = Mock(return_value=['tas', 'pr'])
        return mip_tables

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        return Mock()

    def test_init_with_minimal_parameters(self, temp_dir, mock_request, mock_mip_tables):
        """Test initialization with only required parameters."""
        dataset = CordexDataset(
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
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            mip_table='day',
            start='201501',
            end='201512',
            logger=mock_logger,
            stream='test_stream'
        )

        assert dataset._root == os.path.join(temp_dir, '')
        assert dataset._request is mock_request
        assert dataset._mip_tables is mock_mip_tables
        assert dataset._mip_table == 'day'
        assert dataset._start == '201501'
        assert dataset._end == '201512'
        assert dataset._logger is mock_logger
        assert dataset._stream == 'test_stream'

    def test_init_creates_global_attributes_cache(self, temp_dir, mock_request, mock_mip_tables):
        """Test that init creates a global_attributes_cache instance."""
        dataset = CordexDataset(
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
            CordexDataset(
                root=nonexistent_dir,
                request=mock_request,
                mip_tables=mock_mip_tables
            )

    def test_init_calls_parent_constructor(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that init calls parent StructuredDataset constructor."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            mip_table='day',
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


class TestCordexDatasetIsResponsible:
    """Tests for CordexDataset.is_responsible classmethod."""

    def test_is_responsible_returns_true_for_cordex_lowercase(self):
        """Test that is_responsible returns True for 'cordex' in lowercase."""
        result = CordexDataset.is_responsible('cordex')
        assert result is True

    def test_is_responsible_returns_true_for_cordex_uppercase(self):
        """Test that is_responsible returns True for 'CORDEX' in uppercase."""
        result = CordexDataset.is_responsible('CORDEX')
        assert result is True

    def test_is_responsible_returns_true_for_cordex_mixed_case(self):
        """Test that is_responsible returns True for 'Cordex' in mixed case."""
        result = CordexDataset.is_responsible('Cordex')
        assert result is True

    def test_is_responsible_returns_false_for_cf17(self):
        """Test that is_responsible returns False for 'cf17'."""
        result = CordexDataset.is_responsible('cf17')
        assert result is False

    def test_is_responsible_returns_false_for_cmip6(self):
        """Test that is_responsible returns False for 'cmip6'."""
        result = CordexDataset.is_responsible('cmip6')
        assert result is False

    def test_is_responsible_returns_false_for_empty_string(self):
        """Test that is_responsible returns False for empty string."""
        result = CordexDataset.is_responsible('')
        assert result is False

    def test_is_responsible_returns_boolean_type(self):
        """Test that is_responsible always returns a boolean type."""
        result_true = CordexDataset.is_responsible('cordex')
        assert isinstance(result_true, bool)

        result_false = CordexDataset.is_responsible('cf17')
        assert isinstance(result_false, bool)

    def test_is_responsible_is_classmethod(self):
        """Test that is_responsible can be called on the class without instantiation."""
        result = CordexDataset.is_responsible('cordex')
        assert isinstance(result, bool)


class TestCordexDatasetLoadDataset:
    """Tests for CordexDataset.load_dataset method."""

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
        mip_tables.tables = {'day': {}}
        return mip_tables

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        logger = Mock()
        return logger

    def test_load_dataset_sets_loader_class(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that load_dataset sets the _loader_class attribute."""
        dataset = CordexDataset(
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
        dataset = CordexDataset(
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
        dataset = CordexDataset(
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
        dataset = CordexDataset(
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


class TestCordexDatasetCheckFilename:
    """Tests for CordexDataset.check_filename method."""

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
        mip_tables.tables = {'day': {}}
        mip_tables.get_variables = Mock(return_value=['tas', 'pr'])
        return mip_tables

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        return Mock()

    def test_check_filename_valid_filename_without_date_range(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename with valid 9-part filename without date range."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-11',
            'driving_source_id': 'HadREM3-GA7-05',
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'r1i1p1f2',
            'institution_id': 'MOHC',
            'source_id': 'HadREM3-GA7-05'
        }.get(attr))

        # CORDEX filename format:
        # variable_id_domain_id_driving_source_id_driving_experiment_id_driving_variant_label_institution_id_source_id_versionrealization_frequency.nc
        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is True
        assert len(messages) == 0

    def test_check_filename_valid_filename_with_date_range(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename with valid 10-part filename with date range."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-11',
            'driving_source_id': 'HadREM3-GA7-05',
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'r1i1p1f2',
            'institution_id': 'MOHC',
            'source_id': 'HadREM3-GA7-05',
            'frequency': 'day'
        }.get(attr))

        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day_20000101-20001231.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is True
        assert len(messages) == 0

    def test_check_filename_domain_id_mismatch(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when domain_id doesn't match filename."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-22',  # Mismatch
            'driving_source_id': 'HadREM3-GA7-05',
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'r1i1p1f2',
            'institution_id': 'MOHC',
            'source_id': 'HadREM3-GA7-05'
        }.get(attr))

        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        assert any("domain_id" in msg and "EUR-22" in msg for msg in messages)

    def test_check_filename_driving_source_id_mismatch(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when driving_source_id doesn't match filename."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-11',
            'driving_source_id': 'DifferentModel',  # Mismatch
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'r1i1p1f2',
            'institution_id': 'MOHC',
            'source_id': 'HadREM3-GA7-05'
        }.get(attr))

        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        assert any("driving_source_id" in msg for msg in messages)

    def test_check_filename_driving_experiment_id_mismatch(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when driving_experiment_id doesn't match filename."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-11',
            'driving_source_id': 'HadREM3-GA7-05',
            'driving_experiment_id': 'historical',  # Mismatch
            'driving_variant_label': 'r1i1p1f2',
            'institution_id': 'MOHC',
            'source_id': 'HadREM3-GA7-05'
        }.get(attr))

        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        assert any("driving_experiment_id" in msg for msg in messages)

    def test_check_filename_invalid_driving_variant_label_format(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename with invalid driving_variant_label format."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-11',
            'driving_source_id': 'HadREM3-GA7-05',
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'invalid',  # Invalid format
            'institution_id': 'MOHC',
            'source_id': 'HadREM3-GA7-05'
        }.get(attr))

        # Invalid format in member_id position
        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_invalid_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        assert any("Invalid driving ensemble member" in msg for msg in messages)

    def test_check_filename_driving_variant_label_mismatch(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when driving_variant_label doesn't match filename."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-11',
            'driving_source_id': 'HadREM3-GA7-05',
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'r2i1p1f1',  # Different ensemble member
            'institution_id': 'MOHC',
            'source_id': 'HadREM3-GA7-05'
        }.get(attr))

        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        assert any("Driving ensemble member" in msg and "not consistent" in msg for msg in messages)

    def test_check_filename_institution_id_mismatch(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when institution_id doesn't match filename."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-11',
            'driving_source_id': 'HadREM3-GA7-05',
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'r1i1p1f2',
            'institution_id': 'DIFFERENT',  # Mismatch
            'source_id': 'HadREM3-GA7-05'
        }.get(attr))

        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        assert any("institution_id" in msg for msg in messages)

    def test_check_filename_source_id_mismatch(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when source_id doesn't match filename."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-11',
            'driving_source_id': 'HadREM3-GA7-05',
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'r1i1p1f2',
            'institution_id': 'MOHC',
            'source_id': 'DifferentModel'  # Mismatch
        }.get(attr))

        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        assert any("source_id" in msg for msg in messages)

    def test_check_filename_missing_attribute(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when required attribute is missing from file."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        def getncattr_side_effect(attr):
            if attr == 'domain_id':
                raise AttributeError("Missing attribute")
            return {
                'driving_source_id': 'HadREM3-GA7-05',
                'driving_experiment_id': 'evaluation',
                'driving_variant_label': 'r1i1p1f2',
                'institution_id': 'MOHC',
                'source_id': 'HadREM3-GA7-05'
            }.get(attr)

        mock_ds.getncattr = Mock(side_effect=getncattr_side_effect)

        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        # Should have a message about missing attribute
        assert any("domain_id" in msg and "missing" in msg for msg in messages)

    def test_check_filename_with_subexperiment_id_in_member_id(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when member_id contains a subexperiment_id."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-11',
            'driving_source_id': 'HadREM3-GA7-05',
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'r1i1p1f2',
            'institution_id': 'MOHC',
            'source_id': 'HadREM3-GA7-05'
        }.get(attr))

        # member_id can be variant_label-subexperiment_id format
        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2-s2000_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is True
        assert len(messages) == 0

    def test_check_filename_invalid_date_range(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename with invalid date range format."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-11',
            'driving_source_id': 'HadREM3-GA7-05',
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'r1i1p1f2',
            'institution_id': 'MOHC',
            'source_id': 'HadREM3-GA7-05',
            'frequency': 'day'
        }.get(attr))

        # Invalid date format
        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day_invalid-dates.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        # parse_date_range will raise ValidationError for invalid dates
        assert len(messages) > 0

    def test_check_filename_missing_frequency_with_date_range(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when frequency is missing but date range is present."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        def getncattr_side_effect(attr):
            if attr == 'frequency':
                raise AttributeError("Missing frequency")
            return {
                'domain_id': 'EUR-11',
                'driving_source_id': 'HadREM3-GA7-05',
                'driving_experiment_id': 'evaluation',
                'driving_variant_label': 'r1i1p1f2',
                'institution_id': 'MOHC',
                'source_id': 'HadREM3-GA7-05'
            }.get(attr)

        mock_ds.getncattr = Mock(side_effect=getncattr_side_effect)

        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day_20000101-20001231.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        # Should have a message about missing frequency
        assert any("frequency" in msg and "not present" in msg for msg in messages)

    def test_check_filename_returns_tuple(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that check_filename returns a tuple of (bool, list)."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-11',
            'driving_source_id': 'HadREM3-GA7-05',
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'r1i1p1f2',
            'institution_id': 'MOHC',
            'source_id': 'HadREM3-GA7-05'
        }.get(attr))

        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        result = dataset.check_filename(mock_ds, filename)

        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], bool)
        assert isinstance(result[1], list)

    def test_check_filename_with_multiple_attribute_mismatches(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test check_filename when multiple attributes don't match filename."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        mock_ds = Mock()
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'domain_id': 'EUR-22',  # Mismatch
            'driving_source_id': 'DifferentModel',  # Mismatch
            'driving_experiment_id': 'evaluation',
            'driving_variant_label': 'r1i1p1f2',
            'institution_id': 'MOHC',
            'source_id': 'HadREM3-GA7-05'
        }.get(attr))

        filename = 'hus1000_EUR-11_HadREM3-GA7-05_evaluation_r1i1p1f2_MOHC_HadREM3-GA7-05_fpsconv-x2yn2-v1_day.nc'
        valid, messages = dataset.check_filename(mock_ds, filename)

        assert valid is False
        # Should have multiple error messages
        assert len(messages) >= 2


class TestCordexDatasetAggregateFiles:
    """Tests for CordexDataset._aggregate_files method."""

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
        dataset = CordexDataset(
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
        dataset = CordexDataset(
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
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        dataset._dataset = ['file1.nc', 'file2.nc']

        mock_ds = Mock()
        mock_ds.__enter__ = Mock(return_value=mock_ds)
        mock_ds.__exit__ = Mock(return_value=False)
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'mip_era': 'CORDEX',
            'source_id': 'HadREM3-GA7-05',
            'table_id': 'day',
            'variant_label': 'r1i1p1f1',
            'grid_label': 'gn',
            'domain': 'EUR-11',
            'driving_experiment_id': 'evaluation',
            'frequency': 'day',
            'version_realization': 'v1',
            'driving_source_id': 'MOHC-HadGEM2-ES',
            'driving_variant_label': 'r1i1p1f2',
            'variable_id': 'tas',
            'variable_name': 'air_temperature'
        }.get(attr))

        dataset._loader_class = Mock(return_value=mock_ds)

        aggregated, var_names = dataset._aggregate_files()

        # Both files should be in same group
        assert len(aggregated) == 1
        file_index = list(aggregated.keys())[0]
        assert len(aggregated[file_index]) == 2

    def test_aggregate_files_creates_separate_groups_for_different_facets(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that _aggregate_files creates separate groups for different facets."""
        dataset = CordexDataset(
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

        def getncattr_side_effect(attr):
            file_num = call_count[0] // 13  # 13 attributes per file
            call_count[0] += 1

            base_attrs = {
                'mip_era': 'CORDEX',
                'source_id': 'HadREM3-GA7-05',
                'table_id': 'day',
                'variant_label': 'r1i1p1f1',
                'grid_label': 'gn',
                'domain': 'EUR-11',
                'driving_experiment_id': 'evaluation',
                'frequency': 'day',
                'version_realization': 'v1',
                'driving_source_id': 'MOHC-HadGEM2-ES',
                'driving_variant_label': 'r1i1p1f2'
            }

            if file_num == 0:
                base_attrs.update({'variable_id': 'tas', 'variable_name': 'air_temperature'})
            else:
                base_attrs.update({'variable_id': 'pr', 'variable_name': 'precipitation'})

            return base_attrs.get(attr)

        mock_ds.getncattr = Mock(side_effect=getncattr_side_effect)

        aggregated, var_names = dataset._aggregate_files()

        # Should have two separate groups
        assert len(aggregated) == 2

    def test_aggregate_files_uses_variable_id_when_variable_name_missing(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test fallback to variable_id when variable_name is missing."""
        dataset = CordexDataset(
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
        def getncattr_side_effect(attr):
            if attr == 'variable_name':
                raise AttributeError("variable_name not found")
            return {
                'mip_era': 'CORDEX',
                'source_id': 'HadREM3-GA7-05',
                'table_id': 'day',
                'variant_label': 'r1i1p1f1',
                'grid_label': 'gn',
                'domain': 'EUR-11',
                'driving_experiment_id': 'evaluation',
                'frequency': 'day',
                'version_realization': 'v1',
                'driving_source_id': 'MOHC-HadGEM2-ES',
                'driving_variant_label': 'r1i1p1f2',
                'variable_id': 'tas'
            }.get(attr)

        mock_ds.getncattr = Mock(side_effect=getncattr_side_effect)

        aggregated, var_names = dataset._aggregate_files()

        # Should use variable_id as var_name
        file_index = list(var_names.keys())[0]
        assert var_names[file_index] == 'tas'

    def test_aggregate_files_logs_error_on_attribute_error(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that _aggregate_files logs error when AttributeError occurs."""
        dataset = CordexDataset(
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
        mock_ds.getncattr = Mock(side_effect=AttributeError("Missing attribute"))

        aggregated, var_names = dataset._aggregate_files()

        # Should have logged error
        assert mock_logger.error.called
        assert 'file1.nc' in str(mock_logger.error.call_args)

    def test_aggregate_files_logs_info_message(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that _aggregate_files logs info message."""
        dataset = CordexDataset(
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

    def test_aggregate_files_stores_variable_names_by_file_index(self, temp_dir, mock_request, mock_mip_tables, mock_logger):
        """Test that _aggregate_files stores variable names indexed by file facets."""
        dataset = CordexDataset(
            root=temp_dir,
            request=mock_request,
            mip_tables=mock_mip_tables,
            logger=mock_logger
        )

        dataset._dataset = ['file1.nc']

        mock_ds = Mock()
        mock_ds.__enter__ = Mock(return_value=mock_ds)
        mock_ds.__exit__ = Mock(return_value=False)
        mock_ds.getncattr = Mock(side_effect=lambda attr: {
            'mip_era': 'CORDEX',
            'source_id': 'HadREM3-GA7-05',
            'table_id': 'day',
            'variant_label': 'r1i1p1f1',
            'grid_label': 'gn',
            'domain': 'EUR-11',
            'driving_experiment_id': 'evaluation',
            'frequency': 'day',
            'version_realization': 'v1',
            'driving_source_id': 'MOHC-HadGEM2-ES',
            'driving_variant_label': 'r1i1p1f2',
            'variable_id': 'tas',
            'variable_name': 'air_temperature'
        }.get(attr))

        dataset._loader_class = Mock(return_value=mock_ds)

        aggregated, var_names = dataset._aggregate_files()

        # Variable name should match the file index
        assert len(var_names) == 1
        file_index = list(var_names.keys())[0]
        assert var_names[file_index] == 'air_temperature'


class TestCordexDatasetClassStructure:
    """Tests for CordexDataset class structure and inheritance."""

    def test_cordexdataset_inherits_from_structured_dataset(self):
        """Test that CordexDataset inherits from StructuredDataset."""
        from cdds.qc.plugins.base.dataset import StructuredDataset

        assert issubclass(CordexDataset, StructuredDataset)

    def test_cordexdataset_has_all_required_methods(self):
        """Test that CordexDataset has all required methods."""
        required_methods = ['__init__', 'load_dataset', 'is_responsible',
                           'check_filename', '_aggregate_files']

        for method in required_methods:
            assert hasattr(CordexDataset, method)
            assert callable(getattr(CordexDataset, method))


class TestCordexDatasetModule:
    """Tests for the cordex.dataset module."""

    def test_module_can_be_imported(self):
        """Test that the cdds.qc.plugins.cordex.dataset module can be imported."""
        try:
            import cdds.qc.plugins.cordex.dataset
            assert True
        except ImportError as e:
            pytest.fail(f"Failed to import cdds.qc.plugins.cordex.dataset: {e}")

    def test_module_exports_cordexdataset_class(self):
        """Test that the module exports the CordexDataset class."""
        import cdds.qc.plugins.cordex.dataset

        assert hasattr(cdds.qc.plugins.cordex.dataset, 'CordexDataset')
        assert callable(getattr(cdds.qc.plugins.cordex.dataset, 'CordexDataset', None))
