# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.get_aggregated_files method.
"""

import pytest
from unittest.mock import Mock


def test_get_aggregated_files_returns_empty_dict_initially(tmp_path):
    """Test that get_aggregated_files returns empty dict when _aggregated is empty."""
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

    # With empty _aggregated, should return empty dict
    result = dataset.get_aggregated_files()
    assert result == {}
    assert isinstance(result, dict)


def test_get_aggregated_files_returns_dict_type(tmp_path):
    """Test that get_aggregated_files returns a dict type."""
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

    result = dataset.get_aggregated_files()
    assert isinstance(result, dict)


def test_get_aggregated_files_with_chunked_only_true_filters_single_files(tmp_path):
    """Test that get_aggregated_files with chunked_only=True only returns chunked entries."""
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

    # Populate _aggregated with mix of single and chunked files
    dataset._aggregated = {
        "var1": ["file1.nc"],  # Single file - should be filtered out
        "var2": ["file2a.nc", "file2b.nc"],  # Chunked - should be included
        "var3": ["file3.nc"],  # Single file - should be filtered out
        "var4": ["file4a.nc", "file4b.nc", "file4c.nc"],  # Chunked - should be included
    }

    result = dataset.get_aggregated_files(chunked_only=True)

    # Should only include var2 and var4
    assert len(result) == 2
    assert "var1" not in result
    assert "var2" in result
    assert "var3" not in result
    assert "var4" in result
    assert result["var2"] == ["file2a.nc", "file2b.nc"]
    assert result["var4"] == ["file4a.nc", "file4b.nc", "file4c.nc"]


def test_get_aggregated_files_with_chunked_only_false_returns_all(tmp_path):
    """Test that get_aggregated_files with chunked_only=False returns all entries."""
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

    # Populate _aggregated with mix of single and chunked files
    dataset._aggregated = {
        "var1": ["file1.nc"],
        "var2": ["file2a.nc", "file2b.nc"],
        "var3": ["file3.nc"],
        "var4": ["file4a.nc", "file4b.nc", "file4c.nc"],
    }

    result = dataset.get_aggregated_files(chunked_only=False)

    # Should include all entries
    assert len(result) == 4
    assert "var1" in result
    assert "var2" in result
    assert "var3" in result
    assert "var4" in result
    assert result["var1"] == ["file1.nc"]
    assert result["var2"] == ["file2a.nc", "file2b.nc"]
    assert result["var3"] == ["file3.nc"]
    assert result["var4"] == ["file4a.nc", "file4b.nc", "file4c.nc"]


def test_get_aggregated_files_default_parameter_is_chunked_only_true(tmp_path):
    """Test that get_aggregated_files defaults to chunked_only=True."""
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

    dataset._aggregated = {
        "var1": ["file1.nc"],  # Single file
        "var2": ["file2a.nc", "file2b.nc"],  # Chunked
    }

    # Call without parameter (should default to chunked_only=True)
    result = dataset.get_aggregated_files()

    # Should only include chunked entries
    assert len(result) == 1
    assert "var1" not in result
    assert "var2" in result


def test_get_aggregated_files_with_only_single_files(tmp_path):
    """Test that get_aggregated_files returns empty dict when all files are single."""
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

    # Only single files
    dataset._aggregated = {
        "var1": ["file1.nc"],
        "var2": ["file2.nc"],
        "var3": ["file3.nc"],
    }

    result = dataset.get_aggregated_files(chunked_only=True)

    # Should return empty dict
    assert result == {}


def test_get_aggregated_files_with_only_chunked_files(tmp_path):
    """Test that get_aggregated_files returns all when only chunked files exist."""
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

    # Only chunked files
    dataset._aggregated = {
        "var1": ["file1a.nc", "file1b.nc"],
        "var2": ["file2a.nc", "file2b.nc"],
        "var3": ["file3a.nc", "file3b.nc", "file3c.nc"],
    }

    result = dataset.get_aggregated_files(chunked_only=True)

    # Should return all entries
    assert len(result) == 3
    assert "var1" in result
    assert "var2" in result
    assert "var3" in result


def test_get_aggregated_files_preserves_list_contents(tmp_path):
    """Test that get_aggregated_files preserves the list contents."""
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

    expected_files = ["/path/to/file1.nc", "/path/to/file2.nc", "/path/to/file3.nc"]
    dataset._aggregated = {
        "var1": expected_files,
    }

    result = dataset.get_aggregated_files(chunked_only=True)

    # Should preserve the exact list
    assert result["var1"] == expected_files
    assert result["var1"] is dataset._aggregated["var1"]  # Same reference


def test_get_aggregated_files_returns_same_reference_when_chunked_only_false(tmp_path):
    """Test that get_aggregated_files returns same reference when chunked_only=False."""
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

    dataset._aggregated = {
        "var1": ["file1.nc"],
        "var2": ["file2a.nc", "file2b.nc"],
    }

    result = dataset.get_aggregated_files(chunked_only=False)

    # Should return the same dict object
    assert result is dataset._aggregated


def test_get_aggregated_files_returns_new_dict_when_chunked_only_true(tmp_path):
    """Test that get_aggregated_files returns new dict when chunked_only=True."""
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

    dataset._aggregated = {
        "var1": ["file1.nc"],
        "var2": ["file2a.nc", "file2b.nc"],
    }

    result = dataset.get_aggregated_files(chunked_only=True)

    # Should return a new dict object (not the same reference)
    assert result is not dataset._aggregated


def test_get_aggregated_files_with_varying_chunk_sizes(tmp_path):
    """Test that get_aggregated_files correctly handles varying chunk sizes."""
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

    dataset._aggregated = {
        "var1": ["file1.nc"],  # 1 file - not chunked
        "var2": ["file2a.nc", "file2b.nc"],  # 2 files - chunked
        "var3": ["file3a.nc", "file3b.nc", "file3c.nc"],  # 3 files - chunked
        "var4": ["file4a.nc", "file4b.nc", "file4c.nc", "file4d.nc", "file4e.nc"],  # 5 files - chunked
    }

    result = dataset.get_aggregated_files(chunked_only=True)

    # Should include all entries with 2+ files
    assert len(result) == 3
    assert "var1" not in result
    assert "var2" in result
    assert "var3" in result
    assert "var4" in result
    assert len(result["var2"]) == 2
    assert len(result["var3"]) == 3
    assert len(result["var4"]) == 5


def test_get_aggregated_files_with_empty_aggregated(tmp_path):
    """Test that get_aggregated_files handles empty _aggregated correctly."""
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

    # _aggregated is empty dict (default)
    assert dataset._aggregated == {}

    # Both modes should return empty dict
    result_chunked = dataset.get_aggregated_files(chunked_only=True)
    result_all = dataset.get_aggregated_files(chunked_only=False)

    assert result_chunked == {}
    assert result_all == {}


def test_get_aggregated_files_does_not_modify_aggregated(tmp_path):
    """Test that get_aggregated_files does not modify _aggregated."""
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

    original_aggregated = {
        "var1": ["file1.nc"],
        "var2": ["file2a.nc", "file2b.nc"],
        "var3": ["file3.nc"],
    }
    dataset._aggregated = original_aggregated.copy()

    # Call get_aggregated_files
    result = dataset.get_aggregated_files(chunked_only=True)

    # _aggregated should remain unchanged
    assert dataset._aggregated == original_aggregated
    assert len(dataset._aggregated) == 3
