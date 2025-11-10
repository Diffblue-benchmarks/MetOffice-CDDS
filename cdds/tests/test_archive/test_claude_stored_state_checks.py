# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.archive.stored_state_checks module.
"""
import pytest
from unittest.mock import Mock, patch
from metomi.isodatetime.data import Duration, TimePoint

from cdds.archive.stored_state_checks import (
    check_state_already_published,
    check_state_extending_embargoed,
    check_state_extending_published,
    _calculate_extending_state,
    check_state_recovery_continuation,
    check_state_withdrawn,
    check_state_previously_published_datestamp,
    check_state_first_publication,
    check_state_multiple_embargoed,
    get_stored_state_checkers,
    get_stored_state,
)


class TestCheckStateAlreadyPublished:
    """Tests for check_state_already_published function."""

    def test_check_state_already_published_no_available_key(self):
        """Test returns None when no AVAILABLE key in stored_data."""
        var_dict = {
            'stored_data': {},
            'frequency': 'mon',
            'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=12)]
        }
        result = check_state_already_published(var_dict)
        assert result is None

    def test_check_state_already_published_available_empty(self):
        """Test returns None when AVAILABLE exists but is empty."""
        var_dict = {
            'stored_data': {'AVAILABLE': {}},
            'frequency': 'mon',
            'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=12)]
        }
        result = check_state_already_published(var_dict)
        assert result is None

    def test_check_state_already_published_valid_append(self):
        """Test returns None when appending to published data (valid operation)."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1),
            TimePoint(year=2020, month_of_year=6)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'AVAILABLE': {
                        '20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=6), TimePoint(year=2020, month_of_year=12)]
            }
            result = check_state_already_published(var_dict)
            assert result is None

    def test_check_state_already_published_valid_prepend(self):
        """Test returns None when prepending to published data (valid operation)."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=6),
            TimePoint(year=2020, month_of_year=12)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'AVAILABLE': {
                        '20200601': ['/path/to/file1.nc', '/path/to/file2.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=6)]
            }
            result = check_state_already_published(var_dict)
            assert result is None

    def test_check_state_already_published_invalid_overlap(self):
        """Test returns ALREADY_PUBLISHED when there's invalid overlap."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1),
            TimePoint(year=2020, month_of_year=12)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'AVAILABLE': {
                        '20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=6), TimePoint(year=2020, month_of_year=9)]
            }
            result = check_state_already_published(var_dict)
            assert result == 'ALREADY_PUBLISHED'


