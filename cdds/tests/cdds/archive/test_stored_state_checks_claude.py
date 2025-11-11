# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.archive.stored_state_checks module.
"""
import pytest
from unittest.mock import Mock, patch
from metomi.isodatetime.data import Duration

from cdds.archive import stored_state_checks
from cdds.archive.constants import DATA_PUBLICATION_STATUS_DICT


class TestCheckStateAlreadyPublished:
    """Tests for check_state_already_published function."""

    def test_no_stored_data_available_key(self):
        """Test when stored_data has no AVAILABLE key."""
        var_dict = {
            'stored_data': {},
            'frequency': 'mon',
            'date_range': ('20200101', '20201231')
        }
        result = stored_state_checks.check_state_already_published(var_dict)
        assert result is None

    def test_stored_data_available_empty(self):
        """Test when AVAILABLE data exists but is empty."""
        var_dict = {
            'stored_data': {'AVAILABLE': {}},
            'frequency': 'mon',
            'date_range': ('20200101', '20201231')
        }
        result = stored_state_checks.check_state_already_published(var_dict)
        assert result is None

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_appending_data_to_published(self, mock_plugin_store):
        """Test valid append operation to published data."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = ('20200101', '20200630')
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
                }
            },
            'frequency': 'mon',
            'date_range': ('20200630', '20201231')
        }
        result = stored_state_checks.check_state_already_published(var_dict)
        assert result is None

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_prepending_data_to_published(self, mock_plugin_store):
        """Test valid prepend operation to published data."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = ('20200701', '20201231')
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20200701': ['/path/to/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': ('20200101', '20200701')
        }
        result = stored_state_checks.check_state_already_published(var_dict)
        assert result is None

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_already_published_exact_overlap(self, mock_plugin_store):
        """Test when trying to publish data that's already published."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = ('20200101', '20201231')
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
                }
            },
            'frequency': 'mon',
            'date_range': ('20200301', '20200630')
        }
        result = stored_state_checks.check_state_already_published(var_dict)
        assert result == 'ALREADY_PUBLISHED'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_already_published_invalid_date_range(self, mock_plugin_store):
        """Test when date range doesn't match append or prepend criteria."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = ('20200101', '20200630')
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': ('20200601', '20201231')
        }
        result = stored_state_checks.check_state_already_published(var_dict)
        assert result == 'ALREADY_PUBLISHED'


class TestCheckStateExtendingEmbargoed:
    """Tests for check_state_extending_embargoed function."""

    def test_no_embargoed_key(self):
        """Test when stored_data has no EMBARGOED key."""
        var_dict = {
            'stored_data': {},
            'frequency': 'mon',
            'date_range': ('20200101', '20201231')
        }
        result = stored_state_checks.check_state_extending_embargoed(var_dict)
        assert result is None

    def test_embargoed_data_empty(self):
        """Test when EMBARGOED data exists but is empty."""
        var_dict = {
            'stored_data': {'EMBARGOED': {}},
            'frequency': 'mon',
            'date_range': ('20200101', '20201231')
        }
        result = stored_state_checks.check_state_extending_embargoed(var_dict)
        assert result is None

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_appending_to_embargoed(self, mock_plugin_store):
        """Test appending data to embargoed data."""
        from metomi.isodatetime.data import TimePoint
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2020, month_of_year=6, day_of_month=30)
        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        new_start_date = TimePoint(year=2020, month_of_year=6, day_of_month=30)
        new_end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31)

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (new_start_date, new_end_date)
        }
        result = stored_state_checks.check_state_extending_embargoed(var_dict)
        assert result == 'APPENDING'


class TestCheckStateExtendingPublished:
    """Tests for check_state_extending_published function."""

    def test_no_available_key(self):
        """Test when stored_data has no AVAILABLE key."""
        var_dict = {
            'stored_data': {},
            'frequency': 'mon',
            'date_range': ('20200101', '20201231')
        }
        result = stored_state_checks.check_state_extending_published(var_dict)
        assert result is None

    def test_available_data_empty(self):
        """Test when AVAILABLE data exists but is empty."""
        var_dict = {
            'stored_data': {'AVAILABLE': {}},
            'frequency': 'mon',
            'date_range': ('20200101', '20201231')
        }
        result = stored_state_checks.check_state_extending_published(var_dict)
        assert result is None

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_appending_to_published(self, mock_plugin_store):
        """Test appending data to published data."""
        from metomi.isodatetime.data import TimePoint
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2020, month_of_year=6, day_of_month=30)
        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        new_start_date = TimePoint(year=2020, month_of_year=6, day_of_month=30)
        new_end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31)

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (new_start_date, new_end_date)
        }
        result = stored_state_checks.check_state_extending_published(var_dict)
        assert result == 'APPENDING'


class TestCalculateExtendingState:
    """Tests for _calculate_extending_state function."""

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_appending_regular_frequency(self, mock_plugin_store):
        """Test appending with a regular frequency (no gap allowed)."""
        from metomi.isodatetime.data import TimePoint
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2020, month_of_year=6, day_of_month=30)
        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        new_start_date = TimePoint(year=2020, month_of_year=6, day_of_month=30)
        new_end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31)

        var_dict = {
            'frequency': 'mon',
            'date_range': (new_start_date, new_end_date)
        }
        archived_data = {
            'v20200101': ['/path/to/file1.nc']
        }
        result = stored_state_checks._calculate_extending_state(var_dict, archived_data)
        assert result == 'APPENDING'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_prepending_regular_frequency(self, mock_plugin_store):
        """Test prepending with a regular frequency."""
        from metomi.isodatetime.data import TimePoint
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        start_date = TimePoint(year=2020, month_of_year=7, day_of_month=1)
        end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31)
        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        new_start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        new_end_date = TimePoint(year=2020, month_of_year=7, day_of_month=1)

        var_dict = {
            'frequency': 'mon',
            'date_range': (new_start_date, new_end_date)
        }
        archived_data = {
            'v20200701': ['/path/to/file1.nc']
        }
        result = stored_state_checks._calculate_extending_state(var_dict, archived_data)
        assert result == 'PREPENDING'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_appending_with_6hr_point_gap_allowed(self, mock_plugin_store):
        """Test appending with 6hrPt frequency allowing a 6-hour gap."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        # Simulate dates where there's a 6-hour gap
        from metomi.isodatetime.data import TimePoint
        start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=0)
        end_date = TimePoint(year=2020, month_of_year=6, day_of_month=30, hour_of_day=18)
        new_start_date = TimePoint(year=2020, month_of_year=7, day_of_month=1, hour_of_day=0)
        new_end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31, hour_of_day=18)

        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'frequency': '6hrPt',
            'date_range': (new_start_date, new_end_date)
        }
        archived_data = {
            'v20200101': ['/path/to/file1.nc']
        }
        result = stored_state_checks._calculate_extending_state(var_dict, archived_data)
        assert result == 'APPENDING'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_appending_with_3hr_point_gap_allowed(self, mock_plugin_store):
        """Test appending with 3hrPt frequency allowing a 3-hour gap."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        from metomi.isodatetime.data import TimePoint
        start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=0)
        end_date = TimePoint(year=2020, month_of_year=6, day_of_month=30, hour_of_day=21)
        new_start_date = TimePoint(year=2020, month_of_year=7, day_of_month=1, hour_of_day=0)
        new_end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31, hour_of_day=21)

        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'frequency': '3hrPt',
            'date_range': (new_start_date, new_end_date)
        }
        archived_data = {
            'v20200101': ['/path/to/file1.nc']
        }
        result = stored_state_checks._calculate_extending_state(var_dict, archived_data)
        assert result == 'APPENDING'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_appending_with_1hr_point_gap_allowed(self, mock_plugin_store):
        """Test appending with 1hrPt frequency allowing a 1-hour gap."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        from metomi.isodatetime.data import TimePoint
        start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=0)
        end_date = TimePoint(year=2020, month_of_year=6, day_of_month=30, hour_of_day=23)
        new_start_date = TimePoint(year=2020, month_of_year=7, day_of_month=1, hour_of_day=0)
        new_end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31, hour_of_day=23)

        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'frequency': '1hrPt',
            'date_range': (new_start_date, new_end_date)
        }
        archived_data = {
            'v20200101': ['/path/to/file1.nc']
        }
        result = stored_state_checks._calculate_extending_state(var_dict, archived_data)
        assert result == 'APPENDING'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_no_match_invalid_date_range(self, mock_plugin_store):
        """Test when date range doesn't match append or prepend criteria."""
        from metomi.isodatetime.data import TimePoint
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2020, month_of_year=6, day_of_month=30)
        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        new_start_date = TimePoint(year=2020, month_of_year=3, day_of_month=1)
        new_end_date = TimePoint(year=2020, month_of_year=9, day_of_month=30)

        var_dict = {
            'frequency': 'mon',
            'date_range': (new_start_date, new_end_date)
        }
        archived_data = {
            'v20200101': ['/path/to/file1.nc']
        }
        result = stored_state_checks._calculate_extending_state(var_dict, archived_data)
        assert result is None


