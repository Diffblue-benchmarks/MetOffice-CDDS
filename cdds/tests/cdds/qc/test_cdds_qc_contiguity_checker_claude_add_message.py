"""
Tests for cdds.qc.contiguity_checker.CollectionsCheck.add_message method.

This method is a helper function that populates the internal error message dictionary.
It appends error messages to self.results[filepath] if the message is not None.

Key behaviors:
- If message is None: returns False and does not modify self.results
- If message is not None:
  - Appends dict with "index" (var_key) and "message" to self.results[filepath]
  - Returns True
- Uses defaultdict(list) for self.results, so missing filepaths get empty lists automatically
"""

import pytest
from unittest.mock import Mock
from metomi.isodatetime.data import TimePoint
from cdds.qc.contiguity_checker import CollectionsCheck


class TestAddMessage:
    """Test suite for CollectionsCheck.add_message method."""

    @pytest.fixture
    def mock_request(self):
        """Create a mock request object."""
        request = Mock()
        request.metadata.calendar = 'gregorian'
        request.metadata.base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        request.metadata.branch_time_in_parent = None
        request.metadata.frequency = 'mon'
        request.facets = {'variable': 'tas'}
        return request

    @pytest.fixture
    def checker(self, mock_request):
        """Create a CollectionsCheck instance."""
        return CollectionsCheck(mock_request)

    def test_returns_true_when_message_is_not_none(self, checker):
        """Test that add_message returns True when message is not None."""
        filepath = 'test_file.nc'
        var_key = 'tas_001'
        message = 'Test error message'

        result = checker.add_message(filepath, var_key, message)

        assert result is True

    def test_returns_false_when_message_is_none(self, checker):
        """Test that add_message returns False when message is None."""
        filepath = 'test_file.nc'
        var_key = 'tas_001'
        message = None

        result = checker.add_message(filepath, var_key, message)

        assert result is False

    def test_appends_message_to_results_when_not_none(self, checker):
        """Test that message is appended to results when not None."""
        filepath = 'test_file.nc'
        var_key = 'tas_001'
        message = 'Test error message'

        checker.add_message(filepath, var_key, message)

        assert filepath in checker.results
        assert len(checker.results[filepath]) == 1
        assert checker.results[filepath][0]['index'] == var_key
        assert checker.results[filepath][0]['message'] == message

    def test_does_not_modify_results_when_message_is_none(self, checker):
        """Test that results are not modified when message is None."""
        filepath = 'test_file.nc'
        var_key = 'tas_001'
        message = None

        checker.add_message(filepath, var_key, message)

        assert len(checker.results[filepath]) == 0

    def test_appends_multiple_messages_to_same_file(self, checker):
        """Test that multiple messages can be appended to the same filepath."""
        filepath = 'test_file.nc'
        var_key1 = 'tas_001'
        var_key2 = 'tas_002'
        message1 = 'First error message'
        message2 = 'Second error message'

        checker.add_message(filepath, var_key1, message1)
        checker.add_message(filepath, var_key2, message2)

        assert len(checker.results[filepath]) == 2
        assert checker.results[filepath][0]['index'] == var_key1
        assert checker.results[filepath][0]['message'] == message1
        assert checker.results[filepath][1]['index'] == var_key2
        assert checker.results[filepath][1]['message'] == message2

    def test_handles_different_filepaths_separately(self, checker):
        """Test that messages for different filepaths are stored separately."""
        filepath1 = 'file1.nc'
        filepath2 = 'file2.nc'
        var_key1 = 'tas_001'
        var_key2 = 'tas_002'
        message1 = 'Error in file1'
        message2 = 'Error in file2'

        checker.add_message(filepath1, var_key1, message1)
        checker.add_message(filepath2, var_key2, message2)

        assert len(checker.results[filepath1]) == 1
        assert len(checker.results[filepath2]) == 1
        assert checker.results[filepath1][0]['message'] == message1
        assert checker.results[filepath2][0]['message'] == message2

    def test_stores_message_dict_with_correct_keys(self, checker):
        """Test that stored message dict has 'index' and 'message' keys."""
        filepath = 'test_file.nc'
        var_key = 'tas_001'
        message = 'Test error message'

        checker.add_message(filepath, var_key, message)

        message_dict = checker.results[filepath][0]
        assert 'index' in message_dict
        assert 'message' in message_dict
        assert len(message_dict) == 2  # Only these two keys

    def test_handles_empty_string_message(self, checker):
        """Test that empty string is treated as a valid message (not None)."""
        filepath = 'test_file.nc'
        var_key = 'tas_001'
        message = ''

        result = checker.add_message(filepath, var_key, message)

        assert result is True
        assert len(checker.results[filepath]) == 1
        assert checker.results[filepath][0]['message'] == ''

    def test_handles_long_message(self, checker):
        """Test that long messages are handled correctly."""
        filepath = 'test_file.nc'
        var_key = 'tas_001'
        message = 'A' * 1000  # Very long message

        result = checker.add_message(filepath, var_key, message)

        assert result is True
        assert len(checker.results[filepath]) == 1
        assert len(checker.results[filepath][0]['message']) == 1000

    def test_handles_special_characters_in_message(self, checker):
        """Test that special characters in messages are preserved."""
        filepath = 'test_file.nc'
        var_key = 'tas_001'
        message = 'Error: value 1.5e-10 != 2.3e-10 (diff: -8.0e-11)'

        result = checker.add_message(filepath, var_key, message)

        assert result is True
        assert checker.results[filepath][0]['message'] == message

    def test_handles_multiline_message(self, checker):
        """Test that multiline messages are handled correctly."""
        filepath = 'test_file.nc'
        var_key = 'tas_001'
        message = 'Line 1\nLine 2\nLine 3'

        result = checker.add_message(filepath, var_key, message)

        assert result is True
        assert checker.results[filepath][0]['message'] == message

    def test_var_key_stored_as_index(self, checker):
        """Test that var_key is stored under 'index' key in the dict."""
        filepath = 'test_file.nc'
        var_key = 'tas_gn_mon_001'
        message = 'Test message'

        checker.add_message(filepath, var_key, message)

        assert checker.results[filepath][0]['index'] == var_key

    def test_filepath_with_path_separators(self, checker):
        """Test that filepaths with directory separators are handled correctly."""
        filepath = '/path/to/data/test_file.nc'
        var_key = 'tas_001'
        message = 'Test message'

        result = checker.add_message(filepath, var_key, message)

        assert result is True
        assert filepath in checker.results
        assert len(checker.results[filepath]) == 1

    def test_defaultdict_creates_empty_list_for_new_filepath(self, checker):
        """Test that results defaultdict creates empty list for new filepath."""
        # Access a filepath that hasn't been used yet
        new_filepath = 'never_seen_before.nc'

        # Accessing the defaultdict should create an empty list
        assert len(checker.results[new_filepath]) == 0
        assert isinstance(checker.results[new_filepath], list)

    def test_multiple_none_messages_do_not_modify_results(self, checker):
        """Test that multiple None messages don't modify results."""
        filepath = 'test_file.nc'
        var_key = 'tas_001'

        checker.add_message(filepath, var_key, None)
        checker.add_message(filepath, var_key, None)
        checker.add_message(filepath, var_key, None)

        assert len(checker.results[filepath]) == 0

    def test_mixed_none_and_valid_messages(self, checker):
        """Test that None messages are skipped but valid ones are added."""
        filepath = 'test_file.nc'
        var_key1 = 'tas_001'
        var_key2 = 'tas_002'
        var_key3 = 'tas_003'

        result1 = checker.add_message(filepath, var_key1, 'Message 1')
        result2 = checker.add_message(filepath, var_key2, None)
        result3 = checker.add_message(filepath, var_key3, 'Message 3')

        assert result1 is True
        assert result2 is False
        assert result3 is True
        assert len(checker.results[filepath]) == 2
        assert checker.results[filepath][0]['index'] == var_key1
        assert checker.results[filepath][1]['index'] == var_key3

    def test_preserves_order_of_messages(self, checker):
        """Test that messages are appended in order."""
        filepath = 'test_file.nc'
        messages = [
            ('var_001', 'First message'),
            ('var_002', 'Second message'),
            ('var_003', 'Third message'),
            ('var_004', 'Fourth message')
        ]

        for var_key, message in messages:
            checker.add_message(filepath, var_key, message)

        assert len(checker.results[filepath]) == 4
        for i, (var_key, message) in enumerate(messages):
            assert checker.results[filepath][i]['index'] == var_key
            assert checker.results[filepath][i]['message'] == message

    def test_same_var_key_can_have_multiple_messages(self, checker):
        """Test that the same var_key can have multiple messages."""
        filepath = 'test_file.nc'
        var_key = 'tas_001'
        message1 = 'First error for tas_001'
        message2 = 'Second error for tas_001'

        checker.add_message(filepath, var_key, message1)
        checker.add_message(filepath, var_key, message2)

        assert len(checker.results[filepath]) == 2
        assert checker.results[filepath][0]['index'] == var_key
        assert checker.results[filepath][1]['index'] == var_key
        assert checker.results[filepath][0]['message'] == message1
        assert checker.results[filepath][1]['message'] == message2

    def test_message_dict_is_independent(self, checker):
        """Test that each message dict is independent (not shared references)."""
        filepath = 'test_file.nc'

        checker.add_message(filepath, 'var_001', 'Message 1')
        checker.add_message(filepath, 'var_002', 'Message 2')

        # Modifying one dict should not affect the other
        checker.results[filepath][0]['extra_key'] = 'extra_value'

        assert 'extra_key' in checker.results[filepath][0]
        assert 'extra_key' not in checker.results[filepath][1]
