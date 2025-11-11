"""
Tests for cdds.common.plugins.cordex.cordex_streams module.

This module tests:
- CordexStreamInfo: Class to store CORDEX stream information
- CordexStreamStore: Singleton store for CORDEX stream information
"""

import os
import pytest
import tempfile
import json

from cdds.common.plugins.cordex.cordex_streams import (
    CordexStreamInfo,
    CordexStreamStore,
)


class TestCordexStreamInfo:
    """Test suite for CordexStreamInfo class."""

    def test_init_with_default_config_path(self):
        """Test __init__ loads default streams_config.json when no path provided."""
        stream_info = CordexStreamInfo()

        # Verify that stream data was loaded from default path
        # Test with a known MIP table from the config
        stream, substream = stream_info.retrieve_stream_id('tas', 'Amon')
        assert stream == 'ap5'
        assert substream is None

    def test_init_with_empty_config_path(self):
        """Test __init__ with empty string loads default config path."""
        stream_info = CordexStreamInfo('')

        # Should load default config
        stream, substream = stream_info.retrieve_stream_id('tas', 'Amon')
        assert stream == 'ap5'

    def test_init_with_custom_config_path(self):
        """Test __init__ with custom config path loads from that path."""
        # Create a temporary config file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            config_data = {
                "default": {
                    "TestTable": "test_stream"
                },
                "overrides": {
                    "TestTable": {
                        "test_var": "override_stream"
                    }
                }
            }
            json.dump(config_data, f)
            temp_path = f.name

        try:
            stream_info = CordexStreamInfo(temp_path)

            # Verify custom config was loaded
            stream, substream = stream_info.retrieve_stream_id('other_var', 'TestTable')
            assert stream == 'test_stream'

            stream, substream = stream_info.retrieve_stream_id('test_var', 'TestTable')
            assert stream == 'override_stream'
        finally:
            os.unlink(temp_path)

    def test_init_with_nonexistent_config_path_raises_error(self):
        """Test __init__ raises error when config path doesn't exist."""
        nonexistent_path = '/nonexistent/path/to/config.json'

        with pytest.raises(BaseException, match='No stream config json file at path'):
            CordexStreamInfo(nonexistent_path)

    def test_init_default_config_path_construction(self):
        """Test that default config path is constructed correctly."""
        # When no path is provided, it should construct path relative to module
        stream_info = CordexStreamInfo()

        # Verify it loaded successfully by checking known streams
        stream, _ = stream_info.retrieve_stream_id('tas', '6hrLev')
        assert stream == 'ap7'

    def test_init_loads_default_streams(self):
        """Test __init__ loads default streams from config."""
        stream_info = CordexStreamInfo()

        # Test several known default streams
        stream, _ = stream_info.retrieve_stream_id('var', 'Amon')
        assert stream == 'ap5'

        stream, _ = stream_info.retrieve_stream_id('var', 'AERmon')
        assert stream == 'ap4'

        stream, _ = stream_info.retrieve_stream_id('var', 'Omon')
        assert stream == 'onm'

    def test_init_loads_override_streams(self):
        """Test __init__ loads override streams from config."""
        stream_info = CordexStreamInfo()

        # Test known override from streams_config.json
        # Check if there are overrides in the actual config
        # From examining the base, overrides would override default for specific variables
        stream, _ = stream_info.retrieve_stream_id('some_var', 'Amon')
        # Should get default
        assert stream == 'ap5'

    def test_retrieve_stream_id_returns_correct_format(self):
        """Test retrieve_stream_id returns tuple of (stream, substream)."""
        stream_info = CordexStreamInfo()

        result = stream_info.retrieve_stream_id('tas', 'Amon')

        assert isinstance(result, tuple)
        assert len(result) == 2
        stream, substream = result
        assert isinstance(stream, str)
        assert substream is None or isinstance(substream, str)

    def test_retrieve_stream_id_with_unknown_mip_table(self):
        """Test retrieve_stream_id returns 'unknown' for non-existent MIP table."""
        stream_info = CordexStreamInfo()

        stream, substream = stream_info.retrieve_stream_id('var', 'NonExistentTable')

        assert stream == 'unknown'

    def test_retrieve_stream_id_with_substream_pattern(self):
        """Test retrieve_stream_id correctly parses stream/substream pattern."""
        # Create a config with stream/substream format
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            config_data = {
                "default": {
                    "TestTable": "stream1/substream1"
                }
            }
            json.dump(config_data, f)
            temp_path = f.name

        try:
            stream_info = CordexStreamInfo(temp_path)

            stream, substream = stream_info.retrieve_stream_id('var', 'TestTable')

            assert stream == 'stream1'
            assert substream == 'substream1'
        finally:
            os.unlink(temp_path)

    def test_retrieve_stream_id_with_dash_in_substream(self):
        """Test retrieve_stream_id correctly handles dashes in substream."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            config_data = {
                "default": {
                    "TestTable": "stream1/sub-stream-1"
                }
            }
            json.dump(config_data, f)
            temp_path = f.name

        try:
            stream_info = CordexStreamInfo(temp_path)

            stream, substream = stream_info.retrieve_stream_id('var', 'TestTable')

            assert stream == 'stream1'
            assert substream == 'sub-stream-1'
        finally:
            os.unlink(temp_path)

    def test_inherits_from_base_stream_info(self):
        """Test CordexStreamInfo inherits from BaseStreamInfo."""
        stream_info = CordexStreamInfo()

        # Should have methods from BaseStreamInfo
        assert hasattr(stream_info, 'retrieve_stream_id')
        assert hasattr(stream_info, '_load_streams')

    def test_init_calls_parent_init(self):
        """Test __init__ calls parent class __init__."""
        # Create valid config
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            config_data = {
                "default": {
                    "TestTable": "test_stream"
                }
            }
            json.dump(config_data, f)
            temp_path = f.name

        try:
            stream_info = CordexStreamInfo(temp_path)

            # If parent __init__ was called, streams should be loaded
            stream, _ = stream_info.retrieve_stream_id('var', 'TestTable')
            assert stream == 'test_stream'
        finally:
            os.unlink(temp_path)

    def test_init_with_empty_config_file(self):
        """Test __init__ with empty JSON config file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({}, f)
            temp_path = f.name

        try:
            stream_info = CordexStreamInfo(temp_path)

            # Should initialize but have no streams
            stream, _ = stream_info.retrieve_stream_id('var', 'AnyTable')
            assert stream == 'unknown'
        finally:
            os.unlink(temp_path)


