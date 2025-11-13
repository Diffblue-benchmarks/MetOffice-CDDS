# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.check_filenames_and_sizes method.
"""

import pytest
from unittest.mock import Mock, MagicMock


def test_check_filenames_and_sizes_returns_empty_dict_for_empty_dataset(tmp_path):
    """Test that check_filenames_and_sizes returns empty dict when _dataset is empty."""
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

    mock_request = Mock()
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None
    )

    # With empty _dataset, should return empty dict
    errors = dataset.check_filenames_and_sizes()
    assert errors == {}
    assert isinstance(errors, dict)


def test_check_filenames_and_sizes_returns_dict_type(tmp_path):
    """Test that check_filenames_and_sizes returns a dict type."""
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

    errors = dataset.check_filenames_and_sizes()
    assert isinstance(errors, dict)


def test_check_filenames_and_sizes_calls_check_filename_for_each_file(tmp_path):
    """Test that check_filenames_and_sizes calls check_filename for each file in _dataset."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    check_filename_calls = []

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            check_filename_calls.append(filename)
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create test files
    file1 = test_dir / "file1_Amon_201001-201012.nc"
    file1.write_bytes(b"test data 1")
    file2 = test_dir / "file2_Amon_201101-201112.nc"
    file2.write_bytes(b"test data 2")

    mock_request = Mock()
    mock_request.data.max_file_size = 1000000

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None
    )

    # Populate _dataset
    dataset._dataset = [str(file1), str(file2)]
    dataset._loader_class = Mock(side_effect=lambda fp: MagicMock())

    errors = dataset.check_filenames_and_sizes()

    # check_filename should have been called for each file
    assert len(check_filename_calls) == 2
    assert "file1_Amon_201001-201012.nc" in check_filename_calls
    assert "file2_Amon_201101-201112.nc" in check_filename_calls


def test_check_filenames_and_sizes_returns_errors_from_check_filename(tmp_path):
    """Test that check_filenames_and_sizes returns errors from check_filename."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            if "bad" in filename:
                return False, ["Invalid filename format"]
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create test files
    good_file = test_dir / "file1_Amon_201001-201012.nc"
    good_file.write_bytes(b"test data 1")
    bad_file = test_dir / "bad_filename.nc"
    bad_file.write_bytes(b"test data 2")

    mock_request = Mock()
    mock_request.data.max_file_size = 1000000

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None
    )

    dataset._dataset = [str(good_file), str(bad_file)]
    dataset._loader_class = Mock(side_effect=lambda fp: MagicMock())

    errors = dataset.check_filenames_and_sizes()

    # Should have error for bad_file only
    assert len(errors) == 1
    assert str(bad_file) in errors
    assert "Invalid filename format" in errors[str(bad_file)]


def test_check_filenames_and_sizes_checks_file_size(tmp_path):
    """Test that check_filenames_and_sizes checks file size against max_file_size."""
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

    # Create a file that exceeds the size limit
    large_file = test_dir / "large_file_Amon_201001-201012.nc"
    large_file.write_bytes(b"x" * 2000)  # 2000 bytes

    mock_request = Mock()
    mock_request.data.max_file_size = 1000  # Only 1000 bytes allowed

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None
    )

    dataset._dataset = [str(large_file)]
    dataset._loader_class = Mock(side_effect=lambda fp: MagicMock())

    errors = dataset.check_filenames_and_sizes()

    # Should have error about file size
    assert len(errors) == 1
    assert str(large_file) in errors
    assert "exceeds the limit" in errors[str(large_file)][0]
    assert "2000 bytes" in errors[str(large_file)][0]
    assert "1000 bytes" in errors[str(large_file)][0]


def test_check_filenames_and_sizes_allows_files_under_size_limit(tmp_path):
    """Test that check_filenames_and_sizes allows files under the size limit."""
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

    # Create a file that is under the size limit
    small_file = test_dir / "small_file_Amon_201001-201012.nc"
    small_file.write_bytes(b"x" * 500)  # 500 bytes

    mock_request = Mock()
    mock_request.data.max_file_size = 1000  # 1000 bytes allowed

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None
    )

    dataset._dataset = [str(small_file)]
    dataset._loader_class = Mock(side_effect=lambda fp: MagicMock())

    errors = dataset.check_filenames_and_sizes()

    # Should have no errors
    assert errors == {}


def test_check_filenames_and_sizes_combines_filename_and_size_errors(tmp_path):
    """Test that check_filenames_and_sizes combines filename and size errors."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            return False, ["Invalid filename format"]

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create a file with both filename and size issues
    bad_file = test_dir / "bad_filename.nc"
    bad_file.write_bytes(b"x" * 2000)  # 2000 bytes, too large

    mock_request = Mock()
    mock_request.data.max_file_size = 1000  # Only 1000 bytes allowed

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None
    )

    dataset._dataset = [str(bad_file)]
    dataset._loader_class = Mock(side_effect=lambda fp: MagicMock())

    errors = dataset.check_filenames_and_sizes()

    # Should have both errors
    assert len(errors) == 1
    assert str(bad_file) in errors
    assert len(errors[str(bad_file)]) == 2
    assert "Invalid filename format" in errors[str(bad_file)]
    assert any("exceeds the limit" in msg for msg in errors[str(bad_file)])


