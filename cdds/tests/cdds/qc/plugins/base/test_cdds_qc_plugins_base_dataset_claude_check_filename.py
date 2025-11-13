# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.check_filename method.
"""

import pytest
from unittest.mock import Mock


def test_check_filename_is_abstract_method(tmp_path):
    """Test that check_filename is an abstract method in StructuredDataset."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    # Verify check_filename exists
    assert hasattr(StructuredDataset, 'check_filename')

    # Verify it's marked as abstract
    import inspect
    assert hasattr(StructuredDataset.check_filename, '__isabstractmethod__')
    assert StructuredDataset.check_filename.__isabstractmethod__ is True


def test_cannot_instantiate_without_implementing_check_filename(tmp_path):
    """Test that a subclass without check_filename implementation cannot be instantiated."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    # Create a minimal concrete class that doesn't implement check_filename
    class IncompleteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Should not be able to instantiate because check_filename is not implemented
    with pytest.raises(TypeError) as excinfo:
        IncompleteDataset(
            root=str(test_dir),
            request=Mock(),
            mip_tables=None
        )

    # The error message should mention abstract methods
    assert "abstract" in str(excinfo.value).lower()


def test_concrete_subclass_with_check_filename_can_be_instantiated(tmp_path):
    """Test that a subclass with check_filename properly implemented can be instantiated."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    # Create a complete concrete class that implements all abstract methods
    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return project.lower() == 'test_project'

        def load_dataset(self, loader_class):
            pass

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
    assert hasattr(dataset, 'check_filename')


def test_check_filename_signature_accepts_ds_and_filename_parameters(tmp_path):
    """Test that check_filename accepts ds and filename parameters as per the signature."""
    from cdds.qc.plugins.base.dataset import StructuredDataset
    import inspect

    # Get the signature of the abstract method
    sig = inspect.signature(StructuredDataset.check_filename)
    params = list(sig.parameters.keys())

    # Should have 'self', 'ds', and 'filename'
    assert 'ds' in params, f"Expected 'ds' parameter, got: {params}"
    assert 'filename' in params, f"Expected 'filename' parameter, got: {params}"


def test_check_filename_can_be_called_on_concrete_implementation(tmp_path):
    """Test that check_filename can be called on a concrete implementation."""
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
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Call check_filename - should not raise an error
    mock_ds = Mock()
    valid, messages = dataset.check_filename(mock_ds, "test_file.nc")

    # Should return a tuple
    assert isinstance(valid, bool)
    assert isinstance(messages, list)


def test_check_filename_returns_tuple_of_bool_and_list(tmp_path):
    """Test that check_filename implementation returns (bool, list) tuple."""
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
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    result = dataset.check_filename(Mock(), "test_file.nc")

    # Should return a tuple
    assert isinstance(result, tuple)
    assert len(result) == 2

    # First element should be bool, second should be list
    assert isinstance(result[0], bool)
    assert isinstance(result[1], list)


def test_check_filename_returns_true_and_empty_list_for_valid_filename(tmp_path):
    """Test that check_filename returns True and empty list for valid filenames."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            # Simulate validation logic - simple check
            if filename.endswith(".nc"):
                return True, []
            return False, ["Invalid file extension"]

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    valid, messages = dataset.check_filename(Mock(), "valid_file.nc")

    assert valid is True
    assert messages == []


def test_check_filename_returns_false_and_error_messages_for_invalid_filename(tmp_path):
    """Test that check_filename returns False and error messages for invalid filenames."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            messages = []
            valid = True

            if not filename.endswith(".nc"):
                valid = False
                messages.append("File must have .nc extension")

            if "_" not in filename:
                valid = False
                messages.append("Filename must contain underscores")

            return valid, messages

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    valid, messages = dataset.check_filename(Mock(), "badfile.txt")

    assert valid is False
    assert len(messages) == 2
    assert "File must have .nc extension" in messages
    assert "Filename must contain underscores" in messages


def test_check_filename_can_access_dataset_object(tmp_path):
    """Test that check_filename receives and can use the dataset object."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    received_ds = []

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            received_ds.append(ds)
            # Could potentially access ds attributes here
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

    mock_ds = Mock()
    dataset.check_filename(mock_ds, "test_file.nc")

    # Should have received the dataset object
    assert len(received_ds) == 1
    assert received_ds[0] is mock_ds


def test_check_filename_can_validate_filename_structure(tmp_path):
    """Test that check_filename can validate complex filename structures."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            """
            Validate filename format: <var>_<table>_<model>_<exp>_<date_range>.nc
            """
            messages = []
            valid = True

            if not filename.endswith(".nc"):
                valid = False
                messages.append("Must have .nc extension")
                return valid, messages

            parts = filename[:-3].split("_")  # Remove .nc and split

            if len(parts) < 5:
                valid = False
                messages.append(f"Filename must have at least 5 parts, got {len(parts)}")
            else:
                # Check date range format (last part)
                date_part = parts[-1]
                if "-" not in date_part:
                    valid = False
                    messages.append("Date range must contain hyphen")

            return valid, messages

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Valid filename
    valid, messages = dataset.check_filename(Mock(), "tas_Amon_model_exp_201001-201012.nc")
    assert valid is True
    assert messages == []

    # Invalid filename (too few parts)
    valid, messages = dataset.check_filename(Mock(), "tas_Amon.nc")
    assert valid is False
    assert len(messages) > 0


def test_check_filename_multiple_validations(tmp_path):
    """Test that check_filename can perform multiple validation checks."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            messages = []
            valid = True

            # Check 1: Extension
            if not filename.endswith(".nc"):
                valid = False
                messages.append("Invalid extension")

            # Check 2: Length
            if len(filename) < 10:
                valid = False
                messages.append("Filename too short")

            # Check 3: Contains required separator
            if "_" not in filename:
                valid = False
                messages.append("Missing underscore separator")

            return valid, messages

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # File with multiple issues
    valid, messages = dataset.check_filename(Mock(), "bad.txt")

    assert valid is False
    assert len(messages) == 3
    assert "Invalid extension" in messages
    assert "Filename too short" in messages
    assert "Missing underscore separator" in messages


def test_check_filename_with_different_filenames(tmp_path):
    """Test that check_filename behaves consistently across different filename inputs."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            if filename.startswith("good_") and filename.endswith(".nc"):
                return True, []
            return False, ["Invalid filename"]

        def _aggregate_files(self):
            return {}, {}

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=Mock(),
        mip_tables=None
    )

    # Test various filenames
    test_cases = [
        ("good_file.nc", True, 0),
        ("bad_file.nc", False, 1),
        ("good_data.nc", True, 0),
        ("bad.txt", False, 1),
    ]

    for filename, expected_valid, expected_msg_count in test_cases:
        valid, messages = dataset.check_filename(Mock(), filename)
        assert valid == expected_valid, f"Failed for {filename}"
        assert len(messages) == expected_msg_count, f"Failed for {filename}"
