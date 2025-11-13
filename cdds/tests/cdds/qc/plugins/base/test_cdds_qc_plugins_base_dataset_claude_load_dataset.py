# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.load_dataset method.
"""

import pytest
from unittest.mock import Mock


def test_load_dataset_is_abstract_method(tmp_path):
    """Test that load_dataset is an abstract method in StructuredDataset."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    # Verify load_dataset exists
    assert hasattr(StructuredDataset, 'load_dataset')

    # Verify it's marked as abstract
    import inspect
    assert hasattr(StructuredDataset.load_dataset, '__isabstractmethod__')
    assert StructuredDataset.load_dataset.__isabstractmethod__ is True


def test_cannot_instantiate_without_implementing_load_dataset(tmp_path):
    """Test that a subclass without load_dataset implementation cannot be instantiated."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    # Create a minimal concrete class that doesn't implement load_dataset
    class IncompleteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Should not be able to instantiate because load_dataset is not implemented
    with pytest.raises(TypeError) as excinfo:
        IncompleteDataset(
            root=str(test_dir),
            request=Mock(),
            mip_tables=None
        )

    # The error message should mention abstract methods
    assert "abstract" in str(excinfo.value).lower()


def test_concrete_subclass_with_load_dataset_can_be_instantiated(tmp_path):
    """Test that a subclass with load_dataset properly implemented can be instantiated."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    # Create a complete concrete class that implements all abstract methods
    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return project.lower() == 'test_project'

        def load_dataset(self, loader_class):
            self._loader_class = loader_class
            self._dataset = []

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Should be able to instantiate now
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    assert dataset is not None
    assert hasattr(dataset, 'load_dataset')


def test_load_dataset_signature_accepts_loader_class_parameter(tmp_path):
    """Test that load_dataset accepts a loader_class parameter as per the signature."""
    from cdds.qc.plugins.base.dataset import StructuredDataset
    import inspect

    # Get the signature of the abstract method
    sig = inspect.signature(StructuredDataset.load_dataset)
    params = list(sig.parameters.keys())

    # Should have 'self' and 'loader_class'
    assert 'loader_class' in params, f"Expected 'loader_class' parameter, got: {params}"


def test_load_dataset_can_be_called_on_concrete_implementation(tmp_path):
    """Test that load_dataset can be called on a concrete implementation."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            self._loader_class = loader_class
            self._dataset = []
            self._aggregated = {}
            self._var_names = {}

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Call load_dataset - should not raise an error
    mock_loader = Mock()
    dataset.load_dataset(mock_loader)

    # Verify loader_class was set
    assert dataset._loader_class is mock_loader


def test_load_dataset_sets_loader_class(tmp_path):
    """Test that load_dataset implementation typically sets the _loader_class."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            # Typical implementation pattern
            self._loader_class = loader_class
            self._dataset = self.walk_directory()

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        logger=mock_logger
    )

    # Before calling load_dataset, _loader_class should be None
    assert dataset._loader_class is None

    # Call load_dataset
    mock_loader = Mock()
    dataset.load_dataset(mock_loader)

    # After calling load_dataset, _loader_class should be set
    assert dataset._loader_class is mock_loader


def test_load_dataset_calls_walk_directory(tmp_path):
    """Test that load_dataset implementation typically calls walk_directory."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    walk_directory_called = []

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            self._loader_class = loader_class
            self._dataset = self.walk_directory()

        def walk_directory(self):
            walk_directory_called.append(True)
            return super().walk_directory()

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        logger=mock_logger
    )

    # walk_directory should not have been called yet
    assert len(walk_directory_called) == 0

    # Call load_dataset
    dataset.load_dataset(Mock())

    # walk_directory should have been called
    assert len(walk_directory_called) == 1


def test_load_dataset_populates_dataset(tmp_path):
    """Test that load_dataset populates the _dataset list."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            self._loader_class = loader_class
            self._dataset = self.walk_directory()

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create some test .nc files
    (test_dir / "file1_Amon_201001-201012.nc").touch()
    (test_dir / "file2_Amon_201101-201112.nc").touch()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        logger=mock_logger
    )

    # Before load_dataset, _dataset should be empty
    assert dataset._dataset == []

    # Call load_dataset
    dataset.load_dataset(Mock())

    # After load_dataset, _dataset should be populated
    assert len(dataset._dataset) == 2
    assert all(fp.endswith(".nc") for fp in dataset._dataset)


def test_load_dataset_calls_aggregate_files(tmp_path):
    """Test that load_dataset implementation typically calls _aggregate_files."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    aggregate_files_called = []

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            self._loader_class = loader_class
            self._dataset = self.walk_directory()
            aggregated, var_names = self._aggregate_files()
            self._aggregated = aggregated
            self._var_names = var_names

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            aggregate_files_called.append(True)
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        logger=mock_logger
    )

    # _aggregate_files should not have been called yet
    assert len(aggregate_files_called) == 0

    # Call load_dataset
    dataset.load_dataset(Mock())

    # _aggregate_files should have been called
    assert len(aggregate_files_called) == 1


def test_load_dataset_populates_aggregated_and_var_names(tmp_path):
    """Test that load_dataset populates _aggregated and _var_names."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            self._loader_class = loader_class
            self._dataset = self.walk_directory()
            aggregated, var_names = self._aggregate_files()
            self._aggregated = aggregated
            self._var_names = var_names

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            return {"key1": ["file1"]}, {"tas": "air_temperature"}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        logger=mock_logger
    )

    # Before load_dataset, these should be empty
    assert dataset._aggregated == {}
    assert dataset._var_names == {}

    # Call load_dataset
    dataset.load_dataset(Mock())

    # After load_dataset, these should be populated
    assert dataset._aggregated == {"key1": ["file1"]}
    assert dataset._var_names == {"tas": "air_temperature"}


def test_load_dataset_with_none_loader_class(tmp_path):
    """Test that load_dataset can be called with None as loader_class."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            self._loader_class = loader_class
            self._dataset = []

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Call load_dataset with None - should not raise an error
    dataset.load_dataset(None)

    # Verify loader_class was set to None
    assert dataset._loader_class is None


def test_load_dataset_can_be_called_multiple_times(tmp_path):
    """Test that load_dataset can be called multiple times."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    call_count = []

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            call_count.append(1)
            self._loader_class = loader_class
            self._dataset = []

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Call load_dataset multiple times
    dataset.load_dataset(Mock())
    dataset.load_dataset(Mock())
    dataset.load_dataset(Mock())

    # All calls should have succeeded
    assert len(call_count) == 3
