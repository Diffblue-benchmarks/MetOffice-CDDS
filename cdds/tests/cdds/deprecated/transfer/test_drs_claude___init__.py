# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax.__init__ method in cdds.deprecated.transfer.drs module.
"""
import pytest
import tempfile
import os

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
def cmip6_config_file(tmp_path):
    """Create a CMIP6-style configuration file for testing."""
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
def config_with_options(tmp_path):
    """Create a configuration file with options section."""
    config_file = tmp_path / "test_options.cfg"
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

[options]
check_vocab = True
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestDataRefSyntaxInit:
    """Tests for DataRefSyntax.__init__ method."""

    def test_init_basic_successful_initialization(self, minimal_config_file):
        """Test that __init__ successfully creates a DataRefSyntax object with valid config."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Check that instance variables are initialized correctly
        assert drs_obj._cfg == cfg
        assert drs_obj._project == "TestProject"
        assert drs_obj._facets == {}
        assert drs_obj._state is None
        assert drs_obj._files == []
        assert drs_obj._project_config is not None
        assert isinstance(drs_obj._project_config, dict)
        assert drs_obj._option is not None
        assert isinstance(drs_obj._option, dict)
        assert drs_obj._handlers is not None
        assert isinstance(drs_obj._handlers, dict)

    def test_init_sets_project_config(self, minimal_config_file):
        """Test that __init__ correctly sets _project_config from the config file."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Check that project config contains expected keys
        assert "valid" in drs_obj._project_config
        assert "name" in drs_obj._project_config
        assert "project" in drs_obj._project_config
        assert drs_obj._project_config["project"] == "TestProject"

    def test_init_missing_project_section_raises_exception(self, minimal_config_file):
        """Test that __init__ raises DrsException when project section is missing."""
        cfg = config.Config(minimal_config_file)

        with pytest.raises(drs.DrsException) as exc_info:
            drs.DataRefSyntax(cfg, "NonExistentProject")

        assert "No configuration found for mandatory section" in str(exc_info.value)
        assert "NonExistentProject" in str(exc_info.value)

    def test_init_missing_valid_facets_raises_exception(self, tmp_path):
        """Test that __init__ raises DrsException when 'valid' attribute is missing."""
        config_file = tmp_path / "test_no_valid.cfg"
        config_content = """[TestProject]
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
        cfg = config.Config(str(config_file))

        with pytest.raises(drs.DrsException) as exc_info:
            drs.DataRefSyntax(cfg, "TestProject")

        assert "No definition of valid facets found" in str(exc_info.value)

    def test_init_invalid_facets_in_config_raises_exception(self, tmp_path):
        """Test that __init__ raises DrsException when config uses invalid facets."""
        config_file = tmp_path / "test_invalid_facets.cfg"
        config_content = """[TestProject]
valid = project|variable
name = variable|invalid_facet
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        with pytest.raises(drs.DrsException) as exc_info:
            drs.DataRefSyntax(cfg, "TestProject")

        assert "Configuration contains invalid facets" in str(exc_info.value)
        assert "invalid_facet" in str(exc_info.value)

    def test_init_with_optional_facets_in_name(self, tmp_path):
        """Test that __init__ handles optional facets (in square brackets) correctly."""
        config_file = tmp_path / "test_optional.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id|date
name = variable|table_id|[date]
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
        cfg = config.Config(str(config_file))

        # Should not raise an exception even though date is in brackets
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        assert drs_obj._project_config is not None

    def test_init_sets_empty_options_when_no_options_section(self, minimal_config_file):
        """Test that __init__ sets _option to empty dict when no options section exists."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj._option == {}

    def test_init_sets_options_when_options_section_exists(self, config_with_options):
        """Test that __init__ correctly sets _option when options section exists."""
        cfg = config.Config(config_with_options)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj._option is not None
        assert "check_vocab" in drs_obj._option
        assert drs_obj._option["check_vocab"] == "True"

    def test_init_sets_empty_handlers_when_no_handlers_section(self, minimal_config_file):
        """Test that __init__ sets _handlers to empty dict when no handlers section exists."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj._handlers == {}

    def test_init_cmip6_configuration(self, cmip6_config_file):
        """Test that __init__ works with CMIP6-style configuration."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        assert drs_obj._project == "CMIP6"
        assert "activity_id" in drs_obj._project_config
        assert "variant_label" in drs_obj._project_config["valid"]
        assert drs_obj._project_config["project"] == "CMIP6"
        assert drs_obj._project_config["institute"] == "MOHC"
        assert drs_obj._project_config["activity_id"] == "CMIP"

    def test_init_facets_start_empty(self, minimal_config_file):
        """Test that __init__ initializes facets as empty dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Facets should be empty on initialization
        assert drs_obj._facets == {}
        assert len(drs_obj.facets) == 0

    def test_init_state_is_none(self, minimal_config_file):
        """Test that __init__ initializes state as None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj._state is None
        assert drs_obj.state is None

    def test_init_files_start_empty(self, minimal_config_file):
        """Test that __init__ initializes files as empty list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj._files == []
        assert len(drs_obj.files) == 0

    def test_init_with_predefined_facets_in_config(self, tmp_path):
        """Test that __init__ handles predefined facets correctly (facets that are also in valid)."""
        config_file = tmp_path / "test_predefined.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id|institute
name = variable|table_id
dataset_id = project|variable
mass = project|variable
pattern = variable|table_id
local = variable

project = TestProject
institute = MOHC

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Project and institute are both in valid set and have values in config
        assert "project" in drs_obj._project_config
        assert "institute" in drs_obj._project_config

    def test_init_preserves_cfg_reference(self, minimal_config_file):
        """Test that __init__ preserves the reference to the Config object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # The same config object should be stored
        assert drs_obj._cfg is cfg

    def test_init_multiple_instances_independent(self, minimal_config_file):
        """Test that multiple DataRefSyntax instances are independent."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        # They should be different objects
        assert drs_obj1 is not drs_obj2
        assert drs_obj1._facets is not drs_obj2._facets
        assert drs_obj1._files is not drs_obj2._files

    def test_init_with_complex_valid_facets_list(self, tmp_path):
        """Test that __init__ handles a complex valid facets list correctly."""
        config_file = tmp_path / "test_complex.cfg"
        config_content = """[TestProject]
