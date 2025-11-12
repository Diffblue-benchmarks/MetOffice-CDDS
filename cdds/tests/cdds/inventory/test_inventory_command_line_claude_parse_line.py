# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.command_line.parse_line function.
"""
import pytest
from cdds.inventory.command_line import parse_line
from cdds.inventory.dao import DBVariableStatus


class TestParseLine:
    """Tests for parse_line function."""

    def test_parse_line_with_completed_status(self):
        """Test parse_line with completed status."""
        line = "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 completed"

        dataset_id, status = parse_line(line)

        assert dataset_id == "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218"
        assert status == DBVariableStatus.AVAILABLE.value
        assert status == 'available'

    def test_parse_line_with_in_progress_status(self):
        """Test parse_line with 'in progress' status (multi-word)."""
        line = "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.pr.gn.v20191218 in progress"

        dataset_id, status = parse_line(line)

        assert dataset_id == "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.pr.gn.v20191218"
        assert status == DBVariableStatus.IN_PROGRESS.value
        assert status == 'in progress'

    def test_parse_line_with_failed_status(self):
        """Test parse_line with failed status."""
        line = "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.amip.r1i1p1f3.Amon.tas.gn.v20191218 failed"

        dataset_id, status = parse_line(line)

        assert dataset_id == "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.amip.r1i1p1f3.Amon.tas.gn.v20191218"
        assert status == DBVariableStatus.IN_PROGRESS.value
        assert status == 'in progress'

    def test_parse_line_with_inconsistent_state_status(self):
        """Test parse_line with 'inconsistent state' status (multi-word)."""
        line = "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.piControl.r1i1p1f1.Omon.thetao.gn.v20200101 inconsistent state"

        dataset_id, status = parse_line(line)

        assert dataset_id == "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.piControl.r1i1p1f1.Omon.thetao.gn.v20200101"
        assert status == DBVariableStatus.IN_PROGRESS.value
        assert status == 'in progress'

    def test_parse_line_with_short_dataset_id(self):
        """Test parse_line with shorter dataset ID."""
        line = "TEST.DATASET.ID completed"

        dataset_id, status = parse_line(line)

        assert dataset_id == "TEST.DATASET.ID"
        assert status == 'available'

    def test_parse_line_with_different_separators_in_dataset_id(self):
        """Test parse_line with dataset ID containing various characters."""
        line = "Project.Activity.Institution-Name.Model_Name.Experiment.r1i1p1f1.Table.var.grid.v20200101 completed"

        dataset_id, status = parse_line(line)

        assert dataset_id == "Project.Activity.Institution-Name.Model_Name.Experiment.r1i1p1f1.Table.var.grid.v20200101"
        assert status == 'available'

    def test_parse_line_splits_on_whitespace(self):
        """Test parse_line correctly splits on whitespace."""
        # Ensure it splits on space, not other characters
        line = "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 completed"

        dataset_id, status = parse_line(line)

        # Dataset ID should contain dots and dashes but not spaces
        assert '.' in dataset_id
        assert '-' in dataset_id
        assert ' ' not in dataset_id

    def test_parse_line_status_mapping_completed_to_available(self):
        """Test parse_line maps 'completed' status to 'available'."""
        line = "dataset.id completed"

        dataset_id, status = parse_line(line)

        # Verify the mapping: completed -> AVAILABLE -> 'available'
        assert status == DBVariableStatus.AVAILABLE.value
        assert status == 'available'

    def test_parse_line_status_mapping_failed_to_in_progress(self):
        """Test parse_line maps 'failed' status to 'in progress'."""
        line = "dataset.id failed"

        dataset_id, status = parse_line(line)

        # Verify the mapping: failed -> IN_PROGRESS -> 'in progress'
        assert status == DBVariableStatus.IN_PROGRESS.value
        assert status == 'in progress'

    def test_parse_line_with_extra_whitespace_in_status(self):
        """Test parse_line handles multi-word status with multiple spaces."""
        # Status with multiple words separated by single spaces
        line = "dataset.id in progress"

        dataset_id, status = parse_line(line)

        assert dataset_id == "dataset.id"
        assert status == 'in progress'

    def test_parse_line_with_three_word_status(self):
        """Test parse_line with three-word status 'inconsistent state'."""
        line = "dataset.id inconsistent state"

        dataset_id, status = parse_line(line)

        assert dataset_id == "dataset.id"
        # 'inconsistent state' should be joined back together
        assert status == 'in progress'

    def test_parse_line_returns_tuple(self):
        """Test parse_line returns a tuple."""
        line = "dataset.id completed"

        result = parse_line(line)

        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_parse_line_with_invalid_status_raises_key_error(self):
        """Test parse_line raises KeyError for invalid status."""
        line = "dataset.id unknown_status"

        with pytest.raises(KeyError):
            parse_line(line)

    def test_parse_line_with_empty_status_raises_key_error(self):
        """Test parse_line raises KeyError when status is missing.

        When only dataset_id is present without status, the function
        creates an empty string for status and tries to look it up in
        JASMIN_STATUS_MAP, which raises KeyError.
        """
        line = "dataset.id"

        with pytest.raises(KeyError):
            parse_line(line)

    def test_parse_line_with_empty_string_raises_index_error(self):
        """Test parse_line raises IndexError with empty string."""
        line = ""

        with pytest.raises(IndexError):
            parse_line(line)

    def test_parse_line_with_only_whitespace_raises_index_error(self):
        """Test parse_line raises IndexError with only whitespace."""
        line = "   "

        with pytest.raises(IndexError):
            parse_line(line)

    def test_parse_line_preserves_all_status_words(self):
        """Test parse_line preserves all words in multi-word status."""
        line = "dataset.id inconsistent state"

        dataset_id, status = parse_line(line)

        # The intermediate step should join 'inconsistent' and 'state'
        # Then map through JASMIN_STATUS_MAP to get 'in progress'
        assert dataset_id == "dataset.id"
        assert status == 'in progress'

    def test_parse_line_all_jasmin_status_map_keys(self):
        """Test parse_line works with all keys in JASMIN_STATUS_MAP."""
        # Test all valid statuses
        test_cases = [
            ("dataset.id completed", "dataset.id", "available"),
            ("dataset.id in progress", "dataset.id", "in progress"),
            ("dataset.id failed", "dataset.id", "in progress"),
            ("dataset.id inconsistent state", "dataset.id", "in progress"),
        ]

        for line, expected_id, expected_status in test_cases:
            dataset_id, status = parse_line(line)
            assert dataset_id == expected_id
            assert status == expected_status

    def test_parse_line_with_complex_dataset_id(self):
        """Test parse_line with complex realistic dataset ID."""
        line = "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 in progress"

        dataset_id, status = parse_line(line)

        # Verify it has the expected number of components (10 parts separated by dots)
        parts = dataset_id.split('.')
        assert len(parts) == 10
        assert parts[0] == "CMIP6"
        assert parts[1] == "CMIP"
        assert parts[2] == "MOHC"
        assert parts[-1] == "v20191218"
        assert status == "in progress"

    def test_parse_line_dataset_id_first_element_only(self):
        """Test parse_line takes only first element as dataset_id."""
        # Even if there are dots in the dataset_id, it should be the first whitespace-separated element
        line = "dataset.id.with.many.dots completed"

        dataset_id, status = parse_line(line)

        assert dataset_id == "dataset.id.with.many.dots"
        assert status == "available"

    def test_parse_line_status_is_string_value(self):
        """Test parse_line returns status as string value, not enum."""
        line = "dataset.id completed"

        dataset_id, status = parse_line(line)

        # Status should be the string value, not the enum object
        assert isinstance(status, str)
        assert status == "available"
        assert not isinstance(status, DBVariableStatus)
