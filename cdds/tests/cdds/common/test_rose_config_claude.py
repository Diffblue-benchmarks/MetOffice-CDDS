# (C) British Crown Copyright 2011-2025, Met Office.
# Please see LICENSE.md for license details.
"""Tests for cdds.common.rose_config module."""

import copy
import os
import pytest
import tempfile
from io import StringIO

from cdds.common.rose_config import (
    ConfigNode,
    ConfigNodeDiff,
    ConfigLoader,
    ConfigSyntaxError,
    load,
    sort_element,
    sort_settings,
    compare,
    CHAR_ASSIGN,
    CHAR_COMMENT,
    STATE_SECT_IGNORED,
)


class TestConfigNode:
    """Tests for ConfigNode class."""

    def test_init_defaults(self):
        """Test ConfigNode initialization with default values."""
        node = ConfigNode()
        assert node.value == {}
        assert node.state == ConfigNode.STATE_NORMAL
        assert node.comments == []

    def test_init_with_values(self):
        """Test ConfigNode initialization with custom values."""
        node = ConfigNode(value="test", state=ConfigNode.STATE_USER_IGNORED, comments=["comment"])
        assert node.value == "test"
        assert node.state == ConfigNode.STATE_USER_IGNORED
        assert node.comments == ["comment"]

    def test_repr(self):
        """Test ConfigNode string representation."""
        node = ConfigNode(value=42, state="!", comments=["test"])
        repr_str = repr(node)
        assert "value" in repr_str
        assert "42" in repr_str
        assert "state" in repr_str
        assert "comments" in repr_str

    def test_len(self):
        """Test __len__ method."""
        node = ConfigNode()
        assert len(node) == 0
        node.set(["foo"], "bar")
        assert len(node) == 1
        node.set(["baz"], "qux")
        assert len(node) == 2

    def test_getitem(self):
        """Test __getitem__ method."""
        node = ConfigNode()
        node.set(["foo"], "bar")
        child_node = node["foo"]
        assert isinstance(child_node, ConfigNode)
        assert child_node.value == "bar"

    def test_setitem(self):
        """Test __setitem__ method."""
        node = ConfigNode()
        new_node = ConfigNode(value="test")
        node["key"] = new_node
        assert node["key"] == new_node

    def test_delitem(self):
        """Test __delitem__ method."""
        node = ConfigNode()
        node.set(["foo"], "bar")
        assert "foo" in node.value
        del node["foo"]
        assert "foo" not in node.value

    def test_iter(self):
        """Test __iter__ method."""
        node = ConfigNode()
        node.set(["foo"], "bar")
        node.set(["baz"], "qux")
        keys = list(node)
        assert set(keys) == {"foo", "baz"}

    def test_iter_non_dict_value(self):
        """Test __iter__ with non-dict value."""
        node = ConfigNode(value="string")
        keys = list(node)
        assert keys == []

    def test_eq_same_instance(self):
        """Test __eq__ with same instance."""
        node = ConfigNode()
        assert node == node

    def test_eq_different_nodes(self):
        """Test __eq__ with different nodes."""
        node1 = ConfigNode()
        node1.set(["foo"], "bar")
        node2 = ConfigNode()
        node2.set(["foo"], "bar")
        assert node1 == node2

    def test_eq_different_values(self):
        """Test __eq__ with different values."""
        node1 = ConfigNode()
        node1.set(["foo"], "bar")
        node2 = ConfigNode()
        node2.set(["foo"], "different")
        assert node1 != node2

    def test_eq_with_none(self):
        """Test __eq__ with None."""
        node = ConfigNode()
        assert node != None

    def test_ne(self):
        """Test __ne__ method."""
        node1 = ConfigNode()
        node1.set(["foo"], "bar")
        node2 = ConfigNode()
        node2.set(["foo"], "different")
        assert node1 != node2

    def test_is_ignored_normal(self):
        """Test is_ignored with normal state."""
        node = ConfigNode()
        assert not node.is_ignored()

    def test_is_ignored_user_ignored(self):
        """Test is_ignored with user ignored state."""
        node = ConfigNode(state=ConfigNode.STATE_USER_IGNORED)
        assert node.is_ignored()

    def test_is_ignored_syst_ignored(self):
        """Test is_ignored with system ignored state."""
        node = ConfigNode(state=ConfigNode.STATE_SYST_IGNORED)
        assert node.is_ignored()

    def test_walk_basic(self):
        """Test walk method with basic hierarchy."""
        node = ConfigNode()
        node.set(["foo"], "Foo")
        node.set(["bar"], "Bar")
        keys_list = [keys for keys, sub_node in node.walk()]
        assert ["", "foo"] in keys_list or ["foo"] in keys_list
        assert ["", "bar"] in keys_list or ["bar"] in keys_list

    def test_walk_nested(self):
        """Test walk method with nested hierarchy."""
        node = ConfigNode()
        node.set(["foo", "bar"], "Bar")
        node.set(["foo", "baz"], "Baz")
        keys_list = [keys for keys, sub_node in node.walk()]
        assert ["foo"] in keys_list
        assert ["foo", "bar"] in keys_list
        assert ["foo", "baz"] in keys_list

    def test_walk_with_keys(self):
        """Test walk method starting from specific keys."""
        node = ConfigNode()
        node.set(["foo", "bar"], "Bar")
        node.set(["foo", "baz"], "Baz")
        keys_list = [keys for keys, sub_node in node.walk(keys=["foo"])]
        assert ["foo", "bar"] in keys_list
        assert ["foo", "baz"] in keys_list
        assert ["foo"] not in keys_list

    def test_walk_no_ignore(self):
        """Test walk method with no_ignore flag."""
        node = ConfigNode()
        node.set(["foo"], "Foo")
        node.set(["bar"], "Bar", state=ConfigNode.STATE_USER_IGNORED)
        keys_list = [keys for keys, sub_node in node.walk(no_ignore=True)]
        # bar should be filtered out
        assert any("bar" in keys for keys in keys_list) == False

    def test_walk_invalid_keys(self):
        """Test walk with invalid/non-existent keys."""
        node = ConfigNode()
        node.set(["foo"], "bar")
        keys_list = [keys for keys, sub_node in node.walk(keys=["invalid"])]
        assert keys_list == []

    def test_get_no_keys(self):
        """Test get method without keys."""
        node = ConfigNode(value=42)
        result = node.get()
        assert result is node

    def test_get_with_keys(self):
        """Test get method with keys."""
        node = ConfigNode()
        node.set(["foo", "bar"], "Bar")
        result = node.get(["foo", "bar"])
        assert result.value == "Bar"

    def test_get_nonexistent(self):
        """Test get method with non-existent keys."""
        node = ConfigNode()
        result = node.get(["nonexistent"])
        assert result is None

    def test_get_no_ignore(self):
        """Test get method with no_ignore flag."""
        node = ConfigNode()
        node.set(["foo"], "bar", state=ConfigNode.STATE_USER_IGNORED)
        result = node.get(["foo"], no_ignore=True)
        assert result is None

    def test_get_with_empty_string_in_keys(self):
        """Test get method with empty string in keys."""
        node = ConfigNode()
        node.set(["foo"], "bar")
        result = node.get(["", "foo"])
        assert result.value == "bar"

    def test_get_filter_no_ignore_false(self):
        """Test get_filter with no_ignore=False."""
        node = ConfigNode(value=42, state=ConfigNode.STATE_USER_IGNORED)
        result = node.get_filter(False)
        assert result is node

    def test_get_filter_no_ignore_true_normal(self):
        """Test get_filter with no_ignore=True on normal node."""
        node = ConfigNode(value=42)
        result = node.get_filter(True)
        assert result is node

    def test_get_filter_no_ignore_true_ignored(self):
        """Test get_filter with no_ignore=True on ignored node."""
        node = ConfigNode(value=42, state=ConfigNode.STATE_USER_IGNORED)
        result = node.get_filter(True)
        assert result is None

    def test_get_value_no_keys(self):
        """Test get_value without keys."""
        node = ConfigNode()
        node.set(["foo"], "bar")
        value = node.get_value()
        assert isinstance(value, dict)
        assert "foo" in value

    def test_get_value_with_keys(self):
        """Test get_value with keys."""
        node = ConfigNode()
        node.set(["foo", "bar"], "Bar")
        value = node.get_value(["foo", "bar"])
        assert value == "Bar"

    def test_get_value_nonexistent_with_default(self):
        """Test get_value with non-existent keys and default."""
        node = ConfigNode()
        value = node.get_value(["nonexistent"], default="default_value")
        assert value == "default_value"

    def test_set_simple(self):
        """Test set method with simple key."""
        node = ConfigNode()
        node.set(["foo"], "bar")
        assert node.get_value(["foo"]) == "bar"

    def test_set_nested(self):
        """Test set method with nested keys."""
        node = ConfigNode()
        node.set(["foo", "bar", "baz"], "value")
        assert node.get_value(["foo", "bar", "baz"]) == "value"

    def test_set_with_state(self):
        """Test set method with state."""
        node = ConfigNode()
        node.set(["foo"], "bar", state=ConfigNode.STATE_USER_IGNORED)
        result = node.get(["foo"])
        assert result.state == ConfigNode.STATE_USER_IGNORED

    def test_set_with_comments(self):
        """Test set method with comments."""
        node = ConfigNode()
        node.set(["foo"], "bar", comments=["comment1", "comment2"])
        result = node.get(["foo"])
        assert result.comments == ["comment1", "comment2"]

    def test_set_no_keys(self):
        """Test set method without keys returns self."""
        node = ConfigNode()
        result = node.set()
        assert result is node

    def test_set_empty_string_key(self):
        """Test set method with empty string in keys."""
        node = ConfigNode()
        node.set([""], "value")
        # Empty string keys should be skipped
        assert node.value == "value"

    def test_set_overwrites_non_dict_value(self):
        """Test set method overwrites non-dict value when needed."""
        node = ConfigNode()
        node.set(["foo"], "bar")
        node.set(["foo", "nested"], "value")
        # foo should now be a dict containing nested
        result = node.get(["foo", "nested"])
        assert result.value == "value"

    def test_unset_valid_key(self):
        """Test unset method with valid key."""
        node = ConfigNode()
        node.set(["foo"], "bar")
        removed = node.unset(["foo"])
        assert removed.value == "bar"
        assert node.get(["foo"]) is None

    def test_unset_no_keys(self):
        """Test unset method without keys."""
        node = ConfigNode()
        result = node.unset(None)
        assert result is None

    def test_unset_nonexistent_key(self):
        """Test unset method with non-existent key."""
        node = ConfigNode()
        result = node.unset(["nonexistent"])
        assert result is None

    def test_unset_nested_key(self):
        """Test unset method with nested key."""
        node = ConfigNode()
        node.set(["foo", "bar"], "baz")
        removed = node.unset(["foo", "bar"])
        assert removed.value == "baz"
        assert node.get(["foo", "bar"]) is None

    def test_add_with_diff(self):
        """Test add method with ConfigNodeDiff."""
        node = ConfigNode()
        node.set(["foo"], "bar")

        diff = ConfigNodeDiff()
        diff.set_added_setting(["baz"], ("Baz", "", []))

        node.add(diff)
        assert node.get_value(["baz"]) == "Baz"

    def test_add_with_modified_setting(self):
        """Test add method with modified setting in diff."""
        node = ConfigNode()
        node.set(["foo"], "bar")

        diff = ConfigNodeDiff()
        diff.set_modified_setting(["foo"], ("bar", "", []), ("new_bar", "", []))

        node.add(diff)
        assert node.get_value(["foo"]) == "new_bar"

    def test_add_with_removed_setting(self):
        """Test add method with removed setting in diff."""
        node = ConfigNode()
        node.set(["foo"], "bar")

        diff = ConfigNodeDiff()
        diff.set_removed_setting(["foo"], ("bar", "", []))

        node.add(diff)
        assert node.get(["foo"]) is None

    def test_add_operator_with_config_node(self):
        """Test __add__ operator with another ConfigNode."""
        node1 = ConfigNode()
        node1.set(["foo"], "Foo")

        node2 = ConfigNode()
        node2.set(["bar"], "Bar")

        result = node1 + node2
        assert result.get_value(["", "foo"]) == "Foo" or result.get_value(["foo"]) == "Foo"
        assert result.get_value(["", "bar"]) == "Bar" or result.get_value(["bar"]) == "Bar"

    def test_add_operator_with_diff(self):
        """Test __add__ operator with ConfigNodeDiff."""
        node = ConfigNode()
        node.set(["foo"], "Foo")

        diff = ConfigNodeDiff()
        diff.set_added_setting(["bar"], ("Bar", "", []))

        result = node + diff
        assert result.get_value(["", "bar"]) == "Bar" or result.get_value(["bar"]) == "Bar"

    def test_sub_operator(self):
        """Test __sub__ operator."""
        node1 = ConfigNode()
        node1.set(["foo"], "Foo")

        node2 = ConfigNode()
        node2.set(["bar"], "Bar")

        diff = node1 - node2
        assert isinstance(diff, ConfigNodeDiff)

    def test_getstate(self):
        """Test __getstate__ method."""
        node = ConfigNode(value="test", state="!", comments=["comment"])
        state = node.__getstate__()
        assert state["value"] == "test"
        assert state["state"] == "!"
        assert state["comments"] == ["comment"]

    def test_setstate(self):
        """Test __setstate__ method."""
        node = ConfigNode()
        state = {"value": "test", "state": "!", "comments": ["comment"]}
        node.__setstate__(state)
        assert node.value == "test"
        assert node.state == "!"
        assert node.comments == ["comment"]

    def test_deepcopy(self):
        """Test that ConfigNode can be deep copied."""
        node = ConfigNode()
        node.set(["foo", "bar"], "baz")
        copied = copy.deepcopy(node)
        assert copied == node
        assert copied is not node
        # Modify copied and ensure original is unchanged
        copied.set(["foo", "bar"], "modified")
        assert node.get_value(["foo", "bar"]) == "baz"