class TestCheckStateExtendingEmbargoed:
    """Tests for check_state_extending_embargoed function."""

    def test_check_state_extending_embargoed_no_embargoed_key(self):
        """Test returns None when no EMBARGOED key in stored_data."""
        var_dict = {
            'stored_data': {},
            'frequency': 'mon',
            'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=12)]
        }
        result = check_state_extending_embargoed(var_dict)
        assert result is None

    def test_check_state_extending_embargoed_embargoed_empty(self):
        """Test returns None when EMBARGOED exists but is empty."""
        var_dict = {
            'stored_data': {'EMBARGOED': {}},
            'frequency': 'mon',
            'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=12)]
        }
        result = check_state_extending_embargoed(var_dict)
        assert result is None

    def test_check_state_extending_embargoed_valid_append(self):
        """Test returns APPENDING when appending to embargoed data."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1),
            TimePoint(year=2020, month_of_year=6)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'EMBARGOED': {
                        '20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=6), TimePoint(year=2020, month_of_year=12)]
            }
            result = check_state_extending_embargoed(var_dict)
            assert result == 'APPENDING'


class TestCheckStateExtendingPublished:
    """Tests for check_state_extending_published function."""

    def test_check_state_extending_published_no_available_key(self):
        """Test returns None when no AVAILABLE key in stored_data."""
        var_dict = {
            'stored_data': {},
            'frequency': 'mon',
            'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=12)]
        }
        result = check_state_extending_published(var_dict)
        assert result is None

    def test_check_state_extending_published_available_empty(self):
        """Test returns None when AVAILABLE exists but is empty."""
        var_dict = {
            'stored_data': {'AVAILABLE': {}},
            'frequency': 'mon',
            'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=12)]
        }
        result = check_state_extending_published(var_dict)
        assert result is None

    def test_check_state_extending_published_valid_append(self):
        """Test returns APPENDING when appending to published data."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1),
            TimePoint(year=2020, month_of_year=6)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'AVAILABLE': {
                        '20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=6), TimePoint(year=2020, month_of_year=12)]
            }
            result = check_state_extending_published(var_dict)
            assert result == 'APPENDING'

    def test_check_state_extending_published_valid_prepend(self):
        """Test returns PREPENDING when prepending to published data."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=6),
            TimePoint(year=2020, month_of_year=12)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'AVAILABLE': {
                        '20200601': ['/path/to/file1.nc', '/path/to/file2.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=6)]
            }
            result = check_state_extending_published(var_dict)
            assert result == 'PREPENDING'


class TestCalculateExtendingState:
    """Tests for _calculate_extending_state private function."""

    def test_calculate_extending_state_append(self):
        """Test returns APPENDING when new data appends to existing data."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1),
            TimePoint(year=2020, month_of_year=6)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=6), TimePoint(year=2020, month_of_year=12)]
            }
            archived_data = {
                '20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
            }
            result = _calculate_extending_state(var_dict, archived_data)
            assert result == 'APPENDING'

    def test_calculate_extending_state_prepend(self):
        """Test returns PREPENDING when new data prepends to existing data."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=6),
            TimePoint(year=2020, month_of_year=12)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=6)]
            }
            archived_data = {
                '20200601': ['/path/to/file1.nc', '/path/to/file2.nc']
            }
            result = _calculate_extending_state(var_dict, archived_data)
            assert result == 'PREPENDING'

    def test_calculate_extending_state_6hrpt_with_gap(self):
        """Test returns APPENDING for 6hrPt frequency with allowed gap."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        # End date of existing data
        existing_end = TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=6)
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=0),
            existing_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            # New data starts exactly 6 hours after existing data ends
            new_start = TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=12)
            var_dict = {
                'frequency': '6hrPt',
                'date_range': [new_start, TimePoint(year=2020, month_of_year=1, day_of_month=2)]
            }
            archived_data = {
                '202001010000': ['/path/to/file1.nc']
            }
            result = _calculate_extending_state(var_dict, archived_data)
            assert result == 'APPENDING'

    def test_calculate_extending_state_3hrpt_with_gap(self):
        """Test returns APPENDING for 3hrPt frequency with allowed gap."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        existing_end = TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=3)
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=0),
            existing_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            new_start = TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=6)
            var_dict = {
                'frequency': '3hrPt',
                'date_range': [new_start, TimePoint(year=2020, month_of_year=1, day_of_month=2)]
            }
            archived_data = {
                '202001010000': ['/path/to/file1.nc']
            }
            result = _calculate_extending_state(var_dict, archived_data)
            assert result == 'APPENDING'

    def test_calculate_extending_state_1hrpt_with_gap(self):
        """Test returns APPENDING for 1hrPt frequency with allowed gap."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        existing_end = TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=1)
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=0),
            existing_end
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            new_start = TimePoint(year=2020, month_of_year=1, day_of_month=1, hour_of_day=2)
            var_dict = {
                'frequency': '1hrPt',
                'date_range': [new_start, TimePoint(year=2020, month_of_year=1, day_of_month=2)]
            }
            archived_data = {
                '202001010000': ['/path/to/file1.nc']
            }
            result = _calculate_extending_state(var_dict, archived_data)
            assert result == 'APPENDING'

    def test_calculate_extending_state_invalid_overlap(self):
        """Test returns None when dates don't form valid append/prepend."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1),
            TimePoint(year=2020, month_of_year=12)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=6), TimePoint(year=2020, month_of_year=9)]
            }
            archived_data = {
                '20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
            }
            result = _calculate_extending_state(var_dict, archived_data)
            assert result is None


class TestCheckStateRecoveryContinuation:
    """Tests for check_state_recovery_continuation function."""

    def test_check_state_recovery_continuation_no_embargoed_key(self):
        """Test returns None when no EMBARGOED key in stored_data."""
        var_dict = {
            'stored_data': {},
            'frequency': 'mon',
            'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=12)]
        }
        result = check_state_recovery_continuation(var_dict)
        assert result is None

    def test_check_state_recovery_continuation_embargoed_empty(self):
        """Test returns None when EMBARGOED exists but is empty."""
        var_dict = {
            'stored_data': {'EMBARGOED': {}},
            'frequency': 'mon',
            'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=12)]
        }
        result = check_state_recovery_continuation(var_dict)
        assert result is None

    def test_check_state_recovery_continuation_empty_file_list(self):
        """Test returns None when EMBARGOED has dates but no files."""
        # Setup mock plugin (will be called but file_list will be empty)
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {'EMBARGOED': {'20200101': []}},
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=12)]
            }
            result = check_state_recovery_continuation(var_dict)
            assert result is None

    def test_check_state_recovery_continuation_valid(self):
        """Test returns PROCESSING_CONTINUATION when new data encompasses existing data."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=3),
            TimePoint(year=2020, month_of_year=6)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'EMBARGOED': {
                        '20200301': ['/path/to/file1.nc', '/path/to/file2.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=12)]
            }
            result = check_state_recovery_continuation(var_dict)
            assert result == 'PROCESSING_CONTINUATION'

    def test_check_state_recovery_continuation_invalid_partial_overlap(self):
        """Test returns None when new data doesn't fully encompass existing data."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1),
            TimePoint(year=2020, month_of_year=12)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'EMBARGOED': {
                        '20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=6), TimePoint(year=2020, month_of_year=9)]
            }
            result = check_state_recovery_continuation(var_dict)
            assert result is None


class TestCheckStateWithdrawn:
    """Tests for check_state_withdrawn function."""

    def test_check_state_withdrawn_no_withdrawn_key(self):
        """Test returns None when no WITHDRAWN key in stored_data."""
        var_dict = {
            'stored_data': {},
        }
        result = check_state_withdrawn(var_dict)
        assert result is None

    def test_check_state_withdrawn_withdrawn_empty(self):
        """Test returns None when WITHDRAWN exists but is empty."""
        var_dict = {
            'stored_data': {'WITHDRAWN': {}},
        }
        result = check_state_withdrawn(var_dict)
        assert result is None

    def test_check_state_withdrawn_empty_file_list(self):
        """Test returns None when WITHDRAWN has dates but no files."""
        var_dict = {
            'stored_data': {'WITHDRAWN': {'20200101': []}},
        }
        result = check_state_withdrawn(var_dict)
        assert result is None

    def test_check_state_withdrawn_valid(self):
        """Test returns PREVIOUSLY_WITHDRAWN when withdrawn data exists."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['/path/to/file1.nc', '/path/to/file2.nc']
                }
            },
        }
        result = check_state_withdrawn(var_dict)
        assert result == 'PREVIOUSLY_WITHDRAWN'

    def test_check_state_withdrawn_multiple_datestamps(self):
        """Test returns PREVIOUSLY_WITHDRAWN when multiple withdrawn datestamps exist."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['/path/to/file1.nc'],
                    '20200201': ['/path/to/file2.nc']
                }
            },
        }
        result = check_state_withdrawn(var_dict)
        assert result == 'PREVIOUSLY_WITHDRAWN'


class TestCheckStatePreviouslyPublishedDatestamp:
    """Tests for check_state_previously_published_datestamp function."""

    def test_check_state_previously_published_datestamp_no_matches(self):
        """Test returns None when datestamp not found in any state."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {},
        }
        result = check_state_previously_published_datestamp(var_dict)
        assert result is None

    def test_check_state_previously_published_datestamp_in_available(self):
        """Test returns DATESTAMP_REUSE when datestamp found in AVAILABLE."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['/path/to/file1.nc']
                }
            },
        }
        result = check_state_previously_published_datestamp(var_dict)
        assert result == 'DATESTAMP_REUSE'

    def test_check_state_previously_published_datestamp_in_superseded(self):
        """Test returns DATESTAMP_REUSE when datestamp found in SUPERSEDED."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'SUPERSEDED': {
                    '20200101': ['/path/to/file1.nc']
                }
            },
        }
        result = check_state_previously_published_datestamp(var_dict)
        assert result == 'DATESTAMP_REUSE'

    def test_check_state_previously_published_datestamp_in_withdrawn(self):
        """Test returns DATESTAMP_REUSE when datestamp found in WITHDRAWN."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['/path/to/file1.nc']
                }
            },
        }
        result = check_state_previously_published_datestamp(var_dict)
        assert result == 'DATESTAMP_REUSE'

    def test_check_state_previously_published_datestamp_not_in_embargoed(self):
        """Test returns None when datestamp only in EMBARGOED (allowed)."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['/path/to/file1.nc']
                }
            },
        }
        result = check_state_previously_published_datestamp(var_dict)
        assert result is None

    def test_check_state_previously_published_datestamp_different_datestamp(self):
        """Test returns None when different datestamp exists."""
        var_dict = {
            'new_datestamp': '20200101',
            'stored_data': {
                'AVAILABLE': {
                    '20200201': ['/path/to/file1.nc']
                }
            },
        }
        result = check_state_previously_published_datestamp(var_dict)
        assert result is None