def test_check_filenames_and_sizes_handles_ioerror(tmp_path):
    """Test that check_filenames_and_sizes handles IOError gracefully."""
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

    # Create a file
    test_file = test_dir / "test_file_Amon_201001-201012.nc"
    test_file.write_bytes(b"test data")

    mock_request = Mock()
    mock_request.data.max_file_size = 1000000
    mock_logger = Mock()

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None,
        logger=mock_logger
    )

    dataset._dataset = [str(test_file)]
    # Make loader_class raise IOError
    dataset._loader_class = Mock(side_effect=IOError("Cannot open file"))

    errors = dataset.check_filenames_and_sizes()

    # Should not have errors in return dict (IOError is logged but not returned)
    assert errors == {}

    # Should have logged the error
    mock_logger.error.assert_called_once()
    assert "Unable to load file" in mock_logger.error.call_args[0][0]


def test_check_filenames_and_sizes_closes_dataset(tmp_path):
    """Test that check_filenames_and_sizes closes the dataset after checking."""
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

    test_file = test_dir / "test_file_Amon_201001-201012.nc"
    test_file.write_bytes(b"test data")

    mock_request = Mock()
    mock_request.data.max_file_size = 1000000

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None
    )

    dataset._dataset = [str(test_file)]

    # Create a mock dataset object to track close calls
    mock_ds = MagicMock()
    dataset._loader_class = Mock(return_value=mock_ds)

    errors = dataset.check_filenames_and_sizes()

    # close() should have been called
    mock_ds.close.assert_called_once()


def test_check_filenames_and_sizes_with_multiple_files(tmp_path):
    """Test that check_filenames_and_sizes processes multiple files correctly."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            if "error" in filename:
                return False, [f"Error in {filename}"]
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Create multiple files
    good_file1 = test_dir / "good1_Amon_201001-201012.nc"
    good_file1.write_bytes(b"test data 1")

    error_file = test_dir / "error_file_Amon_201001-201012.nc"
    error_file.write_bytes(b"test data 2")

    good_file2 = test_dir / "good2_Amon_201001-201012.nc"
    good_file2.write_bytes(b"test data 3")

    large_file = test_dir / "large_Amon_201001-201012.nc"
    large_file.write_bytes(b"x" * 2000)

    mock_request = Mock()
    mock_request.data.max_file_size = 1000

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None
    )

    dataset._dataset = [str(good_file1), str(error_file), str(good_file2), str(large_file)]
    dataset._loader_class = Mock(side_effect=lambda fp: MagicMock())

    errors = dataset.check_filenames_and_sizes()

    # Should have errors for error_file and large_file
    assert len(errors) == 2
    assert str(error_file) in errors
    assert str(large_file) in errors
    assert str(good_file1) not in errors
    assert str(good_file2) not in errors


def test_check_filenames_and_sizes_with_no_errors(tmp_path):
    """Test that check_filenames_and_sizes returns empty dict when all files are valid."""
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

    # Create valid files
    file1 = test_dir / "file1_Amon_201001-201012.nc"
    file1.write_bytes(b"test data 1")

    file2 = test_dir / "file2_Amon_201101-201112.nc"
    file2.write_bytes(b"test data 2")

    mock_request = Mock()
    mock_request.data.max_file_size = 1000000

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None
    )

    dataset._dataset = [str(file1), str(file2)]
    dataset._loader_class = Mock(side_effect=lambda fp: MagicMock())

    errors = dataset.check_filenames_and_sizes()

    # Should have no errors
    assert errors == {}


def test_check_filenames_and_sizes_uses_basename_for_check_filename(tmp_path):
    """Test that check_filenames_and_sizes passes basename to check_filename, not full path."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    received_filenames = []

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return True

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            received_filenames.append(filename)
            return True, []

        def _aggregate_files(self):
            pass

    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    test_file = test_dir / "file1_Amon_201001-201012.nc"
    test_file.write_bytes(b"test data")

    mock_request = Mock()
    mock_request.data.max_file_size = 1000000

    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None
    )

    dataset._dataset = [str(test_file)]
    dataset._loader_class = Mock(side_effect=lambda fp: MagicMock())

    errors = dataset.check_filenames_and_sizes()

    # Should have received only the basename, not full path
    assert len(received_filenames) == 1
    assert received_filenames[0] == "file1_Amon_201001-201012.nc"
    assert "/" not in received_filenames[0]
