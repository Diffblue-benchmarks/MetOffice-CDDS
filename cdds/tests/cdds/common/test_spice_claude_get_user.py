# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.spice.get_user function.
"""
import os
import pytest
from unittest.mock import patch
from cdds.common.spice import get_user


class TestGetUser:
    """Tests for get_user function."""

    def test_get_user_returns_string(self):
        """Test that get_user returns a string value."""
        # Execute
        result = get_user()

        # Verify it returns a string (the actual username)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_get_user_returns_same_as_os_getlogin(self):
        """Test that get_user returns the same value as os.getlogin()."""
        # Execute
        result = get_user()

        # Verify it matches os.getlogin() directly
        assert result == os.getlogin()

    @patch('cdds.common.spice.os.getlogin')
    def test_get_user_calls_os_getlogin(self, mock_getlogin):
        """Test that get_user calls os.getlogin()."""
        # Setup
        mock_getlogin.return_value = 'testuser'

        # Execute
        result = get_user()

        # Verify
        mock_getlogin.assert_called_once()
        assert result == 'testuser'

    @patch('cdds.common.spice.os.getlogin')
    def test_get_user_with_different_usernames(self, mock_getlogin):
        """Test get_user with various username formats."""
        test_usernames = [
            'user',
            'user123',
            'test.user',
            'test_user',
            'test-user',
            'a',
            'verylongusernamethatisunusualbutvalid'
        ]

        for username in test_usernames:
            mock_getlogin.return_value = username
            result = get_user()
            assert result == username

    @patch('cdds.common.spice.os.getlogin')
    def test_get_user_propagates_os_error(self, mock_getlogin):
        """Test that get_user propagates OSError from os.getlogin()."""
        # Setup - os.getlogin() can raise OSError in some environments
        mock_getlogin.side_effect = OSError("No login name")

        # Execute and verify exception propagates
        with pytest.raises(OSError, match="No login name"):
            get_user()