class TestCheckStateFirstPublication:
    """Tests for check_state_first_publication function."""

    def test_check_state_first_publication_empty_stored_data(self):
        """Test returns FIRST_PUBLICATION when stored_data is empty."""
        var_dict = {
            'stored_data': {},
        }
        result = check_state_first_publication(var_dict)
        assert result == 'FIRST_PUBLICATION'

    def test_check_state_first_publication_no_files(self):
        """Test returns FIRST_PUBLICATION when stored_data has no files."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {},
                'EMBARGOED': {}
            },
        }
        result = check_state_first_publication(var_dict)
        assert result == 'FIRST_PUBLICATION'

    def test_check_state_first_publication_empty_file_lists(self):
        """Test returns FIRST_PUBLICATION when all file lists are empty."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {'20200101': []},
                'EMBARGOED': {'20200201': []}
            },
        }
        result = check_state_first_publication(var_dict)
        assert result == 'FIRST_PUBLICATION'

    def test_check_state_first_publication_has_files(self):
        """Test returns None when stored_data has files."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['/path/to/file1.nc']
                }
            },
        }
        result = check_state_first_publication(var_dict)
        assert result is None


class TestCheckStateMultipleEmbargoed:
    """Tests for check_state_multiple_embargoed function."""

    def test_check_state_multiple_embargoed_no_embargoed_key(self):
        """Test returns None when no EMBARGOED key in stored_data."""
        var_dict = {
            'stored_data': {},
            'new_datestamp': '20200101'
        }
        result = check_state_multiple_embargoed(var_dict)
        assert result is None

    def test_check_state_multiple_embargoed_empty(self):
        """Test returns None when EMBARGOED is empty."""
        var_dict = {
            'stored_data': {'EMBARGOED': {}},
            'new_datestamp': '20200101'
        }
        result = check_state_multiple_embargoed(var_dict)
        assert result is None

    def test_check_state_multiple_embargoed_same_datestamp(self):
        """Test returns None when single embargoed datestamp matches new_datestamp."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['/path/to/file1.nc']
                }
            },
            'new_datestamp': '20200101'
        }
        result = check_state_multiple_embargoed(var_dict)
        assert result is None

    def test_check_state_multiple_embargoed_different_datestamp(self):
        """Test returns MULTIPLE_EMBARGOED when single embargoed datestamp differs."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['/path/to/file1.nc']
                }
            },
            'new_datestamp': '20200201'
        }
        result = check_state_multiple_embargoed(var_dict)
        assert result == 'MULTIPLE_EMBARGOED'

    def test_check_state_multiple_embargoed_multiple_datestamps(self):
        """Test returns MULTIPLE_EMBARGOED when multiple embargoed datestamps exist."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['/path/to/file1.nc'],
                    '20200201': ['/path/to/file2.nc']
                }
            },
            'new_datestamp': '20200101'
        }
        result = check_state_multiple_embargoed(var_dict)
        assert result == 'MULTIPLE_EMBARGOED'