class TestConfigNodeDiff:
    """Tests for ConfigNodeDiff class."""

    def test_init(self):
        """Test ConfigNodeDiff initialization."""
        diff = ConfigNodeDiff()
        assert diff._data[ConfigNodeDiff.KEY_ADDED] == {}
        assert diff._data[ConfigNodeDiff.KEY_MODIFIED] == {}
        assert diff._data[ConfigNodeDiff.KEY_REMOVED] == {}

    def test_set_added_setting(self):
        """Test set_added_setting method."""
        diff = ConfigNodeDiff()
        diff.set_added_setting(["foo"], ("Foo", "", []))
        added = diff.get_added()
        assert len(added) == 1
        assert added[0] == (("foo",), ("Foo", "", []))

    def test_set_modified_setting(self):
        """Test set_modified_setting method."""
        diff = ConfigNodeDiff()
        diff.set_modified_setting(["foo"], ("old", "", []), ("new", "", []))
        modified = diff.get_modified()
        assert len(modified) == 1
        assert modified[0] == (("foo",), (("old", "", []), ("new", "", [])))

    def test_set_removed_setting(self):
        """Test set_removed_setting method."""
        diff = ConfigNodeDiff()
        diff.set_removed_setting(["foo"], ("Foo", "", []))
        removed = diff.get_removed()
        assert len(removed) == 1
        assert removed[0] == (("foo",), ("Foo", "", []))

    def test_get_added(self):
        """Test get_added returns sorted list."""
        diff = ConfigNodeDiff()
        diff.set_added_setting(["zzz"], ("Z", "", []))
        diff.set_added_setting(["aaa"], ("A", "", []))
        added = diff.get_added()
        assert added[0][0] == ("aaa",)
        assert added[1][0] == ("zzz",)

    def test_get_modified(self):
        """Test get_modified returns sorted list."""
        diff = ConfigNodeDiff()
        diff.set_modified_setting(["zzz"], ("Z", "", []), ("ZZZ", "", []))
        diff.set_modified_setting(["aaa"], ("A", "", []), ("AAA", "", []))
        modified = diff.get_modified()
        assert modified[0][0] == ("aaa",)
        assert modified[1][0] == ("zzz",)

    def test_get_removed(self):
        """Test get_removed returns sorted list."""
        diff = ConfigNodeDiff()
        diff.set_removed_setting(["zzz"], ("Z", "", []))
        diff.set_removed_setting(["aaa"], ("A", "", []))
        removed = diff.get_removed()
        assert removed[0][0] == ("aaa",)
        assert removed[1][0] == ("zzz",)

    def test_get_all_keys(self):
        """Test get_all_keys method."""
        diff = ConfigNodeDiff()
        diff.set_added_setting(["foo"], ("Foo", "", []))
        diff.set_modified_setting(["bar"], ("old", "", []), ("new", "", []))
        diff.set_removed_setting(["baz"], ("Baz", "", []))
        all_keys = diff.get_all_keys()
        assert set(all_keys) == {("foo",), ("bar",), ("baz",)}

    def test_get_reversed(self):
        """Test get_reversed method."""
        diff = ConfigNodeDiff()
        diff.set_added_setting(["foo"], ("Foo", "", []))
        diff.set_removed_setting(["bar"], ("Bar", "", []))
        diff.set_modified_setting(["baz"], ("old", "", []), ("new", "", []))

        reversed_diff = diff.get_reversed()

        # Added becomes removed
        assert reversed_diff.get_removed()[0][0] == ("foo",)
        # Removed becomes added
        assert reversed_diff.get_added()[0][0] == ("bar",)
        # Modified gets reversed
        modified = reversed_diff.get_modified()
        assert modified[0][1] == (("new", "", []), ("old", "", []))

    def test_delete_removed(self):
        """Test delete_removed method."""
        diff = ConfigNodeDiff()
        diff.set_removed_setting(["foo"], ("Foo", "", []))
        diff.set_removed_setting(["bar"], ("Bar", "", []))
        assert len(diff.get_removed()) == 2

        diff.delete_removed()
        assert len(diff.get_removed()) == 0

    def test_set_from_configs_added(self):
        """Test set_from_configs with added settings."""
        node1 = ConfigNode()
        node1.set(["foo"], "Foo")

        node2 = ConfigNode()
        node2.set(["foo"], "Foo")
        node2.set(["bar"], "Bar")

        diff = ConfigNodeDiff()
        diff.set_from_configs(node1, node2)

        added = diff.get_added()
        assert len(added) == 1
        # bar was added
        assert any("bar" in keys for keys, _ in added)

    def test_set_from_configs_removed(self):
        """Test set_from_configs with removed settings."""
        node1 = ConfigNode()
        node1.set(["foo"], "Foo")
        node1.set(["bar"], "Bar")

        node2 = ConfigNode()
        node2.set(["foo"], "Foo")

        diff = ConfigNodeDiff()
        diff.set_from_configs(node1, node2)

        removed = diff.get_removed()
        assert len(removed) == 1
        # bar was removed
        assert any("bar" in keys for keys, _ in removed)

    def test_set_from_configs_modified(self):
        """Test set_from_configs with modified settings."""
        node1 = ConfigNode()
        node1.set(["foo"], "old_value")

        node2 = ConfigNode()
        node2.set(["foo"], "new_value")

        diff = ConfigNodeDiff()
        diff.set_from_configs(node1, node2)

        modified = diff.get_modified()
        assert len(modified) == 1
        assert modified[0][1] == (("old_value", "", []), ("new_value", "", []))

    def test_get_as_opt_config(self):
        """Test get_as_opt_config method."""
        diff = ConfigNodeDiff()
        diff.set_added_setting(["foo"], ("Foo", "", []))
        diff.set_removed_setting(["bar"], ("Bar", "", []))

        opt_config = diff.get_as_opt_config()

        # Added settings should be present
        assert opt_config.get_value(["", "foo"]) == "Foo" or opt_config.get_value(["foo"]) == "Foo"
        # Removed settings should be marked as user ignored
        bar_node = opt_config.get(["", "bar"]) or opt_config.get(["bar"])
        assert bar_node is not None
        assert bar_node.state == ConfigNode.STATE_USER_IGNORED


