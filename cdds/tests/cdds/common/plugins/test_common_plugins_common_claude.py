"""
Tests for cdds.common.plugins.common module.

This module tests:
- LoadResult dataclass
- LoadResults dataclass and its add method
"""

import pytest
from cdds.common.plugins.common import LoadResult, LoadResults


class TestLoadResult:
    """Test suite for LoadResult dataclass."""

    def test_load_result_default_initialization(self):
        """Test LoadResult can be initialized with default values."""
        result = LoadResult()
        assert result.id == ''
        assert result.path == ''
        assert result.loaded is False

    def test_load_result_with_all_parameters(self):
        """Test LoadResult initialization with all parameters."""
        result = LoadResult(id='model123', path='/path/to/model.json', loaded=True)
        assert result.id == 'model123'
        assert result.path == '/path/to/model.json'
        assert result.loaded is True

    def test_load_result_with_partial_parameters(self):
        """Test LoadResult initialization with partial parameters."""
        result = LoadResult(id='model456', loaded=False)
        assert result.id == 'model456'
        assert result.path == ''
        assert result.loaded is False

    def test_load_result_loaded_false(self):
        """Test LoadResult with loaded=False."""
        result = LoadResult(id='unloaded_model', path='/path/to/file.json', loaded=False)
        assert result.id == 'unloaded_model'
        assert result.path == '/path/to/file.json'
        assert result.loaded is False

    def test_load_result_is_dataclass(self):
        """Test that LoadResult is a dataclass with expected fields."""
        result = LoadResult(id='test', path='/test/path', loaded=True)
        # Dataclasses have __dataclass_fields__
        assert hasattr(LoadResult, '__dataclass_fields__')
        assert 'id' in LoadResult.__dataclass_fields__
        assert 'path' in LoadResult.__dataclass_fields__
        assert 'loaded' in LoadResult.__dataclass_fields__


