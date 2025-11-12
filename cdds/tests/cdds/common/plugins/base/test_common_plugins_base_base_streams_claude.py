"""
Tests for cdds.common.plugins.base.base_streams module.

This module tests:
- StreamIdentifier dataclass
- BaseStreamInfo abstract class
- BaseStreamStore abstract class
"""

import os
import pytest
import tempfile
import json
from abc import ABCMeta

from cdds.common.plugins.base.base_streams import (
    StreamIdentifier,
    BaseStreamInfo,
    BaseStreamStore,
)


class TestStreamIdentifier:
    """Test suite for StreamIdentifier dataclass."""

    def test_stream_identifier_creation_with_defaults(self):
        """Test StreamIdentifier can be created with default values."""
        stream_id = StreamIdentifier()

        assert stream_id.mip_table == ""
        assert stream_id.default_stream == ""
        assert stream_id.overrides == {}

    def test_stream_identifier_creation_with_values(self):
        """Test StreamIdentifier can be created with specific values."""
        stream_id = StreamIdentifier(
            mip_table="Amon",
            default_stream="ap5",
            overrides={"tas": "ap6"}
        )

        assert stream_id.mip_table == "Amon"
        assert stream_id.default_stream == "ap5"
        assert stream_id.overrides == {"tas": "ap6"}

    def test_add_overrides_adds_new_overrides(self):
        """Test add_overrides adds new override entries."""
        stream_id = StreamIdentifier(
            mip_table="Amon",
            default_stream="ap5"
        )

        new_overrides = {"tasmax": "ap6", "tasmin": "ap6"}
        stream_id.add_overrides(new_overrides)

        assert stream_id.overrides == {"tasmax": "ap6", "tasmin": "ap6"}

    def test_add_overrides_updates_existing_overrides(self):
        """Test add_overrides updates existing override entries."""
        stream_id = StreamIdentifier(
            mip_table="Amon",
            default_stream="ap5",
            overrides={"tas": "ap6"}
        )

        new_overrides = {"tas": "ap7", "pr": "ap8"}
        stream_id.add_overrides(new_overrides)

        assert stream_id.overrides["tas"] == "ap7"
        assert stream_id.overrides["pr"] == "ap8"

    def test_add_overrides_with_empty_dict(self):
        """Test add_overrides with empty dictionary doesn't change state."""
        stream_id = StreamIdentifier(
            mip_table="Amon",
            default_stream="ap5",
            overrides={"tas": "ap6"}
        )

        stream_id.add_overrides({})

        assert stream_id.overrides == {"tas": "ap6"}

    def test_get_stream_returns_default_when_no_variable(self):
        """Test get_stream returns default stream when variable is None."""
        stream_id = StreamIdentifier(
            mip_table="Amon",
            default_stream="ap5",
            overrides={"tas": "ap6"}
        )

        result = stream_id.get_stream()

        assert result == "ap5"

    def test_get_stream_returns_default_when_variable_is_none(self):
        """Test get_stream returns default stream when variable is explicitly None."""
        stream_id = StreamIdentifier(
            mip_table="Amon",
            default_stream="ap5",
            overrides={"tas": "ap6"}
        )

        result = stream_id.get_stream(None)

        assert result == "ap5"

    def test_get_stream_returns_override_when_variable_exists(self):
        """Test get_stream returns override stream when variable has an override."""
        stream_id = StreamIdentifier(
            mip_table="Amon",
            default_stream="ap5",
            overrides={"tas": "ap6", "pr": "ap7"}
        )

        result = stream_id.get_stream("tas")

        assert result == "ap6"

    def test_get_stream_returns_default_when_variable_not_in_overrides(self):
        """Test get_stream returns default when variable is not in overrides."""
        stream_id = StreamIdentifier(
            mip_table="Amon",
            default_stream="ap5",
            overrides={"tas": "ap6"}
        )

        result = stream_id.get_stream("pr")

        assert result == "ap5"

    def test_get_stream_with_empty_string_variable(self):
        """Test get_stream returns default when variable is empty string."""
        stream_id = StreamIdentifier(
            mip_table="Amon",
            default_stream="ap5",
            overrides={"tas": "ap6"}
        )

        result = stream_id.get_stream("")

        # Empty string is falsy, so should return default
        assert result == "ap5"


