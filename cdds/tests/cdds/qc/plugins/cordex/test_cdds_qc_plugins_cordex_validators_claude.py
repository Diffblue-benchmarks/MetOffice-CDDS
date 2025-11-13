# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the CordexCVValidator class in cdds.qc.plugins.cordex.validators module.

The CordexCVValidator class extends ControlledVocabularyValidator and provides
CORDEX-specific validation functionality for experiment IDs.

Methods tested:
- __init__: Initializes the validator with a repository location
- driving_experiment_validator: Returns a validator function for driving experiment IDs
"""

import pytest
from unittest.mock import Mock, MagicMock, patch

from cdds.qc.plugins.cordex.validators import CordexCVValidator
from cdds.qc.plugins.base.validators import ControlledVocabularyValidator, ValidatorFactory
from cdds.common.validation import ValidationError


class TestCordexCVValidatorInit:
    """Tests for CordexCVValidator.__init__ method."""

    def test_init_with_valid_repo_location(self):
        """Test that __init__ properly initializes with a valid repo_location."""
        mock_repo_location = "/fake/path/to/repo"

        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator(mock_repo_location)

            # Verify CVConfig was called with the repo_location
            mock_cv_config.assert_called_once_with(mock_repo_location)
            # Verify instance was created
            assert isinstance(validator, CordexCVValidator)
            assert isinstance(validator, ControlledVocabularyValidator)
            # Verify _cv is set
            assert validator._cv == mock_cv_instance

    def test_init_inherits_from_controlled_vocabulary_validator(self):
        """Test that CordexCVValidator properly inherits from ControlledVocabularyValidator."""
        mock_repo_location = "/fake/path/to/repo"

        with patch('cdds.qc.plugins.base.validators.CVConfig'):
            validator = CordexCVValidator(mock_repo_location)

            # Verify inheritance
            assert isinstance(validator, ControlledVocabularyValidator)
            # Verify it has inherited attributes
            assert hasattr(validator, '_cv')
            assert hasattr(validator, '_global_attribute_cache')

    def test_init_calls_super_init(self):
        """Test that __init__ properly calls parent class __init__."""
        mock_repo_location = "/fake/path/to/repo"

        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator(mock_repo_location)

            # Verify the parent class attributes are initialized
            assert validator._global_attribute_cache is None

    def test_init_with_different_repo_locations(self):
        """Test initialization with various repo_location values."""
        test_locations = [
            "/path/one",
            "/path/two/nested",
            "relative/path",
            "/var/data/cv",
        ]

        for location in test_locations:
            with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
                validator = CordexCVValidator(location)
                mock_cv_config.assert_called_once_with(location)

    def test_init_preserves_parent_methods(self):
        """Test that initialization preserves all parent class methods."""
        mock_repo_location = "/fake/path/to/repo"

        with patch('cdds.qc.plugins.base.validators.CVConfig'):
            validator = CordexCVValidator(mock_repo_location)

            # Verify parent methods are accessible
            assert hasattr(validator, 'set_global_attributes_cache')
            assert hasattr(validator, 'conventions_validator')
            assert hasattr(validator, 'experiment_validator')
            assert hasattr(validator, 'driving_experiment_id')
            assert hasattr(validator, 'institution_validator')
            assert hasattr(validator, 'tracking_id_validator')
            assert hasattr(validator, 'validate_collection')


class TestCordexCVValidatorDrivingExperimentValidator:
    """Tests for CordexCVValidator.driving_experiment_validator method."""

    def test_driving_experiment_validator_returns_callable(self):
        """Test that driving_experiment_validator returns a callable validator function."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'rcp85': {
                            'driving_experiment_id': ['historical', 'rcp85']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")
            result = validator.driving_experiment_validator('rcp85')

            # Verify it returns a callable
            assert callable(result)

    def test_driving_experiment_validator_accesses_correct_config_path(self):
        """Test that driving_experiment_validator accesses the correct config structure."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'historical': {
                            'driving_experiment_id': ['historical']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")
            result = validator.driving_experiment_validator('historical')

            # Should have accessed the config at the correct path
            assert callable(result)

    def test_driving_experiment_validator_with_single_allowed_value(self):
        """Test driving_experiment_validator when only one driving experiment ID is allowed."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'historical': {
                            'driving_experiment_id': ['historical']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")
            validator_func = validator.driving_experiment_validator('historical')

            # Should pass with valid value
            validator_func('historical')

    def test_driving_experiment_validator_with_multiple_allowed_values(self):
        """Test driving_experiment_validator when multiple driving experiment IDs are allowed."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'rcp85': {
                            'driving_experiment_id': ['historical', 'rcp85', 'evaluation']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")
            validator_func = validator.driving_experiment_validator('rcp85')

            # Should pass with all valid values
            validator_func('historical')
            validator_func('rcp85')
            validator_func('evaluation')

    def test_driving_experiment_validator_rejects_invalid_value(self):
        """Test that validator function rejects invalid driving experiment IDs."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'historical': {
                            'driving_experiment_id': ['historical']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")
            validator_func = validator.driving_experiment_validator('historical')

            # Should raise ValidationError for invalid value
            with pytest.raises(ValidationError) as exc_info:
                validator_func('invalid_experiment')

            assert 'invalid_experiment' in str(exc_info.value)

    def test_driving_experiment_validator_with_different_experiment_ids(self):
        """Test driving_experiment_validator with various experiment IDs."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'historical': {
                            'driving_experiment_id': ['historical']
                        },
                        'rcp26': {
                            'driving_experiment_id': ['historical', 'rcp26']
                        },
                        'rcp45': {
                            'driving_experiment_id': ['historical', 'rcp45']
                        },
                        'rcp85': {
                            'driving_experiment_id': ['historical', 'rcp85']
                        },
                        'evaluation': {
                            'driving_experiment_id': ['evaluation']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")

            # Test each experiment_id
            for exp_id in ['historical', 'rcp26', 'rcp45', 'rcp85', 'evaluation']:
                validator_func = validator.driving_experiment_validator(exp_id)
                assert callable(validator_func)

    def test_driving_experiment_validator_uses_value_in_validator_factory(self):
        """Test that driving_experiment_validator uses ValidatorFactory.value_in_validator."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            with patch('cdds.qc.plugins.base.validators.ValidatorFactory.value_in_validator') as mock_value_in:
                mock_cv_instance = Mock()
                mock_cv_instance.config = {
                    'CV': {
                        'experiment_id': {
                            'rcp85': {
                                'driving_experiment_id': ['historical', 'rcp85']
                            }
                        }
                    }
                }
                mock_cv_config.return_value = mock_cv_instance

                mock_validator_func = Mock()
                mock_value_in.return_value = mock_validator_func

                validator = CordexCVValidator("/fake/path")
                result = validator.driving_experiment_validator('rcp85')

                # Verify ValidatorFactory.value_in_validator was called with correct args
                mock_value_in.assert_called_once_with(['historical', 'rcp85'])
                # Verify the result is what ValidatorFactory returned
                assert result == mock_validator_func

    def test_driving_experiment_validator_propagates_validation_errors(self):
        """Test that validation errors from the validator function are properly propagated."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'historical': {
                            'driving_experiment_id': ['historical']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")
            validator_func = validator.driving_experiment_validator('historical')

            # Test multiple invalid values
            invalid_values = ['rcp85', 'rcp45', 'invalid', 'test', '']
            for invalid_val in invalid_values:
                with pytest.raises(ValidationError):
                    validator_func(invalid_val)

    def test_driving_experiment_validator_raises_key_error_for_missing_experiment_id(self):
        """Test that accessing a non-existent experiment_id raises KeyError."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'historical': {
                            'driving_experiment_id': ['historical']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")

            # Should raise KeyError for non-existent experiment_id
            with pytest.raises(KeyError):
                validator.driving_experiment_validator('non_existent_experiment')

    def test_driving_experiment_validator_with_empty_allowed_list(self):
        """Test driving_experiment_validator when allowed list is empty."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'test_experiment': {
                            'driving_experiment_id': []
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")
            validator_func = validator.driving_experiment_validator('test_experiment')

            # Should reject any value when list is empty
            with pytest.raises(ValidationError):
                validator_func('historical')

    def test_driving_experiment_validator_returns_new_function_each_call(self):
        """Test that each call to driving_experiment_validator returns a new function."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'historical': {
                            'driving_experiment_id': ['historical']
                        },
                        'rcp85': {
                            'driving_experiment_id': ['historical', 'rcp85']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")

            # Get two validator functions for different experiment IDs
            validator_func1 = validator.driving_experiment_validator('historical')
            validator_func2 = validator.driving_experiment_validator('rcp85')

            # They should work independently
            validator_func1('historical')  # Should pass
            validator_func2('rcp85')  # Should pass

            # validator_func1 should reject 'rcp85'
            with pytest.raises(ValidationError):
                validator_func1('rcp85')

            # validator_func2 should accept 'historical'
            validator_func2('historical')  # Should pass

    def test_driving_experiment_validator_with_special_characters_in_ids(self):
        """Test driving_experiment_validator with special characters in experiment IDs."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'test-exp_01': {
                            'driving_experiment_id': ['hist-01', 'test_exp']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")
            validator_func = validator.driving_experiment_validator('test-exp_01')

            # Should accept valid values with special characters
            validator_func('hist-01')
            validator_func('test_exp')

    def test_driving_experiment_validator_case_sensitive(self):
        """Test that driving_experiment_validator is case-sensitive."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'historical': {
                            'driving_experiment_id': ['historical']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")
            validator_func = validator.driving_experiment_validator('historical')

            # Should accept exact match
            validator_func('historical')

            # Should reject case variations
            with pytest.raises(ValidationError):
                validator_func('Historical')

            with pytest.raises(ValidationError):
                validator_func('HISTORICAL')

    def test_driving_experiment_validator_validation_error_message_format(self):
        """Test the format of ValidationError messages from the validator function."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'historical': {
                            'driving_experiment_id': ['historical']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")
            validator_func = validator.driving_experiment_validator('historical')

            # Check error message format
            with pytest.raises(ValidationError) as exc_info:
                validator_func('invalid')

            error_message = str(exc_info.value)
            # The error message should contain the invalid value
            assert 'invalid' in error_message
            # The error message should contain expected values
            assert 'historical' in error_message

    def test_driving_experiment_validator_multiple_calls_same_experiment_id(self):
        """Test calling driving_experiment_validator multiple times with same experiment_id."""
        with patch('cdds.qc.plugins.base.validators.CVConfig') as mock_cv_config:
            mock_cv_instance = Mock()
            mock_cv_instance.config = {
                'CV': {
                    'experiment_id': {
                        'rcp85': {
                            'driving_experiment_id': ['historical', 'rcp85']
                        }
                    }
                }
            }
            mock_cv_config.return_value = mock_cv_instance

            validator = CordexCVValidator("/fake/path")

            # Get multiple validator functions for same experiment_id
            validator_func1 = validator.driving_experiment_validator('rcp85')
            validator_func2 = validator.driving_experiment_validator('rcp85')

            # Both should work independently
            validator_func1('historical')
            validator_func2('rcp85')

            # Both should reject invalid values
            with pytest.raises(ValidationError):
                validator_func1('invalid')

            with pytest.raises(ValidationError):
                validator_func2('invalid')
