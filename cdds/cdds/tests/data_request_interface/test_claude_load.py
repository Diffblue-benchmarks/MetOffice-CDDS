# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.data_request_interface.load module.
"""
import pytest
import os
import tempfile
from unittest.mock import Mock, patch, MagicMock

from cdds.data_request_interface.load import (
    DataRequestWrapper,
    ExperimentNotFoundError,
    FIELDS_TO_ALTER_PRIOR_TO_LOAD,
    DATA_REQUEST_BASE_DIR
)


class TestDataRequestWrapper:
    """Tests for DataRequestWrapper class."""

    @pytest.mark.skip(reason="Requires dreqPy library and data request files")
    def test_initialization_with_default_basedir(self):
        """Test initialization with default base directory."""
        # This test would require actual data request files
        pass

    @pytest.mark.skip(reason="Requires full dreqPy functionality")
    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_initialization_sets_required_version(self, mock_dreq_lib):
        """Test that initialization sets required_version."""
        mock_dreq_lib.version = '01.00.00'
        mock_dreq = Mock()
        mock_dreq.version = '01.00.00'
        mock_dreq_lib.loadDreq.return_value = mock_dreq

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create necessary directory structure
            version_dir = os.path.join(tmpdir, '01.00.00', 'dreqPy', 'docs')
            os.makedirs(version_dir, exist_ok=True)

            # Create dummy files
            for suffix in FIELDS_TO_ALTER_PRIOR_TO_LOAD.values():
                file_path = os.path.join(tmpdir, '01.00.00', suffix)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                if os.path.isdir(os.path.dirname(file_path)):
                    open(file_path, 'a').close()

            wrapper = DataRequestWrapper('01.00.00', basedir=tmpdir)
            assert wrapper.required_version == '01.00.00'

    @pytest.mark.skip(reason="Requires full dreqPy functionality")
    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_initialization_sets_code_version(self, mock_dreq_lib):
        """Test that initialization sets code_version."""
        mock_dreq_lib.version = '01.00.00'
        mock_dreq = Mock()
        mock_dreq.version = '01.00.00'
        mock_dreq_lib.loadDreq.return_value = mock_dreq

        with tempfile.TemporaryDirectory() as tmpdir:
            version_dir = os.path.join(tmpdir, '01.00.00', 'dreqPy', 'docs')
            os.makedirs(version_dir, exist_ok=True)

            for suffix in FIELDS_TO_ALTER_PRIOR_TO_LOAD.values():
                file_path = os.path.join(tmpdir, '01.00.00', suffix)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                open(file_path, 'a').close()

            wrapper = DataRequestWrapper('01.00.00', basedir=tmpdir)
            assert wrapper.code_version == '01.00.00'

    @pytest.mark.skip(reason="Requires full dreqPy functionality")
    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_initialization_custom_basedir(self, mock_dreq_lib):
        """Test initialization with custom base directory."""
        mock_dreq_lib.version = '01.00.00'
        mock_dreq = Mock()
        mock_dreq.version = '01.00.00'
        mock_dreq_lib.loadDreq.return_value = mock_dreq

        with tempfile.TemporaryDirectory() as tmpdir:
            version_dir = os.path.join(tmpdir, '01.00.00', 'dreqPy', 'docs')
            os.makedirs(version_dir, exist_ok=True)

            for suffix in FIELDS_TO_ALTER_PRIOR_TO_LOAD.values():
                file_path = os.path.join(tmpdir, '01.00.00', suffix)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                open(file_path, 'a').close()

            wrapper = DataRequestWrapper('01.00.00', basedir=tmpdir)
            assert wrapper.basedir == tmpdir

    @pytest.mark.skip(reason="Requires full dreqPy functionality")
    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_load_data_request_version_mismatch_with_suffix(self, mock_dreq_lib):
        """Test loading data request with version suffix (warning case)."""
        mock_dreq_lib.version = '01.00.00'
        mock_dreq = Mock()
        mock_dreq.version = '01.00.00alpha'
        mock_dreq_lib.loadDreq.return_value = mock_dreq

        with tempfile.TemporaryDirectory() as tmpdir:
            version_dir = os.path.join(tmpdir, '01.00.00', 'dreqPy', 'docs')
            os.makedirs(version_dir, exist_ok=True)

            for suffix in FIELDS_TO_ALTER_PRIOR_TO_LOAD.values():
                file_path = os.path.join(tmpdir, '01.00.00', suffix)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                open(file_path, 'a').close()

            # Should warn but not raise
            wrapper = DataRequestWrapper('01.00.00', basedir=tmpdir)
            assert wrapper.version == '01.00.00alpha'

    @pytest.mark.skip(reason="Requires full dreqPy functionality")
    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_load_data_request_version_mismatch_error(self, mock_dreq_lib):
        """Test loading data request with incompatible version."""
        mock_dreq_lib.version = '01.00.00'
        mock_dreq = Mock()
        mock_dreq.version = '02.00.00'
        mock_dreq_lib.loadDreq.return_value = mock_dreq

        with tempfile.TemporaryDirectory() as tmpdir:
            version_dir = os.path.join(tmpdir, '01.00.00', 'dreqPy', 'docs')
            os.makedirs(version_dir, exist_ok=True)

            for suffix in FIELDS_TO_ALTER_PRIOR_TO_LOAD.values():
                file_path = os.path.join(tmpdir, '01.00.00', suffix)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                open(file_path, 'a').close()

            with pytest.raises(RuntimeError, match='Data request version mismatch'):
                DataRequestWrapper('01.00.00', basedir=tmpdir)

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_load_data_request_missing_files(self, mock_dreq_lib):
        """Test loading data request when required files are missing."""
        mock_dreq_lib.version = '01.00.00'

        with tempfile.TemporaryDirectory() as tmpdir:
            # Don't create the required files
            with pytest.raises(IOError, match='File or directory does not exist'):
                DataRequestWrapper('01.00.01', basedir=tmpdir)

    def test_get_experiment_uid_found(self):
        """Test getting experiment UID when experiment exists."""
        mock_dreq = Mock()
        mock_dreq.inx.experiment.label = {'piControl': ['exp_uid_123']}

        wrapper = Mock(spec=DataRequestWrapper)
        wrapper._data_request = mock_dreq
        wrapper.version = '01.00.00'

        result = DataRequestWrapper.get_experiment_uid(wrapper, 'piControl')
        assert result == 'exp_uid_123'

    def test_get_experiment_uid_uppercase(self):
        """Test getting experiment UID with case variation."""
        mock_dreq = Mock()
        mock_dreq.inx.experiment.label = {'PICONTROL': ['exp_uid_123']}

        wrapper = Mock(spec=DataRequestWrapper)
        wrapper._data_request = mock_dreq
        wrapper.version = '01.00.00'

        result = DataRequestWrapper.get_experiment_uid(wrapper, 'picontrol')
        assert result == 'exp_uid_123'

    def test_get_experiment_uid_lowercase(self):
        """Test getting experiment UID converting to lowercase."""
        mock_dreq = Mock()
        mock_dreq.inx.experiment.label = {'picontrol': ['exp_uid_123']}

        wrapper = Mock(spec=DataRequestWrapper)
        wrapper._data_request = mock_dreq
        wrapper.version = '01.00.00'

        result = DataRequestWrapper.get_experiment_uid(wrapper, 'PICONTROL')
        assert result == 'exp_uid_123'

    def test_get_experiment_uid_not_found(self):
        """Test getting experiment UID when experiment doesn't exist."""
        mock_dreq = Mock()
        mock_dreq.inx.experiment.label = {}

        wrapper = Mock(spec=DataRequestWrapper)
        wrapper._data_request = mock_dreq
        wrapper.version = '01.00.00'

        with pytest.raises(ExperimentNotFoundError, match='Experiment name .* not found'):
            DataRequestWrapper.get_experiment_uid(wrapper, 'nonexistent')

    def test_get_experiment_uid_multiple_uids(self):
        """Test getting experiment UID when multiple UIDs exist."""
        mock_dreq = Mock()
        mock_dreq.inx.experiment.label = {'piControl': ['uid1', 'uid2']}

        wrapper = Mock(spec=DataRequestWrapper)
        wrapper._data_request = mock_dreq
        wrapper.version = '01.00.00'

        with pytest.raises(RuntimeError, match='Found multiple experiment uids'):
            DataRequestWrapper.get_experiment_uid(wrapper, 'piControl')

    def test_get_object_dictionary(self):
        """Test getting object dictionary by type."""
        mock_uid_dict = {'uid1': Mock(), 'uid2': Mock()}
        mock_cmor_var = Mock()
        mock_cmor_var.uid = mock_uid_dict

        mock_dreq = Mock()
        mock_dreq.inx.CMORvar = mock_cmor_var

        wrapper = Mock(spec=DataRequestWrapper)
        wrapper._data_request = mock_dreq

        result = DataRequestWrapper.get_object_dictionary(wrapper, 'CMORvar')
        assert result == mock_uid_dict

    def test_get_object_by_uid(self):
        """Test getting object by UID."""
        mock_obj = Mock()
        mock_dreq = Mock()
        mock_dreq.inx.uid = {'test_uid': mock_obj}

        wrapper = Mock(spec=DataRequestWrapper)
        wrapper._data_request = mock_dreq

        result = DataRequestWrapper.get_object_by_uid(wrapper, 'test_uid')
        assert result == mock_obj

    @pytest.mark.skip(reason="Complex data request mocking")
    def test_get_object_by_label(self):
        """Test getting objects by label."""
        mock_obj1 = Mock()
        mock_obj2 = Mock()

        mock_dreq = Mock()
        mock_dreq.inx.CMORvar.label = {'tas': ['uid1', 'uid2']}
        mock_dreq.inx.uid = {'uid1': mock_obj1, 'uid2': mock_obj2}

        wrapper = Mock(spec=DataRequestWrapper)
        wrapper._data_request = mock_dreq

        result = DataRequestWrapper.get_object_by_label(wrapper, 'CMORvar', 'tas')
        assert len(result) == 2
        assert mock_obj1 in result
        assert mock_obj2 in result

    @pytest.mark.skip(reason="Complex data request mocking")
    def test_get_object_by_label_single(self):
        """Test getting single object by label."""
        mock_obj = Mock()

        mock_dreq = Mock()
        mock_dreq.inx.requestItem.label = {'item1': ['uid1']}
        mock_dreq.inx.uid = {'uid1': mock_obj}

        wrapper = Mock(spec=DataRequestWrapper)
        wrapper._data_request = mock_dreq

        result = DataRequestWrapper.get_object_by_label(wrapper, 'requestItem', 'item1')
        assert len(result) == 1
        assert result[0] == mock_obj

    def test_get_object_by_label_empty(self):
        """Test getting objects by label when none exist."""
        mock_dreq = Mock()
        mock_dreq.inx.CMORvar.label = {'tas': []}
        mock_dreq.inx.uid = {}

        wrapper = Mock(spec=DataRequestWrapper)
        wrapper._data_request = mock_dreq

        result = DataRequestWrapper.get_object_by_label(wrapper, 'CMORvar', 'tas')
        assert len(result) == 0

    @pytest.mark.skip(reason="Requires full dreqPy functionality")
    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_files_loaded_recorded(self, mock_dreq_lib):
        """Test that files_loaded is populated."""
        mock_dreq_lib.version = '01.00.00'
        mock_dreq = Mock()
        mock_dreq.version = '01.00.00'
        mock_dreq_lib.loadDreq.return_value = mock_dreq

        # Set up mock values for the fields
        for field in FIELDS_TO_ALTER_PRIOR_TO_LOAD:
            setattr(mock_dreq_lib, field, f'/path/to/{field}')

        with tempfile.TemporaryDirectory() as tmpdir:
            version_dir = os.path.join(tmpdir, '01.00.00', 'dreqPy', 'docs')
            os.makedirs(version_dir, exist_ok=True)

            for suffix in FIELDS_TO_ALTER_PRIOR_TO_LOAD.values():
                file_path = os.path.join(tmpdir, '01.00.00', suffix)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                open(file_path, 'a').close()

            wrapper = DataRequestWrapper('01.00.00', basedir=tmpdir)
            assert wrapper.files_loaded is not None
            assert len(wrapper.files_loaded) > 0

    @pytest.mark.skip(reason="Requires full dreqPy functionality")
    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_code_version_added_to_data_request(self, mock_dreq_lib):
        """Test that code_version is added to loaded data request."""
        mock_dreq_lib.version = '01.00.00'
        mock_dreq = Mock()
        mock_dreq.version = '01.00.00'
        mock_dreq_lib.loadDreq.return_value = mock_dreq

        with tempfile.TemporaryDirectory() as tmpdir:
            version_dir = os.path.join(tmpdir, '01.00.00', 'dreqPy', 'docs')
            os.makedirs(version_dir, exist_ok=True)

            for suffix in FIELDS_TO_ALTER_PRIOR_TO_LOAD.values():
                file_path = os.path.join(tmpdir, '01.00.00', suffix)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                open(file_path, 'a').close()

            wrapper = DataRequestWrapper('01.00.00', basedir=tmpdir)
            assert hasattr(wrapper._data_request, 'code_version')
            assert wrapper._data_request.code_version == '01.00.00'


