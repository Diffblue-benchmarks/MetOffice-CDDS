# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.stream property.
"""

import pytest
from unittest.mock import Mock


def test_stream_property_returns_none_when_not_set(tmp_path):
    """Test that stream property returns None when stream parameter is not provided."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    # Create a concrete implementation for testing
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

    # Create test directory
    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create dataset without stream parameter (defaults to None)
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Verify stream returns None
    assert dataset.stream is None


def test_stream_property_returns_provided_value(tmp_path):
    """Test that stream property returns the value provided during initialization."""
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

    # Create dataset with specific stream value
    stream_value = "test_stream"
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        stream=stream_value
    )

    # Verify stream returns the provided value
    assert dataset.stream == stream_value


def test_stream_property_with_various_stream_values(tmp_path):
    """Test that stream property correctly handles various stream values."""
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

    # Test various stream values
    test_streams = [
        "stream1",
        "stream2",
        "monthly",
        "daily",
        "3hr",
        "6hrLev",
        None,
        "",
    ]

    for stream_val in test_streams:
        dataset = ConcreteDataset(
            root=str(test_dir),
            request=Mock(),
            mip_tables=None,
            stream=stream_val
        )
        assert dataset.stream == stream_val


def test_stream_property_is_read_only(tmp_path):
    """Test that stream property is read-only and cannot be set directly."""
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
        stream="initial_stream"
    )

    # Verify stream property is read-only (no setter)
    with pytest.raises(AttributeError):
        dataset.stream = "new_stream"


def test_stream_property_returns_consistent_value(tmp_path):
    """Test that stream property returns the same value on multiple accesses."""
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

    stream_value = "consistent_stream"
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None,
        stream=stream_value
    )

    # Access stream property multiple times
    first_access = dataset.stream
    second_access = dataset.stream
    third_access = dataset.stream

    # All accesses should return the same value
    assert first_access == stream_value
    assert second_access == stream_value
    assert third_access == stream_value
    assert first_access == second_access == third_access


def test_stream_property_with_special_characters(tmp_path):
    """Test that stream property handles stream values with special characters."""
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

    # Test stream values with special characters
    special_streams = [
        "stream-with-dash",
        "stream_with_underscore",
        "stream.with.dot",
        "stream123",
        "UPPERCASE_STREAM",
        "MixedCase_Stream-123",
    ]

    for stream_val in special_streams:
        dataset = ConcreteDataset(
            root=str(test_dir),
            request=Mock(),
            mip_tables=None,
            stream=stream_val
        )
        assert dataset.stream == stream_val
