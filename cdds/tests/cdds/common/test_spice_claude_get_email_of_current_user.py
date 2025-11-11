# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.spice.get_email_of_current_user function.
"""
import pytest
from unittest.mock import patch, Mock
from cdds.common.spice import get_email_of_current_user


class TestGetEmailOfCurrentUser:
    """Tests for get_email_of_current_user function."""

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_successful_match(self, mock_run_command, mock_get_user):
        """Test successful email retrieval when user is found in aliases."""
        # Setup
        mock_get_user.return_value = 'testuser'
        mock_run_command.return_value = '''otheruser: other@example.com
testuser: testuser@example.com
anotheruser: another@example.com'''

        # Execute
        result = get_email_of_current_user()

        # Verify
        assert result == 'testuser@example.com'
        mock_run_command.assert_called_once_with(['getent', 'aliases'])
        mock_get_user.assert_called_once()

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_first_entry(self, mock_run_command, mock_get_user):
        """Test email retrieval when user is the first entry."""
        # Setup
        mock_get_user.return_value = 'firstuser'
        mock_run_command.return_value = 'firstuser: first@example.com'

        # Execute
        result = get_email_of_current_user()

        # Verify
        assert result == 'first@example.com'

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_last_entry(self, mock_run_command, mock_get_user):
        """Test email retrieval when user is the last entry."""
        # Setup
        mock_get_user.return_value = 'lastuser'
        mock_run_command.return_value = '''user1: email1@example.com
user2: email2@example.com
lastuser: last@example.com'''

        # Execute
        result = get_email_of_current_user()

        # Verify
        assert result == 'last@example.com'

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_not_found(self, mock_run_command, mock_get_user, caplog):
        """Test when user is not found in aliases, returns None with warning."""
        # Setup
        mock_get_user.return_value = 'unknownuser'
        mock_run_command.return_value = '''user1: email1@example.com
user2: email2@example.com'''

        # Execute
        with caplog.at_level('WARNING'):
            result = get_email_of_current_user()

        # Verify
        assert result is None
        assert any('Email address of current user could not be determined' in record.message
                   for record in caplog.records)

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_empty_aliases(self, mock_run_command, mock_get_user, caplog):
        """Test when aliases output is empty."""
        # Setup
        mock_get_user.return_value = 'testuser'
        mock_run_command.return_value = ''

        # Execute
        with caplog.at_level('WARNING'):
            result = get_email_of_current_user()

        # Verify
        assert result is None
        assert any('Email address of current user could not be determined' in record.message
                   for record in caplog.records)

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_with_whitespace(self, mock_run_command, mock_get_user):
        """Test that whitespace around username and email is stripped."""
        # Setup
        mock_get_user.return_value = 'testuser'
        mock_run_command.return_value = '  testuser  :  testuser@example.com  '

        # Execute
        result = get_email_of_current_user()

        # Verify
        assert result == 'testuser@example.com'

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_malformed_line_skipped(self, mock_run_command, mock_get_user, caplog):
        """Test that malformed lines without colons are skipped with critical log."""
        # Setup
        mock_get_user.return_value = 'testuser'
        mock_run_command.return_value = '''user1: email1@example.com
malformed line without colon
testuser: testuser@example.com'''

        # Execute
        with caplog.at_level('CRITICAL'):
            result = get_email_of_current_user()

        # Verify
        assert result == 'testuser@example.com'
        critical_messages = [record.message for record in caplog.records if record.levelname == 'CRITICAL']
        assert any('Could not interpret line from "getent aliases" command' in msg and
                   'malformed line without colon' in msg for msg in critical_messages)

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_multiple_malformed_lines(self, mock_run_command, mock_get_user, caplog):
        """Test that multiple malformed lines are all logged and skipped."""
        # Setup
        mock_get_user.return_value = 'testuser'
        mock_run_command.return_value = '''malformed1
user1: email1@example.com
malformed2
testuser: testuser@example.com
malformed3'''

        # Execute
        with caplog.at_level('CRITICAL'):
            result = get_email_of_current_user()

        # Verify
        assert result == 'testuser@example.com'
        critical_messages = [record.message for record in caplog.records if record.levelname == 'CRITICAL']
        # Only 2 malformed lines are encountered before the match (malformed3 is after the break)
        assert len([msg for msg in critical_messages if 'Could not interpret line' in msg]) == 2

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_line_with_multiple_colons(self, mock_run_command, mock_get_user, caplog):
        """Test handling of lines with multiple colons causes ValueError."""
        # Setup
        mock_get_user.return_value = 'testuser'
        # Multiple colons cause line.split(':') to produce >2 parts, triggering ValueError
        mock_run_command.return_value = '''testuser: test:user@example.com
validuser: valid@example.com'''

        # Execute
        with caplog.at_level('CRITICAL'):
            result = get_email_of_current_user()

        # Verify - line with multiple colons is skipped due to ValueError
        # Result is None because testuser line is malformed and validuser doesn't match
        assert result is None
        critical_messages = [record.message for record in caplog.records if record.levelname == 'CRITICAL']
        assert any('testuser: test:user@example.com' in msg for msg in critical_messages)

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_stops_after_first_match(self, mock_run_command, mock_get_user):
        """Test that search stops after finding first match (break statement)."""
        # Setup
        mock_get_user.return_value = 'testuser'
        # User appears twice - should return first match
        mock_run_command.return_value = '''testuser: first@example.com
testuser: second@example.com'''

        # Execute
        result = get_email_of_current_user()

        # Verify
        assert result == 'first@example.com'

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_case_sensitive_match(self, mock_run_command, mock_get_user):
        """Test that username matching is case-sensitive."""
        # Setup
        mock_get_user.return_value = 'testuser'
        mock_run_command.return_value = '''TestUser: uppercase@example.com
TESTUSER: allcaps@example.com
testuser: lowercase@example.com'''

        # Execute
        result = get_email_of_current_user()

        # Verify - only exact case match should be found
        assert result == 'lowercase@example.com'

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_with_empty_lines(self, mock_run_command, mock_get_user, caplog):
        """Test handling of empty lines in aliases output."""
        # Setup
        mock_get_user.return_value = 'testuser'
        mock_run_command.return_value = '''user1: email1@example.com

testuser: testuser@example.com

user2: email2@example.com'''

        # Execute
        with caplog.at_level('CRITICAL'):
            result = get_email_of_current_user()

        # Verify
        assert result == 'testuser@example.com'
        # Empty lines should cause ValueError and be logged as critical
        # Only the first empty line is encountered before the match (second is after the break)
        critical_messages = [record.message for record in caplog.records if record.levelname == 'CRITICAL']
        assert len(critical_messages) == 1

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_with_different_email_formats(self, mock_run_command, mock_get_user):
        """Test with various valid email formats."""
        email_formats = [
            'user@example.com',
            'user.name@example.com',
            'user+tag@example.com',
            'user_name@example.co.uk',
            'user-name@subdomain.example.com',
            'user123@example456.com',
        ]

        for email in email_formats:
            mock_get_user.return_value = 'testuser'
            mock_run_command.return_value = f'testuser: {email}'

            result = get_email_of_current_user()
            assert result == email

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_with_special_username_characters(self, mock_run_command, mock_get_user):
        """Test with usernames containing special characters."""
        test_cases = [
            ('user.name', 'user.name@example.com'),
            ('user_name', 'user_name@example.com'),
            ('user-name', 'user-name@example.com'),
            ('user123', 'user123@example.com'),
        ]

        for username, expected_email in test_cases:
            mock_get_user.return_value = username
            mock_run_command.return_value = f'{username}: {expected_email}'

            result = get_email_of_current_user()
            assert result == expected_email

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_line_with_only_colon(self, mock_run_command, mock_get_user, caplog):
        """Test handling of line with only a colon."""
        # Setup
        mock_get_user.return_value = 'testuser'
        mock_run_command.return_value = ''':
testuser: testuser@example.com'''

        # Execute
        with caplog.at_level('CRITICAL'):
            result = get_email_of_current_user()

        # Verify - should handle the malformed line gracefully
        assert result == 'testuser@example.com'

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_line_with_no_email_part(self, mock_run_command, mock_get_user):
        """Test handling of line with username but no email after colon."""
        # Setup
        mock_get_user.return_value = 'testuser'
        mock_run_command.return_value = '''user1:
testuser: testuser@example.com'''

        # Execute
        result = get_email_of_current_user()

        # Verify - should skip the malformed line and find the valid one
        assert result == 'testuser@example.com'

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_all_lines_malformed(self, mock_run_command, mock_get_user, caplog):
        """Test when all lines are malformed, should return None with warning."""
        # Setup
        mock_get_user.return_value = 'testuser'
        mock_run_command.return_value = '''malformed1
malformed2
malformed3'''

        # Execute
        with caplog.at_level('WARNING'):
            result = get_email_of_current_user()

        # Verify
        assert result is None
        assert any('Email address of current user could not be determined' in record.message
                   for record in caplog.records)

    @patch('cdds.common.spice.get_user')
    @patch('cdds.common.spice.run_command')
    def test_get_email_of_current_user_only_newlines(self, mock_run_command, mock_get_user, caplog):
        """Test when output contains only newlines."""
        # Setup
        mock_get_user.return_value = 'testuser'
        mock_run_command.return_value = '\n\n\n'

        # Execute
        with caplog.at_level('WARNING'):
            result = get_email_of_current_user()

        # Verify
        assert result is None
        assert any('Email address of current user could not be determined' in record.message
                   for record in caplog.records)
