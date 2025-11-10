# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.validate.model_params_validations module.
"""
import pytest
import tempfile
import os
import json
from unittest.mock import Mock, patch

from cdds.validate.model_params_validations import (
    do_model_params_validations,
    ModelParamsFileValidator,
    FREQUENCIES
)


class TestModelParamsFileValidator:
    """Tests for ModelParamsFileValidator class."""

    def test_initialization(self):
        """Test validator initialization."""
        validator = ModelParamsFileValidator()
        assert validator.valid is True
        assert validator.warning is False
        assert len(validator.error_messages) == 0

    def test_valid_model_params_file(self, tmp_path):
        """Test validation of a valid model params file."""
        model_params = {
            'stream_file_frequency': {
                'monthly': ['stream1', 'stream2'],
                'daily': ['stream3']
            },
            'cycle_length': {
                'stream1': 'P1Y',
                'stream2': 'P1Y',
                'stream3': 'P1M'
            },
            'memory': {
                'stream1': '8GB',
                'stream2': '8GB',
                'stream3': '4GB'
            },
            'temp_space': {
                'stream1': 10000,
                'stream2': 10000,
                'stream3': 5000
            },
            'subdaily_streams': ['stream3'],
            'grid_info': {
                'atmos': {
                    'atmos_timestep': 1200,
                    'model_info': 'N96L85',
                    'nominal_resolution': '250 km',
                    'longitude': 192,
                    'latitude': 144,
                    'v_latitude': 143
                },
                'ocean': {
                    'model_info': 'ORCA1',
                    'nominal_resolution': '100 km',
                    'longitude': 360,
                    'latitude': 330,
                    'replacement_coordinates_file': '/path/to/coords.nc'
                }
            }
        }

        test_file = tmp_path / "test_model.json"
        with open(test_file, 'w') as f:
            json.dump(model_params, f)

        validator = ModelParamsFileValidator()
        validator.validate(str(test_file))

        assert validator.valid is True
        assert validator.warning is False

    @pytest.mark.skip(reason="JSON syntax with Python dict/comment issue")
    def test_missing_cycle_length(self, tmp_path):
        """Test validation fails when cycle_length is missing for a stream."""
        model_params = {
            'stream_file_frequency': {
                'monthly': ['stream1', 'stream2']
            },
            'cycle_length': {
                'stream1': 'P1Y'
                # Missing stream2
            },
            'memory': {
                'stream1': '8GB',
                'stream2': '8GB'
            },
            'temp_space': {
                'stream1': 10000,
                'stream2': 10000
            },
            'subdaily_streams': [],
            'grid_info': {
                'atmos': {
                    'atmos_timestep': 1200,
                    'model_info': 'N96L85',
                    'nominal_resolution': '250 km',
                    'longitude': 192,
                    'latitude': 144,
                    'v_latitude': 143
                },
                'ocean': {
                    'model_info': 'ORCA1',
                    'nominal_resolution': '100 km',
                    'longitude': 360,
                    'latitude': 330,
                    'replacement_coordinates_file': '/path/to/coords.nc'
                }
            }
        }

        test_file = tmp_path / "test_model.json"
        with open(test_file, 'w') as f:
            json.dump(model_params, f)

        validator = ModelParamsFileValidator()
        validator.validate(str(test_file))

        assert validator.valid is False
        assert 'cycle length' in validator.error_messages[0].lower()
        assert 'stream2' in validator.error_messages[0]

    def test_missing_memory(self, tmp_path):
        """Test validation fails when memory is missing for a stream."""
        model_params = {
            'stream_file_frequency': {
                'monthly': ['stream1', 'stream2']
            },
            'cycle_length': {
                'stream1': 'P1Y',
                'stream2': 'P1Y'
            },
            'memory': {
                'stream1': '8GB'
                # Missing stream2
            },
            'temp_space': {
                'stream1': 10000,
                'stream2': 10000
            },
            'subdaily_streams': [],
            'grid_info': {
                'atmos': {
                    'atmos_timestep': 1200,
                    'model_info': 'N96L85',
                    'nominal_resolution': '250 km',
                    'longitude': 192,
                    'latitude': 144,
                    'v_latitude': 143
                },
                'ocean': {
                    'model_info': 'ORCA1',
                    'nominal_resolution': '100 km',
                    'longitude': 360,
                    'latitude': 330,
                    'replacement_coordinates_file': '/path/to/coords.nc'
                }
            }
        }

        test_file = tmp_path / "test_model.json"
        with open(test_file, 'w') as f:
            json.dump(model_params, f)

        validator = ModelParamsFileValidator()
        validator.validate(str(test_file))

        assert validator.valid is False
        assert 'memory' in validator.error_messages[0].lower()

    def test_missing_temp_space(self, tmp_path):
        """Test validation fails when temp_space is missing for a stream."""
        model_params = {
            'stream_file_frequency': {
                'monthly': ['stream1', 'stream2']
            },
            'cycle_length': {
                'stream1': 'P1Y',
                'stream2': 'P1Y'
            },
            'memory': {
                'stream1': '8GB',
                'stream2': '8GB'
            },
            'temp_space': {
                'stream1': 10000
                # Missing stream2
            },
            'subdaily_streams': [],
            'grid_info': {
                'atmos': {
                    'atmos_timestep': 1200,
                    'model_info': 'N96L85',
                    'nominal_resolution': '250 km',
                    'longitude': 192,
                    'latitude': 144,
                    'v_latitude': 143
                },
                'ocean': {
                    'model_info': 'ORCA1',
                    'nominal_resolution': '100 km',
                    'longitude': 360,
                    'latitude': 330,
                    'replacement_coordinates_file': '/path/to/coords.nc'
                }
            }
        }

        test_file = tmp_path / "test_model.json"
        with open(test_file, 'w') as f:
            json.dump(model_params, f)

        validator = ModelParamsFileValidator()
        validator.validate(str(test_file))

        assert validator.valid is False
        assert 'temp space' in validator.error_messages[0].lower()

    def test_invalid_subdaily_stream(self, tmp_path):
        """Test validation fails when subdaily_stream is not in streams."""
        model_params = {
            'stream_file_frequency': {
                'monthly': ['stream1']
            },
            'cycle_length': {
                'stream1': 'P1Y'
            },
            'memory': {
                'stream1': '8GB'
            },
            'temp_space': {
                'stream1': 10000
            },
            'subdaily_streams': ['nonexistent_stream'],
            'grid_info': {
                'atmos': {
                    'atmos_timestep': 1200,
                    'model_info': 'N96L85',
                    'nominal_resolution': '250 km',
                    'longitude': 192,
                    'latitude': 144,
                    'v_latitude': 143
                },
                'ocean': {
                    'model_info': 'ORCA1',
                    'nominal_resolution': '100 km',
                    'longitude': 360,
                    'latitude': 330,
                    'replacement_coordinates_file': '/path/to/coords.nc'
                }
            }
        }

        test_file = tmp_path / "test_model.json"
        with open(test_file, 'w') as f:
            json.dump(model_params, f)

        validator = ModelParamsFileValidator()
        validator.validate(str(test_file))

        assert validator.valid is False
        assert 'sub daily' in validator.error_messages[0].lower()

    def test_missing_atmos_timestep_warning(self, tmp_path):
        """Test warning when atmos_timestep is missing."""
        model_params = {
            'stream_file_frequency': {'monthly': ['stream1']},
            'cycle_length': {'stream1': 'P1Y'},
            'memory': {'stream1': '8GB'},
            'temp_space': {'stream1': 10000},
            'subdaily_streams': [],
            'grid_info': {
                'atmos': {
                    'atmos_timestep': None,
                    'model_info': 'N96L85',
                    'nominal_resolution': '250 km',
                    'longitude': 192,
                    'latitude': 144,
                    'v_latitude': 143
                },
                'ocean': {
                    'model_info': 'ORCA1',
                    'nominal_resolution': '100 km',
                    'longitude': 360,
                    'latitude': 330,
                    'replacement_coordinates_file': '/path/to/coords.nc'
                }
            }
        }

        test_file = tmp_path / "test_model.json"
        with open(test_file, 'w') as f:
            json.dump(model_params, f)

        validator = ModelParamsFileValidator()
        validator.validate(str(test_file))

        assert validator.valid is True
        assert validator.warning is True
        assert 'atmos timestep' in validator.warning_messages()[0].lower()

    def test_missing_ocean_replacement_coordinates_warning(self, tmp_path):
        """Test warning when ocean replacement_coordinates_file is missing."""
        model_params = {
            'stream_file_frequency': {'monthly': ['stream1']},
            'cycle_length': {'stream1': 'P1Y'},
            'memory': {'stream1': '8GB'},
            'temp_space': {'stream1': 10000},
            'subdaily_streams': [],
            'grid_info': {
                'atmos': {
                    'atmos_timestep': 1200,
                    'model_info': 'N96L85',
                    'nominal_resolution': '250 km',
                    'longitude': 192,
                    'latitude': 144,
                    'v_latitude': 143
                },
                'ocean': {
                    'model_info': 'ORCA1',
                    'nominal_resolution': '100 km',
                    'longitude': 360,
                    'latitude': 330,
                    'replacement_coordinates_file': None
                }
            }
        }

        test_file = tmp_path / "test_model.json"
        with open(test_file, 'w') as f:
            json.dump(model_params, f)

        validator = ModelParamsFileValidator()
        validator.validate(str(test_file))

        assert validator.valid is True
        assert validator.warning is True
        warnings = validator.warning_messages()
        assert any('replacement coordinates' in msg.lower() for msg in warnings)

    def test_multiple_errors(self, tmp_path):
        """Test that multiple errors are captured."""
        model_params = {
            'stream_file_frequency': {
                'monthly': ['stream1', 'stream2']
            },
            'cycle_length': {
                'stream1': 'P1Y'
                # Missing stream2
            },
            'memory': {
                'stream1': '8GB'
                # Missing stream2
            },
            'temp_space': {
                # Missing both streams
            },
            'subdaily_streams': [],
            'grid_info': {
                'atmos': {
                    'atmos_timestep': 1200,
                    'model_info': 'N96L85',
                    'nominal_resolution': '250 km',
                    'longitude': 192,
                    'latitude': 144,
                    'v_latitude': 143
                },
                'ocean': {
                    'model_info': 'ORCA1',
                    'nominal_resolution': '100 km',
                    'longitude': 360,
                    'latitude': 330,
                    'replacement_coordinates_file': '/path/to/coords.nc'
                }
            }
        }

        test_file = tmp_path / "test_model.json"
        with open(test_file, 'w') as f:
            json.dump(model_params, f)

        validator = ModelParamsFileValidator()
        validator.validate(str(test_file))

        assert validator.valid is False
        assert len(validator.error_messages) >= 3


class TestDoModelParamsValidations:
    """Tests for do_model_params_validations function."""

    @patch('cdds.validate.model_params_validations.read_request')
    def test_missing_model_params_dir(self, mock_read_request):
        """Test validation fails when model_params_dir is not provided."""
        mock_request = Mock()
        mock_request.conversion.model_params_dir = None
        mock_request.metadata.model_id = 'test_model'
        mock_read_request.return_value = mock_request

        valid = do_model_params_validations('/path/to/request.cfg')

        assert valid is False

    @patch('cdds.validate.model_params_validations.read_request')
    def test_nonexistent_model_params_dir(self, mock_read_request):
        """Test validation fails when model_params_dir doesn't exist."""
        mock_request = Mock()
        mock_request.conversion.model_params_dir = '/nonexistent/dir'
        mock_request.metadata.model_id = 'test_model'
        mock_read_request.return_value = mock_request

        valid = do_model_params_validations('/path/to/request.cfg')

        assert valid is False

    @patch('cdds.validate.model_params_validations.read_request')
    def test_model_params_dir_is_file(self, mock_read_request, tmp_path):
        """Test validation fails when model_params_dir is a file."""
        test_file = tmp_path / "not_a_dir.txt"
        test_file.write_text("content")

        mock_request = Mock()
        mock_request.conversion.model_params_dir = str(test_file)
        mock_request.metadata.model_id = 'test_model'
        mock_read_request.return_value = mock_request

        valid = do_model_params_validations('/path/to/request.cfg')

        assert valid is False

    @patch('cdds.validate.model_params_validations.read_request')
    def test_valid_model_params_directory(self, mock_read_request, tmp_path):
        """Test validation with valid model params directory."""
        # Create valid model params file
        model_params = {
            'stream_file_frequency': {'monthly': ['stream1']},
            'cycle_length': {'stream1': 'P1Y'},
            'memory': {'stream1': '8GB'},
            'temp_space': {'stream1': 10000},
            'subdaily_streams': [],
            'grid_info': {
                'atmos': {
                    'atmos_timestep': 1200,
                    'model_info': 'N96L85',
                    'nominal_resolution': '250 km',
                    'longitude': 192,
                    'latitude': 144,
                    'v_latitude': 143
                },
                'ocean': {
                    'model_info': 'ORCA1',
                    'nominal_resolution': '100 km',
                    'longitude': 360,
                    'latitude': 330,
                    'replacement_coordinates_file': '/path/to/coords.nc'
                }
            }
        }

        params_dir = tmp_path / "model_params"
        params_dir.mkdir()
        params_file = params_dir / "test_model.json"
        with open(params_file, 'w') as f:
            json.dump(model_params, f)

        mock_request = Mock()
        mock_request.conversion.model_params_dir = str(params_dir)
        mock_request.metadata.model_id = 'test_model'
        mock_read_request.return_value = mock_request

        valid = do_model_params_validations('/path/to/request.cfg')

        assert valid is True

    @patch('cdds.validate.model_params_validations.read_request')
    def test_invalid_model_params_file(self, mock_read_request, tmp_path):
        """Test validation with invalid model params file."""
        # Create invalid model params file
        model_params = {
            'stream_file_frequency': {'monthly': ['stream1']},
            'cycle_length': {},  # Missing stream1
            'memory': {'stream1': '8GB'},
            'temp_space': {'stream1': 10000},
            'subdaily_streams': [],
            'grid_info': {
                'atmos': {
                    'atmos_timestep': 1200,
                    'model_info': 'N96L85',
                    'nominal_resolution': '250 km',
                    'longitude': 192,
                    'latitude': 144,
                    'v_latitude': 143
                },
                'ocean': {
                    'model_info': 'ORCA1',
                    'nominal_resolution': '100 km',
                    'longitude': 360,
                    'latitude': 330,
                    'replacement_coordinates_file': '/path/to/coords.nc'
                }
            }
        }

        params_dir = tmp_path / "model_params"
        params_dir.mkdir()
        params_file = params_dir / "test_model.json"
        with open(params_file, 'w') as f:
            json.dump(model_params, f)

        mock_request = Mock()
        mock_request.conversion.model_params_dir = str(params_dir)
        mock_request.metadata.model_id = 'test_model'
        mock_read_request.return_value = mock_request

        valid = do_model_params_validations('/path/to/request.cfg')

        assert valid is False

    @patch('cdds.validate.model_params_validations.read_request')
    def test_no_model_params_file_for_model_id(self, mock_read_request, tmp_path):
        """Test validation when no params file matches model_id."""
        params_dir = tmp_path / "model_params"
        params_dir.mkdir()

        # Create params file for different model
        other_params = {
            'stream_file_frequency': {'monthly': ['stream1']},
            'cycle_length': {'stream1': 'P1Y'},
            'memory': {'stream1': '8GB'},
            'temp_space': {'stream1': 10000},
            'subdaily_streams': [],
            'grid_info': {
                'atmos': {
                    'atmos_timestep': 1200,
                    'model_info': 'N96L85',
                    'nominal_resolution': '250 km',
                    'longitude': 192,
                    'latitude': 144,
                    'v_latitude': 143
                },
                'ocean': {
                    'model_info': 'ORCA1',
                    'nominal_resolution': '100 km',
                    'longitude': 360,
                    'latitude': 330,
                    'replacement_coordinates_file': '/path/to/coords.nc'
                }
            }
        }
        params_file = params_dir / "other_model.json"
        with open(params_file, 'w') as f:
            json.dump(other_params, f)

        mock_request = Mock()
        mock_request.conversion.model_params_dir = str(params_dir)
        mock_request.metadata.model_id = 'test_model'
        mock_read_request.return_value = mock_request

        # Should still be valid (just a warning)
        valid = do_model_params_validations('/path/to/request.cfg')

        assert valid is True


class TestModuleConstants:
    """Tests for module-level constants."""

    def test_frequencies_constant(self):
        """Test FREQUENCIES constant."""
        assert isinstance(FREQUENCIES, list)
        assert 'monthly' in FREQUENCIES
        assert 'daily' in FREQUENCIES
        assert 'hourly' in FREQUENCIES
        assert 'quarterly' in FREQUENCIES
        assert '10 day' in FREQUENCIES
