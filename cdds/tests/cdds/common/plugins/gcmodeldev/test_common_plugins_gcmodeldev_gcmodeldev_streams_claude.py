"""
Tests for cdds.common.plugins.gcmodeldev.gcmodeldev_streams module.

This module tests the GCModelDev stream classes:
- GCModelDevStreamInfo: Class to store stream information for GCModelDev
- GCModelDevStreamStore: Singleton store for stream information
"""

import os
import pytest
import tempfile
import json

from cdds.common.plugins.gcmodeldev.gcmodeldev_streams import (
    GCModelDevStreamInfo,
    GCModelDevStreamStore,
)
from cdds.common.plugins.base.base_streams import BaseStreamInfo, BaseStreamStore


class TestGCModelDevStreamInfo:
    """Test suite for GCModelDevStreamInfo class."""

    def test_init_default_config_path(self):
        """Test initialization with default config path loads streams_config.json."""
        stream_info = GCModelDevStreamInfo()

        # Should load successfully and have streams from default config
        assert hasattr(stream_info, '_streams')
        assert 'Amon' in stream_info._streams
        assert 'Omon' in stream_info._streams

    def test_init_default_path_location(self):
        """Test that default config path points to correct location."""
        stream_info = GCModelDevStreamInfo()

        # Verify the expected streams from the default config are loaded
        assert stream_info._streams['Amon'].default_stream == 'ap6'
        assert stream_info._streams['Omon'].default_stream == 'onm'

    def test_init_with_custom_config_path(self):
        """Test initialization with custom config path."""
        # Create a temporary config file
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'custom_streams_config.json')
            custom_config = {
                "default": {
                    "CustomTable": "custom_stream"
                },
                "overrides": {
                    "CustomTable": {
                        "var1": "override_stream"
                    }
                }
            }

            with open(config_path, 'w') as f:
                json.dump(custom_config, f)

            # Initialize with custom config
            stream_info = GCModelDevStreamInfo(config_path)

            # Verify custom config was loaded
            assert 'CustomTable' in stream_info._streams
            assert stream_info._streams['CustomTable'].default_stream == 'custom_stream'
            assert stream_info._streams['CustomTable'].overrides['var1'] == 'override_stream'

    def test_init_with_nonexistent_config_raises_error(self):
        """Test that initialization with non-existent config path raises BaseException."""
        with pytest.raises(BaseException, match='No stream config json file at path'):
            GCModelDevStreamInfo('/nonexistent/path/config.json')

    def test_init_with_empty_string_uses_default(self):
        """Test that passing empty string uses default config path."""
        stream_info = GCModelDevStreamInfo('')

        # Should load default config
        assert 'Amon' in stream_info._streams
        assert stream_info._streams['Amon'].default_stream == 'ap6'

    def test_inherits_from_base_stream_info(self):
        """Test that GCModelDevStreamInfo inherits from BaseStreamInfo."""
        stream_info = GCModelDevStreamInfo()
        assert isinstance(stream_info, BaseStreamInfo)

    def test_retrieve_stream_id_for_default_stream(self):
        """Test retrieve_stream_id returns correct stream for MIP table."""
        stream_info = GCModelDevStreamInfo()

        # Test with Amon table (no variable specified, should use default)
        stream, substream = stream_info.retrieve_stream_id(None, 'Amon')
        assert stream == 'ap6'
        assert substream is None

    def test_retrieve_stream_id_for_omon_table(self):
        """Test retrieve_stream_id returns correct stream for Omon table."""
        stream_info = GCModelDevStreamInfo()

        stream, substream = stream_info.retrieve_stream_id(None, 'Omon')
        assert stream == 'onm'
        assert substream is None

    def test_retrieve_stream_id_for_unknown_table(self):
        """Test retrieve_stream_id returns 'unknown' for non-existent MIP table."""
        stream_info = GCModelDevStreamInfo()

        stream, substream = stream_info.retrieve_stream_id(None, 'NonExistentTable')
        assert stream == 'unknown'
        assert substream is None

    def test_retrieve_stream_id_with_variable_uses_default(self):
        """Test retrieve_stream_id with variable uses default when no override exists."""
        stream_info = GCModelDevStreamInfo()

        # Amon has no overrides in default config
        stream, substream = stream_info.retrieve_stream_id('tas', 'Amon')
        assert stream == 'ap6'
        assert substream is None

    def test_retrieve_stream_id_with_substream(self):
        """Test retrieve_stream_id correctly parses stream/substream format."""
        # Create config with stream/substream format
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'substream_config.json')
            config = {
                "default": {
                    "TestTable": "main_stream/sub_stream"
                },
                "overrides": {}
            }

            with open(config_path, 'w') as f:
                json.dump(config, f)

            stream_info = GCModelDevStreamInfo(config_path)
            stream, substream = stream_info.retrieve_stream_id(None, 'TestTable')

            assert stream == 'main_stream'
            assert substream == 'sub_stream'

    def test_retrieve_stream_id_with_override(self):
        """Test retrieve_stream_id uses override when variable is specified."""
        # Create config with overrides
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'override_config.json')
            config = {
                "default": {
                    "TestTable": "default_stream"
                },
                "overrides": {
                    "TestTable": {
                        "special_var": "override_stream"
                    }
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config, f)

            stream_info = GCModelDevStreamInfo(config_path)

            # Test default stream
            stream, substream = stream_info.retrieve_stream_id('normal_var', 'TestTable')
            assert stream == 'default_stream'

            # Test override stream
            stream, substream = stream_info.retrieve_stream_id('special_var', 'TestTable')
            assert stream == 'override_stream'

    def test_config_with_empty_overrides(self):
        """Test that config with empty overrides section works correctly."""
        stream_info = GCModelDevStreamInfo()

        # Default config has empty overrides
        # Should still work and return default streams
        stream, substream = stream_info.retrieve_stream_id('any_var', 'Amon')
        assert stream == 'ap6'

    def test_config_with_only_overrides_no_default(self):
        """Test that config with overrides but no default still creates stream identifiers."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'override_only_config.json')
            config = {
                "overrides": {
                    "TestTable": {
                        "var1": "stream1"
                    }
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config, f)

            stream_info = GCModelDevStreamInfo(config_path)

            # Should create stream identifier with no default but with overrides
            assert 'TestTable' in stream_info._streams
            stream, substream = stream_info.retrieve_stream_id('var1', 'TestTable')
            assert stream == 'stream1'


class TestGCModelDevStreamStore:
    """Test suite for GCModelDevStreamStore class."""

    def setup_method(self):
        """Clean singleton instance before each test."""
        from cdds.common.plugins.streams import StreamStore
        GCModelDevStreamStore.clean_instance()
        # Also clean the base class singleton
        StreamStore._instance = None

    def teardown_method(self):
        """Clean singleton instance after each test."""
        from cdds.common.plugins.streams import StreamStore
        GCModelDevStreamStore.clean_instance()
        # Also clean the base class singleton
        StreamStore._instance = None

    def test_init(self):
        """Test initialization of GCModelDevStreamStore."""
        store = GCModelDevStreamStore()

        # Should have stream_info attribute
        assert hasattr(store, '_stream_info')
        assert isinstance(store._stream_info, GCModelDevStreamInfo)

    def test_inherits_from_base_stream_store(self):
        """Test that GCModelDevStreamStore inherits from BaseStreamStore."""
        store = GCModelDevStreamStore()
        assert isinstance(store, BaseStreamStore)

    def test_create_instance(self):
        """Test create_instance class method creates a new instance."""
        store = GCModelDevStreamStore.create_instance()

        assert isinstance(store, GCModelDevStreamStore)
        assert isinstance(store._stream_info, GCModelDevStreamInfo)

    def test_create_instance_returns_new_instance_each_time(self):
        """Test that create_instance returns a new instance (not singleton behavior)."""
        # Note: create_instance should create new instance, not return singleton
        store1 = GCModelDevStreamStore.create_instance()
        GCModelDevStreamStore.clean_instance()  # Clean to allow new instance
        store2 = GCModelDevStreamStore.create_instance()

        # They should be different objects (create_instance doesn't implement singleton)
        assert store1 is not store2

    def test_singleton_pattern(self):
        """Test that StreamStore follows singleton pattern through instance() method."""
        # First call creates instance
        store1 = GCModelDevStreamStore.instance()
        # Second call returns same instance
        store2 = GCModelDevStreamStore.instance()

        assert store1 is store2

    def test_singleton_prevents_double_initialization(self):
        """Test that singleton pattern prevents double initialization through instance()."""
        # The singleton check happens in StreamStore.__init__() which checks StreamStore._instance
        # Import StreamStore to set its _instance
        from cdds.common.plugins.streams import StreamStore

        # First, create an instance and manually set it in the base class
        store1 = GCModelDevStreamStore()
        StreamStore._instance = store1

        # Now trying to create a new instance should raise
        with pytest.raises(Exception, match='Class is a singleton and can not initialised twice!'):
            store2 = GCModelDevStreamStore()

    def test_get_returns_stream_info(self):
        """Test get() method returns the stored stream information."""
        store = GCModelDevStreamStore()
        stream_info = store.get()

        assert isinstance(stream_info, GCModelDevStreamInfo)
        # Verify it's the same instance stored internally
        assert stream_info is store._stream_info

    def test_get_returns_functional_stream_info(self):
        """Test that stream_info returned by get() is functional."""
        store = GCModelDevStreamStore()
        stream_info = store.get()

        # Test that we can use it to retrieve stream IDs
        stream, substream = stream_info.retrieve_stream_id(None, 'Amon')
        assert stream == 'ap6'
        assert substream is None

    def test_clean_instance(self):
        """Test clean_instance allows creating a new singleton instance."""
        store1 = GCModelDevStreamStore()

        # Clean the instance
        GCModelDevStreamStore.clean_instance()

        # Should now be able to create a new instance
        store2 = GCModelDevStreamStore()
        assert store1 is not store2

    def test_instance_after_clean(self):
        """Test that instance() creates new singleton after clean_instance()."""
        store1 = GCModelDevStreamStore.instance()

        GCModelDevStreamStore.clean_instance()

        store2 = GCModelDevStreamStore.instance()
        assert store1 is not store2

    def test_stream_info_loads_default_config(self):
        """Test that stream_info in store loads the default GCModelDev config."""
        store = GCModelDevStreamStore()
        stream_info = store.get()

        # Verify it has the expected streams from default config
        stream, substream = stream_info.retrieve_stream_id(None, 'Amon')
        assert stream == 'ap6'

        stream, substream = stream_info.retrieve_stream_id(None, 'Omon')
        assert stream == 'onm'

    def test_store_has_logger(self):
        """Test that store has logger attribute from base class."""
        store = GCModelDevStreamStore()
        assert hasattr(store, '_logger')

    def test_multiple_get_calls_return_same_object(self):
        """Test that multiple calls to get() return the same stream_info object."""
        store = GCModelDevStreamStore()

        info1 = store.get()
        info2 = store.get()
        info3 = store.get()

        assert info1 is info2
        assert info2 is info3