class TestGetStoredStateCheckers:
    """Tests for get_stored_state_checkers function."""

    def test_get_stored_state_checkers_returns_list(self):
        """Test that get_stored_state_checkers returns a list."""
        result = get_stored_state_checkers()
        assert isinstance(result, list)

    def test_get_stored_state_checkers_has_correct_functions(self):
        """Test that get_stored_state_checkers returns correct functions."""
        result = get_stored_state_checkers()
        expected_functions = [
            check_state_previously_published_datestamp,
            check_state_already_published,
            check_state_multiple_embargoed,
            check_state_extending_published,
            check_state_extending_embargoed,
            check_state_recovery_continuation,
            check_state_withdrawn,
            check_state_first_publication,
        ]
        assert result == expected_functions

    def test_get_stored_state_checkers_order(self):
        """Test that checkers are in correct order (error states first)."""
        result = get_stored_state_checkers()
        # First three should be error state checks
        assert result[0] == check_state_previously_published_datestamp
        assert result[1] == check_state_already_published
        assert result[2] == check_state_multiple_embargoed
        # Remaining should be valid state checks
        assert result[3] == check_state_extending_published
        assert result[4] == check_state_extending_embargoed
        assert result[5] == check_state_recovery_continuation
        assert result[6] == check_state_withdrawn
        assert result[7] == check_state_first_publication

    def test_get_stored_state_checkers_length(self):
        """Test that get_stored_state_checkers returns 8 checkers."""
        result = get_stored_state_checkers()
        assert len(result) == 8

    def test_get_stored_state_checkers_all_callable(self):
        """Test that all returned items are callable functions."""
        result = get_stored_state_checkers()
        for checker in result:
            assert callable(checker)


