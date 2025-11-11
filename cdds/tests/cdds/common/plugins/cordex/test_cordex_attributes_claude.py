"""
Tests for cdds.common.plugins.cordex.cordex_attributes module.

This module tests the CORDEX global attributes class:
- CordexGlobalAttributes: Concrete implementation for CORDEX metadata
"""

import pytest

from cdds.common.plugins.cordex.cordex_attributes import CordexGlobalAttributes
from cdds.common.plugins.attributes import GlobalAttributes


class MockRequest:
    """Mock request object for testing."""
    pass


class TestCordexGlobalAttributes:
    """Test suite for CordexGlobalAttributes class."""

    def test_cordex_global_attributes_creation_with_valid_request(self):
        """Test successful creation with a valid request."""
        request = MockRequest()

        attrs = CordexGlobalAttributes(request)

        assert isinstance(attrs, CordexGlobalAttributes)
        assert isinstance(attrs, GlobalAttributes)

    def test_cordex_global_attributes_creation_with_none_request(self):
        """Test creation with None request (if allowed)."""
        # CORDEX doesn't validate, so it should accept None
        attrs = CordexGlobalAttributes(None)

        assert isinstance(attrs, CordexGlobalAttributes)

    def test_cordex_global_attributes_calls_parent_init(self):
        """Test that parent __init__ is called and request is stored."""
        request = MockRequest()

        attrs = CordexGlobalAttributes(request)

        # Verify parent __init__ was called by checking _request attribute exists
        # We need to access _request to verify the parent init was properly called
        # since there's no public API to check this
        assert hasattr(attrs, '_request')
        assert attrs._request is request

    def test_further_info_url_returns_empty_string(self):
        """Test that further_info_url returns an empty string."""
        request = MockRequest()

        attrs = CordexGlobalAttributes(request)
        url = attrs.further_info_url()

        assert url == ''

    def test_further_info_url_returns_string_type(self):
        """Test that further_info_url returns a string type."""
        request = MockRequest()

        attrs = CordexGlobalAttributes(request)
        url = attrs.further_info_url()

        assert isinstance(url, str)

    def test_further_info_url_is_consistent(self):
        """Test that further_info_url returns same value on multiple calls."""
        request = MockRequest()

        attrs = CordexGlobalAttributes(request)

        first_call = attrs.further_info_url()
        second_call = attrs.further_info_url()
        third_call = attrs.further_info_url()

        assert first_call == second_call == third_call
        assert first_call == ''

    def test_further_info_url_with_none_request(self):
        """Test that further_info_url works even with None request."""
        attrs = CordexGlobalAttributes(None)
        url = attrs.further_info_url()

        assert url == ''
        assert isinstance(url, str)

    def test_inheritance_hierarchy(self):
        """Test that CordexGlobalAttributes inherits from GlobalAttributes."""
        request = MockRequest()

        attrs = CordexGlobalAttributes(request)

        assert isinstance(attrs, CordexGlobalAttributes)
        assert isinstance(attrs, GlobalAttributes)
        assert isinstance(attrs, object)

    def test_cordex_global_attributes_has_further_info_url_method(self):
        """Test that CordexGlobalAttributes has the further_info_url method."""
        request = MockRequest()

        attrs = CordexGlobalAttributes(request)

        assert hasattr(attrs, 'further_info_url')
        assert callable(attrs.further_info_url)

    def test_further_info_url_length_is_zero(self):
        """Test that the empty string returned has zero length."""
        request = MockRequest()

        attrs = CordexGlobalAttributes(request)
        url = attrs.further_info_url()

        assert len(url) == 0

    def test_further_info_url_is_falsy(self):
        """Test that the empty string is falsy in boolean context."""
        request = MockRequest()

        attrs = CordexGlobalAttributes(request)
        url = attrs.further_info_url()

        assert not url

    def test_multiple_instances_are_independent(self):
        """Test that multiple instances don't interfere with each other."""
        request1 = MockRequest()
        request2 = MockRequest()

        attrs1 = CordexGlobalAttributes(request1)
        attrs2 = CordexGlobalAttributes(request2)

        assert attrs1._request is request1
        assert attrs2._request is request2
        assert attrs1._request is not attrs2._request

    def test_further_info_url_different_from_default_attributes(self):
        """Test that CORDEX returns empty string, unlike DefaultGlobalAttributes."""
        from cdds.common.plugins.attributes import DefaultGlobalAttributes

        request = MockRequest()

        cordex_attrs = CordexGlobalAttributes(request)
        default_attrs = DefaultGlobalAttributes(request)

        cordex_url = cordex_attrs.further_info_url()
        default_url = default_attrs.further_info_url()

        # CORDEX returns '', DefaultGlobalAttributes returns 'none'
        assert cordex_url == ''
        assert default_url == 'none'
        assert cordex_url != default_url
