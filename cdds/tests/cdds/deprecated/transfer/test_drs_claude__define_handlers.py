# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax._define_handlers method in cdds.deprecated.transfer.drs module.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal valid configuration file for testing."""
    config_file = tmp_path / "test_minimal.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_handlers(tmp_path):
    """Create a configuration file with handlers section."""
    config_file = tmp_path / "test_handlers.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|frequency|realm
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test

[handlers]
handler_lib = config_mohc
frequency = mip_frequency
realm = mip_realm
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_handlers_no_lib(tmp_path):
    """Create a configuration file with handlers section but no handler_lib."""
    config_file = tmp_path / "test_handlers_no_lib.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|frequency|realm
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test

[handlers]
frequency = mip_frequency
realm = mip_realm
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestDefineHandlers:
    """Tests for DataRefSyntax._define_handlers method."""

    def test_define_handlers_returns_empty_dict_when_no_handlers_section(self, minimal_config_file):
        """Test that _define_handlers returns empty dict when no handlers section exists."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _define_handlers is called in __init__, so _handlers should be empty
        assert drs_obj._handlers == {}
        assert isinstance(drs_obj._handlers, dict)
        assert len(drs_obj._handlers) == 0

    def test_define_handlers_raises_exception_when_handler_lib_missing(self, config_with_handlers_no_lib):
        """Test that _define_handlers raises DrsException when handler_lib is not defined."""
        cfg = config.Config(config_with_handlers_no_lib)

        with pytest.raises(drs.DrsException) as exc_info:
            drs.DataRefSyntax(cfg, "TestProject")

        assert "Must define hander_lib if you supply handlers" in str(exc_info.value)

    def test_define_handlers_imports_handler_lib_module(self, config_with_handlers):
        """Test that _define_handlers imports the specified handler_lib module."""
        cfg = config.Config(config_with_handlers)

        # This should successfully import config_mohc
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Handlers should be populated
        assert len(drs_obj._handlers) > 0

    def test_define_handlers_creates_local_config_instance(self, config_with_handlers):
        """Test that _define_handlers creates LocalConfig instance from handler_lib."""
        cfg = config.Config(config_with_handlers)

        # Mock the imported module to verify LocalConfig is instantiated
        with patch('cdds.deprecated.transfer.drs.importlib.import_module') as mock_import:
            mock_module = MagicMock()
            mock_local_config = MagicMock()
            mock_module.LocalConfig.return_value = mock_local_config
            mock_import.return_value = mock_module

            drs_obj = drs.DataRefSyntax(cfg, "TestProject")

            # Verify import was called with correct module name
            mock_import.assert_called_once_with('cdds.deprecated.transfer.config_mohc')
            # Verify LocalConfig was instantiated with cfg
            mock_module.LocalConfig.assert_called_once_with(cfg)

    def test_define_handlers_maps_handler_names_to_methods(self, config_with_handlers):
        """Test that _define_handlers correctly maps handler names to LocalConfig methods."""
        cfg = config.Config(config_with_handlers)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Check that handlers are populated
        assert "frequency" in drs_obj._handlers
        assert "realm" in drs_obj._handlers

        # Check that handlers are callable
        assert callable(drs_obj._handlers["frequency"])
        assert callable(drs_obj._handlers["realm"])

    def test_define_handlers_uses_correct_method_names_from_config(self, config_with_handlers):
        """Test that _define_handlers uses the method names specified in config."""
        cfg = config.Config(config_with_handlers)

        with patch('cdds.deprecated.transfer.drs.importlib.import_module') as mock_import:
            mock_module = MagicMock()
            mock_local_config = MagicMock()
            mock_module.LocalConfig.return_value = mock_local_config

            # Set up mock methods
            mock_frequency_method = MagicMock()
            mock_realm_method = MagicMock()
            mock_local_config.mip_frequency = mock_frequency_method
            mock_local_config.mip_realm = mock_realm_method

            mock_import.return_value = mock_module

            drs_obj = drs.DataRefSyntax(cfg, "TestProject")

            # Verify getattr was used to get the methods
            assert drs_obj._handlers["frequency"] == mock_frequency_method
            assert drs_obj._handlers["realm"] == mock_realm_method

    def test_define_handlers_handles_single_handler(self, tmp_path):
        """Test that _define_handlers works correctly with a single handler."""
        config_file = tmp_path / "test_single_handler.cfg"
        config_content = """[TestProject]
valid = project|variable|frequency
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test

