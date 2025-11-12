# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.prepare.request_file.request module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock, call
from cdds.prepare.request_file.request import (
    get_svn_url,
    write_request_from_rose_suite_info,
    SVN_URL_TEMPLATE,
    ROSE_SUITE_FILENAME
)
from cdds.common.request.rose_suite.suite_info import RoseSuiteArguments


class TestGetSvnUrl:
    """Tests for get_svn_url function."""

    @patch('cdds.prepare.request_file.request.check_svn_location')
    @patch('cdds.prepare.request_file.request.determine_rose_suite_url')
    def test_get_svn_url_with_accessible_internal_location(self, mock_determine_url, mock_check_svn):
        """Test get_svn_url when internal location is accessible."""
        # Setup
        arguments = RoseSuiteArguments()
        arguments.suite = 'u-ab123'
        arguments.branch = 'main'
        arguments.revision = '12345'

        mock_determine_url.return_value = 'https://metomi/svn/roses-u.xm/a/b/1/2/3/'
        mock_check_svn.return_value = True

        # Execute
        result = get_svn_url(arguments)

        # Verify
        expected_url = 'https://metomi/svn/roses-u.xm/a/b/1/2/3/main/rose-suite.info@12345'
        assert result == expected_url
        mock_determine_url.assert_called_once_with('u-ab123')
        mock_check_svn.assert_called_once_with('https://metomi/svn/roses-u.xm/a/b/1/2/3/')

    @patch('cdds.prepare.request_file.request.check_svn_location')
    @patch('cdds.prepare.request_file.request.determine_rose_suite_url')
    def test_get_svn_url_with_inaccessible_internal_location(self, mock_determine_url, mock_check_svn):
        """Test get_svn_url falls back to external when internal is inaccessible."""
        # Setup
        arguments = RoseSuiteArguments()
        arguments.suite = 'u-ab123'
        arguments.branch = 'dev/feature'
        arguments.revision = '54321'

        # First call returns internal URL, second call returns external URL
        mock_determine_url.side_effect = [
            'https://metomi/svn/roses-u.xm/a/b/1/2/3/',
            'https://code.metoffice.gov.uk/svn/roses-u/a/b/1/2/3/'
        ]
        mock_check_svn.return_value = False

        # Execute
        result = get_svn_url(arguments)

        # Verify
        expected_url = 'https://code.metoffice.gov.uk/svn/roses-u/a/b/1/2/3/dev/feature/rose-suite.info@54321'
        assert result == expected_url
        assert mock_determine_url.call_count == 2
        mock_determine_url.assert_any_call('u-ab123')
        mock_determine_url.assert_any_call('u-ab123', False)
        mock_check_svn.assert_called_once_with('https://metomi/svn/roses-u.xm/a/b/1/2/3/')

    @patch('cdds.prepare.request_file.request.check_svn_location')
    @patch('cdds.prepare.request_file.request.determine_rose_suite_url')
    def test_get_svn_url_with_mi_suite(self, mock_determine_url, mock_check_svn):
        """Test get_svn_url with mi-prefixed suite."""
        # Setup
        arguments = RoseSuiteArguments()
        arguments.suite = 'mi-xy789'
        arguments.branch = 'trunk'
        arguments.revision = '99999'

        mock_determine_url.return_value = 'https://metomi/svn/roses_mi/x/y/7/8/9/'
        mock_check_svn.return_value = True

        # Execute
        result = get_svn_url(arguments)

        # Verify
        expected_url = 'https://metomi/svn/roses_mi/x/y/7/8/9/trunk/rose-suite.info@99999'
        assert result == expected_url
        mock_determine_url.assert_called_once_with('mi-xy789')

    @patch('cdds.prepare.request_file.request.check_svn_location')
    @patch('cdds.prepare.request_file.request.determine_rose_suite_url')
    def test_get_svn_url_formats_correctly(self, mock_determine_url, mock_check_svn):
        """Test get_svn_url formats the URL correctly with template."""
        # Setup
        arguments = RoseSuiteArguments()
        arguments.suite = 'u-test1'
        arguments.branch = 'my/branch/path'
        arguments.revision = '1'

        base_url = 'https://example.com/svn/'
        mock_determine_url.return_value = base_url
        mock_check_svn.return_value = True

        # Execute
        result = get_svn_url(arguments)

        # Verify - check that template is used correctly
        assert result == f'{base_url}my/branch/path/rose-suite.info@1'
        assert ROSE_SUITE_FILENAME in result
        assert arguments.branch in result
        assert arguments.revision in result


