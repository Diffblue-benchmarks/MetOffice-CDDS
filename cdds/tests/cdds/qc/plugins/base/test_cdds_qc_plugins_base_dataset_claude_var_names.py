# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.var_names property.
"""

import pytest
from unittest.mock import Mock


def test_var_names_property_returns_empty_dict_initially(tmp_path):
    """Test that var_names property returns an empty dict when dataset is initialized."""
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

    # Initially, var_names should return an empty dict
    assert dataset.var_names == {}
    assert isinstance(dataset.var_names, dict)
    assert len(dataset.var_names) == 0


def test_var_names_property_returns_dict_type(tmp_path):
    """Test that var_names property returns a dict type."""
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

    # Verify type is dict
    assert isinstance(dataset.var_names, dict)


def test_var_names_property_is_read_only(tmp_path):
    """Test that var_names property is read-only and cannot be set directly."""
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

    # Verify var_names property is read-only (no setter)
    with pytest.raises(AttributeError):
        dataset.var_names = {"var1": "Variable 1"}


def test_var_names_property_returns_consistent_value(tmp_path):
    """Test that var_names property returns the same dict on multiple accesses."""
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

    # Access var_names property multiple times
    first_access = dataset.var_names
    second_access = dataset.var_names
    third_access = dataset.var_names

    # All accesses should return the same dict object
    assert first_access is second_access
    assert second_access is third_access
    assert first_access is third_access


def test_var_names_property_reflects_internal_changes(tmp_path):
    """Test that var_names property reflects changes to the internal _var_names dict."""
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

        def populate_var_names(self, var_names_dict):
            """Helper method to populate the internal var_names for testing."""
            self._var_names = var_names_dict

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Initially empty
    assert dataset.var_names == {}

    # Populate the var_names
    test_var_names = {
        "tas": "air_temperature",
        "pr": "precipitation_flux",
        "huss": "specific_humidity"
    }
    dataset.populate_var_names(test_var_names)

    # var_names should reflect the changes
    assert dataset.var_names == test_var_names
    assert len(dataset.var_names) == 3


def test_var_names_property_can_be_modified_through_returned_dict(tmp_path):
    """Test that modifications to the returned dict affect the internal var_names."""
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

    # Get the var_names dict and modify it
    var_names = dataset.var_names
    var_names["tas"] = "air_temperature"
    var_names["pr"] = "precipitation_flux"

    # The property should reflect these changes since it returns the same dict object
    assert len(dataset.var_names) == 2
    assert dataset.var_names["tas"] == "air_temperature"
    assert dataset.var_names["pr"] == "precipitation_flux"


def test_var_names_property_with_aggregate_files(tmp_path):
    """Test that var_names property works with _aggregate_files method."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            # Simulate what subclasses do: populate _var_names from _aggregate_files
            aggregated, var_names = self._aggregate_files()
            self._aggregated = aggregated
            self._var_names = var_names

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            # Return mock aggregated data and variable names
            aggregated = {
                "file1": ["/path/to/file1.nc"],
                "file2": ["/path/to/file2.nc"]
            }
            var_names = {
                "tas": "air_temperature",
                "pr": "precipitation_flux"
            }
            return aggregated, var_names

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Call load_dataset to populate the var_names
    dataset.load_dataset(None)

    # var_names should contain the variable mappings
    assert len(dataset.var_names) == 2
    assert dataset.var_names["tas"] == "air_temperature"
    assert dataset.var_names["pr"] == "precipitation_flux"


def test_var_names_property_preserves_identity(tmp_path):
    """Test that var_names property returns the exact same dict object (identity)."""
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

    # Get var_names multiple times and check identity
    first_ref = dataset.var_names
    second_ref = dataset.var_names

    # Should be the exact same object in memory
    assert first_ref is second_ref
    assert id(first_ref) == id(second_ref)


def test_var_names_property_supports_dict_operations(tmp_path):
    """Test that var_names supports standard dict operations."""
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

    # Add some test data
    dataset.var_names["tas"] = "air_temperature"
    dataset.var_names["pr"] = "precipitation_flux"
    dataset.var_names["huss"] = "specific_humidity"

    # Test dict operations
    assert "tas" in dataset.var_names
    assert "pr" in dataset.var_names
    assert "nonexistent" not in dataset.var_names
    assert list(dataset.var_names.keys()) == ["tas", "pr", "huss"]
    assert list(dataset.var_names.values()) == ["air_temperature", "precipitation_flux", "specific_humidity"]
    assert dataset.var_names.get("tas") == "air_temperature"
    assert dataset.var_names.get("nonexistent") is None
    assert dataset.var_names.get("nonexistent", "default") == "default"


def test_var_names_property_with_empty_aggregate_result(tmp_path):
    """Test that var_names handles empty result from _aggregate_files."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            aggregated, var_names = self._aggregate_files()
            self._aggregated = aggregated
            self._var_names = var_names

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            # Return empty results
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    dataset.load_dataset(None)

    # var_names should be empty
    assert dataset.var_names == {}
    assert len(dataset.var_names) == 0


def test_var_names_property_with_multiple_variables(tmp_path):
    """Test that var_names can store multiple variable mappings."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            aggregated, var_names = self._aggregate_files()
            self._var_names = var_names

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            # Return multiple variable mappings
            var_names = {
                "tas": "air_temperature",
                "pr": "precipitation_flux",
                "huss": "specific_humidity",
                "ps": "surface_air_pressure",
                "uas": "eastward_wind",
                "vas": "northward_wind"
            }
            return {}, var_names

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    dataset.load_dataset(None)

    # var_names should contain all variable mappings
    assert len(dataset.var_names) == 6
    assert dataset.var_names["tas"] == "air_temperature"
    assert dataset.var_names["pr"] == "precipitation_flux"
    assert dataset.var_names["huss"] == "specific_humidity"
    assert dataset.var_names["ps"] == "surface_air_pressure"
    assert dataset.var_names["uas"] == "eastward_wind"
    assert dataset.var_names["vas"] == "northward_wind"