class TestCheckStateRecoveryContinuation:
    """Tests for check_state_recovery_continuation function."""

    def test_no_embargoed_key(self):
        """Test when stored_data has no EMBARGOED key."""
        var_dict = {
            'stored_data': {},
            'frequency': 'mon',
            'date_range': ('20200101', '20201231')
        }
        result = stored_state_checks.check_state_recovery_continuation(var_dict)
        assert result is None

    def test_embargoed_data_empty(self):
        """Test when EMBARGOED data exists but is empty."""
        var_dict = {
            'stored_data': {'EMBARGOED': {}},
            'frequency': 'mon',
            'date_range': ('20200101', '20201231')
        }
        result = stored_state_checks.check_state_recovery_continuation(var_dict)
        assert result is None

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_embargoed_data_with_empty_file_list(self, mock_plugin_store):
        """Test when EMBARGOED data has datestamp but no files."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': []
                }
            },
            'frequency': 'mon',
            'date_range': ('20200101', '20201231')
        }
        result = stored_state_checks.check_state_recovery_continuation(var_dict)
        assert result is None

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_processing_continuation_exact_match(self, mock_plugin_store):
        """Test recovery continuation when new data exactly matches embargoed data."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = ('20200101', '20201231')
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
                }
            },
            'frequency': 'mon',
            'date_range': ('20200101', '20201231')
        }
        result = stored_state_checks.check_state_recovery_continuation(var_dict)
        assert result == 'PROCESSING_CONTINUATION'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_processing_continuation_embargoed_is_subset(self, mock_plugin_store):
        """Test recovery continuation when embargoed data is subset of new data."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = ('20200301', '20200930')
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': ('20200101', '20201231')
        }
        result = stored_state_checks.check_state_recovery_continuation(var_dict)
        assert result == 'PROCESSING_CONTINUATION'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_not_processing_continuation_embargoed_exceeds_new_data(self, mock_plugin_store):
        """Test when embargoed data exceeds new data range."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = ('20200101', '20201231')
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': ('20200301', '20200930')
        }
        result = stored_state_checks.check_state_recovery_continuation(var_dict)
        assert result is None


