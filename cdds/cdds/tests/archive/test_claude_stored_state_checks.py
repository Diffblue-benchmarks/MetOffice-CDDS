# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.archive.stored_state_checks module.
"""
import pytest
from unittest.mock import Mock, patch
from datetime import datetime
from metomi.isodatetime.data import Duration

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
    get_stored_state
)


@pytest.fixture
def mock_model_file_info():
    """Mock model file info."""
    with patch('cdds.archive.stored_state_checks.PluginStore') as mock_store:
        mock_plugin = Mock()
        mock_file_info = Mock()
        mock_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1850, 12, 31)
        )
        mock_plugin.model_file_info.return_value = mock_file_info
        mock_store.instance.return_value.get_plugin.return_value = mock_plugin
        yield mock_file_info


class TestCheckStateAlreadyPublished:
    """Tests for check_state_already_published function."""

    def test_no_available_data(self):
        """Test with no available data."""
        var_dict = {'stored_data': {}}
        result = check_state_already_published(var_dict)
        assert result is None

    def test_empty_available_data(self):
        """Test with empty available data."""
        var_dict = {'stored_data': {'AVAILABLE': {}}}
        result = check_state_already_published(var_dict)
        assert result is None

    def test_already_published(self, mock_model_file_info):
        """Test data that is already published."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20231001': [
                        'moose:/crum/test/file1.nc',
                        'moose:/crum/test/file2.nc'
                    ]
                }
            },
            'frequency': 'mon',
            'date_range': (datetime(1850, 1, 1), datetime(1850, 6, 30))
        }

        # Mock returns same date range as stored
        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1850, 12, 31)
        )

        result = check_state_already_published(var_dict)
        assert result == 'ALREADY_PUBLISHED'

    def test_valid_append_operation(self, mock_model_file_info):
        """Test valid append operation."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (datetime(1851, 1, 1), datetime(1851, 12, 31))
        }

        # Stored data ends at 1850-12-31
        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1851, 1, 1)
        )

        result = check_state_already_published(var_dict)
        assert result is None

    def test_valid_prepend_operation(self, mock_model_file_info):
        """Test valid prepend operation."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (datetime(1849, 1, 1), datetime(1850, 1, 1))
        }

        # Stored data starts at 1850-01-01
        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1850, 12, 31)
        )

        result = check_state_already_published(var_dict)
        assert result is None


class TestCheckStateExtendingEmbargoed:
    """Tests for check_state_extending_embargoed function."""

    def test_no_embargoed_data(self):
        """Test with no embargoed data."""
        var_dict = {'stored_data': {}}
        result = check_state_extending_embargoed(var_dict)
        assert result is None

    def test_empty_embargoed_data(self):
        """Test with empty embargoed data."""
        var_dict = {'stored_data': {'EMBARGOED': {}}}
        result = check_state_extending_embargoed(var_dict)
        assert result is None

    def test_appending_embargoed(self, mock_model_file_info):
        """Test appending to embargoed data."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (datetime(1851, 1, 1), datetime(1851, 12, 31))
        }

        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1851, 1, 1)
        )

        result = check_state_extending_embargoed(var_dict)
        assert result == 'APPENDING'


class TestCheckStateExtendingPublished:
    """Tests for check_state_extending_published function."""

    def test_no_published_data(self):
        """Test with no published data."""
        var_dict = {'stored_data': {}}
        result = check_state_extending_published(var_dict)
        assert result is None

    def test_appending_published(self, mock_model_file_info):
        """Test appending to published data."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (datetime(1851, 1, 1), datetime(1851, 12, 31))
        }

        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1851, 1, 1)
        )

        result = check_state_extending_published(var_dict)
        assert result == 'APPENDING'