class TestConfigLoader:
    """Tests for ConfigLoader class."""

    def test_init_defaults(self):
        """Test ConfigLoader initialization with defaults."""
        loader = ConfigLoader()
        assert loader.char_assign == CHAR_ASSIGN
        assert loader.char_comment == CHAR_COMMENT

    def test_init_custom_chars(self):
        """Test ConfigLoader initialization with custom characters."""
        loader = ConfigLoader(char_assign=":", char_comment=";")
        assert loader.char_assign == ":"
        assert loader.char_comment == ";"

    def test_load_simple_config(self):
        """Test loading a simple config."""
        config_text = "[section]\nkey=value\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            node = loader.load(temp_file)
            assert node.get_value(["section", "key"]) == "value"
        finally:
            os.unlink(temp_file)

    def test_load_with_comments(self):
        """Test loading config with comments."""
        config_text = "# This is a comment\n[section]\nkey=value\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            node = loader.load(temp_file)
            # Comments at the top level are stored in the root node
            assert len(node.comments) > 0
        finally:
            os.unlink(temp_file)

    def test_load_with_ignored_section(self):
        """Test loading config with ignored section."""
        config_text = "[!section]\nkey=value\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            node = loader.load(temp_file)
            section_node = node.get(["section"])
            assert section_node.state == ConfigNode.STATE_USER_IGNORED
        finally:
            os.unlink(temp_file)

    def test_load_with_ignored_option(self):
        """Test loading config with ignored option."""
        config_text = "[section]\n!key=value\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            node = loader.load(temp_file)
            option_node = node.get(["section", "key"])
            assert option_node.state == ConfigNode.STATE_USER_IGNORED
        finally:
            os.unlink(temp_file)

    def test_load_multiline_value(self):
        """Test loading config with multiline value."""
        config_text = "[section]\nkey=line1\n    =line2\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            node = loader.load(temp_file)
            value = node.get_value(["section", "key"])
            assert "line1" in value
            assert "line2" in value
        finally:
            os.unlink(temp_file)

    def test_load_from_file_handle(self):
        """Test loading from file handle."""
        config_text = "[section]\nkey=value\n"
        handle = StringIO(config_text)

        loader = ConfigLoader()
        node = loader.load(handle)
        assert node.get_value(["section", "key"]) == "value"

    def test_load_from_list_defines(self):
        """Test loading from list of defines."""
        defines = ["[section]key=value", "[section]key2=value2"]

        loader = ConfigLoader()
        node = loader.load(defines)
        assert node.get_value(["section", "key"]) == "value"
        assert node.get_value(["section", "key2"]) == "value2"

    def test_load_empty_section(self):
        """Test loading empty section."""
        config_text = "[]\nkey=value\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            node = loader.load(temp_file)
            # Empty section should place items at root
            assert node.get_value(["key"]) == "value"
        finally:
            os.unlink(temp_file)

    def test_load_bad_syntax(self):
        """Test loading config with bad syntax."""
        config_text = "this is not valid syntax\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            with pytest.raises(ConfigSyntaxError) as exc_info:
                loader.load(temp_file)
            assert exc_info.value.code == ConfigSyntaxError.BAD_SYNTAX
        finally:
            os.unlink(temp_file)

    def test_load_bad_section_char(self):
        """Test loading config with bad character in section."""
        config_text = "[section[nested]]\nkey=value\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            with pytest.raises(ConfigSyntaxError) as exc_info:
                loader.load(temp_file)
            assert exc_info.value.code == ConfigSyntaxError.BAD_CHAR
        finally:
            os.unlink(temp_file)

    def test_can_miss_opt_conf_key_valid(self):
        """Test can_miss_opt_conf_key with valid parenthesized key."""
        result = ConfigLoader.can_miss_opt_conf_key("(optional)")
        assert result == "optional"

    def test_can_miss_opt_conf_key_invalid(self):
        """Test can_miss_opt_conf_key with non-parenthesized key."""
        result = ConfigLoader.can_miss_opt_conf_key("required")
        assert result is None

    def test_load_with_opts_no_opts(self):
        """Test load_with_opts when no opts are present."""
        config_text = "[section]\nkey=value\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            node = loader.load_with_opts(temp_file)
            assert node.get_value(["section", "key"]) == "value"
        finally:
            os.unlink(temp_file)

    def test_load_with_opts_with_config_map(self):
        """Test load_with_opts with return_config_map=True."""
        config_text = "[section]\nkey=value\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            node, config_map = loader.load_with_opts(temp_file, return_config_map=True)
            assert node.get_value(["section", "key"]) == "value"
            assert None in config_map
            assert config_map[None].get_value(["section", "key"]) == "value"
        finally:
            os.unlink(temp_file)

    def test_comment_strip(self):
        """Test _comment_strip method."""
        result = ConfigLoader._comment_strip("# This is a comment  ")
        # _comment_strip only removes the comment character, not all whitespace
        assert result == " This is a comment"

    def test_check_section_value_with_env_var(self):
        """Test _check_section_value with environment variable syntax."""
        result = ConfigLoader._check_section_value("section:${VAR}/path")
        assert result == -1  # Should not check env var syntax

    def test_check_section_value_valid_curly_braces(self):
        """Test _check_section_value with valid curly braces."""
        result = ConfigLoader._check_section_value("section:{value}")
        assert result == -1

    def test_check_section_value_invalid_curly_braces(self):
        """Test _check_section_value with invalid curly braces."""
        result = ConfigLoader._check_section_value("section:}value")
        assert result > -1

    def test_check_section_value_valid_parens(self):
        """Test _check_section_value with valid parentheses."""
        result = ConfigLoader._check_section_value("section:(value)")
        assert result == -1

    def test_check_section_value_invalid_parens(self):
        """Test _check_section_value with invalid parentheses."""
        result = ConfigLoader._check_section_value("section:)value")
        assert result > -1

    def test_check_section_value_wrong_order(self):
        """Test _check_section_value with wrong order of braces."""
        result = ConfigLoader._check_section_value("section:(value){other}")
        assert result > -1


