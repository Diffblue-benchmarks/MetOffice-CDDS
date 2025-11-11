"""
Tests for cdds.common.request.validations.cv_validators module.

This module tests the CVValidatorFactory class which provides validators for:
- path_validator: Validates CV file path existence
- institution_validator: Validates institution_id against CV
- model_validator: Validates model_id against CV
- experiment_validator: Validates experiment_id and sub_experiment_id against CV
- model_types_validator: Validates model types against allowed/required types in CV
- parent_validator: Validates parent_experiment_id against CV
"""

import os
import pytest
import tempfile
from unittest.mock import Mock, patch

from cdds.common.request.validations.cv_validators import CVValidatorFactory
from cdds.common.request.validations.exceptions import CVPathError, CVEntryError


class TestPathValidator:
    """Test suite for CVValidatorFactory.path_validator method."""

    def test_path_validator_accepts_valid_file(self):
        """Test that path_validator accepts a valid file path."""
        validator = CVValidatorFactory.path_validator()

        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name

        try:
            # Should not raise an exception
            validator(tmp_path)
        finally:
            os.unlink(tmp_path)

    def test_path_validator_raises_on_nonexistent_path(self):
        """Test that path_validator raises CVPathError for non-existent path."""
        validator = CVValidatorFactory.path_validator()

        with pytest.raises(CVPathError):
            validator('/path/that/does/not/exist.json')

    def test_path_validator_raises_on_directory(self):
        """Test that path_validator raises CVPathError when path is a directory."""
        validator = CVValidatorFactory.path_validator()

        # Create a temporary directory
        with tempfile.TemporaryDirectory() as tmp_dir:
            with pytest.raises(CVPathError):
                validator(tmp_dir)

    def test_path_validator_with_empty_string(self):
        """Test that path_validator raises CVPathError for empty string path."""
        validator = CVValidatorFactory.path_validator()

        with pytest.raises(CVPathError):
            validator('')

    def test_path_validator_returns_callable(self):
        """Test that path_validator returns a callable function."""
        validator = CVValidatorFactory.path_validator()

        assert callable(validator)


class TestInstitutionValidator:
    """Test suite for CVValidatorFactory.institution_validator method."""

    def test_institution_validator_accepts_valid_institution(self):
        """Test that institution_validator accepts a valid institution_id."""
        validator = CVValidatorFactory.institution_validator()

        mock_cv_config = Mock()
        mock_cv_config.institution.return_value = 'Met Office'

        mock_request = Mock()
        mock_request.metadata.institution_id = 'MOHC'

        # Should not raise an exception
        validator(mock_cv_config, mock_request)

        mock_cv_config.institution.assert_called_once_with('MOHC')

    def test_institution_validator_raises_on_unknown_institution(self):
        """Test that institution_validator raises CVEntryError for unknown institution_id."""
        validator = CVValidatorFactory.institution_validator()

        mock_cv_config = Mock()
        mock_cv_config.institution.return_value = 'unknown'

        mock_request = Mock()
        mock_request.metadata.institution_id = 'INVALID_INSTITUTION'

        with pytest.raises(CVEntryError, match='Unknown "institution_id"'):
            validator(mock_cv_config, mock_request)

    def test_institution_validator_returns_callable(self):
        """Test that institution_validator returns a callable function."""
        validator = CVValidatorFactory.institution_validator()

        assert callable(validator)

    def test_institution_validator_with_different_institution_ids(self):
        """Test that institution_validator correctly validates different institution IDs."""
        validator = CVValidatorFactory.institution_validator()

        mock_cv_config = Mock()

        # Test multiple valid institutions
        for inst_id in ['MOHC', 'NCAR', 'IPSL']:
            mock_cv_config.institution.return_value = f'Institution {inst_id}'
            mock_request = Mock()
            mock_request.metadata.institution_id = inst_id

            validator(mock_cv_config, mock_request)


