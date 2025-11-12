"""
Tests for cdds.common.plugins.attributes module.

This module tests the global attributes classes used for plugins:
- GlobalAttributes abstract base class
- DefaultGlobalAttributes concrete implementation
"""

import pytest
from abc import ABCMeta

from cdds.common.plugins.attributes import (
    GlobalAttributes,
    DefaultGlobalAttributes,
)


class TestGlobalAttributes:
    """Test suite for GlobalAttributes abstract class."""

    def test_global_attributes_is_abstract(self):
        """Test that GlobalAttributes uses ABCMeta metaclass."""
        assert isinstance(GlobalAttributes, ABCMeta)

    def test_cannot_instantiate_global_attributes_directly(self):
        """Test that GlobalAttributes cannot be instantiated due to abstract method."""
        # GlobalAttributes has an abstract method, so it cannot be instantiated
        with pytest.raises(TypeError) as exc_info:
            GlobalAttributes(request=None)

        # The error message should mention that it can't be instantiated
        # and should mention the abstract method
        assert "Can't instantiate abstract class" in str(exc_info.value)
        assert "further_info_url" in str(exc_info.value)

    def test_concrete_subclass_can_be_created(self):
        """Test that a concrete subclass implementing further_info_url can be instantiated."""

        class ConcreteGlobalAttributes(GlobalAttributes):
            def further_info_url(self) -> str:
                return "http://example.com"

        # This should work without raising an error
        instance = ConcreteGlobalAttributes(request=None)
        assert isinstance(instance, GlobalAttributes)
        assert instance.further_info_url() == "http://example.com"

    def test_concrete_subclass_has_access_to_request(self):
        """Test that concrete subclass can access the _request attribute set by __init__."""

        class ConcreteGlobalAttributes(GlobalAttributes):
            def further_info_url(self) -> str:
                return "http://example.com"

            def get_request(self):
                return self._request

        mock_request = "mock_request_object"
        instance = ConcreteGlobalAttributes(request=mock_request)
        assert instance.get_request() == mock_request


class TestDefaultGlobalAttributes:
    """Test suite for DefaultGlobalAttributes class."""

    def test_default_global_attributes_creation_with_none(self):
        """Test DefaultGlobalAttributes can be created with None request."""
        attrs = DefaultGlobalAttributes(request=None)

        assert isinstance(attrs, DefaultGlobalAttributes)
        assert isinstance(attrs, GlobalAttributes)

    def test_default_global_attributes_creation_without_argument(self):
        """Test DefaultGlobalAttributes can be created without any arguments."""
        attrs = DefaultGlobalAttributes()

        assert isinstance(attrs, DefaultGlobalAttributes)
        assert isinstance(attrs, GlobalAttributes)

    def test_default_global_attributes_creation_with_request_object(self):
        """Test DefaultGlobalAttributes can be created with a request object."""
        mock_request = "mock_request_object"
        attrs = DefaultGlobalAttributes(request=mock_request)

        assert isinstance(attrs, DefaultGlobalAttributes)
        assert isinstance(attrs, GlobalAttributes)

    def test_further_info_url_returns_none_string(self):
        """Test that further_info_url returns 'none' string, not None or empty."""
        attrs = DefaultGlobalAttributes()

        result = attrs.further_info_url()

        assert result == 'none'
        assert isinstance(result, str)
        assert result != ''
        assert result is not None

    def test_further_info_url_returns_none_with_request(self):
        """Test that further_info_url returns 'none' regardless of request object."""
        mock_request = "some_request_object"
        attrs = DefaultGlobalAttributes(request=mock_request)

        result = attrs.further_info_url()

        assert result == 'none'

    def test_further_info_url_is_consistent(self):
        """Test that further_info_url returns same value on multiple calls."""
        attrs = DefaultGlobalAttributes()

        first_call = attrs.further_info_url()
        second_call = attrs.further_info_url()
        third_call = attrs.further_info_url()

        assert first_call == second_call == third_call == 'none'

    def test_inheritance_hierarchy(self):
        """Test that DefaultGlobalAttributes properly inherits from GlobalAttributes."""
        attrs = DefaultGlobalAttributes()

        assert isinstance(attrs, DefaultGlobalAttributes)
        assert isinstance(attrs, GlobalAttributes)
        assert isinstance(attrs, object)

    def test_default_global_attributes_has_further_info_url_method(self):
        """Test that DefaultGlobalAttributes has the further_info_url method."""
        attrs = DefaultGlobalAttributes()

        assert hasattr(attrs, 'further_info_url')
        assert callable(attrs.further_info_url)

    def test_default_global_attributes_overrides_abstract_method(self):
        """Test that DefaultGlobalAttributes properly overrides the abstract method."""
        # Should not raise TypeError since further_info_url is implemented
        attrs = DefaultGlobalAttributes()

        # Should be callable and return expected value
        assert attrs.further_info_url() == 'none'

    def test_request_parameter_stored_in_parent(self):
        """Test that request parameter is properly passed to parent __init__."""
        # Create a simple mock request object
        class MockRequest:
            pass

        mock_request = MockRequest()
        attrs = DefaultGlobalAttributes(request=mock_request)

        # The parent __init__ should store the request in _request
        # We need to access it to verify, though it's private
        # This is to verify the parent's __init__ was called properly
        assert hasattr(attrs, '_request')
        assert attrs._request is mock_request

    def test_return_type_annotation_matches_implementation(self):
        """Test that further_info_url returns a str as annotated."""
        attrs = DefaultGlobalAttributes()

        result = attrs.further_info_url()

        # Verify return type matches annotation
        assert isinstance(result, str)