class TestConfigSyntaxError:
    """Tests for ConfigSyntaxError class."""

    def test_init(self):
        """Test ConfigSyntaxError initialization."""
        error = ConfigSyntaxError(
            ConfigSyntaxError.BAD_CHAR,
            "test.conf",
            10,
            5,
            "test line\n"
        )
        assert error.code == ConfigSyntaxError.BAD_CHAR
        assert error.file_name == "test.conf"
        assert error.line_num == 10
        assert error.col_num == 5
        assert error.line == "test line\n"

    def test_str(self):
        """Test ConfigSyntaxError string representation."""
        error = ConfigSyntaxError(
            ConfigSyntaxError.BAD_SYNTAX,
            "test.conf",
            10,
            5,
            "test line"
        )
        error_str = str(error)
        assert "test.conf" in error_str
        assert "10" in error_str
        assert "test line" in error_str
        assert "^" in error_str  # Should have caret pointer

    def test_bad_char_message(self):
        """Test BAD_CHAR error message."""
        error = ConfigSyntaxError(
            ConfigSyntaxError.BAD_CHAR,
            "test.conf",
            1,
            0,
            "line"
        )
        error_str = str(error)
        assert ConfigSyntaxError.MESSAGES[ConfigSyntaxError.BAD_CHAR] in error_str

    def test_bad_syntax_message(self):
        """Test BAD_SYNTAX error message."""
        error = ConfigSyntaxError(
            ConfigSyntaxError.BAD_SYNTAX,
            "test.conf",
            1,
            0,
            "line"
        )
        error_str = str(error)
        assert ConfigSyntaxError.MESSAGES[ConfigSyntaxError.BAD_SYNTAX] in error_str