valid = project|institute|source_id|experiment_id|variant_label|table_id|grid|variable|activity_id|date
name = variable|table_id|source_id|experiment_id|variant_label|grid|[date]
dataset_id = project|institute|source_id|experiment_id|table_id|variant_label
mass = project|institute|source_id|experiment_id|variant_label|table_id|grid
pattern = variable|table_id
local = activity_id|source_id|experiment_id|variant_label

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Should successfully initialize
        assert drs_obj._project_config is not None
        assert len(drs_obj._project_config["valid"].split("|")) == 10

    def test_init_validates_all_template_facets_against_valid(self, tmp_path):
        """Test that __init__ validates facets in all templates against valid list."""
        config_file = tmp_path / "test_validate.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable|invalid_mass_facet
pattern = variable|table_id
local = variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        # Should raise exception because mass template uses invalid_mass_facet
        with pytest.raises(drs.DrsException) as exc_info:
            drs.DataRefSyntax(cfg, "TestProject")

        assert "Configuration contains invalid facets" in str(exc_info.value)
        assert "invalid_mass_facet" in str(exc_info.value)

    def test_init_allows_unused_valid_facets(self, tmp_path):
        """Test that __init__ allows valid facets that aren't used in templates."""
        config_file = tmp_path / "test_unused.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id|unused_facet|another_unused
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
        cfg = config.Config(str(config_file))

        # Should not raise exception even though unused_facet is not used anywhere
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        assert drs_obj._project_config is not None
