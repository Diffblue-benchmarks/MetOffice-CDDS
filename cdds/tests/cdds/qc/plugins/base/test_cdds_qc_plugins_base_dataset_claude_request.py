# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.request property.
"""

import pytest
from unittest.mock import Mock


def test_request_property_returns_provided_request_object(tmp_path):
    """Test that request property returns the request object provided during initialization."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create a mock Request object
    request_obj = Mock()

    # Create dataset with the request object
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=request_obj,
        mip_tables=None
    )

    # Verify request property returns the same object
    assert dataset.request is request_obj


def test_request_property_preserves_object_identity(tmp_path):
    """Test that request property returns the exact same object (identity check)."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create a mock Request object
    request_obj = Mock()

    # Create dataset
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=request_obj,
        mip_tables=None
    )

    # Verify identity (same object in memory)
    assert dataset.request is request_obj
    assert id(dataset.request) == id(request_obj)


def test_request_property_returns_consistent_value(tmp_path):
    """Test that request property returns the same object on multiple accesses."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    request_obj = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=request_obj,
        mip_tables=None
    )

    # Access request property multiple times
    first_access = dataset.request
    second_access = dataset.request
    third_access = dataset.request

    # All accesses should return the same object
    assert first_access is request_obj
    assert second_access is request_obj
    assert third_access is request_obj
    assert first_access is second_access is third_access


def test_request_property_is_read_only(tmp_path):
    """Test that request property is read-only and cannot be set directly."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    request_obj = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=request_obj,
        mip_tables=None
    )

    # Verify request property is read-only (no setter)
    new_request = Mock()
    with pytest.raises(AttributeError):
        dataset.request = new_request


def test_request_property_with_configured_request_object(tmp_path):
    """Test that request property works with a configured mock Request object."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create a mock Request object with configured attributes
    request_obj = Mock()
    request_obj.data.max_file_size = 1000000  # 1 MB

    # Create dataset
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=request_obj,
        mip_tables=None
    )

    # Verify request property returns the configured object
    assert dataset.request is request_obj
    assert dataset.request.data.max_file_size == 1000000


def test_request_property_allows_accessing_request_attributes(tmp_path):
    """Test that request property allows accessing attributes of the request object."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create a mock Request object with various attributes
    request_obj = Mock()
    request_obj.data.max_file_size = 2000000

    # Create dataset
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=request_obj,
        mip_tables=None
    )

    # Verify we can access request attributes through the property
    assert hasattr(dataset.request, 'data')
    assert hasattr(dataset.request, 'metadata')
    assert dataset.request.data.max_file_size == 2000000


def test_request_property_with_different_request_objects(tmp_path):
    """Test that different dataset instances can have different request objects."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    test_dir1 = tmp_path / "test_dataset1"
    test_dir1.mkdir()
    test_dir2 = tmp_path / "test_dataset2"
    test_dir2.mkdir()

    # Create two different mock Request objects
    request_obj1 = Mock()
    request_obj1.data.max_file_size = 1000000

    request_obj2 = Mock()
    request_obj2.data.max_file_size = 2000000

    # Create two datasets with different request objects
    dataset1 = ConcreteDataset(
        root=str(test_dir1),
        request=request_obj1,
        mip_tables=None
    )

    dataset2 = ConcreteDataset(
        root=str(test_dir2),
        request=request_obj2,
        mip_tables=None
    )

    # Verify each dataset has its own request object
    assert dataset1.request is request_obj1
    assert dataset2.request is request_obj2
    assert dataset1.request is not dataset2.request
    assert dataset1.request.data.max_file_size == 1000000
    assert dataset2.request.data.max_file_size == 2000000
