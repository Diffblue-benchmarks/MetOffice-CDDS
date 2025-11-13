# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.validate.model_params_validations module.
"""
import pytest
import tempfile
import os
import json
from unittest.mock import Mock, patch, MagicMock
from cdds.validate.model_params_validations import (
    do_model_params_validations,
    _validate_model_params,
    ModelParamsFileValidator,
    FREQUENCIES
)


class TestConstants:
    """Tests for module constants."""

    def test_frequencies_constant(self):
        """Test FREQUENCIES constant contains expected values."""
        assert 'monthly' in FREQUENCIES
        assert '10 day' in FREQUENCIES
        assert 'quarterly' in FREQUENCIES
        assert 'daily' in FREQUENCIES
        assert 'hourly' in FREQUENCIES
        assert len(FREQUENCIES) == 5


class TestDoModelParamsValidations:
    """Tests for do_model_params_validations function."""

    @patch('cdds.validate.model_params_validations._validate_model_params')
    @patch('cdds.validate.model_params_validations.read_request')
    def test_do_model_params_validations_success(self, mock_read_request, mock_validate):
        """Test do_model_params_validations returns True when validation succeeds."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.model_params_dir = '/valid/path'
        mock_request.metadata.model_id = 'test_model'
        mock_read_request.return_value = mock_request
        mock_validate.return_value = True

        with tempfile.TemporaryDirectory() as tmpdir:
            mock_request.conversion.model_params_dir = tmpdir

            # Execute
            result = do_model_params_validations('/path/to/request.conf')

            # Verify
            assert result is True
            mock_validate.assert_called_once_with(tmpdir, 'test_model')

    @patch('cdds.validate.model_params_validations.read_request')
    def test_do_model_params_validations_no_model_params_dir(self, mock_read_request):
        """Test do_model_params_validations returns False when model_params_dir is None."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.model_params_dir = None
        mock_request.metadata.model_id = 'test_model'
        mock_read_request.return_value = mock_request

        # Execute
        result = do_model_params_validations('/path/to/request.conf')

        # Verify
        assert result is False

    @patch('cdds.validate.model_params_validations.read_request')
    def test_do_model_params_validations_nonexistent_directory(self, mock_read_request):
        """Test do_model_params_validations returns False when directory does not exist."""
        # Setup mocks
        mock_request = Mock()
        mock_request.conversion.model_params_dir = '/nonexistent/path'
        mock_request.metadata.model_id = 'test_model'
        mock_read_request.return_value = mock_request

        # Execute
        result = do_model_params_validations('/path/to/request.conf')

        # Verify
        assert result is False

    @patch('cdds.validate.model_params_validations.read_request')
    def test_do_model_params_validations_path_is_not_directory(self, mock_read_request):
        """Test do_model_params_validations returns False when path is a file not a directory."""
        # Setup mocks
        mock_request = Mock()
        mock_request.metadata.model_id = 'test_model'
        mock_read_request.return_value = mock_request

        with tempfile.NamedTemporaryFile(delete=False) as tmpfile:
            try:
                mock_request.conversion.model_params_dir = tmpfile.name

                # Execute
                result = do_model_params_validations('/path/to/request.conf')

                # Verify
                assert result is False
            finally:
                os.unlink(tmpfile.name)

    @patch('cdds.validate.model_params_validations._validate_model_params')
    @patch('cdds.validate.model_params_validations.read_request')
    def test_do_model_params_validations_validation_fails(self, mock_read_request, mock_validate):
        """Test do_model_params_validations returns False when validation fails."""
        # Setup mocks
        mock_request = Mock()
        mock_request.metadata.model_id = 'test_model'
        mock_read_request.return_value = mock_request
        mock_validate.return_value = False

        with tempfile.TemporaryDirectory() as tmpdir:
            mock_request.conversion.model_params_dir = tmpdir

            # Execute
            result = do_model_params_validations('/path/to/request.conf')

            # Verify
            assert result is False


class TestValidateModelParams:
    """Tests for _validate_model_params function."""

    def test_validate_model_params_with_valid_file(self):
        """Test _validate_model_params with a valid model params file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a valid model params file
            model_params = {
                'stream_file_frequency': {
                    'monthly': ['stream1'],
                    'daily': ['stream2']
                },
                'cycle_length': {
                    'stream1': '1 month',
                    'stream2': '1 day'
                },
                'memory': {
                    'stream1': '1GB',
                    'stream2': '2GB'
                },
                'temp_space': {
                    'stream1': '10GB',
                    'stream2': '20GB'
                },
                'subdaily_streams': ['stream2'],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '20min',
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'v_latitude': 180
                    },
                    'ocean': {
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'replacement_coordinates_file': '/path/to/file'
                    }
                }
            }

            model_id = 'test_model'
            model_file = os.path.join(tmpdir, f'{model_id}.json')
            with open(model_file, 'w') as f:
                json.dump(model_params, f)

            # Execute
            result = _validate_model_params(tmpdir, model_id)

            # Verify
            assert result is True

    def test_validate_model_params_with_invalid_file(self):
        """Test _validate_model_params with an invalid model params file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create an invalid model params file (missing cycle_length for stream1)
            model_params = {
                'stream_file_frequency': {
                    'monthly': ['stream1'],
                    'daily': ['stream2']
                },
                'cycle_length': {
                    'stream2': '1 day'
                },
                'memory': {
                    'stream1': '1GB',
                    'stream2': '2GB'
                },
                'temp_space': {
                    'stream1': '10GB',
                    'stream2': '20GB'
                },
                'subdaily_streams': [],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '20min',
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'v_latitude': 180
                    },
                    'ocean': {
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'replacement_coordinates_file': '/path/to/file'
                    }
                }
            }

            model_id = 'test_model'
            model_file = os.path.join(tmpdir, f'{model_id}.json')
            with open(model_file, 'w') as f:
                json.dump(model_params, f)

            # Execute
            result = _validate_model_params(tmpdir, model_id)

            # Verify
            assert result is False

    def test_validate_model_params_no_matching_model_id(self):
        """Test _validate_model_params when no file matches model_id."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a model params file with different model_id
            model_params = {
                'stream_file_frequency': {'monthly': ['stream1']},
                'cycle_length': {'stream1': '1 month'},
                'memory': {'stream1': '1GB'},
                'temp_space': {'stream1': '10GB'},
                'subdaily_streams': [],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '20min',
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'v_latitude': 180
                    },
                    'ocean': {
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'replacement_coordinates_file': '/path/to/file'
                    }
                }
            }

            model_file = os.path.join(tmpdir, 'other_model.json')
            with open(model_file, 'w') as f:
                json.dump(model_params, f)

            # Execute
            result = _validate_model_params(tmpdir, 'test_model')

            # Verify - should still be True as validation of existing files succeeds
            assert result is True

    def test_validate_model_params_empty_directory(self):
        """Test _validate_model_params with an empty directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Execute
            result = _validate_model_params(tmpdir, 'test_model')

            # Verify
            assert result is True

    def test_validate_model_params_with_warnings(self):
        """Test _validate_model_params with a file that has warnings."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a model params file with empty grid info (triggers warnings)
            model_params = {
                'stream_file_frequency': {
                    'monthly': ['stream1']
                },
                'cycle_length': {
                    'stream1': '1 month'
                },
                'memory': {
                    'stream1': '1GB'
                },
                'temp_space': {
                    'stream1': '10GB'
                },
                'subdaily_streams': [],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '',
                        'model_info': '',
                        'nominal_resolution': '',
                        'longitude': 0,
                        'latitude': 0,
                        'v_latitude': 0
                    },
                    'ocean': {
                        'model_info': '',
                        'nominal_resolution': '',
                        'longitude': 0,
                        'latitude': 0,
                        'replacement_coordinates_file': ''
                    }
                }
            }

            model_id = 'test_model'
            model_file = os.path.join(tmpdir, f'{model_id}.json')
            with open(model_file, 'w') as f:
                json.dump(model_params, f)

            # Execute - should still be valid but with warnings logged
            result = _validate_model_params(tmpdir, model_id)

            # Verify
            assert result is True