class TestBaseStreamInfo:
    """Test suite for BaseStreamInfo abstract class."""

    def test_base_stream_info_is_abstract(self):
        """Test that BaseStreamInfo uses ABCMeta metaclass."""
        assert isinstance(BaseStreamInfo, ABCMeta)

    def test_base_stream_info_can_be_instantiated_as_concrete_class(self):
        """Test that BaseStreamInfo can be instantiated (has no abstract methods)."""
        # BaseStreamInfo has no abstract methods, so it can be instantiated,
        # but will raise BaseException for nonexistent paths
        with pytest.raises(BaseException) as exc_info:
            BaseStreamInfo("/fake/path")

        assert "No stream config json file at path" in str(exc_info.value)

    def test_init_raises_exception_for_nonexistent_file(self):
        """Test __init__ raises BaseException when config file doesn't exist."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with pytest.raises(BaseException) as exc_info:
            ConcreteStreamInfo("/nonexistent/path/config.json")

        assert "No stream config json file at path" in str(exc_info.value)
        assert "/nonexistent/path/config.json" in str(exc_info.value)

    def test_init_loads_streams_from_valid_config(self):
        """Test __init__ loads streams from valid configuration file."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5",
                    "AERmon": "ap4"
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            # Test that streams were loaded by calling retrieve_stream_id
            stream, substream = stream_info.retrieve_stream_id("tas", "Amon")
            assert stream == "ap5"

    def test_load_streams_with_default_section_only(self):
        """Test _load_streams loads default streams correctly."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5",
                    "AERmon": "ap4",
                    "Omon": "onm"
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            # Verify all default streams are loaded
            stream1, _ = stream_info.retrieve_stream_id("", "Amon")
            stream2, _ = stream_info.retrieve_stream_id("", "AERmon")
            stream3, _ = stream_info.retrieve_stream_id("", "Omon")

            assert stream1 == "ap5"
            assert stream2 == "ap4"
            assert stream3 == "onm"

    def test_load_streams_with_overrides_section(self):
        """Test _load_streams loads override streams correctly."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5"
                },
                "overrides": {
                    "Amon": {
                        "tasmax": "ap6",
                        "tasmin": "ap6"
                    }
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            # Test default stream
            stream_default, _ = stream_info.retrieve_stream_id("tas", "Amon")
            assert stream_default == "ap5"

            # Test override streams
            stream_max, _ = stream_info.retrieve_stream_id("tasmax", "Amon")
            stream_min, _ = stream_info.retrieve_stream_id("tasmin", "Amon")
            assert stream_max == "ap6"
            assert stream_min == "ap6"

    def test_load_streams_with_overrides_without_default(self):
        """Test _load_streams creates stream identifier when override exists without default."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "overrides": {
                    "Amon": {
                        "tasmax": "ap6"
                    }
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            # Should create StreamIdentifier with empty default_stream
            stream, _ = stream_info.retrieve_stream_id("tasmax", "Amon")
            assert stream == "ap6"

    def test_load_streams_with_empty_config(self):
        """Test _load_streams handles empty configuration."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {}

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            # Should handle gracefully and return unknown
            stream, _ = stream_info.retrieve_stream_id("tas", "Amon")
            assert stream == "unknown"

    def test_retrieve_stream_id_with_simple_stream(self):
        """Test retrieve_stream_id with simple stream (no substream)."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5"
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

            assert stream == "ap5"
            assert substream is None

    def test_retrieve_stream_id_with_stream_and_substream(self):
        """Test retrieve_stream_id with stream that includes substream."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5/monthly"
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

            assert stream == "ap5"
            assert substream == "monthly"

    def test_retrieve_stream_id_with_hyphenated_substream(self):
        """Test retrieve_stream_id with substream containing hyphens."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5/sub-stream-1"
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            stream, substream = stream_info.retrieve_stream_id("tas", "Amon")

            assert stream == "ap5"
            assert substream == "sub-stream-1"

    def test_retrieve_stream_id_with_nonexistent_mip_table(self):
        """Test retrieve_stream_id returns unknown for nonexistent MIP table."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5"
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            stream, substream = stream_info.retrieve_stream_id("tas", "NonExistentTable")

            assert stream == "unknown"
            assert substream is None

    def test_retrieve_stream_id_uses_override_when_available(self):
        """Test retrieve_stream_id uses override stream when variable has one."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5"
                },
                "overrides": {
                    "Amon": {
                        "tasmax": "ap6/subdaily"
                    }
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            stream, substream = stream_info.retrieve_stream_id("tasmax", "Amon")

            assert stream == "ap6"
            assert substream == "subdaily"

    def test_retrieve_stream_id_with_none_variable(self):
        """Test retrieve_stream_id with None variable returns default stream."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5"
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            stream, substream = stream_info.retrieve_stream_id(None, "Amon")

            assert stream == "ap5"
            assert substream is None

    def test_retrieve_stream_id_with_empty_string_variable(self):
        """Test retrieve_stream_id with empty string variable returns default stream."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5"
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            stream, substream = stream_info.retrieve_stream_id("", "Amon")

            assert stream == "ap5"
            assert substream is None


class TestBaseStreamStore:
    """Test suite for BaseStreamStore abstract class."""

    def test_base_stream_store_is_abstract(self):
        """Test that BaseStreamStore uses ABCMeta metaclass."""
        assert isinstance(BaseStreamStore, ABCMeta)

    def test_cannot_instantiate_base_stream_store_directly(self):
        """Test that BaseStreamStore cannot be instantiated without concrete implementation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            with open(config_path, 'w') as f:
                json.dump({"default": {}}, f)

            class ConcreteStreamInfo(BaseStreamInfo):
                pass

            stream_info = ConcreteStreamInfo(config_path)

            with pytest.raises(TypeError) as exc_info:
                BaseStreamStore(stream_info)

            assert "Can't instantiate abstract class" in str(exc_info.value)

    def test_init_stores_stream_info(self):
        """Test __init__ stores the stream_info parameter."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            with open(config_path, 'w') as f:
                json.dump({"default": {}}, f)

            class ConcreteStreamInfo(BaseStreamInfo):
                pass

            class ConcreteStreamStore(BaseStreamStore):
                @classmethod
                def create_instance(cls):
                    return cls(None)

            stream_info = ConcreteStreamInfo(config_path)
            store = ConcreteStreamStore(stream_info)

            # Verify by calling get() which should return the stored stream_info
            assert store.get() is stream_info

    def test_get_returns_stream_info(self):
        """Test get() returns the stored BaseStreamInfo instance."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            with open(config_path, 'w') as f:
                json.dump({"default": {"Amon": "ap5"}}, f)

            class ConcreteStreamInfo(BaseStreamInfo):
                pass

            class ConcreteStreamStore(BaseStreamStore):
                @classmethod
                def create_instance(cls):
                    return cls(None)

            stream_info = ConcreteStreamInfo(config_path)
            store = ConcreteStreamStore(stream_info)

            result = store.get()

            assert isinstance(result, BaseStreamInfo)
            assert result is stream_info


class TestIntegration:
    """Integration tests for base_streams module."""

    def test_complete_workflow_with_multiple_mip_tables(self):
        """Test complete workflow with multiple MIP tables and overrides."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        class ConcreteStreamStore(BaseStreamStore):
            @classmethod
            def create_instance(cls):
                return cls(None)

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "Amon": "ap5",
                    "AERmon": "ap4",
                    "Omon": "onm",
                    "day": "ap6"
                },
                "overrides": {
                    "Amon": {
                        "tasmax": "ap6/subdaily",
                        "tasmin": "ap6/subdaily"
                    },
                    "AERmon": {
                        "tntrl": "apu"
                    }
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            # Create stream info
            stream_info = ConcreteStreamInfo(config_path)

            # Create store
            store = ConcreteStreamStore(stream_info)

            # Get stream info from store
            retrieved_info = store.get()

            # Test various scenarios
            # 1. Default stream for Amon
            stream, substream = retrieved_info.retrieve_stream_id("tas", "Amon")
            assert stream == "ap5"
            assert substream is None

            # 2. Override stream for Amon with substream
            stream, substream = retrieved_info.retrieve_stream_id("tasmax", "Amon")
            assert stream == "ap6"
            assert substream == "subdaily"

            # 3. Default stream for AERmon
            stream, substream = retrieved_info.retrieve_stream_id("ccn", "AERmon")
            assert stream == "ap4"
            assert substream is None

            # 4. Override stream for AERmon
            stream, substream = retrieved_info.retrieve_stream_id("tntrl", "AERmon")
            assert stream == "apu"
            assert substream is None

            # 5. Ocean stream
            stream, substream = retrieved_info.retrieve_stream_id("tos", "Omon")
            assert stream == "onm"
            assert substream is None

            # 6. Unknown MIP table
            stream, substream = retrieved_info.retrieve_stream_id("var", "UnknownTable")
            assert stream == "unknown"
            assert substream is None

    def test_stream_identifier_complex_updates(self):
        """Test StreamIdentifier with multiple override updates."""
        stream_id = StreamIdentifier(mip_table="Amon", default_stream="ap5")

        # First batch of overrides
        stream_id.add_overrides({"tas": "ap6", "pr": "ap7"})
        assert stream_id.get_stream("tas") == "ap6"
        assert stream_id.get_stream("pr") == "ap7"
        assert stream_id.get_stream("hus") == "ap5"  # Not overridden

        # Second batch updating existing and adding new
        stream_id.add_overrides({"tas": "ap8", "uas": "ap9"})
        assert stream_id.get_stream("tas") == "ap8"  # Updated
        assert stream_id.get_stream("pr") == "ap7"   # Still there
        assert stream_id.get_stream("uas") == "ap9"  # New
        assert stream_id.get_stream("hus") == "ap5"  # Still default

    def test_stream_info_with_complex_stream_patterns(self):
        """Test BaseStreamInfo with various stream/substream patterns."""
        class ConcreteStreamInfo(BaseStreamInfo):
            pass

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "streams.json")
            config_data = {
                "default": {
                    "simple": "stream1",
                    "with_sub": "stream2/sub1",
                    "with_hyphen": "stream3/sub-stream-2",
                    "with_underscore": "stream_4/sub_stream"
                }
            }

            with open(config_path, 'w') as f:
                json.dump(config_data, f)

            stream_info = ConcreteStreamInfo(config_path)

            # Test simple stream
            stream, substream = stream_info.retrieve_stream_id("var", "simple")
            assert stream == "stream1"
            assert substream is None

            # Test with substream
            stream, substream = stream_info.retrieve_stream_id("var", "with_sub")
            assert stream == "stream2"
            assert substream == "sub1"

            # Test with hyphenated substream
            stream, substream = stream_info.retrieve_stream_id("var", "with_hyphen")
            assert stream == "stream3"
            assert substream == "sub-stream-2"

            # Test with underscored names
            stream, substream = stream_info.retrieve_stream_id("var", "with_underscore")
            assert stream == "stream_4"
            assert substream == "sub_stream"
