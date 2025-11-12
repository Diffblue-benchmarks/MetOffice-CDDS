# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.data_request_interface.load module.
"""
import pytest
import os
from unittest.mock import Mock, patch, MagicMock

from cdds.data_request_interface.load import (
    DataRequestWrapper,
    ExperimentNotFoundError,
    DATA_REQUEST_BASE_DIR,
    FIELDS_TO_ALTER_PRIOR_TO_LOAD
)


class TestDataRequestWrapperInit:
    """Tests for DataRequestWrapper.__init__ method"""

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_init_with_default_basedir(self, mock_dreq_lib):
        """Test initialization with default basedir."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance
        wrapper = DataRequestWrapper('01.00.33')

        # Verify attributes
        assert wrapper.required_version == '01.00.33'
        assert wrapper.basedir == DATA_REQUEST_BASE_DIR
        assert wrapper.code_version == '01.00.33'
        assert wrapper.version == '01.00.33'
        assert wrapper._data_request == mock_data_request

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_init_with_custom_basedir(self, mock_dreq_lib):
        """Test initialization with custom basedir."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        custom_basedir = '/custom/path'

        # Create instance
        wrapper = DataRequestWrapper('01.00.33', basedir=custom_basedir)

        # Verify attributes
        assert wrapper.basedir == custom_basedir
        assert wrapper.required_version == '01.00.33'

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_init_calls_load_method(self, mock_dreq_lib):
        """Test that __init__ calls _load_data_request_at_version."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance (should call _load_data_request_at_version)
        wrapper = DataRequestWrapper('01.00.33')

        # Verify loadDreq was called
        mock_dreq_lib.loadDreq.assert_called_once()


class TestLoadDataRequestAtVersion:
    """Tests for DataRequestWrapper._load_data_request_at_version method"""

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_load_same_version_as_code(self, mock_dreq_lib):
        """Test loading data request when code version matches required version."""
        # Setup mocks - same version
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance
        wrapper = DataRequestWrapper('01.00.33')

        # Verify no fields were altered (same version)
        mock_dreq_lib.loadDreq.assert_called_once()
        assert wrapper._data_request.version == '01.00.33'
        assert wrapper._data_request.code_version == '01.00.33'

    @patch('os.path.exists')
    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_load_different_version(self, mock_dreq_lib, mock_exists):
        """Test loading data request with different version than code."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_exists.return_value = True

        # Store original values that will be modified
        for field in FIELDS_TO_ALTER_PRIOR_TO_LOAD:
            setattr(mock_dreq_lib, field, f'original_{field}')

        mock_data_request = Mock()
        mock_data_request.version = '01.00.31'
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance with different version
        wrapper = DataRequestWrapper('01.00.31', basedir='/test/base')

        # Verify loadDreq was called
        mock_dreq_lib.loadDreq.assert_called_once()

        # Verify files_loaded attribute was set
        assert isinstance(wrapper.files_loaded, dict)
        assert len(wrapper.files_loaded) == len(FIELDS_TO_ALTER_PRIOR_TO_LOAD)

    @patch('os.path.exists')
    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_load_missing_version_directory(self, mock_dreq_lib, mock_exists):
        """Test that IOError is raised when version directory doesn't exist."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_exists.return_value = False

        # Store original values
        for field in FIELDS_TO_ALTER_PRIOR_TO_LOAD:
            setattr(mock_dreq_lib, field, f'original_{field}')

        # Attempt to create instance with non-existent version
        with pytest.raises(IOError) as exc_info:
            DataRequestWrapper('01.00.31', basedir='/test/base')

        assert 'File or directory does not exist' in str(exc_info.value)

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_load_version_mismatch(self, mock_dreq_lib):
        """Test RuntimeError when loaded version doesn't match required."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.30'  # Different version
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Attempt to create instance
        with pytest.raises(RuntimeError) as exc_info:
            DataRequestWrapper('01.00.33')

        assert 'Data request version mismatch' in str(exc_info.value)

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_load_version_with_suffix(self, mock_dreq_lib):
        """Test loading when version has a suffix (should log warning but succeed)."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33-beta'  # Has suffix
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance (should succeed with warning)
        wrapper = DataRequestWrapper('01.00.33')

        # Verify it loaded successfully
        assert wrapper.version == '01.00.33-beta'
        assert wrapper.required_version == '01.00.33'

    @patch('os.path.exists')
    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_load_restores_original_values(self, mock_dreq_lib, mock_exists):
        """Test that original module values are restored after loading."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_exists.return_value = True

        # Store original values
        original_values = {}
        for field in FIELDS_TO_ALTER_PRIOR_TO_LOAD:
            original_value = f'original_{field}_value'
            setattr(mock_dreq_lib, field, original_value)
            original_values[field] = original_value

        mock_data_request = Mock()
        mock_data_request.version = '01.00.31'
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance with different version
        wrapper = DataRequestWrapper('01.00.31', basedir='/test/base')

        # Verify original values were restored
        for field, original_value in original_values.items():
            assert getattr(mock_dreq_lib, field) == original_value

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_load_sets_code_version_attribute(self, mock_dreq_lib):
        """Test that code_version is added to data request object."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance
        wrapper = DataRequestWrapper('01.00.33')

        # Verify code_version was set on the data request object
        assert wrapper._data_request.code_version == '01.00.33'