class TestModelParamsFileValidator:
    """Tests for ModelParamsFileValidator class."""

    def test_init(self):
        """Test ModelParamsFileValidator initialization."""
        validator = ModelParamsFileValidator()

        assert validator.valid is True
        assert validator.warning is False
        assert validator.error_messages == []
        assert validator.warning_messages() == []

    def test_error_messages_property(self):
        """Test error_messages property returns error list."""
        validator = ModelParamsFileValidator()

        # Access private attribute to verify the property works correctly
        # This is necessary because error messages are only set internally
        validator._error_messages = ['Error 1', 'Error 2']

        assert validator.error_messages == ['Error 1', 'Error 2']

    def test_valid_property(self):
        """Test valid property returns validation state."""
        validator = ModelParamsFileValidator()

        assert validator.valid is True

        validator._valid = False
        assert validator.valid is False

    def test_warning_property(self):
        """Test warning property returns warning state."""
        validator = ModelParamsFileValidator()

        assert validator.warning is False

        validator._warning = True
        assert validator.warning is True

    def test_warning_messages_method(self):
        """Test warning_messages method returns warning list."""
        validator = ModelParamsFileValidator()

        validator._warning_messages = ['Warning 1', 'Warning 2']

        assert validator.warning_messages() == ['Warning 1', 'Warning 2']

    def test_validate_with_valid_file(self):
        """Test validate method with a valid model params file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmpfile:
            model_params = {
                'stream_file_frequency': {
                    'monthly': ['stream1', 'stream2'],
                    'daily': ['stream3']
                },
                'cycle_length': {
                    'stream1': '1 month',
                    'stream2': '1 month',
                    'stream3': '1 day'
                },
                'memory': {
                    'stream1': '1GB',
                    'stream2': '2GB',
                    'stream3': '3GB'
                },
                'temp_space': {
                    'stream1': '10GB',
                    'stream2': '20GB',
                    'stream3': '30GB'
                },
                'subdaily_streams': ['stream3'],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '20min',
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'v_latitude': 180
                    },
                    'ocean': {
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'replacement_coordinates_file': '/path/to/file'
                    }
                }
            }
            json.dump(model_params, tmpfile)
            tmpfile_path = tmpfile.name

        try:
            validator = ModelParamsFileValidator()
            validator.validate(tmpfile_path)

            assert validator.valid is True
            assert validator.warning is False
            assert len(validator.error_messages) == 0
        finally:
            os.unlink(tmpfile_path)

    def test_validate_with_missing_cycle_length(self):
        """Test validate method with missing cycle_length entries."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmpfile:
            model_params = {
                'stream_file_frequency': {
                    'monthly': ['stream1', 'stream2']
                },
                'cycle_length': {
                    'stream1': '1 month'
                },
                'memory': {
                    'stream1': '1GB',
                    'stream2': '2GB'
                },
                'temp_space': {
                    'stream1': '10GB',
                    'stream2': '20GB'
                },
                'subdaily_streams': [],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '20min',
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'v_latitude': 180
                    },
                    'ocean': {
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'replacement_coordinates_file': '/path/to/file'
                    }
                }
            }
            json.dump(model_params, tmpfile)
            tmpfile_path = tmpfile.name

        try:
            validator = ModelParamsFileValidator()
            validator.validate(tmpfile_path)

            assert validator.valid is False
            assert 'stream2' in validator.error_messages[0]
            assert 'cylc length' in validator.error_messages[0]
        finally:
            os.unlink(tmpfile_path)

    def test_validate_with_missing_memory(self):
        """Test validate method with missing memory entries."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmpfile:
            model_params = {
                'stream_file_frequency': {
                    'monthly': ['stream1', 'stream2']
                },
                'cycle_length': {
                    'stream1': '1 month',
                    'stream2': '1 month'
                },
                'memory': {
                    'stream1': '1GB'
                },
                'temp_space': {
                    'stream1': '10GB',
                    'stream2': '20GB'
                },
                'subdaily_streams': [],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '20min',
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'v_latitude': 180
                    },
                    'ocean': {
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'replacement_coordinates_file': '/path/to/file'
                    }
                }
            }
            json.dump(model_params, tmpfile)
            tmpfile_path = tmpfile.name

        try:
            validator = ModelParamsFileValidator()
            validator.validate(tmpfile_path)

            assert validator.valid is False
            assert 'stream2' in validator.error_messages[0]
            assert 'memory' in validator.error_messages[0]
        finally:
            os.unlink(tmpfile_path)

    def test_validate_with_missing_temp_space(self):
        """Test validate method with missing temp_space entries."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmpfile:
            model_params = {
                'stream_file_frequency': {
                    'monthly': ['stream1', 'stream2']
                },
                'cycle_length': {
                    'stream1': '1 month',
                    'stream2': '1 month'
                },
                'memory': {
                    'stream1': '1GB',
                    'stream2': '2GB'
                },
                'temp_space': {
                    'stream1': '10GB'
                },
                'subdaily_streams': [],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '20min',
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'v_latitude': 180
                    },
                    'ocean': {
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'replacement_coordinates_file': '/path/to/file'
                    }
                }
            }
            json.dump(model_params, tmpfile)
            tmpfile_path = tmpfile.name

        try:
            validator = ModelParamsFileValidator()
            validator.validate(tmpfile_path)

            assert validator.valid is False
            assert 'stream2' in validator.error_messages[0]
            assert 'temp space' in validator.error_messages[0]
        finally:
            os.unlink(tmpfile_path)

    def test_validate_with_invalid_subdaily_streams(self):
        """Test validate method with subdaily_streams not in stream list."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmpfile:
            model_params = {
                'stream_file_frequency': {
                    'monthly': ['stream1']
                },
                'cycle_length': {
                    'stream1': '1 month'
                },
                'memory': {
                    'stream1': '1GB'
                },
                'temp_space': {
                    'stream1': '10GB'
                },
                'subdaily_streams': ['stream_invalid'],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '20min',
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'v_latitude': 180
                    },
                    'ocean': {
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'replacement_coordinates_file': '/path/to/file'
                    }
                }
            }
            json.dump(model_params, tmpfile)
            tmpfile_path = tmpfile.name

        try:
            validator = ModelParamsFileValidator()
            validator.validate(tmpfile_path)

            assert validator.valid is False
            assert 'stream_invalid' in validator.error_messages[0]
            assert 'sub daily' in validator.error_messages[0].lower()
        finally:
            os.unlink(tmpfile_path)

    def test_validate_with_empty_atmos_grid_info(self):
        """Test validate method with empty atmos grid info fields."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmpfile:
            model_params = {
                'stream_file_frequency': {
                    'monthly': ['stream1']
                },
                'cycle_length': {
                    'stream1': '1 month'
                },
                'memory': {
                    'stream1': '1GB'
                },
                'temp_space': {
                    'stream1': '10GB'
                },
                'subdaily_streams': [],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '',
                        'model_info': '',
                        'nominal_resolution': '',
                        'longitude': 0,
                        'latitude': 0,
                        'v_latitude': 0
                    },
                    'ocean': {
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'replacement_coordinates_file': '/path/to/file'
                    }
                }
            }
            json.dump(model_params, tmpfile)
            tmpfile_path = tmpfile.name

        try:
            validator = ModelParamsFileValidator()
            validator.validate(tmpfile_path)

            assert validator.valid is True
            assert validator.warning is True
            assert len(validator.warning_messages()) > 0
            # Check for specific warnings about atmos fields
            warning_text = ' '.join(validator.warning_messages())
            assert 'atmos' in warning_text.lower()
        finally:
            os.unlink(tmpfile_path)

    def test_validate_with_empty_ocean_grid_info(self):
        """Test validate method with empty ocean grid info fields."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmpfile:
            model_params = {
                'stream_file_frequency': {
                    'monthly': ['stream1']
                },
                'cycle_length': {
                    'stream1': '1 month'
                },
                'memory': {
                    'stream1': '1GB'
                },
                'temp_space': {
                    'stream1': '10GB'
                },
                'subdaily_streams': [],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '20min',
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'v_latitude': 180
                    },
                    'ocean': {
                        'model_info': '',
                        'nominal_resolution': '',
                        'longitude': 0,
                        'latitude': 0,
                        'replacement_coordinates_file': ''
                    }
                }
            }
            json.dump(model_params, tmpfile)
            tmpfile_path = tmpfile.name

        try:
            validator = ModelParamsFileValidator()
            validator.validate(tmpfile_path)

            assert validator.valid is True
            assert validator.warning is True
            assert len(validator.warning_messages()) > 0
            # Check for specific warnings about ocean fields
            warning_text = ' '.join(validator.warning_messages())
            assert 'ocean' in warning_text.lower()
        finally:
            os.unlink(tmpfile_path)

    def test_validate_with_multiple_errors(self):
        """Test validate method accumulates multiple errors."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmpfile:
            model_params = {
                'stream_file_frequency': {
                    'monthly': ['stream1', 'stream2']
                },
                'cycle_length': {},
                'memory': {},
                'temp_space': {},
                'subdaily_streams': ['stream_invalid'],
                'grid_info': {
                    'atmos': {
                        'atmos_timestep': '20min',
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'v_latitude': 180
                    },
                    'ocean': {
                        'model_info': 'test',
                        'nominal_resolution': '1deg',
                        'longitude': 360,
                        'latitude': 180,
                        'replacement_coordinates_file': '/path/to/file'
                    }
                }
            }
            json.dump(model_params, tmpfile)
            tmpfile_path = tmpfile.name

        try:
            validator = ModelParamsFileValidator()
            validator.validate(tmpfile_path)

            assert validator.valid is False
            # Should have errors for cylc_length, memory, temp_space, and subdaily_streams
            assert len(validator.error_messages) == 4
        finally:
            os.unlink(tmpfile_path)

    def test_get_subset_method(self):
        """Test _get_subset method returns sorted missing items."""
        validator = ModelParamsFileValidator()

        expected = {'stream1', 'stream2', 'stream3'}
        actual = {'stream1', 'stream3'}

        result = validator._get_subset(expected, actual)

        assert result == ['stream2']

    def test_get_subset_method_no_missing(self):
        """Test _get_subset method returns empty list when no items missing."""
        validator = ModelParamsFileValidator()

        expected = {'stream1', 'stream2'}
        actual = {'stream1', 'stream2', 'stream3'}

        result = validator._get_subset(expected, actual)

        assert result == []

    def test_get_subset_method_multiple_missing(self):
        """Test _get_subset method returns sorted list of multiple missing items."""
        validator = ModelParamsFileValidator()

        expected = {'stream1', 'stream2', 'stream3', 'stream4'}
        actual = {'stream1', 'stream4'}

        result = validator._get_subset(expected, actual)

        assert result == ['stream2', 'stream3']
        assert result == sorted(result)

    def test_validate_cylc_length_method(self):
        """Test _validate_cylc_length method validates cycle lengths."""
        validator = ModelParamsFileValidator()

        expected_streams = {'stream1', 'stream2'}
        cylc_lengths = {'stream1': '1 month', 'stream2': '1 day', 'stream3': '1 hour'}

        validator._validate_cylc_length(expected_streams, cylc_lengths)

        assert validator.valid is True
        assert len(validator.error_messages) == 0

    def test_validate_cylc_length_method_with_missing(self):
        """Test _validate_cylc_length method detects missing streams."""
        validator = ModelParamsFileValidator()

        expected_streams = {'stream1', 'stream2'}
        cylc_lengths = {'stream1': '1 month'}

        validator._validate_cylc_length(expected_streams, cylc_lengths)

        assert validator.valid is False
        assert len(validator.error_messages) == 1
        assert 'stream2' in validator.error_messages[0]

    def test_validate_memory_method(self):
        """Test _validate_memory method validates memory allocations."""
        validator = ModelParamsFileValidator()

        expected_streams = {'stream1', 'stream2'}
        memories = {'stream1': '1GB', 'stream2': '2GB', 'stream3': '3GB'}

        validator._validate_memory(expected_streams, memories)

        assert validator.valid is True
        assert len(validator.error_messages) == 0

    def test_validate_memory_method_with_missing(self):
        """Test _validate_memory method detects missing streams."""
        validator = ModelParamsFileValidator()

        expected_streams = {'stream1', 'stream2'}
        memories = {'stream1': '1GB'}

        validator._validate_memory(expected_streams, memories)

        assert validator.valid is False
        assert len(validator.error_messages) == 1
        assert 'stream2' in validator.error_messages[0]

    def test_validate_temp_space_method(self):
        """Test _validate_temp_space method validates temp space allocations."""
        validator = ModelParamsFileValidator()

        expected_streams = {'stream1', 'stream2'}
        temp_spaces = {'stream1': '10GB', 'stream2': '20GB', 'stream3': '30GB'}

        validator._validate_temp_space(expected_streams, temp_spaces)

        assert validator.valid is True
        assert len(validator.error_messages) == 0

    def test_validate_temp_space_method_with_missing(self):
        """Test _validate_temp_space method detects missing streams."""
        validator = ModelParamsFileValidator()

        expected_streams = {'stream1', 'stream2'}
        temp_spaces = {'stream1': '10GB'}

        validator._validate_temp_space(expected_streams, temp_spaces)

        assert validator.valid is False
        assert len(validator.error_messages) == 1
        assert 'stream2' in validator.error_messages[0]

    def test_validate_sub_dailys_streams_method(self):
        """Test _validate_sub_dailys_streams method validates subdaily streams."""
        validator = ModelParamsFileValidator()

        expected_streams = {'stream1', 'stream2', 'stream3'}
        subdaily_streams = ['stream2', 'stream3']

        validator._validate_sub_dailys_streams(expected_streams, subdaily_streams)

        assert validator.valid is True
        assert len(validator.error_messages) == 0

    def test_validate_sub_dailys_streams_method_with_invalid(self):
        """Test _validate_sub_dailys_streams method detects invalid streams."""
        validator = ModelParamsFileValidator()

        expected_streams = {'stream1', 'stream2'}
        subdaily_streams = ['stream2', 'stream_invalid']

        validator._validate_sub_dailys_streams(expected_streams, subdaily_streams)

        assert validator.valid is False
        assert len(validator.error_messages) == 1
        assert 'stream_invalid' in validator.error_messages[0]

    def test_validate_atmos_grid_info_method(self):
        """Test _validate_atmos_grid_info method with complete info."""
        validator = ModelParamsFileValidator()

        atmos_info = {
            'atmos_timestep': '20min',
            'model_info': 'test_model',
            'nominal_resolution': '1deg',
            'longitude': 360,
            'latitude': 180,
            'v_latitude': 180
        }

        validator._validate_atmos_grid_info(atmos_info)

        assert validator.warning is False
        assert len(validator.warning_messages()) == 0

    def test_validate_atmos_grid_info_method_with_missing_timestep(self):
        """Test _validate_atmos_grid_info method with missing timestep."""
        validator = ModelParamsFileValidator()

        atmos_info = {
            'atmos_timestep': '',
            'model_info': 'test_model',
            'nominal_resolution': '1deg',
            'longitude': 360,
            'latitude': 180,
            'v_latitude': 180
        }

        validator._validate_atmos_grid_info(atmos_info)

        assert validator.warning is True
        assert any('atmos timestep' in msg for msg in validator.warning_messages())

    def test_validate_atmos_grid_info_method_with_missing_model_info(self):
        """Test _validate_atmos_grid_info method with missing model_info."""
        validator = ModelParamsFileValidator()

        atmos_info = {
            'atmos_timestep': '20min',
            'model_info': '',
            'nominal_resolution': '1deg',
            'longitude': 360,
            'latitude': 180,
            'v_latitude': 180
        }

        validator._validate_atmos_grid_info(atmos_info)

        assert validator.warning is True
        assert any('model info' in msg for msg in validator.warning_messages())

    def test_validate_ocean_grid_info_method(self):
        """Test _validate_ocean_grid_info method with complete info."""
        validator = ModelParamsFileValidator()

        ocean_info = {
            'model_info': 'test_model',
            'nominal_resolution': '1deg',
            'longitude': 360,
            'latitude': 180,
            'replacement_coordinates_file': '/path/to/file'
        }

        validator._validate_ocean_grid_info(ocean_info)

        assert validator.warning is False
        assert len(validator.warning_messages()) == 0

    def test_validate_ocean_grid_info_method_with_missing_fields(self):
        """Test _validate_ocean_grid_info method with missing fields."""
        validator = ModelParamsFileValidator()

        ocean_info = {
            'model_info': '',
            'nominal_resolution': '',
            'longitude': 0,
            'latitude': 0,
            'replacement_coordinates_file': ''
        }

        validator._validate_ocean_grid_info(ocean_info)

        assert validator.warning is True
        # Should have warnings for all 5 fields
        assert len(validator.warning_messages()) == 5