class TestModelValidator:
    """Test suite for CVValidatorFactory.model_validator method."""

    def test_model_validator_accepts_valid_model(self):
        """Test that model_validator accepts a valid model_id."""
        validator = CVValidatorFactory.model_validator()

        mock_cv_config = Mock()
        mock_cv_config.source.return_value = 'HadGEM3-GC31-LL'

        mock_request = Mock()
        mock_request.metadata.model_id = 'HadGEM3-GC31-LL'

        # Should not raise an exception
        validator(mock_cv_config, mock_request)

        mock_cv_config.source.assert_called_once_with('HadGEM3-GC31-LL')

    def test_model_validator_raises_on_unknown_model(self):
        """Test that model_validator raises CVEntryError for unknown model_id."""
        validator = CVValidatorFactory.model_validator()

        mock_cv_config = Mock()
        mock_cv_config.source.return_value = 'unknown'

        mock_request = Mock()
        mock_request.metadata.model_id = 'INVALID_MODEL'

        with pytest.raises(CVEntryError, match='Unknown "model_id"'):
            validator(mock_cv_config, mock_request)

    def test_model_validator_returns_callable(self):
        """Test that model_validator returns a callable function."""
        validator = CVValidatorFactory.model_validator()

        assert callable(validator)

    def test_model_validator_with_different_model_ids(self):
        """Test that model_validator correctly validates different model IDs."""
        validator = CVValidatorFactory.model_validator()

        mock_cv_config = Mock()

        # Test multiple valid models
        for model_id in ['HadGEM3-GC31-LL', 'HadGEM3-GC31-MM', 'HadGEM3-GC31-HH']:
            mock_cv_config.source.return_value = model_id
            mock_request = Mock()
            mock_request.metadata.model_id = model_id

            validator(mock_cv_config, mock_request)


class TestExperimentValidator:
    """Test suite for CVValidatorFactory.experiment_validator method."""

    def test_experiment_validator_accepts_valid_experiment_without_sub_experiment(self):
        """Test that experiment_validator accepts valid experiment_id without sub_experiment."""
        validator = CVValidatorFactory.experiment_validator()

        mock_cv_config = Mock()
        mock_cv_config.experiment.return_value = 'piControl'

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.sub_experiment_id = 'none'

        # Should not raise an exception
        validator(mock_cv_config, mock_request)

        mock_cv_config.experiment.assert_called_once_with('piControl')

    def test_experiment_validator_raises_on_unknown_experiment(self):
        """Test that experiment_validator raises CVEntryError for unknown experiment_id."""
        validator = CVValidatorFactory.experiment_validator()

        mock_cv_config = Mock()
        mock_cv_config.experiment.return_value = 'unknown'

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'INVALID_EXPERIMENT'
        mock_request.metadata.sub_experiment_id = 'none'

        with pytest.raises(CVEntryError, match='Unknown experiment_id'):
            validator(mock_cv_config, mock_request)

    def test_experiment_validator_accepts_valid_sub_experiment(self):
        """Test that experiment_validator accepts valid sub_experiment_id."""
        validator = CVValidatorFactory.experiment_validator()

        mock_cv_config = Mock()
        mock_cv_config.experiment.return_value = 'historical'
        mock_cv_config.sub_experiment.return_value = 's1950'

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'historical'
        mock_request.metadata.sub_experiment_id = 's1950'

        # Should not raise an exception
        validator(mock_cv_config, mock_request)

        mock_cv_config.experiment.assert_called_once_with('historical')
        mock_cv_config.sub_experiment.assert_called_once_with('s1950')

    def test_experiment_validator_raises_on_unknown_sub_experiment(self):
        """Test that experiment_validator raises CVEntryError for unknown sub_experiment_id."""
        validator = CVValidatorFactory.experiment_validator()

        mock_cv_config = Mock()
        mock_cv_config.experiment.return_value = 'historical'
        mock_cv_config.sub_experiment.return_value = 'unknown'

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'historical'
        mock_request.metadata.sub_experiment_id = 'INVALID_SUB_EXP'

        with pytest.raises(CVEntryError, match='Sub experiment not conform with CV'):
            validator(mock_cv_config, mock_request)

    def test_experiment_validator_skips_sub_experiment_validation_when_none(self):
        """Test that experiment_validator skips sub_experiment validation when set to 'none'."""
        validator = CVValidatorFactory.experiment_validator()

        mock_cv_config = Mock()
        mock_cv_config.experiment.return_value = 'piControl'

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.sub_experiment_id = 'none'

        validator(mock_cv_config, mock_request)

        # sub_experiment should not be called
        mock_cv_config.sub_experiment.assert_not_called()

    def test_experiment_validator_returns_callable(self):
        """Test that experiment_validator returns a callable function."""
        validator = CVValidatorFactory.experiment_validator()

        assert callable(validator)