class TestModuleFunctions:
    """Tests for module-level functions."""

    def test_load_function(self):
        """Test module-level load function."""
        config_text = "[section]\nkey=value\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            node = load(temp_file)
            assert node.get_value(["section", "key"]) == "value"
        finally:
            os.unlink(temp_file)

    def test_compare_equal(self):
        """Test compare function with equal values."""
        assert compare(5, 5) == 0

    def test_compare_less_than(self):
        """Test compare function with less than."""
        assert compare(3, 5) == -1

    def test_compare_greater_than(self):
        """Test compare function with greater than."""
        assert compare(5, 3) == 1

    def test_compare_strings(self):
        """Test compare function with strings."""
        assert compare("a", "b") == -1
        assert compare("b", "a") == 1
        assert compare("a", "a") == 0

    def test_sort_element_both_digits(self):
        """Test sort_element with both elements as digits."""
        assert sort_element("5", "10") == -1
        assert sort_element("10", "5") == 1
        assert sort_element("5", "5") == 0

    def test_sort_element_first_digit(self):
        """Test sort_element with first element as digit."""
        assert sort_element("5", "abc") == -1

    def test_sort_element_second_digit(self):
        """Test sort_element with second element as digit."""
        assert sort_element("abc", "5") == 1

    def test_sort_element_both_strings(self):
        """Test sort_element with both elements as strings."""
        assert sort_element("abc", "xyz") == -1
        assert sort_element("xyz", "abc") == 1
        assert sort_element("abc", "abc") == 0

    def test_sort_settings_non_strings(self):
        """Test sort_settings with non-string values."""
        assert sort_settings(5, 10) == -1
        assert sort_settings(10, 5) == 1
        assert sort_settings(5, 5) == 0

    def test_sort_settings_simple_strings(self):
        """Test sort_settings with simple strings."""
        assert sort_settings("abc", "xyz") == -1
        assert sort_settings("xyz", "abc") == 1

    def test_sort_settings_with_elements(self):
        """Test sort_settings with element pattern."""
        # Pattern: text(number)
        assert sort_settings("foo(1)", "foo(2)") == -1
        assert sort_settings("foo(10)", "foo(2)") == 1
        assert sort_settings("foo(5)", "foo(5)") == 0

    def test_sort_settings_different_text_parts(self):
        """Test sort_settings with different text parts."""
        assert sort_settings("abc(1)", "xyz(1)") == -1
        assert sort_settings("xyz(1)", "abc(1)") == 1

    def test_sort_settings_no_element_pattern(self):
        """Test sort_settings without element pattern."""
        assert sort_settings("simple1", "simple2") == -1


