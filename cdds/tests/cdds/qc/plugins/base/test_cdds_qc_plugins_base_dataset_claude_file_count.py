# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.file_count property.
"""

import pytest
from unittest.mock import Mock


def test_file_count_property_returns_zero_initially(tmp_path):
    """Test that file_count property returns 0 when dataset is initialized."""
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

    # Initially, file_count should be 0
    assert dataset.file_count == 0
    assert isinstance(dataset.file_count, int)


def test_file_count_property_returns_integer_type(tmp_path):
    """Test that file_count property returns an integer type."""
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

    # Verify type is int
    assert isinstance(dataset.file_count, int)


def test_file_count_property_is_read_only(tmp_path):
    """Test that file_count property is read-only and cannot be set directly."""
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

    # Verify file_count property is read-only (no setter)
    with pytest.raises(AttributeError):
        dataset.file_count = 10


def test_file_count_property_returns_consistent_value(tmp_path):
    """Test that file_count property returns the same value on multiple accesses."""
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

    # Access file_count property multiple times
    first_access = dataset.file_count
    second_access = dataset.file_count
    third_access = dataset.file_count

    # All accesses should return the same value
    assert first_access == second_access == third_access
    assert first_access == 0


def test_file_count_property_increments_with_walk_directory(tmp_path):
    """Test that file_count increments when walk_directory finds files."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            # Simulate what subclasses do: call walk_directory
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

    # Initially 0
    assert dataset.file_count == 0

    # After load_dataset, should be 3
    dataset.load_dataset(None)
    assert dataset.file_count == 3


def test_file_count_property_reflects_actual_file_count(tmp_path):
    """Test that file_count matches the number of files found."""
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

    # Create 5 .nc files
    for i in range(5):
        (test_dir / f"file{i}_Amon_201001-201012.nc").touch()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        logger=mock_logger
    )

    dataset.load_dataset(None)

    # file_count should match the number of files and the filepaths length
    assert dataset.file_count == 5
    assert dataset.file_count == len(dataset.filepaths)


def test_file_count_property_with_mip_table_filtering(tmp_path):
    """Test that file_count reflects filtering by mip_table."""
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

    # file_count should only count Amon files
    assert dataset.file_count == 2
    assert dataset.file_count == len(dataset.filepaths)


def test_file_count_property_with_no_matching_files(tmp_path):
    """Test that file_count remains 0 when no files match the criteria."""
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

    # Create files that won't match the mip_table filter
    (test_dir / "file1_Amon_201001-201012.nc").touch()
    (test_dir / "file2_Omon_201001-201012.nc").touch()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        mip_table="day",  # No day files exist
        logger=mock_logger
    )

    dataset.load_dataset(None)

    # file_count should be 0 as no files match
    assert dataset.file_count == 0
    assert dataset.file_count == len(dataset.filepaths)


def test_file_count_property_with_nested_directories(tmp_path):
    """Test that file_count counts files in nested directories."""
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
    subdir1 = test_dir / "subdir1"
    subdir1.mkdir()
    subdir2 = test_dir / "subdir2"
    subdir2.mkdir()

    # Create files in different directories
    (test_dir / "file1_Amon_201001-201012.nc").touch()
    (subdir1 / "file2_Amon_201101-201112.nc").touch()
    (subdir2 / "file3_day_201001-201012.nc").touch()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        logger=mock_logger
    )

    dataset.load_dataset(None)

    # file_count should count files in all subdirectories
    assert dataset.file_count == 3
    assert dataset.file_count == len(dataset.filepaths)


def test_file_count_property_excludes_non_nc_files(tmp_path):
    """Test that file_count only counts .nc files, not other file types."""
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

    # Create .nc files and other files
    (test_dir / "file1_Amon_201001-201012.nc").touch()
    (test_dir / "file2_Amon_201101-201112.nc").touch()
    (test_dir / "file3.txt").touch()  # Not a .nc file
    (test_dir / "file4.dat").touch()  # Not a .nc file
    (test_dir / "file5_day_201001-201012.nc").touch()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        logger=mock_logger
    )

    dataset.load_dataset(None)

    # file_count should only count .nc files (3 in this case)
    assert dataset.file_count == 3
    assert dataset.file_count == len(dataset.filepaths)


def test_file_count_property_with_date_range_filtering(tmp_path):
    """Test that file_count reflects filtering by date range."""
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

    # Create files with different date ranges
    (test_dir / "file1_Amon_201001-201012.nc").touch()
    (test_dir / "file2_Amon_201101-201112.nc").touch()
    (test_dir / "file3_Amon_201201-201212.nc").touch()
    (test_dir / "file4_Amon_201301-201312.nc").touch()

    mock_logger = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        start="201001",
        end="201112",
        logger=mock_logger
    )

    dataset.load_dataset(None)

    # file_count should only count files in the date range
    assert dataset.file_count == 2
    assert dataset.file_count == len(dataset.filepaths)
