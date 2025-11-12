# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the filter_filesets function in cdds.deprecated.transfer.drs module.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def cmip6_config_file(tmp_path):
    """Create a minimal CMIP6 configuration file for testing."""
    config_file = tmp_path / "test_cmip6.cfg"
    config_content = """[CMIP6]
valid = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label
atomic = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label
name = variable|table_id|source_id|experiment_id|variant_label|grid
dataset_id = project|institute|source_id|experiment_id|table_id|variant_label
mass = project|institute|source_id|experiment_id|variant_label|table_id|grid
pattern = variable|table_id
local = activity_id|source_id|experiment_id|variant_label
sublocal = table_id

activity_id = CMIP
institute = MOHC
project = CMIP6

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def cfg(cmip6_config_file):
    """Create a Config object with CMIP6 configuration."""
    return config.Config(cmip6_config_file)


@pytest.fixture
def drs_builder(cfg):
    """Create a DataRefSyntax builder for CMIP6."""
    return drs.DataRefSyntax(cfg, "CMIP6")


class TestFilterFilesets:
    """Tests for filter_filesets function."""

    def test_filter_filesets_removes_non_matching_variables(self, cfg):
        """Test that filter_filesets removes variables not in the filter list."""
        # Create an atomic dataset collection
        collection = drs.AtomicDatasetCollection()

        # Create multiple DRS facet builders with different table_id and variable combinations
        builder1 = drs.DataRefSyntax(cfg, "CMIP6")
        builder1.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })

        builder2 = drs.DataRefSyntax(cfg, "CMIP6")
        builder2.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'pr',
            'grid': 'gn'
        })

        builder3 = drs.DataRefSyntax(cfg, "CMIP6")
        builder3.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Omon',
            'variable': 'tos',
            'grid': 'gn'
        })

        # Add to collection
        collection.add(builder1)
        collection.add(builder2)
        collection.add(builder3)

        # Verify all three are in the collection
        assert len(list(collection)) == 3

        # Filter to keep only Amon/tas and Omon/tos
        variables_to_keep = [('Amon', 'tas'), ('Omon', 'tos')]
        drs.filter_filesets(collection, variables_to_keep)

        # Check that only the specified variables remain
        remaining = list(collection)
        assert len(remaining) == 2

        # Verify the correct variables are kept
        variables_in_collection = [(fb.facets['table_id'], fb.facets['variable'])
                                   for fb in remaining]
        assert ('Amon', 'tas') in variables_in_collection
        assert ('Omon', 'tos') in variables_in_collection
        assert ('Amon', 'pr') not in variables_in_collection

    def test_filter_filesets_keeps_all_when_all_match(self, cfg):
        """Test that filter_filesets keeps all variables when all are in the filter list."""
        collection = drs.AtomicDatasetCollection()

        builder1 = drs.DataRefSyntax(cfg, "CMIP6")
        builder1.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })

        builder2 = drs.DataRefSyntax(cfg, "CMIP6")
        builder2.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'pr',
            'grid': 'gn'
        })

        collection.add(builder1)
        collection.add(builder2)

        # Keep all variables
        variables_to_keep = [('Amon', 'tas'), ('Amon', 'pr')]
        drs.filter_filesets(collection, variables_to_keep)

        # All should remain
        assert len(list(collection)) == 2

    def test_filter_filesets_removes_all_when_none_match(self, cfg):
        """Test that filter_filesets removes all variables when none are in the filter list."""
        collection = drs.AtomicDatasetCollection()

        builder1 = drs.DataRefSyntax(cfg, "CMIP6")
        builder1.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })

        builder2 = drs.DataRefSyntax(cfg, "CMIP6")
        builder2.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'pr',
            'grid': 'gn'
        })

        collection.add(builder1)
        collection.add(builder2)

        # Don't keep any of the variables
        variables_to_keep = [('Omon', 'tos')]
        drs.filter_filesets(collection, variables_to_keep)

        # All should be removed
        assert len(list(collection)) == 0

    def test_filter_filesets_empty_collection(self, cfg):
        """Test that filter_filesets handles empty collections gracefully."""
        collection = drs.AtomicDatasetCollection()

        variables_to_keep = [('Amon', 'tas')]
        # Should not raise any errors
        drs.filter_filesets(collection, variables_to_keep)

        assert len(list(collection)) == 0

    def test_filter_filesets_empty_filter_list(self, cfg):
        """Test that filter_filesets removes all when filter list is empty."""
        collection = drs.AtomicDatasetCollection()

        builder1 = drs.DataRefSyntax(cfg, "CMIP6")
        builder1.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })

        collection.add(builder1)

        # Empty filter list
        variables_to_keep = []
        drs.filter_filesets(collection, variables_to_keep)

        # All should be removed
        assert len(list(collection)) == 0

    def test_filter_filesets_logs_removed_datasets(self, cfg, caplog):
        """Test that filter_filesets logs when datasets are removed."""
        import logging
        caplog.set_level(logging.INFO)

        collection = drs.AtomicDatasetCollection()

        builder1 = drs.DataRefSyntax(cfg, "CMIP6")
        builder1.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })

        builder2 = drs.DataRefSyntax(cfg, "CMIP6")
        builder2.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'pr',
            'grid': 'gn'
        })

        collection.add(builder1)
        collection.add(builder2)

        # Filter to keep only tas
        variables_to_keep = [('Amon', 'tas')]
        drs.filter_filesets(collection, variables_to_keep)

        # Check that pr was logged as skipped
        assert 'not included in variables list' in caplog.text
        assert 'Amon/pr' in caplog.text

    def test_filter_filesets_multiple_datasets_same_experiment(self, cfg):
        """Test filtering with multiple datasets from the same experiment but different table_ids."""
        collection = drs.AtomicDatasetCollection()

        # Create datasets with same experiment but different table_id
        builder1 = drs.DataRefSyntax(cfg, "CMIP6")
        builder1.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })

        builder2 = drs.DataRefSyntax(cfg, "CMIP6")
        builder2.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'day',
            'variable': 'tas',
            'grid': 'gn'
        })

        builder3 = drs.DataRefSyntax(cfg, "CMIP6")
        builder3.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'pr',
            'grid': 'gn'
        })

        collection.add(builder1)
        collection.add(builder2)
        collection.add(builder3)

        # Keep only Amon/tas
        variables_to_keep = [('Amon', 'tas')]
        drs.filter_filesets(collection, variables_to_keep)

        remaining = list(collection)
        assert len(remaining) == 1
        assert remaining[0].facets['table_id'] == 'Amon'
        assert remaining[0].facets['variable'] == 'tas'

    def test_filter_filesets_preserves_files_in_atomic_dataset(self, cfg):
        """Test that filter_filesets preserves files in kept atomic datasets."""
        collection = drs.AtomicDatasetCollection()

        builder1 = drs.DataRefSyntax(cfg, "CMIP6")
        builder1.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })
        builder1.add_file('tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_195001-195012.nc')
        builder1.add_file('tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_195101-195112.nc')

        builder2 = drs.DataRefSyntax(cfg, "CMIP6")
        builder2.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'pr',
            'grid': 'gn'
        })
        builder2.add_file('pr_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_195001-195012.nc')

        collection.add(builder1)
        collection.add(builder2)

        # Keep only tas
        variables_to_keep = [('Amon', 'tas')]
        drs.filter_filesets(collection, variables_to_keep)

        remaining = list(collection)
        assert len(remaining) == 1
        # Check that the files are preserved
        assert len(remaining[0].files) == 2
        assert 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_195001-195012.nc' in remaining[0].files
        assert 'tas_Amon_HadGEM3-GC31-LL_historical_r1i1p1f1_gn_195101-195112.nc' in remaining[0].files

    def test_filter_filesets_different_dataset_ids(self, cfg):
        """Test filtering with datasets that have different dataset_ids."""
        collection = drs.AtomicDatasetCollection()

        # Create datasets with different experiments (different dataset_ids)
        builder1 = drs.DataRefSyntax(cfg, "CMIP6")
        builder1.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })

        builder2 = drs.DataRefSyntax(cfg, "CMIP6")
        builder2.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'ssp585',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })

        builder3 = drs.DataRefSyntax(cfg, "CMIP6")
        builder3.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'pr',
            'grid': 'gn'
        })

        collection.add(builder1)
        collection.add(builder2)
        collection.add(builder3)

        # Keep only Amon/tas - should keep both historical and ssp585
        variables_to_keep = [('Amon', 'tas')]
        drs.filter_filesets(collection, variables_to_keep)

        remaining = list(collection)
        assert len(remaining) == 2

        experiments = [fb.facets['experiment_id'] for fb in remaining]
        assert 'historical' in experiments
        assert 'ssp585' in experiments
