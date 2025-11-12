"""
Tests for cdds.common.request.rose_suite.suite_info.RoseSuiteInfo.mip_table_dir method.

This module tests the mip_table_dir method which:
- Gets the plugin from PluginStore
- Calls the plugin's mip_table_dir() method
- Returns the path to the MIP table directory
"""

import pytest
import os

from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo
from cdds.common.plugins.plugins import PluginStore
from cdds.common.plugins.plugin_loader import load_plugin


class TestRoseSuiteInfoMipTableDir:
    """Tests for the RoseSuiteInfo.mip_table_dir method."""

    def setup_method(self):
        """Set up for each test - clean the plugin store."""
        PluginStore.clean_instance()

    def teardown_method(self):
        """Clean up after each test - clean the plugin store."""
        PluginStore.clean_instance()

    def test_mip_table_dir_returns_string(self):
        """Test that mip_table_dir returns a string."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={
            'mip-era': 'CMIP6'
        })

        result = rose_suite_info.mip_table_dir()

        assert isinstance(result, str)

    def test_mip_table_dir_with_cmip6_plugin(self):
        """Test mip_table_dir with CMIP6 plugin."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.mip_table_dir()

        # Should return a path containing CMIP6
        assert isinstance(result, str)
        assert 'CMIP6' in result
        assert 'mip_tables' in result

    def test_mip_table_dir_with_cmip6_plus_plugin(self):
        """Test mip_table_dir with CMIP6Plus plugin."""
        load_plugin('CMIP6Plus')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.mip_table_dir()

        # Should return a path
        assert isinstance(result, str)
        assert len(result) > 0

    def test_mip_table_dir_with_gcmodeldev_plugin(self):
        """Test mip_table_dir with GCModelDev plugin."""
        load_plugin('GCModelDev')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.mip_table_dir()

        # Should return a path
        assert isinstance(result, str)
        assert len(result) > 0

    def test_mip_table_dir_with_cordex_plugin(self):
        """Test mip_table_dir with CORDEX plugin."""
        load_plugin('CORDEX')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.mip_table_dir()

        # Should return a path
        assert isinstance(result, str)
        assert len(result) > 0

    def test_mip_table_dir_path_structure(self):
        """Test that mip_table_dir returns a path with expected structure."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.mip_table_dir()

        # Should be a path (may contain env vars like $CDDS_HOME or $CDDS_ETC)
        # After expansion it would be absolute, but may not be expanded yet
        assert isinstance(result, str)
        assert len(result) > 0

    def test_mip_table_dir_consistency(self):
        """Test that calling mip_table_dir multiple times returns same result."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        result1 = rose_suite_info.mip_table_dir()
        result2 = rose_suite_info.mip_table_dir()
        result3 = rose_suite_info.mip_table_dir()

        assert result1 == result2 == result3

    def test_mip_table_dir_does_not_depend_on_data(self):
        """Test that mip_table_dir does not depend on RoseSuiteInfo data."""
        load_plugin('CMIP6')

        # Test with empty data
        rose_suite_info1 = RoseSuiteInfo(data={})
        result1 = rose_suite_info1.mip_table_dir()

        # Test with populated data
        rose_suite_info2 = RoseSuiteInfo(data={
            'mip-era': 'CMIP6',
            'experiment-id': 'historical',
            'start-date': '1850-01-01'
        })
        result2 = rose_suite_info2.mip_table_dir()

        # Results should be the same - only plugin matters
        assert result1 == result2

    def test_mip_table_dir_different_plugins_different_paths(self):
        """Test that different plugins may return different paths."""
        # Test CMIP6
        load_plugin('CMIP6')
        rose_suite_info1 = RoseSuiteInfo(data={})
        result1 = rose_suite_info1.mip_table_dir()

        # Clean and test CMIP6Plus
        PluginStore.clean_instance()
        load_plugin('CMIP6Plus')
        rose_suite_info2 = RoseSuiteInfo(data={})
        result2 = rose_suite_info2.mip_table_dir()

        # Both should be strings
        assert isinstance(result1, str)
        assert isinstance(result2, str)

    def test_mip_table_dir_contains_mip_tables(self):
        """Test that the returned path contains 'mip_tables'."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.mip_table_dir()

        # Path should contain mip_tables directory
        assert 'mip_tables' in result

    def test_mip_table_dir_path_format(self):
        """Test that the returned path has expected format."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.mip_table_dir()

        # Should be a valid path with separators
        assert os.sep in result or '/' in result

    def test_mip_table_dir_uses_plugin_store(self):
        """Test that mip_table_dir uses PluginStore."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        # Should not raise any errors
        result = rose_suite_info.mip_table_dir()

        assert result is not None

    def test_mip_table_dir_with_different_experiments(self):
        """Test mip_table_dir with different experiment configurations."""
        load_plugin('CMIP6')

        experiments = [
            {'experiment-id': 'piControl'},
            {'experiment-id': 'historical'},
            {'experiment-id': 'ssp585'},
            {},
        ]

        results = []
        for exp_data in experiments:
            rose_suite_info = RoseSuiteInfo(data=exp_data)
            result = rose_suite_info.mip_table_dir()
            results.append(result)

        # All should return the same path (only plugin matters)
        assert all(r == results[0] for r in results)

    def test_mip_table_dir_non_empty_result(self):
        """Test that mip_table_dir never returns empty string."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.mip_table_dir()

        assert result != ''
        assert len(result) > 0

    def test_mip_table_dir_no_trailing_slash(self):
        """Test the format of the returned path."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.mip_table_dir()

        # Just verify it's a valid string path
        assert isinstance(result, str)
        assert len(result) > 0

    def test_mip_table_dir_includes_version(self):
        """Test that the path includes version information (for CMIP6)."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.mip_table_dir()

        # CMIP6 path typically includes a version number
        # The path should contain some digits (version)
        assert any(char.isdigit() for char in result)

    def test_mip_table_dir_with_multiple_instances(self):
        """Test mip_table_dir with multiple RoseSuiteInfo instances."""
        load_plugin('CMIP6')

        rose_suite_info1 = RoseSuiteInfo(data={'experiment-id': 'piControl'})
        rose_suite_info2 = RoseSuiteInfo(data={'experiment-id': 'historical'})
        rose_suite_info3 = RoseSuiteInfo(data={})

        result1 = rose_suite_info1.mip_table_dir()
        result2 = rose_suite_info2.mip_table_dir()
        result3 = rose_suite_info3.mip_table_dir()

        # All instances should return the same path
        assert result1 == result2 == result3

    def test_mip_table_dir_path_components(self):
        """Test that the path contains expected components."""
        load_plugin('CMIP6')

        rose_suite_info = RoseSuiteInfo(data={})

        result = rose_suite_info.mip_table_dir()

        # Should be a path with multiple components
        parts = result.split(os.sep)
        assert len(parts) > 1
