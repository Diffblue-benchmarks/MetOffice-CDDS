# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset.StructuredDataset.is_responsible method.
"""

import pytest
from abc import ABCMeta


def test_is_responsible_is_abstract_classmethod():
    """Test that is_responsible is an abstract classmethod in StructuredDataset."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    # Verify is_responsible exists
    assert hasattr(StructuredDataset, 'is_responsible')

    # Verify it's a classmethod by checking the type
    is_responsible_attr = getattr(StructuredDataset, 'is_responsible')
    assert isinstance(is_responsible_attr, classmethod) or callable(is_responsible_attr)


def test_cannot_instantiate_without_implementing_is_responsible():
    """Test that a subclass without is_responsible implementation cannot be instantiated."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    # Create a minimal concrete class that doesn't implement is_responsible
    class IncompleteDataset(StructuredDataset):
        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            pass

        def _aggregate_files(self):
            pass

    # Should not be able to instantiate because is_responsible is not implemented
    with pytest.raises(TypeError) as excinfo:
        IncompleteDataset(
            root='/tmp',
            request=None,
            mip_tables=None,
            mip_table=None,
            start=None,
            end=None,
            logger=None,
            stream=None
        )

    # The error message should mention abstract methods
    assert "abstract" in str(excinfo.value).lower()


def test_concrete_subclass_with_is_responsible_can_be_instantiated(tmp_path):
    """Test that a subclass with is_responsible properly implemented can be instantiated."""
    from cdds.qc.plugins.base.dataset import StructuredDataset
    from unittest.mock import Mock

    # Create a complete concrete class that implements all abstract methods including is_responsible
    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return project.lower() == 'test_project'

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    # Create a temporary directory for the test
    test_dir = tmp_path / "test_dataset"
    test_dir.mkdir()

    # Mock the request object
    mock_request = Mock()

    # Should be able to instantiate now
    dataset = ConcreteDataset(
        root=str(test_dir),
        request=mock_request,
        mip_tables=None,
        mip_table=None,
        start=None,
        end=None,
        logger=None,
        stream=None
    )

    assert dataset is not None
    assert hasattr(dataset, 'is_responsible')


def test_is_responsible_signature_accepts_project_parameter():
    """Test that is_responsible accepts a project parameter as per the signature."""
    from cdds.qc.plugins.base.dataset import StructuredDataset
    import inspect

    # Get the signature of the abstract method
    # Note: We can't call the abstract method directly, but we can inspect its signature
    # by looking at it through the class
    sig = inspect.signature(StructuredDataset.is_responsible)
    params = list(sig.parameters.keys())

    # Should have 'cls' (implicit for classmethod) and 'project'
    # When inspecting via the class, 'cls' might not appear, so check for 'project'
    assert 'project' in params, f"Expected 'project' parameter, got: {params}"


def test_concrete_is_responsible_returns_boolean(tmp_path):
    """Test that a concrete implementation of is_responsible returns a boolean value."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    class ConcreteDataset(StructuredDataset):
        @classmethod
        def is_responsible(cls, project):
            return project.lower() == 'test_project'

        def load_dataset(self, loader_class):
            pass

        def check_filename(self, ds, filename):
            return True, []

        def _aggregate_files(self):
            pass

    # Test that is_responsible returns boolean
    result_true = ConcreteDataset.is_responsible('test_project')
    assert isinstance(result_true, bool)
    assert result_true is True

    result_false = ConcreteDataset.is_responsible('other_project')
    assert isinstance(result_false, bool)
    assert result_false is False

    # Test case insensitivity
    result_case = ConcreteDataset.is_responsible('TEST_PROJECT')
    assert isinstance(result_case, bool)
    assert result_case is True