class TestLoadResults:
    """Test suite for LoadResults dataclass."""

    def test_load_results_default_initialization(self):
        """Test LoadResults can be initialized with default empty dicts."""
        results = LoadResults()
        assert results.unloaded == {}
        assert results.loaded == {}

    def test_load_results_with_parameters(self):
        """Test LoadResults initialization with parameters."""
        unloaded_dict = {'model1': LoadResult('model1', '/path1', False)}
        loaded_dict = {'model2': LoadResult('model2', '/path2', True)}
        results = LoadResults(unloaded=unloaded_dict, loaded=loaded_dict)
        assert results.unloaded == unloaded_dict
        assert results.loaded == loaded_dict

    def test_load_results_is_dataclass(self):
        """Test that LoadResults is a dataclass with expected fields."""
        results = LoadResults()
        assert hasattr(LoadResults, '__dataclass_fields__')
        assert 'unloaded' in LoadResults.__dataclass_fields__
        assert 'loaded' in LoadResults.__dataclass_fields__

    def test_add_loaded_result(self):
        """Test adding a loaded result to LoadResults."""
        results = LoadResults()
        result = LoadResult(id='model1', path='/path/to/model1.json', loaded=True)
        results.add(result)

        assert 'model1' in results.loaded
        assert results.loaded['model1'] == result
        assert 'model1' not in results.unloaded
        assert len(results.loaded) == 1
        assert len(results.unloaded) == 0

    def test_add_unloaded_result(self):
        """Test adding an unloaded result to LoadResults."""
        results = LoadResults()
        result = LoadResult(id='model2', path='/path/to/model2.json', loaded=False)
        results.add(result)

        assert 'model2' in results.unloaded
        assert results.unloaded['model2'] == result
        assert 'model2' not in results.loaded
        assert len(results.unloaded) == 1
        assert len(results.loaded) == 0

    def test_add_multiple_loaded_results(self):
        """Test adding multiple loaded results."""
        results = LoadResults()
        result1 = LoadResult(id='model1', path='/path/model1.json', loaded=True)
        result2 = LoadResult(id='model2', path='/path/model2.json', loaded=True)
        result3 = LoadResult(id='model3', path='/path/model3.json', loaded=True)

        results.add(result1)
        results.add(result2)
        results.add(result3)

        assert len(results.loaded) == 3
        assert len(results.unloaded) == 0
        assert 'model1' in results.loaded
        assert 'model2' in results.loaded
        assert 'model3' in results.loaded

    def test_add_multiple_unloaded_results(self):
        """Test adding multiple unloaded results."""
        results = LoadResults()
        result1 = LoadResult(id='model1', path='/path/model1.json', loaded=False)
        result2 = LoadResult(id='model2', path='/path/model2.json', loaded=False)
        result3 = LoadResult(id='model3', path='/path/model3.json', loaded=False)

        results.add(result1)
        results.add(result2)
        results.add(result3)

        assert len(results.unloaded) == 3
        assert len(results.loaded) == 0
        assert 'model1' in results.unloaded
        assert 'model2' in results.unloaded
        assert 'model3' in results.unloaded

    def test_add_mixed_results(self):
        """Test adding both loaded and unloaded results."""
        results = LoadResults()
        loaded_result1 = LoadResult(id='loaded1', path='/path/loaded1.json', loaded=True)
        loaded_result2 = LoadResult(id='loaded2', path='/path/loaded2.json', loaded=True)
        unloaded_result1 = LoadResult(id='unloaded1', path='/path/unloaded1.json', loaded=False)
        unloaded_result2 = LoadResult(id='unloaded2', path='/path/unloaded2.json', loaded=False)

        results.add(loaded_result1)
        results.add(unloaded_result1)
        results.add(loaded_result2)
        results.add(unloaded_result2)

        assert len(results.loaded) == 2
        assert len(results.unloaded) == 2
        assert 'loaded1' in results.loaded
        assert 'loaded2' in results.loaded
        assert 'unloaded1' in results.unloaded
        assert 'unloaded2' in results.unloaded

    def test_add_result_with_same_id_overwrites(self):
        """Test that adding a result with same id overwrites previous entry."""
        results = LoadResults()
        result1 = LoadResult(id='model1', path='/path/old.json', loaded=True)
        result2 = LoadResult(id='model1', path='/path/new.json', loaded=True)

        results.add(result1)
        assert results.loaded['model1'].path == '/path/old.json'

        results.add(result2)
        assert results.loaded['model1'].path == '/path/new.json'
        assert len(results.loaded) == 1

    def test_add_result_changes_category_when_loaded_status_changes(self):
        """Test that changing loaded status moves result between categories."""
        results = LoadResults()
        result1 = LoadResult(id='model1', path='/path/model1.json', loaded=False)
        result2 = LoadResult(id='model1', path='/path/model1.json', loaded=True)

        # First add as unloaded
        results.add(result1)
        assert 'model1' in results.unloaded
        assert 'model1' not in results.loaded

        # Then add same id but loaded
        results.add(result2)
        assert 'model1' in results.loaded
        # Note: model1 still exists in unloaded dict as add() doesn't remove from other category
        assert 'model1' in results.unloaded

    def test_add_result_with_empty_id(self):
        """Test adding a result with empty id (default value)."""
        results = LoadResults()
        result = LoadResult(path='/path/model.json', loaded=True)

        results.add(result)
        assert '' in results.loaded
        assert results.loaded[''].path == '/path/model.json'

    def test_add_result_with_empty_path(self):
        """Test adding a result with empty path."""
        results = LoadResults()
        result = LoadResult(id='model_no_path', loaded=False)

        results.add(result)
        assert 'model_no_path' in results.unloaded
        assert results.unloaded['model_no_path'].path == ''

    def test_add_preserves_result_reference(self):
        """Test that add stores the actual result object reference."""
        results = LoadResults()
        result = LoadResult(id='model1', path='/path/model1.json', loaded=True)

        results.add(result)
        # Check that the stored result is the same object
        assert results.loaded['model1'] is result