class TestCheckStateWithdrawn:
    """Tests for check_state_withdrawn function."""

    def test_no_withdrawn_key(self):
        """Test when stored_data has no WITHDRAWN key."""
        var_dict = {
            'stored_data': {}
        }
        result = stored_state_checks.check_state_withdrawn(var_dict)
        assert result is None

    def test_withdrawn_data_empty(self):
        """Test when WITHDRAWN data exists but is empty."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {}
            }
        }
        result = stored_state_checks.check_state_withdrawn(var_dict)
        assert result is None

    def test_withdrawn_data_with_empty_file_list(self):
        """Test when WITHDRAWN data has datestamp but no files."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    'v20200101': []
                }
            }
        }
        result = stored_state_checks.check_state_withdrawn(var_dict)
        assert result is None

    def test_withdrawn_data_exists(self):
        """Test when there is withdrawn data with files."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    'v20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
                }
            }
        }
        result = stored_state_checks.check_state_withdrawn(var_dict)
        assert result == 'PREVIOUSLY_WITHDRAWN'

    def test_withdrawn_data_multiple_datestamps(self):
        """Test when there are multiple withdrawn datestamps."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    'v20200101': ['/path/to/file1.nc'],
                    'v20200201': ['/path/to/file2.nc']
                }
            }
        }
        result = stored_state_checks.check_state_withdrawn(var_dict)
        assert result == 'PREVIOUSLY_WITHDRAWN'