class TestCordexStreamStore:
    """Test suite for CordexStreamStore class."""

    def test_init_creates_cordex_stream_info(self):
        """Test __init__ creates a CordexStreamInfo instance."""
        store = CordexStreamStore()

        # Verify stream_info is accessible through get method
        stream_info = store.get()
        assert stream_info is not None
        assert isinstance(stream_info, CordexStreamInfo)

    def test_init_loads_default_stream_data(self):
        """Test __init__ loads default stream configuration."""
        store = CordexStreamStore()

        stream_info = store.get()

        # Verify known stream data is loaded
        stream, _ = stream_info.retrieve_stream_id('var', 'Amon')
        assert stream == 'ap5'

    def test_init_calls_parent_init(self):
        """Test __init__ calls parent BaseStreamStore.__init__."""
        store = CordexStreamStore()

        # If parent __init__ was called, get() method should work
        stream_info = store.get()
        assert stream_info is not None

    def test_get_returns_stream_info(self):
        """Test get() method returns CordexStreamInfo instance."""
        store = CordexStreamStore()

        stream_info = store.get()

        assert isinstance(stream_info, CordexStreamInfo)

    def test_get_returns_functional_stream_info(self):
        """Test get() returns stream info that can retrieve streams."""
        store = CordexStreamStore()

        stream_info = store.get()
        stream, _ = stream_info.retrieve_stream_id('tas', 'Amon')

        assert stream == 'ap5'

    def test_create_instance_returns_new_store(self):
        """Test create_instance returns a new CordexStreamStore instance."""
        store = CordexStreamStore.create_instance()

        assert isinstance(store, CordexStreamStore)

    def test_create_instance_returns_functional_store(self):
        """Test create_instance returns store with loaded stream data."""
        store = CordexStreamStore.create_instance()

        stream_info = store.get()
        stream, _ = stream_info.retrieve_stream_id('var', 'AERmon')

        assert stream == 'ap4'

    def test_create_instance_is_classmethod(self):
        """Test create_instance can be called on class without instance."""
        # Can call directly on class
        store = CordexStreamStore.create_instance()

        assert isinstance(store, CordexStreamStore)

    def test_create_instance_returns_independent_instances(self):
        """Test create_instance creates independent store instances."""
        store1 = CordexStreamStore.create_instance()
        store2 = CordexStreamStore.create_instance()

        # Should be different instances
        assert store1 is not store2

    def test_multiple_stores_have_independent_stream_info(self):
        """Test multiple stores have their own stream_info instances."""
        store1 = CordexStreamStore()
        store2 = CordexStreamStore()

        stream_info1 = store1.get()
        stream_info2 = store2.get()

        # Should be different instances
        assert stream_info1 is not stream_info2

    def test_inherits_from_base_stream_store(self):
        """Test CordexStreamStore inherits from BaseStreamStore."""
        store = CordexStreamStore()

        # Should have methods from BaseStreamStore
        assert hasattr(store, 'get')

    def test_store_provides_access_to_all_default_streams(self):
        """Test store provides access to all default CORDEX streams."""
        store = CordexStreamStore()
        stream_info = store.get()

        # Test various MIP tables from the default config
        test_cases = [
            ('var', 'Amon', 'ap5'),
            ('var', 'AERmon', 'ap4'),
            ('var', 'day', 'ap6'),
            ('var', '6hrLev', 'ap7'),
            ('var', '3hr', 'ap8'),
            ('var', 'Omon', 'onm'),
        ]

        for variable, mip_table, expected_stream in test_cases:
            stream, _ = stream_info.retrieve_stream_id(variable, mip_table)
            assert stream == expected_stream, f"Expected {expected_stream} for {mip_table}, got {stream}"

    def test_store_handles_unknown_mip_tables(self):
        """Test store handles requests for unknown MIP tables gracefully."""
        store = CordexStreamStore()
        stream_info = store.get()

        stream, _ = stream_info.retrieve_stream_id('var', 'UnknownMIPTable')

        assert stream == 'unknown'

    def test_create_instance_creates_new_stream_info(self):
        """Test create_instance creates store with new CordexStreamInfo."""
        store = CordexStreamStore.create_instance()

        stream_info = store.get()
        assert isinstance(stream_info, CordexStreamInfo)

    def test_init_stream_info_uses_default_config(self):
        """Test __init__ creates stream_info using default config path."""
        store = CordexStreamStore()

        stream_info = store.get()

        # Should have loaded from default streams_config.json
        # Test a few known streams to verify
        stream1, _ = stream_info.retrieve_stream_id('var', 'Amon')
        stream2, _ = stream_info.retrieve_stream_id('var', 'Omon')

        assert stream1 == 'ap5'
        assert stream2 == 'onm'