class TestCalculateExtendingState:
    """Tests for _calculate_extending_state function."""

    def test_appending_state(self, mock_model_file_info):
        """Test calculating appending state."""
        var_dict = {
            'frequency': 'mon',
            'date_range': (datetime(1851, 1, 1), datetime(1851, 12, 31))
        }
        archived_data = {
            'v20231001': ['moose:/crum/test/file1.nc']
        }

        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1851, 1, 1)
        )

        result = _calculate_extending_state(var_dict, archived_data)
        assert result == 'APPENDING'

    def test_prepending_state(self, mock_model_file_info):
        """Test calculating prepending state."""
        var_dict = {
            'frequency': 'mon',
            'date_range': (datetime(1849, 1, 1), datetime(1850, 1, 1))
        }
        archived_data = {
            'v20231001': ['moose:/crum/test/file1.nc']
        }

        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1850, 12, 31)
        )

        result = _calculate_extending_state(var_dict, archived_data)
        assert result == 'PREPENDING'

    def test_invalid_date_range(self, mock_model_file_info):
        """Test with invalid date range."""
        var_dict = {
            'frequency': 'mon',
            'date_range': (datetime(1852, 1, 1), datetime(1852, 12, 31))
        }
        archived_data = {
            'v20231001': ['moose:/crum/test/file1.nc']
        }

        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1851, 1, 1)
        )

        result = _calculate_extending_state(var_dict, archived_data)
        assert result is None

    def test_point_frequency_with_gap(self, mock_model_file_info):
        """Test appending with point frequency (allows gap)."""
        var_dict = {
            'frequency': '6hrPt',
            'date_range': (datetime(1851, 1, 1, 6), datetime(1851, 12, 31))
        }
        archived_data = {
            'v20231001': ['moose:/crum/test/file1.nc']
        }

        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1851, 1, 1, 0)
        )

        result = _calculate_extending_state(var_dict, archived_data)
        assert result == 'APPENDING'


class TestCheckStateRecoveryContinuation:
    """Tests for check_state_recovery_continuation function."""

    def test_no_embargoed_data(self):
        """Test with no embargoed data."""
        var_dict = {'stored_data': {}}
        result = check_state_recovery_continuation(var_dict)
        assert result is None

    def test_empty_embargoed_data(self):
        """Test with empty embargoed data."""
        var_dict = {'stored_data': {'EMBARGOED': {}}}
        result = check_state_recovery_continuation(var_dict)
        assert result is None

    def test_recovery_continuation(self, mock_model_file_info):
        """Test recovery continuation state."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (datetime(1850, 1, 1), datetime(1851, 12, 31))
        }

        # Stored data is subset of new data
        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 6, 1),
            datetime(1850, 12, 31)
        )

        result = check_state_recovery_continuation(var_dict)
        assert result == 'PROCESSING_CONTINUATION'

    def test_not_recovery_continuation(self, mock_model_file_info):
        """Test when stored data is not a subset."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (datetime(1850, 1, 1), datetime(1850, 6, 30))
        }

        # Stored data extends beyond new data
        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1851, 12, 31)
        )

        result = check_state_recovery_continuation(var_dict)
        assert result is None


class TestCheckStateWithdrawn:
    """Tests for check_state_withdrawn function."""

    def test_no_withdrawn_data(self):
        """Test with no withdrawn data."""
        var_dict = {'stored_data': {}}
        result = check_state_withdrawn(var_dict)
        assert result is None

    def test_empty_withdrawn_data(self):
        """Test with empty withdrawn data."""
        var_dict = {'stored_data': {'WITHDRAWN': {}}}
        result = check_state_withdrawn(var_dict)
        assert result is None

    def test_withdrawn_data_exists(self):
        """Test with withdrawn data."""
        var_dict = {
            'stored_data': {
                'WITHDRAWN': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            }
        }

        result = check_state_withdrawn(var_dict)
        assert result == 'PREVIOUSLY_WITHDRAWN'