class TestCheckStatePreviouslyPublishedDatestamp:
    """Tests for check_state_previously_published_datestamp function."""

    def test_no_published_states(self):
        """Test when there are no published states."""
        var_dict = {
            'new_datestamp': 'v20200101',
            'stored_data': {}
        }
        result = stored_state_checks.check_state_previously_published_datestamp(var_dict)
        assert result is None

    def test_datestamp_not_reused(self):
        """Test when datestamp is not in any published state."""
        var_dict = {
            'new_datestamp': 'v20200201',
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc']
                }
            }
        }
        result = stored_state_checks.check_state_previously_published_datestamp(var_dict)
        assert result is None

    def test_datestamp_reused_in_available(self):
        """Test when datestamp is reused from AVAILABLE state."""
        var_dict = {
            'new_datestamp': 'v20200101',
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc']
                }
            }
        }
        result = stored_state_checks.check_state_previously_published_datestamp(var_dict)
        assert result == 'DATESTAMP_REUSE'

    def test_datestamp_reused_in_superseded(self):
        """Test when datestamp is reused from SUPERSEDED state."""
        var_dict = {
            'new_datestamp': 'v20200101',
            'stored_data': {
                'SUPERSEDED': {
                    'v20200101': ['/path/to/file1.nc']
                }
            }
        }
        result = stored_state_checks.check_state_previously_published_datestamp(var_dict)
        assert result == 'DATESTAMP_REUSE'

    def test_datestamp_reused_in_withdrawn(self):
        """Test when datestamp is reused from WITHDRAWN state."""
        var_dict = {
            'new_datestamp': 'v20200101',
            'stored_data': {
                'WITHDRAWN': {
                    'v20200101': ['/path/to/file1.nc']
                }
            }
        }
        result = stored_state_checks.check_state_previously_published_datestamp(var_dict)
        assert result == 'DATESTAMP_REUSE'

    def test_datestamp_in_embargoed_not_reuse(self):
        """Test that datestamp in EMBARGOED state is not considered reuse."""
        var_dict = {
            'new_datestamp': 'v20200101',
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc']
                }
            }
        }
        result = stored_state_checks.check_state_previously_published_datestamp(var_dict)
        assert result is None

    def test_datestamp_reused_multiple_states(self):
        """Test when datestamp appears in multiple published states."""
        var_dict = {
            'new_datestamp': 'v20200101',
            'stored_data': {
                'AVAILABLE': {
                    'v20200201': ['/path/to/file1.nc']
                },
                'SUPERSEDED': {
                    'v20200101': ['/path/to/file2.nc']
                }
            }
        }
        result = stored_state_checks.check_state_previously_published_datestamp(var_dict)
        assert result == 'DATESTAMP_REUSE'


class TestCheckStateFirstPublication:
    """Tests for check_state_first_publication function."""

    def test_empty_stored_data(self):
        """Test when stored_data dictionary is empty."""
        var_dict = {
            'stored_data': {}
        }
        result = stored_state_checks.check_state_first_publication(var_dict)
        assert result == 'FIRST_PUBLICATION'

    def test_stored_data_with_empty_states(self):
        """Test when stored_data has states but no files."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {},
                'EMBARGOED': {}
            }
        }
        result = stored_state_checks.check_state_first_publication(var_dict)
        assert result == 'FIRST_PUBLICATION'

    def test_stored_data_with_empty_file_lists(self):
        """Test when stored_data has datestamps but no files."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': []
                }
            }
        }
        result = stored_state_checks.check_state_first_publication(var_dict)
        assert result == 'FIRST_PUBLICATION'

    def test_stored_data_with_files(self):
        """Test when stored_data has files."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc']
                }
            }
        }
        result = stored_state_checks.check_state_first_publication(var_dict)
        assert result is None

    def test_stored_data_with_multiple_states_and_files(self):
        """Test when stored_data has multiple states with files."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc']
                },
                'WITHDRAWN': {
                    'v20190101': ['/path/to/old_file.nc']
                }
            }
        }
        result = stored_state_checks.check_state_first_publication(var_dict)
        assert result is None