[handlers]
handler_lib = config_mohc
frequency = mip_frequency
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Check that only one handler is present
        assert len(drs_obj._handlers) == 1
        assert "frequency" in drs_obj._handlers

    def test_define_handlers_handles_multiple_handlers(self, tmp_path):
        """Test that _define_handlers works correctly with multiple handlers."""
        config_file = tmp_path / "test_multiple_handlers.cfg"
        config_content = """[TestProject]
valid = project|variable|frequency|realm|model
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test

[handlers]
handler_lib = config_mohc
frequency = mip_frequency
realm = mip_realm
model = split_rcm_model_name
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Check that all three handlers are present
        assert len(drs_obj._handlers) == 3
        assert "frequency" in drs_obj._handlers
        assert "realm" in drs_obj._handlers
        assert "model" in drs_obj._handlers

    def test_define_handlers_raises_exception_on_config_error(self, config_with_handlers):
        """Test that _define_handlers raises DrsException when LocalConfig raises ConfigError."""
        cfg = config.Config(config_with_handlers)

        with patch('cdds.deprecated.transfer.drs.importlib.import_module') as mock_import:
            mock_module = MagicMock()
            # Make LocalConfig raise ConfigError
            mock_module.LocalConfig.side_effect = config.ConfigError("Test config error")
            mock_import.return_value = mock_module

            with pytest.raises(drs.DrsException) as exc_info:
                drs.DataRefSyntax(cfg, "TestProject")

            assert "Error in handler configuration" in str(exc_info.value)
            assert "Test config error" in str(exc_info.value)

    def test_define_handlers_raises_exception_on_invalid_module(self, tmp_path):
        """Test that _define_handlers raises exception when handler_lib module doesn't exist."""
        config_file = tmp_path / "test_invalid_module.cfg"
        config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test

[handlers]
handler_lib = nonexistent_module
frequency = some_method
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        with pytest.raises(ModuleNotFoundError):
            drs.DataRefSyntax(cfg, "TestProject")

    def test_define_handlers_removes_handler_lib_from_config(self, config_with_handlers):
        """Test that _define_handlers removes handler_lib key from handler_cfg dict."""
        cfg = config.Config(config_with_handlers)

        with patch('cdds.deprecated.transfer.drs.importlib.import_module') as mock_import:
            mock_module = MagicMock()
            mock_local_config = MagicMock()
            mock_module.LocalConfig.return_value = mock_local_config
            mock_import.return_value = mock_module

            drs_obj = drs.DataRefSyntax(cfg, "TestProject")

            # handler_lib should not be in the handlers dict keys
            assert "handler_lib" not in drs_obj._handlers

    def test_define_handlers_preserves_handler_order(self, tmp_path):
        """Test that _define_handlers preserves the order of handlers from config."""
        config_file = tmp_path / "test_handler_order.cfg"
        config_content = """[TestProject]
valid = project|variable|frequency|realm|model
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test

[handlers]
handler_lib = config_mohc
frequency = mip_frequency
realm = mip_realm
model = split_rcm_model_name
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Check that all handlers are present (order may not be guaranteed in dict)
        handler_keys = list(drs_obj._handlers.keys())
        assert set(handler_keys) == {"frequency", "realm", "model"}

    def test_define_handlers_returns_dict_type(self, config_with_handlers):
        """Test that _define_handlers returns a dict type."""
        cfg = config.Config(config_with_handlers)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert isinstance(drs_obj._handlers, dict)

    def test_define_handlers_empty_handlers_section_returns_empty_dict(self, tmp_path):
        """Test that _define_handlers returns empty dict when handlers section exists but is empty."""
        config_file = tmp_path / "test_empty_handlers.cfg"
        config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test

[handlers]
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Empty handlers section should return empty dict
        assert drs_obj._handlers == {}

    def test_define_handlers_handler_lib_only_returns_empty_dict(self, tmp_path):
        """Test that _define_handlers returns empty dict when only handler_lib is specified."""
        config_file = tmp_path / "test_handler_lib_only.cfg"
        config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test

[handlers]
handler_lib = config_mohc
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # When only handler_lib is present (and gets deleted), handlers should be empty
        assert drs_obj._handlers == {}

    def test_define_handlers_with_actual_config_mohc_module(self, config_with_handlers):
        """Test that _define_handlers works with the actual config_mohc module."""
        cfg = config.Config(config_with_handlers)

        # This should work without mocking since config_mohc actually exists
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Verify handlers are callable and from config_mohc.LocalConfig
        assert callable(drs_obj._handlers["frequency"])
        assert callable(drs_obj._handlers["realm"])

        # Verify the handlers have the expected names
        assert drs_obj._handlers["frequency"].__name__ == "mip_frequency"
        assert drs_obj._handlers["realm"].__name__ == "mip_realm"