class TestModelTypesValidator:
    """Test suite for CVValidatorFactory.model_types_validator method."""

    def test_model_types_validator_accepts_valid_model_types(self):
        """Test that model_types_validator accepts valid model types."""
        validator = CVValidatorFactory.model_types_validator()

        mock_cv_config = Mock()
        mock_cv_config.allowed_source_types.return_value = ['AOGCM', 'AGCM']
        mock_cv_config.required_source_type.return_value = []

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.model_type = ['AOGCM']

        # Should not raise an exception
        validator(mock_cv_config, mock_request)

        mock_cv_config.allowed_source_types.assert_called_once_with('piControl')
        mock_cv_config.required_source_type.assert_called_once_with('piControl')

    def test_model_types_validator_raises_on_disallowed_model_types(self):
        """Test that model_types_validator raises CVEntryError for disallowed model types."""
        validator = CVValidatorFactory.model_types_validator()

        mock_cv_config = Mock()
        mock_cv_config.allowed_source_types.return_value = ['AOGCM', 'AGCM']
        mock_cv_config.required_source_type.return_value = []

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.model_type = ['INVALID_TYPE']

        with pytest.raises(CVEntryError, match='Not all model types are allowed by the CV'):
            validator(mock_cv_config, mock_request)

    def test_model_types_validator_raises_on_missing_required_types(self):
        """Test that model_types_validator raises CVEntryError when required types are missing."""
        validator = CVValidatorFactory.model_types_validator()

        mock_cv_config = Mock()
        mock_cv_config.allowed_source_types.return_value = ['AOGCM', 'AGCM', 'AER']
        mock_cv_config.required_source_type.return_value = ['AOGCM', 'AER']

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.model_type = ['AOGCM']  # Missing 'AER'

        with pytest.raises(CVEntryError, match='not all required model types are given'):
            validator(mock_cv_config, mock_request)

    def test_model_types_validator_accepts_all_required_types_present(self):
        """Test that model_types_validator accepts when all required types are present."""
        validator = CVValidatorFactory.model_types_validator()

        mock_cv_config = Mock()
        mock_cv_config.allowed_source_types.return_value = ['AOGCM', 'AGCM', 'AER']
        mock_cv_config.required_source_type.return_value = ['AOGCM']

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.model_type = ['AOGCM', 'AER']

        # Should not raise an exception
        validator(mock_cv_config, mock_request)

    def test_model_types_validator_accepts_multiple_valid_types(self):
        """Test that model_types_validator accepts multiple valid model types."""
        validator = CVValidatorFactory.model_types_validator()

        mock_cv_config = Mock()
        mock_cv_config.allowed_source_types.return_value = ['AOGCM', 'AGCM', 'AER']
        mock_cv_config.required_source_type.return_value = []

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.model_type = ['AOGCM', 'AGCM']

        # Should not raise an exception
        validator(mock_cv_config, mock_request)

    def test_model_types_validator_raises_when_some_types_invalid(self):
        """Test that model_types_validator raises when some types are invalid."""
        validator = CVValidatorFactory.model_types_validator()

        mock_cv_config = Mock()
        mock_cv_config.allowed_source_types.return_value = ['AOGCM', 'AGCM']
        mock_cv_config.required_source_type.return_value = []

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.model_type = ['AOGCM', 'INVALID']

        with pytest.raises(CVEntryError, match='Not all model types are allowed by the CV'):
            validator(mock_cv_config, mock_request)

    def test_model_types_validator_accepts_when_no_required_types(self):
        """Test that model_types_validator accepts when there are no required types."""
        validator = CVValidatorFactory.model_types_validator()

        mock_cv_config = Mock()
        mock_cv_config.allowed_source_types.return_value = ['AOGCM', 'AGCM']
        mock_cv_config.required_source_type.return_value = []

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.model_type = ['AOGCM']

        # Should not raise an exception
        validator(mock_cv_config, mock_request)

    def test_model_types_validator_returns_callable(self):
        """Test that model_types_validator returns a callable function."""
        validator = CVValidatorFactory.model_types_validator()

        assert callable(validator)

    def test_model_types_validator_handles_empty_model_types_list(self):
        """Test that model_types_validator handles empty model types list."""
        validator = CVValidatorFactory.model_types_validator()

        mock_cv_config = Mock()
        mock_cv_config.allowed_source_types.return_value = ['AOGCM', 'AGCM']
        mock_cv_config.required_source_type.return_value = []

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'piControl'
        mock_request.metadata.model_type = []

        # Should not raise an exception - empty set is subset of any set
        validator(mock_cv_config, mock_request)