class TestCheckStateMultipleEmbargoed:
    """Tests for check_state_multiple_embargoed function."""

    def test_no_embargoed_key(self):
        """Test when stored_data has no EMBARGOED key."""
        var_dict = {
            'new_datestamp': 'v20200101',
            'stored_data': {}
        }
        result = stored_state_checks.check_state_multiple_embargoed(var_dict)
        assert result is None

    def test_embargoed_empty(self):
        """Test when EMBARGOED exists but is empty."""
        var_dict = {
            'new_datestamp': 'v20200101',
            'stored_data': {
                'EMBARGOED': {}
            }
        }
        result = stored_state_checks.check_state_multiple_embargoed(var_dict)
        assert result is None

    def test_embargoed_single_matching_datestamp(self):
        """Test when EMBARGOED has single datestamp matching new datestamp."""
        var_dict = {
            'new_datestamp': 'v20200101',
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc']
                }
            }
        }
        result = stored_state_checks.check_state_multiple_embargoed(var_dict)
        assert result is None

    def test_embargoed_single_different_datestamp(self):
        """Test when EMBARGOED has single datestamp different from new datestamp."""
        var_dict = {
            'new_datestamp': 'v20200201',
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc']
                }
            }
        }
        result = stored_state_checks.check_state_multiple_embargoed(var_dict)
        assert result == 'MULTIPLE_EMBARGOED'

    def test_embargoed_multiple_datestamps(self):
        """Test when EMBARGOED has multiple datestamps."""
        var_dict = {
            'new_datestamp': 'v20200301',
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc'],
                    'v20200201': ['/path/to/file2.nc']
                }
            }
        }
        result = stored_state_checks.check_state_multiple_embargoed(var_dict)
        assert result == 'MULTIPLE_EMBARGOED'

    def test_embargoed_multiple_datestamps_one_matching(self):
        """Test when EMBARGOED has multiple datestamps, one matching new datestamp."""
        var_dict = {
            'new_datestamp': 'v20200201',
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc'],
                    'v20200201': ['/path/to/file2.nc']
                }
            }
        }
        result = stored_state_checks.check_state_multiple_embargoed(var_dict)
        assert result == 'MULTIPLE_EMBARGOED'


class TestGetStoredStateCheckers:
    """Tests for get_stored_state_checkers function."""

    def test_returns_list_of_functions(self):
        """Test that function returns a list of checker functions."""
        result = stored_state_checks.get_stored_state_checkers()
        assert isinstance(result, list)
        assert len(result) == 8

    def test_correct_order_of_checkers(self):
        """Test that checkers are in the correct order."""
        result = stored_state_checks.get_stored_state_checkers()
        # Error state checks should come first
        assert result[0] == stored_state_checks.check_state_previously_published_datestamp
        assert result[1] == stored_state_checks.check_state_already_published
        assert result[2] == stored_state_checks.check_state_multiple_embargoed
        # Valid state checks should follow
        assert result[3] == stored_state_checks.check_state_extending_published
        assert result[4] == stored_state_checks.check_state_extending_embargoed
        assert result[5] == stored_state_checks.check_state_recovery_continuation
        assert result[6] == stored_state_checks.check_state_withdrawn
        assert result[7] == stored_state_checks.check_state_first_publication

    def test_all_checkers_are_callable(self):
        """Test that all checkers in the list are callable."""
        result = stored_state_checks.get_stored_state_checkers()
        for checker in result:
            assert callable(checker)


