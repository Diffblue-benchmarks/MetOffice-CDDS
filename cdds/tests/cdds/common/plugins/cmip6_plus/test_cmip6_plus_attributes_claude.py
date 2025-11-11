"""
Tests for cdds.common.plugins.cmip6_plus.cmip6_plus_attributes module.

This module tests the CMIP6Plus global attributes classes:
- Cmip6PlusGlobalAttributes: Concrete implementation for CMIP6Plus metadata
- AttributesValidator: Validation class for CMIP6Plus request objects
"""

import pytest

from cdds.common.plugins.cmip6_plus.cmip6_plus_attributes import (
    Cmip6PlusGlobalAttributes,
    AttributesValidator,
)
from cdds.common.plugins.attributes import GlobalAttributes


class MockMetadata:
    """Mock metadata object for testing."""
    def __init__(self, institution_id='MOHC', model_id='HadGEM3-GC31-LL',
                 experiment_id='historical', sub_experiment_id='none',
                 variant_label='r1i1p1f3'):
        self.institution_id = institution_id
        self.model_id = model_id
        self.experiment_id = experiment_id
        self.sub_experiment_id = sub_experiment_id
        self.variant_label = variant_label


class MockRequest:
    """Mock request object for testing."""
    def __init__(self, metadata=None):
        self.metadata = metadata if metadata is not None else MockMetadata()


class TestAttributesValidator:
    """Test suite for AttributesValidator class."""

    def test_validate_request_with_valid_request(self):
        """Test that validation passes with a complete valid request."""
        request = MockRequest()

        # Should not raise any exception
        AttributesValidator.validate_request(request)

    def test_validate_request_missing_institution_id(self):
        """Test that validation fails when institution_id is missing."""
        metadata = MockMetadata(institution_id='')
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            AttributesValidator.validate_request(request)

        assert 'institution ID' in str(exc_info.value)

    def test_validate_request_missing_institution_id_none(self):
        """Test that validation fails when institution_id is None."""
        metadata = MockMetadata(institution_id=None)
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            AttributesValidator.validate_request(request)

        assert 'institution ID' in str(exc_info.value)

    def test_validate_request_missing_model_id(self):
        """Test that validation fails when model_id is missing."""
        metadata = MockMetadata(model_id='')
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            AttributesValidator.validate_request(request)

        assert 'model ID' in str(exc_info.value)

    def test_validate_request_missing_model_id_none(self):
        """Test that validation fails when model_id is None."""
        metadata = MockMetadata(model_id=None)
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            AttributesValidator.validate_request(request)

        assert 'model ID' in str(exc_info.value)

    def test_validate_request_missing_experiment_id(self):
        """Test that validation fails when experiment_id is missing."""
        metadata = MockMetadata(experiment_id='')
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            AttributesValidator.validate_request(request)

        assert 'experiment ID' in str(exc_info.value)

    def test_validate_request_missing_experiment_id_none(self):
        """Test that validation fails when experiment_id is None."""
        metadata = MockMetadata(experiment_id=None)
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            AttributesValidator.validate_request(request)

        assert 'experiment ID' in str(exc_info.value)

    def test_validate_request_missing_sub_experiment_id(self):
        """Test that validation fails when sub_experiment_id is missing."""
        metadata = MockMetadata(sub_experiment_id='')
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            AttributesValidator.validate_request(request)

        assert 'sub experiment ID' in str(exc_info.value)

    def test_validate_request_missing_sub_experiment_id_none(self):
        """Test that validation fails when sub_experiment_id is None."""
        metadata = MockMetadata(sub_experiment_id=None)
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            AttributesValidator.validate_request(request)

        assert 'sub experiment ID' in str(exc_info.value)

    def test_validate_request_missing_variant_label(self):
        """Test that validation fails when variant_label is missing."""
        metadata = MockMetadata(variant_label='')
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            AttributesValidator.validate_request(request)

        assert 'variant label' in str(exc_info.value)

    def test_validate_request_missing_variant_label_none(self):
        """Test that validation fails when variant_label is None."""
        metadata = MockMetadata(variant_label=None)
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            AttributesValidator.validate_request(request)

        assert 'variant label' in str(exc_info.value)

    def test_validate_request_is_classmethod(self):
        """Test that validate_request is a class method."""
        # Can call on class without instance
        request = MockRequest()
        AttributesValidator.validate_request(request)

        # Verify it's a classmethod
        assert hasattr(AttributesValidator.validate_request, '__func__')

    def test_validate_request_with_all_valid_values(self):
        """Test validation with various valid values."""
        metadata = MockMetadata(
            institution_id='NCAR',
            model_id='CESM2',
            experiment_id='ssp585',
            sub_experiment_id='s1960',
            variant_label='r2i1p1f1'
        )
        request = MockRequest(metadata=metadata)

        # Should not raise
        AttributesValidator.validate_request(request)