class TestParentValidator:
    """Test suite for CVValidatorFactory.parent_validator method."""

    def test_parent_validator_accepts_valid_parent_experiment(self):
        """Test that parent_validator accepts valid parent_experiment_id."""
        validator = CVValidatorFactory.parent_validator()

        mock_cv_config = Mock()
        mock_cv_config.parent_experiment_id.return_value = ['piControl']

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'historical'
        mock_request.metadata.parent_experiment_id = 'piControl'

        # Should not raise an exception
        validator(mock_cv_config, mock_request)

        mock_cv_config.parent_experiment_id.assert_called_once_with('historical')

    def test_parent_validator_raises_on_unknown_parent_experiment(self):
        """Test that parent_validator raises CVEntryError when CV returns unknown."""
        validator = CVValidatorFactory.parent_validator()

        mock_cv_config = Mock()
        mock_cv_config.parent_experiment_id.return_value = 'unknown'

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'historical'
        mock_request.metadata.parent_experiment_id = 'piControl'

        with pytest.raises(CVEntryError, match='Unknown parent experiment id'):
            validator(mock_cv_config, mock_request)

    def test_parent_validator_raises_on_mismatched_parent_experiment(self):
        """Test that parent_validator raises CVEntryError when parent doesn't match CV."""
        validator = CVValidatorFactory.parent_validator()

        mock_cv_config = Mock()
        mock_cv_config.parent_experiment_id.return_value = ['piControl', 'spinup']

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'historical'
        mock_request.metadata.parent_experiment_id = 'abrupt-4xCO2'

        with pytest.raises(CVEntryError, match='Parent experiment id does not match with id in CV config'):
            validator(mock_cv_config, mock_request)

    def test_parent_validator_accepts_parent_in_list_of_valid_parents(self):
        """Test that parent_validator accepts parent when it's in list of valid parents."""
        validator = CVValidatorFactory.parent_validator()

        mock_cv_config = Mock()
        mock_cv_config.parent_experiment_id.return_value = ['piControl', 'spinup', 'historical']

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'rcp85'
        mock_request.metadata.parent_experiment_id = 'historical'

        # Should not raise an exception
        validator(mock_cv_config, mock_request)

    def test_parent_validator_returns_callable(self):
        """Test that parent_validator returns a callable function."""
        validator = CVValidatorFactory.parent_validator()

        assert callable(validator)

    def test_parent_validator_with_single_parent_in_list(self):
        """Test that parent_validator works when CV returns a list with single parent."""
        validator = CVValidatorFactory.parent_validator()

        mock_cv_config = Mock()
        mock_cv_config.parent_experiment_id.return_value = ['piControl']

        mock_request = Mock()
        mock_request.metadata.experiment_id = 'historical'
        mock_request.metadata.parent_experiment_id = 'piControl'

        # Should not raise an exception
        validator(mock_cv_config, mock_request)


class TestCVValidatorFactoryClassMethods:
    """Test suite for verifying all validators are class methods."""

    def test_all_validators_are_class_methods(self):
        """Test that all validator factory methods are accessible as class methods."""
        # These should not raise AttributeError
        assert hasattr(CVValidatorFactory, 'path_validator')
        assert hasattr(CVValidatorFactory, 'institution_validator')
        assert hasattr(CVValidatorFactory, 'model_validator')
        assert hasattr(CVValidatorFactory, 'experiment_validator')
        assert hasattr(CVValidatorFactory, 'model_types_validator')
        assert hasattr(CVValidatorFactory, 'parent_validator')

    def test_all_validators_return_callables(self):
        """Test that all validator factory methods return callable functions."""
        validators = [
            CVValidatorFactory.path_validator(),
            CVValidatorFactory.institution_validator(),
            CVValidatorFactory.model_validator(),
            CVValidatorFactory.experiment_validator(),
            CVValidatorFactory.model_types_validator(),
            CVValidatorFactory.parent_validator()
        ]

        for validator in validators:
            assert callable(validator)