class TestGetStoredState:
    """Tests for get_stored_state function."""

    def test_first_publication_state(self):
        """Test get_stored_state returns FIRST_PUBLICATION for empty stored_data."""
        var_dict = {
            'stored_data': {},
            'new_datestamp': 'v20200101'
        }
        result = stored_state_checks.get_stored_state(var_dict)
        assert result == 'FIRST_PUBLICATION'

    def test_previously_withdrawn_state(self):
        """Test get_stored_state returns PREVIOUSLY_WITHDRAWN when withdrawn data exists."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    'v20200101': ['/path/to/file1.nc']
                }
            },
            'new_datestamp': 'v20200201'
        }
        result = stored_state_checks.get_stored_state(var_dict)
        assert result == 'PREVIOUSLY_WITHDRAWN'

    def test_datestamp_reuse_state(self):
        """Test get_stored_state returns DATESTAMP_REUSE for reused datestamp."""
        var_dict = {
            'new_datestamp': 'v20200101',
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc']
                }
            }
        }
        result = stored_state_checks.get_stored_state(var_dict)
        assert result == 'DATESTAMP_REUSE'

    def test_multiple_embargoed_state(self):
        """Test get_stored_state returns MULTIPLE_EMBARGOED for multiple embargoed datestamps."""
        var_dict = {
            'new_datestamp': 'v20200301',
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc'],
                    'v20200201': ['/path/to/file2.nc']
                }
            }
        }
        result = stored_state_checks.get_stored_state(var_dict)
        assert result == 'MULTIPLE_EMBARGOED'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_already_published_state(self, mock_plugin_store):
        """Test get_stored_state returns ALREADY_PUBLISHED for overlapping data."""
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = ('20200101', '20201231')
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': ('20200301', '20200630'),
            'new_datestamp': 'v20200201'
        }
        result = stored_state_checks.get_stored_state(var_dict)
        assert result == 'ALREADY_PUBLISHED'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_appending_state(self, mock_plugin_store):
        """Test get_stored_state returns APPENDING for appending operation."""
        from metomi.isodatetime.data import TimePoint
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2020, month_of_year=6, day_of_month=30)
        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        new_start_date = TimePoint(year=2020, month_of_year=6, day_of_month=30)
        new_end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31)

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (new_start_date, new_end_date),
            'new_datestamp': 'v20200201'
        }
        result = stored_state_checks.get_stored_state(var_dict)
        assert result == 'APPENDING'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_prepending_state(self, mock_plugin_store):
        """Test get_stored_state returns PREPENDING for prepending operation."""
        from metomi.isodatetime.data import TimePoint
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        start_date = TimePoint(year=2020, month_of_year=7, day_of_month=1)
        end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31)
        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        new_start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        new_end_date = TimePoint(year=2020, month_of_year=7, day_of_month=1)

        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20200701': ['/path/to/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (new_start_date, new_end_date),
            'new_datestamp': 'v20200201'
        }
        result = stored_state_checks.get_stored_state(var_dict)
        assert result == 'PREPENDING'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_processing_continuation_state(self, mock_plugin_store):
        """Test get_stored_state returns PROCESSING_CONTINUATION for recovery."""
        from metomi.isodatetime.data import TimePoint
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        start_date = TimePoint(year=2020, month_of_year=3, day_of_month=1)
        end_date = TimePoint(year=2020, month_of_year=9, day_of_month=30)
        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        new_start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        new_end_date = TimePoint(year=2020, month_of_year=12, day_of_month=31)

        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (new_start_date, new_end_date),
            'new_datestamp': 'v20200101'
        }
        result = stored_state_checks.get_stored_state(var_dict)
        assert result == 'PROCESSING_CONTINUATION'

    @patch('cdds.archive.stored_state_checks.PluginStore')
    def test_unknown_state(self, mock_plugin_store):
        """Test get_stored_state returns UNKNOWN when no checker matches."""
        from metomi.isodatetime.data import TimePoint
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        start_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        end_date = TimePoint(year=2020, month_of_year=6, day_of_month=30)
        mock_model_file_info.get_date_range.return_value = (start_date, end_date)
        mock_plugin.model_file_info.return_value = mock_model_file_info
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        new_start_date = TimePoint(year=2020, month_of_year=2, day_of_month=1)
        new_end_date = TimePoint(year=2020, month_of_year=5, day_of_month=1)

        # Use same datestamp to avoid MULTIPLE_EMBARGOED check
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20200101': ['/path/to/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (new_start_date, new_end_date),
            'new_datestamp': 'v20200101'
        }
        result = stored_state_checks.get_stored_state(var_dict)
        assert result == 'UNKNOWN'

    def test_checker_execution_order(self):
        """Test that checkers are executed in the correct order and stop at first match."""
        # Create a var_dict that would match multiple checkers
        # but should return the first matching one (datestamp reuse is checked first)
        var_dict = {
            'new_datestamp': 'v20200101',
            'stored_data': {
                'AVAILABLE': {
                    'v20200101': ['/path/to/file1.nc']
                },
                'WITHDRAWN': {
                    'v20190101': ['/path/to/old_file.nc']
                }
            }
        }
        result = stored_state_checks.get_stored_state(var_dict)
        # Should return DATESTAMP_REUSE (error check) rather than PREVIOUSLY_WITHDRAWN (valid check)
        # because error checks come first in the checker list
        assert result == 'DATESTAMP_REUSE'
