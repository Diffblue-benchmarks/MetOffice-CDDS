# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.filepaths property.
"""

import pytest
from unittest.mock import Mock


def test_filepaths_property_returns_empty_list_initially(tmp_path):
    """Test that filepaths property returns an empty list when dataset is not populated."""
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

    # Initially, filepaths should return an empty list
    assert dataset.filepaths == []
    assert isinstance(dataset.filepaths, list)
    assert len(dataset.filepaths) == 0


def test_filepaths_property_returns_list_type(tmp_path):
    """Test that filepaths property returns a list type."""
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

    # Verify type is list
    assert isinstance(dataset.filepaths, list)


def test_filepaths_property_is_read_only(tmp_path):
    """Test that filepaths property is read-only and cannot be set directly."""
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

    # Verify filepaths property is read-only (no setter)
    with pytest.raises(AttributeError):
        dataset.filepaths = ["/some/path.nc"]


def test_filepaths_property_returns_consistent_value(tmp_path):
    """Test that filepaths property returns the same list on multiple accesses."""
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

    # Access filepaths property multiple times
    first_access = dataset.filepaths
    second_access = dataset.filepaths
    third_access = dataset.filepaths

    # All accesses should return the same list object
    assert first_access is second_access
    assert second_access is third_access
    assert first_access is third_access


def test_filepaths_property_reflects_internal_dataset_changes(tmp_path):
    """Test that filepaths property reflects changes to the internal _dataset list."""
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

        def populate_dataset(self, filepaths):
            """Helper method to populate the internal dataset for testing."""
            self._dataset = filepaths

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Initially empty
    assert dataset.filepaths == []

    # Populate the dataset
    test_files = ["/path/to/file1.nc", "/path/to/file2.nc", "/path/to/file3.nc"]
    dataset.populate_dataset(test_files)

    # filepaths should reflect the changes
    assert dataset.filepaths == test_files
    assert len(dataset.filepaths) == 3


def test_filepaths_property_can_be_modified_through_returned_list(tmp_path):
    """Test that modifications to the returned list affect the internal dataset."""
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

    # Get the filepaths list and modify it
    filepaths = dataset.filepaths
    filepaths.append("/path/to/file1.nc")
    filepaths.append("/path/to/file2.nc")

    # The property should reflect these changes since it returns the same list object
    assert len(dataset.filepaths) == 2
    assert "/path/to/file1.nc" in dataset.filepaths
    assert "/path/to/file2.nc" in dataset.filepaths


def test_filepaths_property_with_walk_directory(tmp_path):
    """Test that filepaths property works with walk_directory method."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            # Simulate what subclasses do: populate _dataset with walk_directory result
            self._dataset = self.walk_directory()

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create some test .nc files
    (test_dir / "file1_Amon_201001-201012.nc").touch()
    (test_dir / "file2_Amon_201101-201112.nc").touch()
    (test_dir / "file3_day_201001-201012.nc").touch()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        logger=mock_logger
    )

    # Call load_dataset to populate the dataset
    dataset.load_dataset(None)

    # filepaths should contain the files found
    assert len(dataset.filepaths) == 3
    assert all(fp.endswith(".nc") for fp in dataset.filepaths)
    assert any("file1_Amon_201001-201012.nc" in fp for fp in dataset.filepaths)
    assert any("file2_Amon_201101-201112.nc" in fp for fp in dataset.filepaths)
    assert any("file3_day_201001-201012.nc" in fp for fp in dataset.filepaths)


def test_filepaths_property_with_mip_table_filtering(tmp_path):
    """Test that filepaths reflects filtering by mip_table."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            self._dataset = self.walk_directory()

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create files with different mip tables
    (test_dir / "file1_Amon_201001-201012.nc").touch()
    (test_dir / "file2_Amon_201101-201112.nc").touch()
    (test_dir / "file3_day_201001-201012.nc").touch()
    (test_dir / "file4_Omon_201001-201012.nc").touch()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        mip_table="Amon",  # Filter by Amon
        logger=mock_logger
    )

    dataset.load_dataset(None)

    # filepaths should only contain Amon files
    assert len(dataset.filepaths) == 2
    assert all("_Amon_" in fp for fp in dataset.filepaths)


def test_filepaths_property_preserves_identity(tmp_path):
    """Test that filepaths property returns the exact same list object (identity)."""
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

    # Get filepaths multiple times and check identity
    first_ref = dataset.filepaths
    second_ref = dataset.filepaths

    # Should be the exact same object in memory
    assert first_ref is second_ref
    assert id(first_ref) == id(second_ref)
