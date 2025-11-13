# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.root property.
"""

import pytest
from unittest.mock import Mock
import os


def test_root_property_returns_provided_root_path(tmp_path):
    """Test that root property returns the root path provided during initialization."""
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

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Verify root property returns the path (with trailing slash added)
    assert dataset.root == str(test_dir) + os.sep


def test_root_property_adds_trailing_slash(tmp_path):
    """Test that root property adds trailing slash to the path."""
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

    # Provide root without trailing slash
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Root should have trailing slash
    assert dataset.root.endswith(os.sep)
    assert dataset.root == os.path.join(str(test_dir), '')


def test_root_property_preserves_trailing_slash_if_provided(tmp_path):
    """Test that root property works correctly even if trailing slash is provided."""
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

    # Provide root with trailing slash
    root_with_slash = str(test_dir) + os.sep
    dataset = ConcreteDataset(
        root=root_with_slash,
        request=Mock(),
        mip_tables=None
    )

    # Root should still have trailing slash (no double slash)
    assert dataset.root.endswith(os.sep)
    assert not dataset.root.endswith(os.sep + os.sep)


def test_root_property_fails_if_directory_does_not_exist(tmp_path):
    """Test that initialization fails if the root directory does not exist."""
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

    # Try to create dataset with non-existent directory
    non_existent_dir = tmp_path / "non_existent"

    with pytest.raises(Exception) as excinfo:
        ConcreteDataset(
            root=str(non_existent_dir),
            request=Mock(),
            mip_tables=None
        )

    assert "is not a directory" in str(excinfo.value)


def test_root_property_fails_if_path_is_file(tmp_path):
    """Test that initialization fails if the root path is a file, not a directory."""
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

    # Create a file instead of a directory
    test_file = tmp_path / "test_file.txt"
    test_file.write_text("test content")

    with pytest.raises(Exception) as excinfo:
        ConcreteDataset(
            root=str(test_file),
            request=Mock(),
            mip_tables=None
        )

    assert "is not a directory" in str(excinfo.value)


def test_root_property_is_read_only(tmp_path):
    """Test that root property is read-only and cannot be set directly."""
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

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Verify root property is read-only (no setter)
    with pytest.raises(AttributeError):
        dataset.root = "/some/other/path"


def test_root_property_returns_consistent_value(tmp_path):
    """Test that root property returns the same value on multiple accesses."""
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

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Access root property multiple times
    first_access = dataset.root
    second_access = dataset.root
    third_access = dataset.root

    # All accesses should return the same value
    assert first_access == second_access == third_access
    assert first_access == str(test_dir) + os.sep


def test_root_property_with_nested_directory_structure(tmp_path):
    """Test that root property works with nested directory structures."""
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

    # Create nested directory structure
    nested_dir = tmp_path / "level1" / "level2" / "level3"
    nested_dir.mkdir(parents=True)

    dataset = ConcreteDataset(
        root=str(nested_dir),
        request=Mock(),
        mip_tables=None
    )

    # Root should return the nested path with trailing slash
    assert dataset.root == str(nested_dir) + os.sep
    assert dataset.root.endswith(os.sep)


def test_root_property_with_different_datasets(tmp_path):
    """Test that different dataset instances have different root paths."""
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

    # Create two different directories
    test_dir1 = tmp_path / "dataset1"
    test_dir1.mkdir()
    test_dir2 = tmp_path / "dataset2"
    test_dir2.mkdir()

    # Create two datasets with different roots
    dataset1 = ConcreteDataset(
        root=str(test_dir1),
        request=Mock(),
        mip_tables=None
    )

    dataset2 = ConcreteDataset(
        root=str(test_dir2),
        request=Mock(),
        mip_tables=None
    )

    # Verify each dataset has its own root path
    assert dataset1.root == str(test_dir1) + os.sep
    assert dataset2.root == str(test_dir2) + os.sep
    assert dataset1.root != dataset2.root


def test_root_property_with_absolute_path(tmp_path):
    """Test that root property works with absolute paths."""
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

    # Use absolute path
    absolute_path = os.path.abspath(str(test_dir))
    dataset = ConcreteDataset(
        root=absolute_path,
        request=Mock(),
        mip_tables=None
    )

    # Root should return absolute path with trailing slash
    assert dataset.root == absolute_path + os.sep
    assert os.path.isabs(dataset.root)