class TestGetStoredState:
    """Tests for get_stored_state function."""

    def test_get_stored_state_first_publication(self):
        """Test returns FIRST_PUBLICATION for empty stored_data."""
        var_dict = {
            'stored_data': {},
            'new_datestamp': '20200101'
        }
        result = get_stored_state(var_dict)
        assert result == 'FIRST_PUBLICATION'

    def test_get_stored_state_previously_withdrawn(self):
        """Test returns PREVIOUSLY_WITHDRAWN when withdrawn data exists."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    '20200101': ['/path/to/file1.nc']
                }
            },
            'new_datestamp': '20200201'
        }
        result = get_stored_state(var_dict)
        assert result == 'PREVIOUSLY_WITHDRAWN'

    def test_get_stored_state_datestamp_reuse(self):
        """Test returns DATESTAMP_REUSE when datestamp already published."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    '20200101': ['/path/to/file1.nc']
                }
            },
            'new_datestamp': '20200101'
        }
        result = get_stored_state(var_dict)
        assert result == 'DATESTAMP_REUSE'

    def test_get_stored_state_multiple_embargoed(self):
        """Test returns MULTIPLE_EMBARGOED when multiple embargoed datestamps exist."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    '20200101': ['/path/to/file1.nc'],
                    '20200201': ['/path/to/file2.nc']
                }
            },
            'new_datestamp': '20200301'
        }
        result = get_stored_state(var_dict)
        assert result == 'MULTIPLE_EMBARGOED'

    def test_get_stored_state_appending(self):
        """Test returns APPENDING when extending published data."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1),
            TimePoint(year=2020, month_of_year=6)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'AVAILABLE': {
                        '20200101': ['/path/to/file1.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=6), TimePoint(year=2020, month_of_year=12)],
                'new_datestamp': '20200201'
            }
            result = get_stored_state(var_dict)
            assert result == 'APPENDING'

    def test_get_stored_state_processing_continuation(self):
        """Test returns PROCESSING_CONTINUATION when continuing recovery."""
        # Setup mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=3),
            TimePoint(year=2020, month_of_year=6)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'EMBARGOED': {
                        '20200101': ['/path/to/file1.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=1), TimePoint(year=2020, month_of_year=12)],
                'new_datestamp': '20200101'
            }
            result = get_stored_state(var_dict)
            assert result == 'PROCESSING_CONTINUATION'

    def test_get_stored_state_unknown(self):
        """Test returns UNKNOWN when no checker matches."""
        # A scenario where no checker matches is when stored_data has data
        # but none of the specific conditions are met. For example, embargoed
        # data exists but dates don't form valid patterns.
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        # Existing data range
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1),
            TimePoint(year=2020, month_of_year=6)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'EMBARGOED': {
                        '20200101': ['/path/to/file1.nc']
                    }
                },
                'frequency': 'mon',
                # New data that doesn't append/prepend and doesn't encompass existing
                # (starts before existing ends, ends after existing ends - partial overlap)
                'date_range': [TimePoint(year=2020, month_of_year=3), TimePoint(year=2020, month_of_year=9)],
                'new_datestamp': '20200101'
            }
            result = get_stored_state(var_dict)
            assert result == 'UNKNOWN'

    def test_get_stored_state_checker_order_matters(self):
        """Test that error checkers run before valid checkers."""
        # This tests that DATESTAMP_REUSE is caught even if data could be appended
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_model_file_info.get_date_range.return_value = (
            TimePoint(year=2020, month_of_year=1),
            TimePoint(year=2020, month_of_year=6)
        )
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_plugin_store = Mock()
        mock_plugin_store.get_plugin.return_value = mock_plugin

        with patch('cdds.archive.stored_state_checks.PluginStore') as mock_ps_class:
            mock_ps_class.instance.return_value = mock_plugin_store

            var_dict = {
                'stored_data': {
                    'AVAILABLE': {
                        '20200101': ['/path/to/file1.nc']
                    }
                },
                'frequency': 'mon',
                'date_range': [TimePoint(year=2020, month_of_year=6), TimePoint(year=2020, month_of_year=12)],
                'new_datestamp': '20200101'  # Reusing datestamp
            }
            result = get_stored_state(var_dict)
            # Should return DATESTAMP_REUSE, not APPENDING
            assert result == 'DATESTAMP_REUSE'