class TestGetExperimentUid:
    """Tests for DataRequestWrapper.get_experiment_uid method"""

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_experiment_uid_exact_match(self, mock_dreq_lib):
        """Test getting experiment uid with exact name match."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'
        mock_data_request.inx.experiment.label = {
            'piControl': ['uid-12345']
        }
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        uid = wrapper.get_experiment_uid('piControl')

        # Verify
        assert uid == 'uid-12345'

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_experiment_uid_uppercase_fallback(self, mock_dreq_lib):
        """Test getting experiment uid with uppercase fallback."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'
        mock_data_request.inx.experiment.label = {
            'PICONTROL': ['uid-12345']
        }
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        uid = wrapper.get_experiment_uid('piControl')

        # Verify it found the uppercase version
        assert uid == 'uid-12345'

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_experiment_uid_lowercase_fallback(self, mock_dreq_lib):
        """Test getting experiment uid with lowercase fallback."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'
        mock_data_request.inx.experiment.label = {
            'picontrol': ['uid-12345']
        }
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        uid = wrapper.get_experiment_uid('PICONTROL')

        # Verify it found the lowercase version
        assert uid == 'uid-12345'

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_experiment_uid_not_found(self, mock_dreq_lib):
        """Test ExperimentNotFoundError when experiment doesn't exist."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'
        mock_data_request.inx.experiment.label = {
            'piControl': ['uid-12345']
        }
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method with non-existent experiment
        wrapper = DataRequestWrapper('01.00.33')
        with pytest.raises(ExperimentNotFoundError) as exc_info:
            wrapper.get_experiment_uid('nonexistent')

        assert 'Experiment name "nonexistent" not found' in str(exc_info.value)
        assert '01.00.33' in str(exc_info.value)

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_experiment_uid_multiple_uids(self, mock_dreq_lib):
        """Test RuntimeError when multiple UIDs found for experiment."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'
        mock_data_request.inx.experiment.label = {
            'piControl': ['uid-12345', 'uid-67890']
        }
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        with pytest.raises(RuntimeError) as exc_info:
            wrapper.get_experiment_uid('piControl')

        assert 'Found multiple experiment uids' in str(exc_info.value)
        assert 'piControl' in str(exc_info.value)


class TestGetObjectDictionary:
    """Tests for DataRequestWrapper.get_object_dictionary method"""

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_object_dictionary_cmorvar(self, mock_dreq_lib):
        """Test getting object dictionary for CMORvar type."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'

        mock_cmorvar_dict = {
            'uid-1': Mock(label='tas'),
            'uid-2': Mock(label='pr')
        }
        mock_data_request.inx.CMORvar.uid = mock_cmorvar_dict
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        result = wrapper.get_object_dictionary('CMORvar')

        # Verify
        assert result == mock_cmorvar_dict
        assert len(result) == 2

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_object_dictionary_requestitem(self, mock_dreq_lib):
        """Test getting object dictionary for requestItem type."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'

        mock_requestitem_dict = {
            'uid-req-1': Mock(),
            'uid-req-2': Mock()
        }
        mock_data_request.inx.requestItem.uid = mock_requestitem_dict
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        result = wrapper.get_object_dictionary('requestItem')

        # Verify
        assert result == mock_requestitem_dict
        assert len(result) == 2

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_object_dictionary_empty(self, mock_dreq_lib):
        """Test getting object dictionary when type has no objects."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'

        mock_data_request.inx.emptyType.uid = {}
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        result = wrapper.get_object_dictionary('emptyType')

        # Verify
        assert result == {}


