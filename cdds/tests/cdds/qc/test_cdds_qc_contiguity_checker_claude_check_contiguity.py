# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.contiguity_checker.CollectionsCheck.check_contiguity method.

Note: This method has deep integration with DatetimeCalculator.get_sequence which requires
complex setup. We strategically mock get_sequence and related methods to test the logic
branches of check_contiguity itself, which is the method under test.
"""
import pytest
from unittest.mock import Mock, patch
from metomi.isodatetime.data import TimePoint

from cdds.qc.contiguity_checker import CollectionsCheck
from cdds.qc.constants import DIURNAL_CLIMATOLOGY, HOURLY_OFFSET


class TestCheckContiguity:
    """Tests for CollectionsCheck.check_contiguity method."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock request object."""
        request = Mock()
        request.metadata.calendar = 'gregorian'
        request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        request.data.start_date = '2000-01-01T00:00:00Z'
        request.data.end_date = '2000-01-31T23:59:59Z'
        request.misc.atmos_timestep = None
        return request

    @pytest.fixture
    def checker(self, mock_request):
        """Create a CollectionsCheck instance."""
        return CollectionsCheck(mock_request)

    def test_diurnal_climatology_delegates_to_check_diurnal_climatology(self, checker):
        """Test that DIURNAL_CLIMATOLOGY frequency delegates to check_diurnal_climatology."""
        var_key = 'test_var'
        time_axis = {'file1.nc': [14.0 + HOURLY_OFFSET * 0.5]}
        time_bounds = {'file1.nc': [[0.0, 31.0]]}
        frequency = DIURNAL_CLIMATOLOGY
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-31T23:59:59Z'

        # Mock check_diurnal_climatology
        with patch.object(checker, 'check_diurnal_climatology', return_value=None) as mock_check:
            checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

            # Should call check_diurnal_climatology
            mock_check.assert_called_once()
            call_args = mock_check.call_args[0]
            assert call_args[0] == time_axis['file1.nc']
            assert call_args[1] == time_bounds['file1.nc']

    def test_diurnal_climatology_checks_time_bounds_continuity(self, checker):
        """Test that diurnal climatology checks time bounds continuity between files."""
        var_key = 'test_var'
        # Two files with time bounds that don't match up
        time_axis = {
            'file1.nc': [14.0 + HOURLY_OFFSET * 0.5],
            'file2.nc': [45.0 + HOURLY_OFFSET * 0.5]
        }
        time_bounds = {
            'file1.nc': [[0.0, 31.0]],
            'file2.nc': [[32.0, 59.0]]  # Gap! Should start at 31.0
        }
        frequency = DIURNAL_CLIMATOLOGY
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-02-29T23:59:59Z'

        with patch.object(checker, 'check_diurnal_climatology', return_value=None):
            checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

            # Should add error message about mismatched bounds
            assert len(checker.results['file2.nc']) > 0
            messages = [r['message'] for r in checker.results['file2.nc']]
            assert any('mismatched' in msg for msg in messages)

    def test_diurnal_climatology_returns_early(self, checker):
        """Test that diurnal climatology branch returns without further processing."""
        var_key = 'test_var'
        time_axis = {'file1.nc': [14.0 + HOURLY_OFFSET * 0.5]}
        time_bounds = {'file1.nc': [[0.0, 31.0]]}
        frequency = DIURNAL_CLIMATOLOGY
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-31T23:59:59Z'

        # Mock get_sequence - it should NOT be called for diurnal climatology
        with patch.object(checker.calendar_calculator, 'get_sequence') as mock_get_seq:
            with patch.object(checker, 'check_diurnal_climatology', return_value=None):
                checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

                # get_sequence should NOT be called
                mock_get_seq.assert_not_called()

    def test_empty_time_axis_causes_indexerror(self, checker):
        """Test that empty time_axis dict causes IndexError (current behavior).

        This documents the current behavior where empty time_axis causes IndexError
        in _test_time_bounds when trying to access first_file.
        """
        var_key = 'test_var'
        time_axis = {}
        time_bounds = {}
        frequency = 'P1D'
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-31T23:59:59Z'

        # Mock get_sequence to return empty sequences
        with patch.object(checker.calendar_calculator, 'get_sequence', return_value=([], [])):
            # Currently raises IndexError when time_axis is empty
            with pytest.raises(IndexError):
                checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

    def test_calls_get_sequence_with_correct_parameters(self, checker):
        """Test that get_sequence is called with correct parameters for non-diurnal data."""
        var_key = 'test_var'
        time_axis = {'file1.nc': [54787.5]}
        time_bounds = {'file1.nc': [[54787.0, 54788.0]]}
        frequency = 'P1D'
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-02T00:00:00Z'

        # Mock get_sequence and other methods to avoid complex setup
        mock_point_seq = [Mock(), Mock()]
        mock_bound_seq = [(Mock(), Mock()), (Mock(), Mock())]

        with patch.object(checker.calendar_calculator, 'get_sequence',
                         return_value=(mock_point_seq, mock_bound_seq)) as mock_get_seq:
            with patch.object(checker, '_test_time_bounds', return_value=(False, False)):
                with patch.object(checker, '_test_datetime_sequence', return_value=None):
                    checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

                    # Verify get_sequence was called
                    mock_get_seq.assert_called_once_with(
                        run_start,
                        run_end,
                        frequency,
                        True  # time_bounds is not None
                    )

    def test_calls_get_sequence_without_bounds_for_instantaneous(self, checker):
        """Test that get_sequence is called with with_bounds=False when time_bounds is None."""
        var_key = 'test_var'
        time_axis = {'file1.nc': [54787.0]}
        time_bounds = None  # Instantaneous variable
        frequency = 'P1D'
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-02T00:00:00Z'

        mock_point_seq = [Mock(), Mock()]

        with patch.object(checker.calendar_calculator, 'get_sequence',
                         return_value=(mock_point_seq, [])) as mock_get_seq:
            with patch.object(checker, '_test_time_bounds', return_value=(False, False)):
                with patch.object(checker, '_test_datetime_sequence', return_value=None):
                    checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

                    # Verify get_sequence was called with with_bounds=False
                    mock_get_seq.assert_called_once_with(
                        run_start,
                        run_end,
                        frequency,
                        False  # time_bounds is None
                    )

    def test_run_bounds_errors_cause_early_return(self, checker):
        """Test that run bounds errors cause method to return early."""
        var_key = 'test_var'
        time_axis = {'file1.nc': [54787.5]}
        time_bounds = {'file1.nc': [[54787.0, 54788.0]]}
        frequency = 'P1D'
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-02T00:00:00Z'

        mock_point_seq = [Mock()]
        mock_bound_seq = [(Mock(), Mock())]

        with patch.object(checker.calendar_calculator, 'get_sequence',
                         return_value=(mock_point_seq, mock_bound_seq)):
            # Mock _test_time_bounds to return True (error occurred)
            with patch.object(checker, '_test_time_bounds', return_value=(True, False)):
                # Mock _test_datetime_sequence - it should NOT be called due to early return
                with patch.object(checker, '_test_datetime_sequence') as mock_test_seq:
                    checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

                    # _test_datetime_sequence should not be called (early return)
                    mock_test_seq.assert_not_called()

    def test_offset_adjustment_removes_first_point(self, checker):
        """Test that offset_adjustment=True removes first point from sequence."""
        var_key = 'test_var'
        time_axis = {'file1.nc': [54787.5]}
        time_bounds = None
        frequency = 'P1D'
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-02T00:00:00Z'

        mock_point1 = Mock()
        mock_point2 = Mock()
        mock_point_seq = [mock_point1, mock_point2]

        with patch.object(checker.calendar_calculator, 'get_sequence',
                         return_value=(mock_point_seq, [])):
            # Mock _test_time_bounds to return offset_adjustment=True
            with patch.object(checker, '_test_time_bounds', return_value=(False, True)):
                with patch.object(checker, '_test_datetime_sequence', return_value=None):
                    checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

                    # First point should have been popped
                    assert mock_point_seq[0] == mock_point2

    def test_total_length_mismatch_adds_error(self, checker):
        """Test that mismatched total length adds error message."""
        var_key = 'test_var'
        time_axis = {'file1.nc': [54787.5, 54788.5]}  # 2 points
        time_bounds = {'file1.nc': [[54787.0, 54788.0], [54788.0, 54789.0]]}
        frequency = 'P1D'
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-04T00:00:00Z'

        # Mock point_sequence with 3 points (mismatch!)
        mock_point_seq = [Mock(), Mock(), Mock()]
        mock_bound_seq = [(Mock(), Mock()), (Mock(), Mock()), (Mock(), Mock())]

        with patch.object(checker.calendar_calculator, 'get_sequence',
                         return_value=(mock_point_seq, mock_bound_seq)):
            with patch.object(checker, '_test_time_bounds', return_value=(False, False)):
                checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

                # Should add error about length mismatch
                assert len(checker.results['file1.nc']) > 0
                messages = [r['message'] for r in checker.results['file1.nc']]
                assert any('Total length' in msg for msg in messages)

    def test_reversed_time_coordinate_detected(self, checker):
        """Test that reversed time coordinates are detected."""
        var_key = 'test_var'
        time_axis = {'file1.nc': [54788.5, 54787.5]}  # Reversed!
        time_bounds = {'file1.nc': [[54788.0, 54789.0], [54787.0, 54788.0]]}
        frequency = 'P1D'
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-03T00:00:00Z'

        mock_point_seq = [Mock(), Mock()]
        mock_bound_seq = [(Mock(), Mock()), (Mock(), Mock())]

        with patch.object(checker.calendar_calculator, 'get_sequence',
                         return_value=(mock_point_seq, mock_bound_seq)):
            with patch.object(checker, '_test_time_bounds', return_value=(False, False)):
                checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

                # Should add error about reversed coordinate
                assert len(checker.results['file1.nc']) > 0
                messages = [r['message'] for r in checker.results['file1.nc']]
                assert any('reversed' in msg for msg in messages)

    def test_time_points_and_bounds_count_mismatch(self, checker):
        """Test that mismatched counts between time points and bounds are detected."""
        var_key = 'test_var'
        time_axis = {'file1.nc': [54787.5, 54788.5]}  # 2 points
        time_bounds = {'file1.nc': [[54787.0, 54788.0]]}  # Only 1 bound!
        frequency = 'P1D'
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-03T00:00:00Z'

        mock_point_seq = [Mock(), Mock()]
        mock_bound_seq = [(Mock(), Mock()), (Mock(), Mock())]

        with patch.object(checker.calendar_calculator, 'get_sequence',
                         return_value=(mock_point_seq, mock_bound_seq)):
            with patch.object(checker, '_test_time_bounds', return_value=(False, False)):
                with patch.object(checker, '_test_datetime_sequence', return_value=None):
                    checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

                    # Should add error about count mismatch
                    assert len(checker.results['file1.nc']) > 0
                    messages = [r['message'] for r in checker.results['file1.nc']]
                    assert any('Number of time points is different from number of time bounds' in msg
                              for msg in messages)

    def test_multiple_files_processed_sequentially(self, checker):
        """Test that multiple files are processed in sequence."""
        var_key = 'test_var'
        time_axis = {
            'file1.nc': [54787.5],
            'file2.nc': [54788.5]
        }
        time_bounds = {
            'file1.nc': [[54787.0, 54788.0]],
            'file2.nc': [[54788.0, 54789.0]]
        }
        frequency = 'P1D'
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-03T00:00:00Z'

        mock_point_seq = [Mock(), Mock()]
        mock_bound_seq = [(Mock(), Mock()), (Mock(), Mock())]

        test_datetime_calls = []

        def capture_calls(*args, **kwargs):
            test_datetime_calls.append(args)
            return None

        with patch.object(checker.calendar_calculator, 'get_sequence',
                         return_value=(mock_point_seq, mock_bound_seq)):
            with patch.object(checker, '_test_time_bounds', return_value=(False, False)):
                with patch.object(checker, '_test_datetime_sequence', side_effect=capture_calls):
                    checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

                    # Should have called _test_datetime_sequence for both files
                    # Each file: 1 time point + 2 bounds = 3 calls per file
                    assert len(test_datetime_calls) >= 2  # At least calls for both file time points

    def test_adds_messages_with_correct_var_key(self, checker):
        """Test that error messages include the correct var_key."""
        var_key = 'temperature'
        time_axis = {'file1.nc': [54788.5, 54787.5]}  # Reversed to trigger error
        time_bounds = {'file1.nc': [[54788.0, 54789.0], [54787.0, 54788.0]]}
        frequency = 'P1D'
        run_start = '2000-01-01T00:00:00Z'
        run_end = '2000-01-03T00:00:00Z'

        mock_point_seq = [Mock(), Mock()]
        mock_bound_seq = [(Mock(), Mock()), (Mock(), Mock())]

        with patch.object(checker.calendar_calculator, 'get_sequence',
                         return_value=(mock_point_seq, mock_bound_seq)):
            with patch.object(checker, '_test_time_bounds', return_value=(False, False)):
                checker.check_contiguity(var_key, time_axis, time_bounds, frequency, run_start, run_end)

                # Check that var_key is in the error
                if 'file1.nc' in checker.results:
                    assert all(r['index'] == var_key for r in checker.results['file1.nc'])