class TestCmip6PlusGlobalAttributes:
    """Test suite for Cmip6PlusGlobalAttributes class."""

    def test_cmip6_plus_global_attributes_creation_with_valid_request(self):
        """Test successful creation with a valid request."""
        request = MockRequest()

        attrs = Cmip6PlusGlobalAttributes(request)

        assert isinstance(attrs, Cmip6PlusGlobalAttributes)
        assert isinstance(attrs, GlobalAttributes)

    def test_cmip6_plus_global_attributes_creation_validates_request(self):
        """Test that __init__ validates the request before creating instance."""
        metadata = MockMetadata(institution_id='')
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            Cmip6PlusGlobalAttributes(request)

        assert 'institution ID' in str(exc_info.value)

    def test_cmip6_plus_global_attributes_calls_parent_init(self):
        """Test that parent __init__ is called and request is stored."""
        request = MockRequest()

        attrs = Cmip6PlusGlobalAttributes(request)

        # Verify parent __init__ was called by checking _request attribute exists
        assert hasattr(attrs, '_request')
        assert attrs._request is request

    def test_cmip6_plus_global_attributes_sets_mip_era(self):
        """Test that _mip_era is set to CMIP6Plus."""
        request = MockRequest()

        attrs = Cmip6PlusGlobalAttributes(request)

        # We need to access _mip_era to verify it's set correctly
        # This is necessary because mip_era is used in further_info_url method
        assert hasattr(attrs, '_mip_era')
        assert attrs._mip_era == 'CMIP6Plus'

    def test_further_info_url_returns_correct_format(self):
        """Test that further_info_url returns correctly formatted URL."""
        request = MockRequest()

        attrs = Cmip6PlusGlobalAttributes(request)
        url = attrs.further_info_url()

        expected = 'https://furtherinfo.es-doc.org/CMIP6Plus.MOHC.HadGEM3-GC31-LL.historical.none.r1i1p1f3'
        assert url == expected

    def test_further_info_url_returns_string(self):
        """Test that further_info_url returns a string."""
        request = MockRequest()

        attrs = Cmip6PlusGlobalAttributes(request)
        url = attrs.further_info_url()

        assert isinstance(url, str)

    def test_further_info_url_starts_with_base_url(self):
        """Test that URL starts with the expected base URL."""
        request = MockRequest()

        attrs = Cmip6PlusGlobalAttributes(request)
        url = attrs.further_info_url()

        assert url.startswith('https://furtherinfo.es-doc.org')

    def test_further_info_url_with_different_institution(self):
        """Test further_info_url with different institution_id."""
        metadata = MockMetadata(institution_id='NCAR')
        request = MockRequest(metadata=metadata)

        attrs = Cmip6PlusGlobalAttributes(request)
        url = attrs.further_info_url()

        assert 'NCAR' in url
        assert url == 'https://furtherinfo.es-doc.org/CMIP6Plus.NCAR.HadGEM3-GC31-LL.historical.none.r1i1p1f3'

    def test_further_info_url_with_different_model(self):
        """Test further_info_url with different model_id."""
        metadata = MockMetadata(model_id='CESM2')
        request = MockRequest(metadata=metadata)

        attrs = Cmip6PlusGlobalAttributes(request)
        url = attrs.further_info_url()

        assert 'CESM2' in url
        assert url == 'https://furtherinfo.es-doc.org/CMIP6Plus.MOHC.CESM2.historical.none.r1i1p1f3'

    def test_further_info_url_with_different_experiment(self):
        """Test further_info_url with different experiment_id."""
        metadata = MockMetadata(experiment_id='ssp585')
        request = MockRequest(metadata=metadata)

        attrs = Cmip6PlusGlobalAttributes(request)
        url = attrs.further_info_url()

        assert 'ssp585' in url
        assert url == 'https://furtherinfo.es-doc.org/CMIP6Plus.MOHC.HadGEM3-GC31-LL.ssp585.none.r1i1p1f3'

    def test_further_info_url_with_different_sub_experiment(self):
        """Test further_info_url with different sub_experiment_id."""
        metadata = MockMetadata(sub_experiment_id='s1960')
        request = MockRequest(metadata=metadata)

        attrs = Cmip6PlusGlobalAttributes(request)
        url = attrs.further_info_url()

        assert 's1960' in url
        assert url == 'https://furtherinfo.es-doc.org/CMIP6Plus.MOHC.HadGEM3-GC31-LL.historical.s1960.r1i1p1f3'

    def test_further_info_url_with_different_variant_label(self):
        """Test further_info_url with different variant_label."""
        metadata = MockMetadata(variant_label='r2i1p1f1')
        request = MockRequest(metadata=metadata)

        attrs = Cmip6PlusGlobalAttributes(request)
        url = attrs.further_info_url()

        assert 'r2i1p1f1' in url
        assert url == 'https://furtherinfo.es-doc.org/CMIP6Plus.MOHC.HadGEM3-GC31-LL.historical.none.r2i1p1f1'

    def test_further_info_url_with_all_custom_values(self):
        """Test further_info_url with all custom metadata values."""
        metadata = MockMetadata(
            institution_id='NCAR',
            model_id='CESM2',
            experiment_id='ssp585',
            sub_experiment_id='s1960',
            variant_label='r2i1p1f1'
        )
        request = MockRequest(metadata=metadata)

        attrs = Cmip6PlusGlobalAttributes(request)
        url = attrs.further_info_url()

        expected = 'https://furtherinfo.es-doc.org/CMIP6Plus.NCAR.CESM2.ssp585.s1960.r2i1p1f1'
        assert url == expected

    def test_further_info_url_is_consistent(self):
        """Test that further_info_url returns same value on multiple calls."""
        request = MockRequest()

        attrs = Cmip6PlusGlobalAttributes(request)

        first_call = attrs.further_info_url()
        second_call = attrs.further_info_url()
        third_call = attrs.further_info_url()

        assert first_call == second_call == third_call

    def test_further_info_url_uses_request_metadata(self):
        """Test that further_info_url accesses request.metadata attributes."""
        request = MockRequest()

        attrs = Cmip6PlusGlobalAttributes(request)
        url = attrs.further_info_url()

        # Verify all metadata fields are present in URL
        assert request.metadata.institution_id in url
        assert request.metadata.model_id in url
        assert request.metadata.experiment_id in url
        assert request.metadata.sub_experiment_id in url
        assert request.metadata.variant_label in url

    def test_further_info_url_format_has_correct_separators(self):
        """Test that URL components after base URL are separated by dots."""
        request = MockRequest()

        attrs = Cmip6PlusGlobalAttributes(request)
        url = attrs.further_info_url()

        # Split by base URL and check the path components are dot-separated
        path_part = url.split('https://furtherinfo.es-doc.org/')[1]
        # Path should be: CMIP6Plus.MOHC.HadGEM3-GC31-LL.historical.none.r1i1p1f3
        # 6 components: CMIP6Plus, MOHC, HadGEM3-GC31-LL, historical, none, r1i1p1f3
        components = path_part.split('.')
        assert len(components) == 6
        assert components[0] == 'CMIP6Plus'
        assert components[1] == 'MOHC'
        assert components[2] == 'HadGEM3-GC31-LL'
        assert components[3] == 'historical'
        assert components[4] == 'none'
        assert components[5] == 'r1i1p1f3'

    def test_inheritance_hierarchy(self):
        """Test that Cmip6PlusGlobalAttributes inherits from GlobalAttributes."""
        request = MockRequest()

        attrs = Cmip6PlusGlobalAttributes(request)

        assert isinstance(attrs, Cmip6PlusGlobalAttributes)
        assert isinstance(attrs, GlobalAttributes)
        assert isinstance(attrs, object)

    def test_cmip6_plus_global_attributes_has_further_info_url_method(self):
        """Test that Cmip6PlusGlobalAttributes has the further_info_url method."""
        request = MockRequest()

        attrs = Cmip6PlusGlobalAttributes(request)

        assert hasattr(attrs, 'further_info_url')
        assert callable(attrs.further_info_url)

    def test_validation_happens_before_parent_init(self):
        """Test that validation occurs before calling parent __init__."""
        # If validation didn't happen first, we'd get a different error
        metadata = MockMetadata(model_id=None)
        request = MockRequest(metadata=metadata)

        with pytest.raises(ValueError) as exc_info:
            Cmip6PlusGlobalAttributes(request)

        # Should get validation error, not AttributeError from trying to use None
        assert 'model ID' in str(exc_info.value)
        assert 'ValueError' in str(type(exc_info.value))