class TestGetObjectByUid:
    """Tests for DataRequestWrapper.get_object_by_uid method"""

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_object_by_uid_success(self, mock_dreq_lib):
        """Test successfully getting object by uid."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'

        mock_object = Mock(label='tas', uid='uid-12345')
        mock_data_request.inx.uid = {
            'uid-12345': mock_object,
            'uid-67890': Mock()
        }
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        result = wrapper.get_object_by_uid('uid-12345')

        # Verify
        assert result == mock_object
        assert result.uid == 'uid-12345'

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_object_by_uid_different_types(self, mock_dreq_lib):
        """Test getting objects of different types by uid."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'

        mock_cmorvar = Mock(label='tas', type='CMORvar')
        mock_experiment = Mock(label='piControl', type='experiment')
        mock_data_request.inx.uid = {
            'uid-var-1': mock_cmorvar,
            'uid-exp-1': mock_experiment
        }
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        var_result = wrapper.get_object_by_uid('uid-var-1')
        exp_result = wrapper.get_object_by_uid('uid-exp-1')

        # Verify
        assert var_result == mock_cmorvar
        assert exp_result == mock_experiment


class TestGetObjectByLabel:
    """Tests for DataRequestWrapper.get_object_by_label method"""

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_object_by_label_single_match(self, mock_dreq_lib):
        """Test getting object by label with single match."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'

        mock_object = Mock(label='tas', uid='uid-12345')
        mock_data_request.inx.CMORvar.label = {
            'tas': ['uid-12345']
        }
        mock_data_request.inx.uid = {
            'uid-12345': mock_object
        }
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        result = wrapper.get_object_by_label('CMORvar', 'tas')

        # Verify
        assert len(result) == 1
        assert result[0] == mock_object

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_object_by_label_multiple_matches(self, mock_dreq_lib):
        """Test getting objects by label with multiple matches."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'

        mock_object1 = Mock(label='tas', uid='uid-12345')
        mock_object2 = Mock(label='tas', uid='uid-67890')
        mock_data_request.inx.CMORvar.label = {
            'tas': ['uid-12345', 'uid-67890']
        }
        mock_data_request.inx.uid = {
            'uid-12345': mock_object1,
            'uid-67890': mock_object2
        }
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        result = wrapper.get_object_by_label('CMORvar', 'tas')

        # Verify
        assert len(result) == 2
        assert mock_object1 in result
        assert mock_object2 in result

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_object_by_label_no_matches(self, mock_dreq_lib):
        """Test getting objects by label with no matches raises KeyError."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'

        mock_data_request.inx.CMORvar.label = {
            'tas': ['uid-12345']
        }
        mock_data_request.inx.uid = {
            'uid-12345': Mock()
        }
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')

        # Verify - should raise KeyError when accessing label dict with non-existent key
        with pytest.raises(KeyError):
            wrapper.get_object_by_label('CMORvar', 'nonexistent')

    @patch('cdds.data_request_interface.load.data_request_lib')
    def test_get_object_by_label_different_types(self, mock_dreq_lib):
        """Test getting objects by label for different object types."""
        # Setup mocks
        mock_dreq_lib.version = '01.00.33'
        mock_data_request = Mock()
        mock_data_request.version = '01.00.33'

        mock_cmorvar = Mock(label='tas', uid='uid-var-1')
        mock_experiment = Mock(label='piControl', uid='uid-exp-1')

        mock_data_request.inx.CMORvar.label = {'tas': ['uid-var-1']}
        mock_data_request.inx.experiment.label = {'piControl': ['uid-exp-1']}
        mock_data_request.inx.uid = {
            'uid-var-1': mock_cmorvar,
            'uid-exp-1': mock_experiment
        }
        mock_dreq_lib.loadDreq.return_value = mock_data_request

        # Create instance and call method
        wrapper = DataRequestWrapper('01.00.33')
        var_result = wrapper.get_object_by_label('CMORvar', 'tas')
        exp_result = wrapper.get_object_by_label('experiment', 'piControl')

        # Verify
        assert len(var_result) == 1
        assert var_result[0] == mock_cmorvar
        assert len(exp_result) == 1
        assert exp_result[0] == mock_experiment


class TestExperimentNotFoundError:
    """Tests for ExperimentNotFoundError exception"""

    def test_exception_can_be_raised(self):
        """Test that ExperimentNotFoundError can be raised."""
        with pytest.raises(ExperimentNotFoundError):
            raise ExperimentNotFoundError("Test message")

    def test_exception_message(self):
        """Test that ExperimentNotFoundError preserves message."""
        message = "Experiment xyz not found"
        with pytest.raises(ExperimentNotFoundError) as exc_info:
            raise ExperimentNotFoundError(message)

        assert str(exc_info.value) == message

    def test_exception_is_exception_subclass(self):
        """Test that ExperimentNotFoundError is an Exception subclass."""
        assert issubclass(ExperimentNotFoundError, Exception)