class TestCheckStatePreviouslyPublishedDatestamp:
    """Tests for check_state_previously_published_datestamp function."""

    def test_no_stored_data(self):
        """Test with no stored data."""
        var_dict = {
            'stored_data': {},
            'new_datestamp': 'v20231101'
        }
        result = check_state_previously_published_datestamp(var_dict)
        assert result is None

    def test_datestamp_reuse(self):
        """Test datestamp reuse detection."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20231101': ['moose:/crum/test/file1.nc']
                }
            },
            'new_datestamp': 'v20231101'
        }

        result = check_state_previously_published_datestamp(var_dict)
        assert result == 'DATESTAMP_REUSE'

    def test_datestamp_in_superseded(self):
        """Test datestamp in superseded state."""
        var_dict = {
            'stored_data': {
                'SUPERSEDED': {
                    'v20231101': ['moose:/crum/test/file1.nc']
                }
            },
            'new_datestamp': 'v20231101'
        }

        result = check_state_previously_published_datestamp(var_dict)
        assert result == 'DATESTAMP_REUSE'

    def test_different_datestamp(self):
        """Test with different datestamp."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            },
            'new_datestamp': 'v20231101'
        }

        result = check_state_previously_published_datestamp(var_dict)
        assert result is None

    def test_embargoed_datestamp_allowed(self):
        """Test embargoed datestamp is not checked."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20231101': ['moose:/crum/test/file1.nc']
                }
            },
            'new_datestamp': 'v20231101'
        }

        result = check_state_previously_published_datestamp(var_dict)
        assert result is None


class TestCheckStateFirstPublication:
    """Tests for check_state_first_publication function."""

    def test_empty_stored_data(self):
        """Test with empty stored data."""
        var_dict = {'stored_data': {}}
        result = check_state_first_publication(var_dict)
        assert result == 'FIRST_PUBLICATION'

    def test_no_files_in_stored_data(self):
        """Test with no files in stored data."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {}
            }
        }
        result = check_state_first_publication(var_dict)
        assert result == 'FIRST_PUBLICATION'

    def test_files_exist_in_stored_data(self):
        """Test with files in stored data."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            }
        }
        result = check_state_first_publication(var_dict)
        assert result is None


class TestCheckStateMultipleEmbargoed:
    """Tests for check_state_multiple_embargoed function."""

    def test_no_embargoed_data(self):
        """Test with no embargoed data."""
        var_dict = {
            'stored_data': {},
            'new_datestamp': 'v20231101'
        }
        result = check_state_multiple_embargoed(var_dict)
        assert result is None

    def test_single_matching_embargoed(self):
        """Test with single matching embargoed datestamp."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20231101': ['moose:/crum/test/file1.nc']
                }
            },
            'new_datestamp': 'v20231101'
        }
        result = check_state_multiple_embargoed(var_dict)
        assert result is None

    def test_single_different_embargoed(self):
        """Test with single different embargoed datestamp."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            },
            'new_datestamp': 'v20231101'
        }
        result = check_state_multiple_embargoed(var_dict)
        assert result == 'MULTIPLE_EMBARGOED'

    def test_multiple_embargoed_datestamps(self):
        """Test with multiple embargoed datestamps."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20231001': ['moose:/crum/test/file1.nc'],
                    'v20231002': ['moose:/crum/test/file2.nc']
                }
            },
            'new_datestamp': 'v20231101'
        }
        result = check_state_multiple_embargoed(var_dict)
        assert result == 'MULTIPLE_EMBARGOED'


class TestGetStoredStateCheckers:
    """Tests for get_stored_state_checkers function."""

    def test_checkers_list(self):
        """Test get_stored_state_checkers returns correct list."""
        checkers = get_stored_state_checkers()

        assert len(checkers) == 8
        assert check_state_previously_published_datestamp in checkers
        assert check_state_already_published in checkers
        assert check_state_multiple_embargoed in checkers
        assert check_state_extending_published in checkers
        assert check_state_extending_embargoed in checkers
        assert check_state_recovery_continuation in checkers
        assert check_state_withdrawn in checkers
        assert check_state_first_publication in checkers

    def test_checkers_order(self):
        """Test checkers are in correct order (error checks first)."""
        checkers = get_stored_state_checkers()

        # Error state checks should be first
        assert checkers[0] == check_state_previously_published_datestamp
        assert checkers[1] == check_state_already_published
        assert checkers[2] == check_state_multiple_embargoed

        # Valid state checks should follow
        assert check_state_first_publication in checkers[-1:]


class TestGetStoredState:
    """Tests for get_stored_state function."""

    def test_first_publication_state(self):
        """Test first publication state detection."""
        var_dict = {'stored_data': {}}
        result = get_stored_state(var_dict)
        assert result == 'FIRST_PUBLICATION'

    def test_datestamp_reuse_error(self):
        """Test datestamp reuse error state."""
        var_dict = {
            'stored_data': {
                'AVAILABLE': {
                    'v20231101': ['moose:/crum/test/file1.nc']
                }
            },
            'new_datestamp': 'v20231101'
        }
        result = get_stored_state(var_dict)
        assert result == 'DATESTAMP_REUSE'

    def test_unknown_state(self, mock_model_file_info):
        """Test unknown state when no checker matches."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20231001': ['moose:/crum/test/file1.nc']
                }
            },
            'frequency': 'mon',
            'date_range': (datetime(1852, 1, 1), datetime(1852, 12, 31)),
            'new_datestamp': 'v20231101'
        }

        # Mock to return dates that don't match any valid state
        mock_model_file_info.get_date_range.return_value = (
            datetime(1850, 1, 1),
            datetime(1851, 1, 1)
        )

        result = get_stored_state(var_dict)
        assert result == 'UNKNOWN'

    def test_multiple_embargoed_error(self):
        """Test multiple embargoed error state."""
        var_dict = {
            'stored_data': {
                'EMBARGOED': {
                    'v20231001': ['moose:/crum/test/file1.nc'],
                    'v20231002': ['moose:/crum/test/file2.nc']
                }
            },
            'new_datestamp': 'v20231101'
        }
        result = get_stored_state(var_dict)
        assert result == 'MULTIPLE_EMBARGOED'