class TestConstants:
    """Tests for module constants."""

    def test_constants_defined(self):
        """Test that module constants are defined correctly."""
        assert CHAR_ASSIGN == "="
        assert CHAR_COMMENT == "#"
        assert STATE_SECT_IGNORED == "^"


class TestEdgeCases:
    """Tests for edge cases and special scenarios."""

    def test_config_node_with_none_keys(self):
        """Test ConfigNode operations with None in keys during set."""
        node = ConfigNode()
        node.set(["foo", None, "bar"], "value")
        # None keys stop processing during set, so value is set at "foo"
        result = node.get(["foo"])
        assert result is not None
        assert result.value == "value"
        # "bar" should not exist since None stopped processing
        result2 = node.get(["foo", "bar"])
        assert result2 is None

    def test_config_loader_with_whitespace_only_lines(self):
        """Test ConfigLoader with whitespace-only lines."""
        config_text = "[section]\n   \nkey=value\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            node = loader.load(temp_file)
            assert node.get_value(["section", "key"]) == "value"
        finally:
            os.unlink(temp_file)

    def test_config_node_eq_with_different_comments(self):
        """Test ConfigNode equality with different comments."""
        node1 = ConfigNode()
        node1.set(["foo"], "bar", comments=["comment1"])

        node2 = ConfigNode()
        node2.set(["foo"], "bar", comments=["comment2"])

        # Different comments should make nodes not equal
        assert node1 != node2

    def test_config_loader_multiline_continuation(self):
        """Test multiline value with continuation character."""
        config_text = "[section]\nkey=line1\n =line2\n"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.conf') as f:
            f.write(config_text)
            f.flush()
            temp_file = f.name

        try:
            loader = ConfigLoader()
            node = loader.load(temp_file)
            value = node.get_value(["section", "key"])
            assert "line1\nline2" == value
        finally:
            os.unlink(temp_file)

    def test_config_node_walk_with_single_leaf(self):
        """Test walk with single leaf node at top level."""
        node = ConfigNode()
        node.set(["foo"], "bar")
        keys_list = [keys for keys, sub_node in node.walk()]
        # Should include the leaf node
        assert len(keys_list) > 0

    def test_config_node_add_with_section_modification(self):
        """Test adding diff with section (None value) modification."""
        node = ConfigNode()
        node.set(["section", "key"], "value")

        diff = ConfigNodeDiff()
        # Modify section itself (not a key within it)
        diff.set_modified_setting(
            ["section"],
            (None, "", []),  # Old: section
            (None, "!", ["new comment"])  # New: section with different state
        )

        node.add(diff)
        section_node = node.get(["section"])
        assert section_node.state == "!"
        assert "new comment" in section_node.comments
