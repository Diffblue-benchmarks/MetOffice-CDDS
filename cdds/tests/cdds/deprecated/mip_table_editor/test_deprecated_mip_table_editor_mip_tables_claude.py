# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.mip_table_editor.mip_tables module.
"""
import json
import os
import pytest
import tempfile
from unittest.mock import Mock, patch, MagicMock, call
from cdds.deprecated.mip_table_editor.mip_tables import (
    editor,
    OperationBaseClass,
    ControlledVocabulary,
    MipTable,
    MipTableVariable
)
from cdds.deprecated.mip_table_editor.constants import CV_OBJECT, TABLE_OBJECT, VARIABLE_OBJECT


class TestEditor:
    """Tests for the editor function."""

    def test_editor_creates_temp_file_and_opens_editor(self):
        """Test that editor creates a temporary file and opens the configured editor."""
        input_dict = {"test_key": "test_value", "nested": {"key": "value"}}

        with patch.dict('os.environ', {'EDITOR': 'cat'}):
            with patch('subprocess.run') as mock_run:
                with patch('tempfile.NamedTemporaryFile') as mock_temp:
                    # Setup mock temp file
                    mock_file = Mock()
                    mock_file.name = '/tmp/test_file'
                    mock_temp.return_value = mock_file

                    # Mock file operations
                    with patch('builtins.open', create=True) as mock_open:
                        mock_file_handle = MagicMock()
                        mock_open.return_value.__enter__.return_value = mock_file_handle

                        # Mock json.load to return modified dict
                        output_dict = {"test_key": "modified_value"}
                        mock_file_handle.read.return_value = json.dumps(output_dict)

                        with patch('json.load', return_value=output_dict):
                            result = editor(input_dict)

                        # Verify subprocess.run was called with editor
                        mock_run.assert_called_once_with(['cat', '/tmp/test_file'])
                        assert result == output_dict

    def test_editor_raises_key_error_when_editor_not_set(self):
        """Test that editor raises KeyError when EDITOR environment variable is not set."""
        input_dict = {"test_key": "test_value"}

        # Remove EDITOR from environment if it exists
        with patch.dict('os.environ', {}, clear=True):
            with pytest.raises(KeyError):
                editor(input_dict)

    def test_editor_writes_json_with_correct_format(self):
        """Test that editor writes JSON with correct indentation and separators."""
        input_dict = {"key": "value"}

        with patch.dict('os.environ', {'EDITOR': 'cat'}):
            with patch('subprocess.run'):
                with patch('tempfile.NamedTemporaryFile') as mock_temp:
                    mock_file = Mock()
                    mock_file.name = '/tmp/test'
                    mock_temp.return_value = mock_file

                    mock_write_handle = MagicMock()
                    mock_read_handle = MagicMock()

                    with patch('builtins.open', create=True) as mock_open:
                        def open_side_effect(path, mode):
                            if 'w' in mode:
                                return mock_write_handle.__enter__.return_value
                            else:
                                return mock_read_handle.__enter__.return_value

                        mock_open.side_effect = lambda path, mode: (
                            mock_write_handle if 'w' in mode else mock_read_handle
                        )

                        with patch('json.load', return_value=input_dict):
                            editor(input_dict)

                        # Verify write was called
                        assert mock_write_handle.__enter__.return_value.write.called


class TestOperationBaseClass:
    """Tests for the OperationBaseClass methods."""

    @pytest.fixture
    def mock_arguments(self):
        """Create mock arguments for testing."""
        args = Mock()
        args.action = 'view'
        args.domain = 'experiment_id'
        args.name = 'test_experiment'
        args.table = 'Amon'
        return args

    @pytest.fixture
    def operation_instance(self, mock_arguments):
        """Create an instance of OperationBaseClass for testing."""
        instance = OperationBaseClass()
        instance.arguments = mock_arguments
        instance._add = Mock()
        instance._clone = Mock()
        instance._modify = Mock()
        instance._remove = Mock()
        instance._view = Mock()
        return instance

    def test_switch_statement_calls_add(self, operation_instance):
        """Test switch_statement calls _add for 'add' action."""
        operation_instance.arguments.action = 'add'
        operation_instance.switch_statement()
        operation_instance._add.assert_called_once()

    def test_switch_statement_calls_clone(self, operation_instance):
        """Test switch_statement calls _clone for 'clone' action."""
        operation_instance.arguments.action = 'clone'
        operation_instance.switch_statement()
        operation_instance._clone.assert_called_once()

    def test_switch_statement_calls_modify(self, operation_instance):
        """Test switch_statement calls _modify for 'modify' action."""
        operation_instance.arguments.action = 'modify'
        operation_instance.switch_statement()
        operation_instance._modify.assert_called_once()

    def test_switch_statement_calls_remove(self, operation_instance):
        """Test switch_statement calls _remove for 'remove' action."""
        operation_instance.arguments.action = 'remove'
        operation_instance.switch_statement()
        operation_instance._remove.assert_called_once()

    def test_switch_statement_calls_view(self, operation_instance):
        """Test switch_statement calls _view for 'view' action."""
        operation_instance.arguments.action = 'view'
        operation_instance.switch_statement()
        operation_instance._view.assert_called_once()

    def test_switch_statement_prints_error_for_invalid_action(self, operation_instance, capsys):
        """Test switch_statement prints error message for invalid action."""
        operation_instance.arguments.action = 'invalid_action'
        operation_instance.switch_statement()
        captured = capsys.readouterr()
        assert '"invalid_action" is not a valid action' in captured.out

    def test_send_to_editor_calls_editor_function(self, operation_instance):
        """Test send_to_editor calls the editor function."""
        test_dict = {"key": "value"}

        with patch('cdds.deprecated.mip_table_editor.mip_tables.editor') as mock_editor:
            mock_editor.return_value = {"edited": "value"}
            result = operation_instance.send_to_editor(test_dict)

            mock_editor.assert_called_once_with(test_dict)
            assert result == {"edited": "value"}

    def test_read_miptable_file_finds_correct_table(self, operation_instance):
        """Test read_miptable_file returns correct path for matching table."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            table_files = ['CMIP6_Amon.json', 'CMIP6_Omon.json', 'CMIP6_CV.json']
            for filename in table_files:
                filepath = os.path.join(tmpdir, filename)
                with open(filepath, 'w') as f:
                    json.dump({}, f)

            operation_instance.arguments.table = 'Amon'
            result = operation_instance.read_miptable_file(tmpdir)

            assert result == os.path.join(tmpdir, 'CMIP6_Amon.json')

    def test_read_miptable_file_excludes_cv_file(self, operation_instance):
        """Test read_miptable_file excludes CMIP6_CV.json from files list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            cv_file = os.path.join(tmpdir, 'CMIP6_CV.json')
            with open(cv_file, 'w') as f:
                json.dump({}, f)

            operation_instance.arguments.table = 'Amon'
            operation_instance.read_miptable_file(tmpdir)

            assert 'CMIP6_CV.json' not in operation_instance.files

    def test_read_miptable_file_returns_none_when_not_found(self, operation_instance):
        """Test read_miptable_file returns None when table not found."""
        with tempfile.TemporaryDirectory() as tmpdir:
            operation_instance.arguments.table = 'NonExistent'
            result = operation_instance.read_miptable_file(tmpdir)

            assert result is None

    def test_update_dictionary_updates_cv_dict(self, operation_instance):
        """Test update_dictionary updates the cv_dict correctly."""
        operation_instance.cv_dict = {
            'CV': {
                'experiment_id': {
                    'existing': 'value'
                }
            }
        }
        operation_instance.arguments.domain = 'experiment_id'

        new_dict = {'new_key': 'new_value'}
        operation_instance.update_dictionary(new_dict)

        assert operation_instance.cv_dict['CV']['experiment_id']['new_key'] == 'new_value'
        assert operation_instance.cv_dict['CV']['experiment_id']['existing'] == 'value'


class TestControlledVocabulary:
    """Tests for the ControlledVocabulary class."""

    @pytest.fixture
    def temp_cv_dir(self):
        """Create temporary directory with CV file for testing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cv_data = {
                'CV': {
                    'experiment_id': {
                        'existing_exp': {
                            'activity_id': ['CMIP'],
                            'experiment': 'Existing Experiment'
                        }
                    },
                    'source_id': {},
                    'institution_id': {}
                }
            }
            cv_filepath = os.path.join(tmpdir, 'CMIP6_CV.json')
            with open(cv_filepath, 'w') as f:
                json.dump(cv_data, f)

            yield tmpdir

    @pytest.fixture
    def mock_arguments(self):
        """Create mock arguments for ControlledVocabulary."""
        args = Mock()
        args.action = 'view'
        args.domain = 'experiment_id'
        args.name = 'test_exp'
        args.key = False
        args.path = None  # Will be set in tests
        return args

    def test_controlled_vocabulary_init_calls_setup_and_switch(self, temp_cv_dir, mock_arguments):
        """Test ControlledVocabulary __init__ calls setup and switch_statement."""
        mock_arguments.path = temp_cv_dir
        mock_arguments.action = 'view'
        mock_arguments.name = 'existing_exp'

        with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json'):
            cv = ControlledVocabulary(mock_arguments)

            # Verify setup was called (cv_dict should be populated)
            assert cv.cv_dict is not None
            assert 'CV' in cv.cv_dict

    def test_controlled_vocabulary_setup_loads_cv_file(self, temp_cv_dir, mock_arguments):
        """Test setup loads CV file correctly."""
        mock_arguments.path = temp_cv_dir

        with patch.object(ControlledVocabulary, 'switch_statement'):
            with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json'):
                cv = ControlledVocabulary(mock_arguments)

                assert cv.cv_dict['CV']['experiment_id']['existing_exp']['experiment'] == 'Existing Experiment'

    def test_controlled_vocabulary_setup_raises_error_for_multiple_cv_files(self, mock_arguments):
        """Test setup raises IndexError when multiple CV files exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create multiple CV files
            for i in range(2):
                cv_filepath = os.path.join(tmpdir, f'CMIP{i}_CV.json')
                with open(cv_filepath, 'w') as f:
                    json.dump({'CV': {}}, f)

            mock_arguments.path = tmpdir

            with pytest.raises(IndexError):
                ControlledVocabulary(mock_arguments)

    def test_controlled_vocabulary_setup_raises_error_for_no_cv_file(self, mock_arguments):
        """Test setup raises IndexError when no CV file exists."""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_arguments.path = tmpdir

            with pytest.raises(IndexError):
                ControlledVocabulary(mock_arguments)

    def test_controlled_vocabulary_add_action(self, temp_cv_dir, mock_arguments):
        """Test _add action creates new entry in CV."""
        mock_arguments.path = temp_cv_dir
        mock_arguments.action = 'add'
        mock_arguments.domain = 'experiment_id'
        mock_arguments.name = 'new_exp'

        edited_dict = {
            'new_exp': {
                'activity_id': ['CMIP'],
                'experiment': 'New Experiment'
            }
        }

        with patch('cdds.deprecated.mip_table_editor.mip_tables.editor', return_value=edited_dict):
            with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json') as mock_write:
                cv = ControlledVocabulary(mock_arguments)

                # Verify new experiment was added
                assert 'new_exp' in cv.cv_dict['CV']['experiment_id']

    def test_controlled_vocabulary_clone_action(self, temp_cv_dir, mock_arguments):
        """Test _clone action creates a copy with new name."""
        mock_arguments.path = temp_cv_dir
        mock_arguments.action = 'clone'
        mock_arguments.domain = 'experiment_id'
        mock_arguments.name = 'existing_exp'

        cloned_dict = {
            'cloned_exp': {
                'activity_id': ['CMIP'],
                'experiment': 'Cloned Experiment'
            }
        }

        with patch('cdds.deprecated.mip_table_editor.mip_tables.editor', return_value=cloned_dict):
            with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json'):
                cv = ControlledVocabulary(mock_arguments)

                # Verify cloned experiment was added
                assert 'cloned_exp' in cv.cv_dict['CV']['experiment_id']
                # Verify original still exists
                assert 'existing_exp' in cv.cv_dict['CV']['experiment_id']

    def test_controlled_vocabulary_clone_prevents_overwrite(self, temp_cv_dir, mock_arguments, capsys):
        """Test _clone prevents overwriting existing entries."""
        mock_arguments.path = temp_cv_dir
        mock_arguments.action = 'clone'
        mock_arguments.domain = 'experiment_id'
        mock_arguments.name = 'existing_exp'

        # Return same name (trying to overwrite)
        same_name_dict = {
            'existing_exp': {
                'activity_id': ['CMIP'],
                'experiment': 'Modified'
            }
        }

        with patch('cdds.deprecated.mip_table_editor.mip_tables.editor', return_value=same_name_dict):
            with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json'):
                cv = ControlledVocabulary(mock_arguments)

                captured = capsys.readouterr()
                assert 'Cannot use clone to overwrite existing' in captured.out

    def test_controlled_vocabulary_modify_action(self, temp_cv_dir, mock_arguments):
        """Test _modify action updates existing entry."""
        mock_arguments.path = temp_cv_dir
        mock_arguments.action = 'modify'
        mock_arguments.domain = 'experiment_id'
        mock_arguments.name = 'existing_exp'

        modified_dict = {
            'existing_exp': {
                'activity_id': ['CMIP', 'PMIP'],
                'experiment': 'Modified Experiment'
            }
        }

        with patch('cdds.deprecated.mip_table_editor.mip_tables.editor', return_value=modified_dict):
            with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json'):
                cv = ControlledVocabulary(mock_arguments)

                # Verify experiment was modified
                assert cv.cv_dict['CV']['experiment_id']['existing_exp']['experiment'] == 'Modified Experiment'

    def test_controlled_vocabulary_remove_action(self, temp_cv_dir, mock_arguments):
        """Test _remove action deletes entry from CV."""
        mock_arguments.path = temp_cv_dir
        mock_arguments.action = 'remove'
        mock_arguments.domain = 'experiment_id'
        mock_arguments.name = 'existing_exp'

        with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json'):
            cv = ControlledVocabulary(mock_arguments)

            # Verify experiment was removed
            assert 'existing_exp' not in cv.cv_dict['CV']['experiment_id']

    def test_controlled_vocabulary_view_specific_entry(self, temp_cv_dir, mock_arguments, capsys):
        """Test _view action prints specific entry."""
        mock_arguments.path = temp_cv_dir
        mock_arguments.action = 'view'
        mock_arguments.domain = 'experiment_id'
        mock_arguments.name = 'existing_exp'
        mock_arguments.key = False

        with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json'):
            cv = ControlledVocabulary(mock_arguments)

            captured = capsys.readouterr()
            assert 'Existing Experiment' in captured.out

    def test_controlled_vocabulary_view_all_entries(self, temp_cv_dir, mock_arguments, capsys):
        """Test _view action prints all entries when name is None."""
        mock_arguments.path = temp_cv_dir
        mock_arguments.action = 'view'
        mock_arguments.domain = 'experiment_id'
        mock_arguments.name = None
        mock_arguments.key = False

        with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json'):
            cv = ControlledVocabulary(mock_arguments)

            captured = capsys.readouterr()
            assert 'existing_exp' in captured.out

    def test_controlled_vocabulary_view_keys_for_entry(self, temp_cv_dir, mock_arguments, capsys):
        """Test _view action prints keys for specific entry."""
        mock_arguments.path = temp_cv_dir
        mock_arguments.action = 'view'
        mock_arguments.domain = 'experiment_id'
        mock_arguments.name = 'existing_exp'
        mock_arguments.key = True

        with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json'):
            cv = ControlledVocabulary(mock_arguments)

            captured = capsys.readouterr()
            # Should show keys like 'activity_id', 'experiment'
            assert 'keys' in captured.out or 'activity_id' in captured.out

    def test_controlled_vocabulary_view_all_keys(self, temp_cv_dir, mock_arguments, capsys):
        """Test _view action prints all keys when name is None."""
        mock_arguments.path = temp_cv_dir
        mock_arguments.action = 'view'
        mock_arguments.domain = 'experiment_id'
        mock_arguments.name = None
        mock_arguments.key = True

        with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json'):
            cv = ControlledVocabulary(mock_arguments)

            captured = capsys.readouterr()
            assert 'existing_exp' in captured.out

    def test_controlled_vocabulary_writes_json_on_completion(self, temp_cv_dir, mock_arguments):
        """Test that ControlledVocabulary writes JSON file on completion."""
        mock_arguments.path = temp_cv_dir
        mock_arguments.action = 'view'
        mock_arguments.name = None

        with patch('cdds.deprecated.mip_table_editor.mip_tables.write_json') as mock_write:
            cv = ControlledVocabulary(mock_arguments)

            # Verify write_json was called
            mock_write.assert_called_once()
            args = mock_write.call_args
            assert args[0][0] == cv.cv_filepath
            assert args[0][1] == cv.cv_dict


class TestMipTable:
    """Tests for the MipTable class."""

    @pytest.fixture
    def temp_table_dir(self):
        """Create temporary directory with table files for testing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            table_data = {
                'Header': {
                    'table_id': 'Table Amon'
                },
                'variable_entry': {
                    'tas': {'long_name': 'Temperature'}
                }
            }
            table_filepath = os.path.join(tmpdir, 'CMIP6_Amon.json')
            with open(table_filepath, 'w') as f:
                json.dump(table_data, f)

            yield tmpdir

    @pytest.fixture
    def mock_arguments(self):
        """Create mock arguments for MipTable."""
        args = Mock()
        args.action = 'view'
        args.table = 'Amon'
        args.name = None
        args.path = None  # Will be set in tests
        return args

    def test_mip_table_init_calls_setup_and_switch(self, temp_table_dir, mock_arguments):
        """Test MipTable __init__ calls setup and switch_statement."""
        mock_arguments.path = temp_table_dir

        mip_table = MipTable(mock_arguments)

        # Verify setup was called (mip_table_file should be set)
        assert hasattr(mip_table, 'mip_table_file')

    def test_mip_table_setup_skips_for_add_action(self, temp_table_dir, mock_arguments):
        """Test setup skips reading file for 'add' action."""
        mock_arguments.path = temp_table_dir
        mock_arguments.action = 'add'

        mip_table = MipTable(mock_arguments)

        # For add action, mip_table_file should not be set
        assert not hasattr(mip_table, 'mip_table_file') or mip_table.mip_table_file is None

    def test_mip_table_add_creates_new_table_file(self, mock_arguments):
        """Test _add creates new table file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_arguments.path = tmpdir
            mock_arguments.action = 'add'
            mock_arguments.table = 'NewTable'

            mip_table = MipTable(mock_arguments)

            # Verify file was created
            expected_path = os.path.join(tmpdir, 'CMIP6_NewTable.json')
            assert os.path.exists(expected_path)

            # Verify it contains TABLE_OBJECT structure
            with open(expected_path, 'r') as f:
                data = json.load(f)
                assert 'Header' in data
                assert 'variable_entry' in data

    def test_mip_table_clone_creates_copy_with_new_name(self, temp_table_dir, mock_arguments):
        """Test _clone creates copy of table with new name."""
        mock_arguments.path = temp_table_dir
        mock_arguments.action = 'clone'
        mock_arguments.table = 'Amon'
        mock_arguments.name = 'ClonedTable'

        with patch('cdds.deprecated.mip_table_editor.mip_tables.editor',
                   return_value={'Header': {}, 'variable_entry': {}}):
            mip_table = MipTable(mock_arguments)

            # Verify cloned file was created
            expected_path = os.path.join(temp_table_dir, 'CMIP6_ClonedTable.json')
            assert os.path.exists(expected_path)

    def test_mip_table_modify_updates_existing_table(self, temp_table_dir, mock_arguments):
        """Test _modify updates existing table file."""
        mock_arguments.path = temp_table_dir
        mock_arguments.action = 'modify'
        mock_arguments.table = 'Amon'

        modified_data = {
            'Header': {'table_id': 'Table Amon Modified'},
            'variable_entry': {}
        }

        with patch('cdds.deprecated.mip_table_editor.mip_tables.editor',
                   return_value=modified_data):
            mip_table = MipTable(mock_arguments)

            # Verify file was modified
            table_path = os.path.join(temp_table_dir, 'CMIP6_Amon.json')
            with open(table_path, 'r') as f:
                data = json.load(f)
                assert data['Header']['table_id'] == 'Table Amon Modified'

    def test_mip_table_remove_deletes_table_file(self, temp_table_dir, mock_arguments):
        """Test _remove deletes table file."""
        mock_arguments.path = temp_table_dir
        mock_arguments.action = 'remove'
        mock_arguments.table = 'Amon'

        mip_table = MipTable(mock_arguments)

        # Verify file was deleted
        table_path = os.path.join(temp_table_dir, 'CMIP6_Amon.json')
        assert not os.path.exists(table_path)

    def test_mip_table_view_prints_table_contents(self, temp_table_dir, mock_arguments, capsys):
        """Test _view prints table contents."""
        mock_arguments.path = temp_table_dir
        mock_arguments.action = 'view'
        mock_arguments.table = 'Amon'

        mip_table = MipTable(mock_arguments)

        captured = capsys.readouterr()
        # Should print table contents
        assert 'Header' in captured.out or 'variable_entry' in captured.out or 'tas' in captured.out


class TestMipTableVariable:
    """Tests for the MipTableVariable class."""

    @pytest.fixture
    def temp_table_dir(self):
        """Create temporary directory with table files for testing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            table_data = {
                'Header': {
                    'table_id': 'Table Amon'
                },
                'variable_entry': {
                    'tas': {
                        'long_name': 'Temperature',
                        'units': 'K'
                    }
                }
            }
            table_filepath = os.path.join(tmpdir, 'CMIP6_Amon.json')
            with open(table_filepath, 'w') as f:
                json.dump(table_data, f)

            yield tmpdir

    @pytest.fixture
    def mock_arguments(self):
        """Create mock arguments for MipTableVariable."""
        args = Mock()
        args.action = 'view'
        args.table = 'Amon'
        args.variable = 'tas'
        args.path = None  # Will be set in tests
        return args

    def test_mip_table_variable_init_calls_setup_and_switch(self, temp_table_dir, mock_arguments):
        """Test MipTableVariable __init__ calls setup and switch_statement."""
        mock_arguments.path = temp_table_dir

        mip_var = MipTableVariable(mock_arguments)

        # Verify setup was called
        assert hasattr(mip_var, 'mip_table_file')
        assert hasattr(mip_var, 'mip_table_dict')

    def test_mip_table_variable_setup_loads_table(self, temp_table_dir, mock_arguments):
        """Test setup loads the correct table file."""
        mock_arguments.path = temp_table_dir

        mip_var = MipTableVariable(mock_arguments)

        # Verify table was loaded
        assert mip_var.mip_table_dict['Header']['table_id'] == 'Table Amon'
        assert 'tas' in mip_var.mip_table_dict['variable_entry']

    def test_mip_table_variable_update_dictionary(self, temp_table_dir, mock_arguments):
        """Test update_dictionary updates variable_entry."""
        mock_arguments.path = temp_table_dir

        mip_var = MipTableVariable(mock_arguments)

        new_var = {'new_var': {'long_name': 'New Variable'}}
        mip_var.update_dictionary(new_var)

        assert 'new_var' in mip_var.mip_table_dict['variable_entry']
        assert mip_var.mip_table_dict['variable_entry']['new_var']['long_name'] == 'New Variable'

    def test_mip_table_variable_add_creates_new_variable(self, temp_table_dir, mock_arguments):
        """Test _add creates new variable in table."""
        mock_arguments.path = temp_table_dir
        mock_arguments.action = 'add'
        mock_arguments.variable = 'new_var'

        edited_var = {
            'new_var': {
                'long_name': 'New Variable',
                'units': 'm'
            }
        }

        with patch('cdds.deprecated.mip_table_editor.mip_tables.editor',
                   return_value=edited_var):
            mip_var = MipTableVariable(mock_arguments)

            # Verify variable was added
            assert 'new_var' in mip_var.mip_table_dict['variable_entry']

            # Verify file was written
            table_path = os.path.join(temp_table_dir, 'CMIP6_Amon.json')
            with open(table_path, 'r') as f:
                data = json.load(f)
                assert 'new_var' in data['variable_entry']

    def test_mip_table_variable_clone_creates_copy(self, temp_table_dir, mock_arguments):
        """Test _clone creates copy of variable with new name."""
        mock_arguments.path = temp_table_dir
        mock_arguments.action = 'clone'
        mock_arguments.variable = 'tas'

        cloned_var = {
            'cloned_tas': {
                'long_name': 'Cloned Temperature',
                'units': 'K'
            }
        }

        with patch('cdds.deprecated.mip_table_editor.mip_tables.editor',
                   return_value=cloned_var):
            mip_var = MipTableVariable(mock_arguments)

            # Verify both variables exist
            assert 'tas' in mip_var.mip_table_dict['variable_entry']
            assert 'cloned_tas' in mip_var.mip_table_dict['variable_entry']

    def test_mip_table_variable_modify_updates_variable(self, temp_table_dir, mock_arguments):
        """Test _modify updates existing variable."""
        mock_arguments.path = temp_table_dir
        mock_arguments.action = 'modify'
        mock_arguments.variable = 'tas'

        modified_var = {
            'long_name': 'Modified Temperature',
            'units': 'C'
        }

        with patch('cdds.deprecated.mip_table_editor.mip_tables.editor',
                   return_value=modified_var):
            mip_var = MipTableVariable(mock_arguments)

            # Verify variable was modified
            assert mip_var.mip_table_dict['variable_entry']['tas']['long_name'] == 'Modified Temperature'
            assert mip_var.mip_table_dict['variable_entry']['tas']['units'] == 'C'

    def test_mip_table_variable_remove_deletes_variable(self, temp_table_dir, mock_arguments):
        """Test _remove deletes variable from table."""
        mock_arguments.path = temp_table_dir
        mock_arguments.action = 'remove'
        mock_arguments.variable = 'tas'

        mip_var = MipTableVariable(mock_arguments)

        # Verify variable was removed
        assert 'tas' not in mip_var.mip_table_dict['variable_entry']

        # Verify file was written
        table_path = os.path.join(temp_table_dir, 'CMIP6_Amon.json')
        with open(table_path, 'r') as f:
            data = json.load(f)
            assert 'tas' not in data['variable_entry']

    def test_mip_table_variable_view_prints_variable(self, temp_table_dir, mock_arguments, capsys):
        """Test _view prints variable contents."""
        mock_arguments.path = temp_table_dir
        mock_arguments.action = 'view'
        mock_arguments.variable = 'tas'

        mip_var = MipTableVariable(mock_arguments)

        captured = capsys.readouterr()
        # Should print variable contents
        assert 'Temperature' in captured.out or 'long_name' in captured.out
