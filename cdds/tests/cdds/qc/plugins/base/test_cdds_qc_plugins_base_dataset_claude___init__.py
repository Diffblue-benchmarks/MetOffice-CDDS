# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.dataset module initialization.
"""

import pytest


def test_module_can_be_imported():
    """Test that the cdds.qc.plugins.base.dataset module can be imported."""
    try:
        import cdds.qc.plugins.base.dataset
        assert True
    except ImportError as e:
        pytest.fail(f"Failed to import cdds.qc.plugins.base.dataset: {e}")


def test_module_exports_structured_dataset_class():
    """Test that the module exports the StructuredDataset class."""
    import cdds.qc.plugins.base.dataset

    assert hasattr(cdds.qc.plugins.base.dataset, 'StructuredDataset')
    assert callable(getattr(cdds.qc.plugins.base.dataset, 'StructuredDataset', None))


def test_structured_dataset_is_abstract():
    """Test that StructuredDataset cannot be instantiated directly (it's abstract)."""
    from cdds.qc.plugins.base.dataset import StructuredDataset

    # StructuredDataset has abstract methods, so it should not be instantiable
    with pytest.raises(TypeError) as excinfo:
        StructuredDataset(
            root='/tmp',
            request=None,
            mip_tables=None,
            mip_table=None,
            start=None,
            end=None,
            logger=None,
            stream=None
        )

    # The error message should mention that we can't instantiate an abstract class
    assert "abstract" in str(excinfo.value).lower()


def test_module_imports_required_dependencies():
    """Test that importing the module doesn't raise ImportError for its dependencies."""
    import cdds.qc.plugins.base.dataset

    # If we got here, all imports in the module succeeded
    # Check that key dependencies are accessible in the module's namespace
    assert hasattr(cdds.qc.plugins.base.dataset, 're')
    assert hasattr(cdds.qc.plugins.base.dataset, 'os')
    assert hasattr(cdds.qc.plugins.base.dataset, 'ABCMeta')
    assert hasattr(cdds.qc.plugins.base.dataset, 'abstractmethod')
    assert hasattr(cdds.qc.plugins.base.dataset, 'OrderedDict')