class TestWriteRequestFromRoseSuiteInfo:
    """Tests for write_request_from_rose_suite_info function."""

    @patch('cdds.prepare.request_file.request.read_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.request.get_svn_url')
    def test_write_request_from_rose_suite_info_success(self, mock_get_svn_url, mock_read_request):
        """Test write_request_from_rose_suite_info writes request file successfully."""
        # Setup
        arguments = RoseSuiteArguments()
        arguments.suite = 'u-ab123'
        arguments.branch = 'main'
        arguments.revision = '12345'
        arguments.output_dir = '/tmp/test'
        arguments.output_file_name = 'request.cfg'

        mock_svn_url = 'https://example.com/svn/suite/rose-suite.info@12345'
        mock_get_svn_url.return_value = mock_svn_url

        mock_request = Mock()
        mock_request.write = Mock()
        mock_read_request.return_value = mock_request

        # Execute
        write_request_from_rose_suite_info(arguments)

        # Verify
        mock_get_svn_url.assert_called_once_with(arguments)
        mock_read_request.assert_called_once_with(mock_svn_url, arguments)
        mock_request.write.assert_called_once_with('/tmp/test/request.cfg')

    @patch('cdds.prepare.request_file.request.read_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.request.get_svn_url')
    def test_write_request_from_rose_suite_info_passes_arguments_correctly(
        self, mock_get_svn_url, mock_read_request
    ):
        """Test write_request_from_rose_suite_info passes arguments to dependencies correctly."""
        # Setup
        arguments = RoseSuiteArguments()
        arguments.suite = 'u-test1'
        arguments.branch = 'dev'
        arguments.revision = '1'
        arguments.output_dir = '/output'
        arguments.output_file_name = 'my_request.cfg'

        mock_get_svn_url.return_value = 'mock_url'
        mock_request = Mock()
        mock_read_request.return_value = mock_request

        # Execute
        write_request_from_rose_suite_info(arguments)

        # Verify the same arguments object is passed through
        mock_get_svn_url.assert_called_once()
        assert mock_get_svn_url.call_args[0][0] is arguments

        mock_read_request.assert_called_once()
        assert mock_read_request.call_args[0][1] is arguments

    @patch('cdds.prepare.request_file.request.read_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.request.get_svn_url')
    def test_write_request_from_rose_suite_info_uses_request_file_property(
        self, mock_get_svn_url, mock_read_request
    ):
        """Test write_request_from_rose_suite_info uses arguments.request_file property."""
        # Setup
        arguments = RoseSuiteArguments()
        arguments.suite = 'u-ab123'
        arguments.branch = 'main'
        arguments.revision = '12345'
        arguments.output_dir = '/custom/path'
        arguments.output_file_name = 'custom.cfg'

        mock_get_svn_url.return_value = 'mock_url'
        mock_request = Mock()
        mock_read_request.return_value = mock_request

        # Execute
        write_request_from_rose_suite_info(arguments)

        # Verify request_file property is used correctly
        expected_path = arguments.request_file  # Uses the property
        mock_request.write.assert_called_once_with(expected_path)

    @patch('cdds.prepare.request_file.request.read_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.request.get_svn_url')
    def test_write_request_from_rose_suite_info_propagates_exception_from_get_svn_url(
        self, mock_get_svn_url, mock_read_request
    ):
        """Test write_request_from_rose_suite_info propagates exception from get_svn_url."""
        # Setup
        arguments = RoseSuiteArguments()
        mock_get_svn_url.side_effect = ValueError("Invalid suite ID")

        # Execute & Verify
        with pytest.raises(ValueError, match="Invalid suite ID"):
            write_request_from_rose_suite_info(arguments)

        # read_request should not be called if get_svn_url fails
        mock_read_request.assert_not_called()

    @patch('cdds.prepare.request_file.request.read_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.request.get_svn_url')
    def test_write_request_from_rose_suite_info_propagates_exception_from_read_request(
        self, mock_get_svn_url, mock_read_request
    ):
        """Test write_request_from_rose_suite_info propagates exception from read_request."""
        # Setup
        arguments = RoseSuiteArguments()
        mock_get_svn_url.return_value = 'mock_url'
        mock_read_request.side_effect = RuntimeError("Failed to read suite info")

        # Execute & Verify
        with pytest.raises(RuntimeError, match="Failed to read suite info"):
            write_request_from_rose_suite_info(arguments)

    @patch('cdds.prepare.request_file.request.read_request_from_rose_suite_info')
    @patch('cdds.prepare.request_file.request.get_svn_url')
    def test_write_request_from_rose_suite_info_propagates_exception_from_write(
        self, mock_get_svn_url, mock_read_request
    ):
        """Test write_request_from_rose_suite_info propagates exception from request.write."""
        # Setup
        arguments = RoseSuiteArguments()
        arguments.output_dir = '/nonexistent/path'
        arguments.output_file_name = 'request.cfg'

        mock_get_svn_url.return_value = 'mock_url'
        mock_request = Mock()
        mock_request.write.side_effect = IOError("Cannot write to file")
        mock_read_request.return_value = mock_request

        # Execute & Verify
        with pytest.raises(IOError, match="Cannot write to file"):
            write_request_from_rose_suite_info(arguments)


class TestModuleConstants:
    """Tests for module constants."""

    def test_rose_suite_filename_constant(self):
        """Test ROSE_SUITE_FILENAME constant has expected value."""
        assert ROSE_SUITE_FILENAME == 'rose-suite.info'

    def test_svn_url_template_constant(self):
        """Test SVN_URL_TEMPLATE constant has expected format."""
        assert SVN_URL_TEMPLATE == '{}{}/{}@{}'

        # Test that it formats correctly with sample values
        base_url = 'https://example.com/'
        branch = 'main'
        filename = 'rose-suite.info'
        revision = '12345'

        formatted = SVN_URL_TEMPLATE.format(base_url, branch, filename, revision)
        assert formatted == 'https://example.com/main/rose-suite.info@12345'
