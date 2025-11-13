# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.mip_table property.
"""

import pytest
from unittest.mock import Mock


def test_mip_table_property_returns_all_when_not_set(tmp_path):
    """Test that mip_table property returns 'all' when mip_table parameter is not provided."""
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

    # Create dataset without mip_table parameter (defaults to None)
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Verify mip_table returns "all" when not set
    assert dataset.mip_table == "all"


def test_mip_table_property_returns_all_when_explicitly_none(tmp_path):
    """Test that mip_table property returns 'all' when mip_table is explicitly set to None."""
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

    # Create dataset with explicit None for mip_table
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        mip_table=None
    )

    # Verify mip_table returns "all" when explicitly None
    assert dataset.mip_table == "all"


def test_mip_table_property_returns_provided_value(tmp_path):
    """Test that mip_table property returns the value provided during initialization."""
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

    # Create dataset with specific mip_table value
    mip_table_value = "Amon"
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        mip_table=mip_table_value
    )

    # Verify mip_table returns the provided value
    assert dataset.mip_table == mip_table_value


def test_mip_table_property_with_various_values(tmp_path):
    """Test that mip_table property correctly handles various mip_table values."""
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

    # Test various mip_table values (common CMIP6 MIP tables)
    test_mip_tables = [
        "Amon",      # Atmospheric monthly
        "Omon",      # Ocean monthly
        "Lmon",      # Land monthly
        "day",       # Daily
        "3hr",       # 3-hourly
        "6hrLev",    # 6-hourly on levels
        "fx",        # Fixed
        "AERmon",    # Aerosol monthly
        "CFmon",     # Cloud feedback monthly
    ]

    for mip_table_val in test_mip_tables:
        dataset = ConcreteDataset(
            root=str(test_dir),
            request=Mock(),
            mip_tables=None,
            mip_table=mip_table_val
        )
        assert dataset.mip_table == mip_table_val


def test_mip_table_property_does_not_return_none(tmp_path):
    """Test that mip_table property never returns None, always returns 'all' instead."""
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

    # Test with None
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        mip_table=None
    )

    # Should return "all", not None
    result = dataset.mip_table
    assert result is not None
    assert result == "all"


def test_mip_table_property_is_read_only(tmp_path):
    """Test that mip_table property is read-only and cannot be set directly."""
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
        mip_tables=None,
        mip_table="Amon"
    )

    # Verify mip_table property is read-only (no setter)
    with pytest.raises(AttributeError):
        dataset.mip_table = "Omon"


def test_mip_table_property_returns_consistent_value(tmp_path):
    """Test that mip_table property returns the same value on multiple accesses."""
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

    # Test with a specific mip_table value
    mip_table_value = "Amon"
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        mip_table=mip_table_value
    )

    # Access mip_table property multiple times
    first_access = dataset.mip_table
    second_access = dataset.mip_table
    third_access = dataset.mip_table

    # All accesses should return the same value
    assert first_access == mip_table_value
    assert second_access == mip_table_value
    assert third_access == mip_table_value
    assert first_access == second_access == third_access


def test_mip_table_property_returns_consistent_all_value(tmp_path):
    """Test that mip_table property consistently returns 'all' when mip_table is None."""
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

    # Test with None (should return "all")
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        mip_table=None
    )

    # Access mip_table property multiple times
    first_access = dataset.mip_table
    second_access = dataset.mip_table
    third_access = dataset.mip_table

    # All accesses should return "all"
    assert first_access == "all"
    assert second_access == "all"
    assert third_access == "all"
    assert first_access == second_access == third_access


def test_mip_table_property_with_empty_string(tmp_path):
    """Test that mip_table property returns empty string when explicitly set (not None)."""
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

    # Test with empty string (which is not None, so should return empty string)
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        mip_table=""
    )

    # Should return empty string, not "all", because empty string is not None
    assert dataset.mip_table == ""
    assert dataset.mip_table != "all"