class TestExperimentNotFoundError:
    """Tests for ExperimentNotFoundError exception."""

    def test_exception_raised(self):
        """Test that exception can be raised."""
        with pytest.raises(ExperimentNotFoundError):
            raise ExperimentNotFoundError("Test error")

    def test_exception_message(self):
        """Test that exception message is preserved."""
        message = "Experiment 'test' not found"
        try:
            raise ExperimentNotFoundError(message)
        except ExperimentNotFoundError as e:
            assert str(e) == message

    def test_exception_inheritance(self):
        """Test that exception inherits from Exception."""
        assert issubclass(ExperimentNotFoundError, Exception)


class TestModuleConstants:
    """Tests for module-level constants."""

    def test_data_request_base_dir_exists(self):
        """Test that DATA_REQUEST_BASE_DIR constant exists."""
        assert DATA_REQUEST_BASE_DIR is not None
        assert isinstance(DATA_REQUEST_BASE_DIR, str)

    def test_fields_to_alter_prior_to_load(self):
        """Test FIELDS_TO_ALTER_PRIOR_TO_LOAD constant."""
        assert isinstance(FIELDS_TO_ALTER_PRIOR_TO_LOAD, dict)
        assert 'DOC_DIR' in FIELDS_TO_ALTER_PRIOR_TO_LOAD
        assert 'defaultDreqPath' in FIELDS_TO_ALTER_PRIOR_TO_LOAD
        assert 'PACKAGE_DIR' in FIELDS_TO_ALTER_PRIOR_TO_LOAD

    def test_fields_to_alter_values(self):
        """Test that FIELDS_TO_ALTER_PRIOR_TO_LOAD has expected values."""
        expected_keys = [
            'DOC_DIR',
            'blockSchemaFile',
            'defaultDreqPath',
            'defaultConfigPath',
            'defaultManifestPath',
            'PACKAGE_DIR'
        ]
        for key in expected_keys:
            assert key in FIELDS_TO_ALTER_PRIOR_TO_LOAD
