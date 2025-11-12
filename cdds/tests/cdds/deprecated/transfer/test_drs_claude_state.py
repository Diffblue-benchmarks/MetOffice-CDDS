# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the state property in cdds.deprecated.transfer.drs module.
"""
import pytest

from cdds.deprecated.transfer import drs, config, state


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal configuration file for testing."""
    config_file = tmp_path / "test_minimal.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id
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
valid = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label|sub_experiment_id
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
source_id = HadGEM3-GC31-LL

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/cmip6
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestState:
    """Test the state property."""

    def test_state_initially_none(self, minimal_config_file):
        """Test that state is initially None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj.state is None

    def test_state_is_property_not_method(self, minimal_config_file):
        """Test that state is accessed as a property, not a method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Access without parentheses
        result = drs_obj.state

        # Verify it's a property
        assert isinstance(type(drs_obj).state, property)

    def test_state_after_filling_from_serialisable_with_available(self, minimal_config_file):
        """Test state after filling from serialisable with 'available' state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas", "table_id": "Amon"},
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        assert drs_obj.state is not None
        assert drs_obj.state.name() == "available"

    def test_state_after_filling_from_serialisable_with_withdrawn(self, minimal_config_file):
        """Test state after filling from serialisable with 'withdrawn' state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"},
                "state": "withdrawn"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        assert drs_obj.state is not None
        assert drs_obj.state.name() == "withdrawn"

    def test_state_after_filling_from_serialisable_with_embargoed(self, minimal_config_file):
        """Test state after filling from serialisable with 'embargoed' state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"},
                "state": "embargoed"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        assert drs_obj.state is not None
        assert drs_obj.state.name() == "embargoed"

    def test_state_after_filling_from_serialisable_with_superseded(self, minimal_config_file):
        """Test state after filling from serialisable with 'superseded' state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"},
                "state": "superseded"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        assert drs_obj.state is not None
        assert drs_obj.state.name() == "superseded"

    def test_state_is_state_object(self, minimal_config_file):
        """Test that state returns a State object (not string)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"},
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        assert drs_obj.state is not None
        assert isinstance(drs_obj.state, state.State)

    def test_state_is_read_only_property(self, minimal_config_file):
        """Test that state property itself cannot be assigned to."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Attempting to set the property should raise AttributeError
        with pytest.raises(AttributeError):
            drs_obj.state = state.make_state("available")

    def test_state_has_name_method(self, minimal_config_file):
        """Test that state object has name() method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"},
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        assert hasattr(drs_obj.state, "name")
        assert callable(drs_obj.state.name)
        assert drs_obj.state.name() == "available"

    def test_state_has_mass_dir_method(self, minimal_config_file):
        """Test that state object has mass_dir() method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"},
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        assert hasattr(drs_obj.state, "mass_dir")
        assert callable(drs_obj.state.mass_dir)
        assert drs_obj.state.mass_dir() == "available"

    def test_state_does_not_modify_other_properties(self, minimal_config_file):
        """Test that accessing state does not modify other properties."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        original_facets = dict(drs_obj.facets)
        original_files = list(drs_obj.files)

        # Access state multiple times
        _ = drs_obj.state
        _ = drs_obj.state
        _ = drs_obj.state

        assert drs_obj.facets == original_facets
        assert drs_obj.files == original_files

    def test_state_returns_consistent_value(self, minimal_config_file):
        """Test that state returns consistent value on multiple accesses."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"},
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        state1 = drs_obj.state
        state2 = drs_obj.state
        state3 = drs_obj.state

        assert state1 is state2 is state3

    def test_state_independence_across_objects(self, minimal_config_file):
        """Test that state is independent across different DRS objects."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        serialised1 = {"drs": {"facets": {"variable": "tas"}, "state": "available"}}
        serialised2 = {"drs": {"facets": {"variable": "pr"}, "state": "withdrawn"}}

        drs_obj1.fill_facets_from_serialisable(serialised1)
        drs_obj2.fill_facets_from_serialisable(serialised2)

        assert drs_obj1.state.name() == "available"
        assert drs_obj2.state.name() == "withdrawn"
        assert drs_obj1.state.name() != drs_obj2.state.name()

    def test_state_after_serialization_roundtrip(self, minimal_config_file):
        """Test that state is preserved after serialization/deserialization."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        # Set state through serialisation
        serialised = {
            "drs": {
                "facets": {"variable": "tas"},
                "state": "embargoed"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        # Serialize and deserialize
        serialised_form = drs_obj.serialisable_form()
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_serialisable(serialised_form)

        assert drs_obj2.state is not None
        assert drs_obj2.state.name() == "embargoed"

    def test_state_with_cmip6_configuration(self, cmip6_config_file):
        """Test state with CMIP6 configuration."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        serialised = {
            "drs": {
                "facets": {"variable": "tas", "table_id": "Amon"},
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        assert drs_obj.state is not None
        assert drs_obj.state.name() == "available"

    def test_state_without_state_in_serialisable(self, minimal_config_file):
        """Test state when serialisable doesn't contain state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"}
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        # State should remain None
        assert drs_obj.state is None

    def test_state_remains_none_with_only_facets(self, minimal_config_file):
        """Test that state remains None when only facets are filled."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        assert drs_obj.state is None

    def test_state_after_adding_files(self, minimal_config_file):
        """Test that state is unaffected by adding files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {
            "drs": {
                "facets": {"variable": "tas"},
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialised)

        original_state_name = drs_obj.state.name()

        # Add some files
        drs_obj.add_file("/tmp/test/tas/file1.nc")
        drs_obj.add_file("/tmp/test/tas/file2.nc")

        # State should remain the same
        assert drs_obj.state.name() == original_state_name

    def test_state_can_be_none_or_state_object(self, minimal_config_file):
        """Test that state can be either None or a State object."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        # First object: state is None
        assert drs_obj1.state is None

        # Second object: state is a State object
        serialised = {"drs": {"facets": {"variable": "tas"}, "state": "available"}}
        drs_obj2.fill_facets_from_serialisable(serialised)
        assert drs_obj2.state is not None
        assert isinstance(drs_obj2.state, state.State)

    def test_state_available_has_expected_properties(self, minimal_config_file):
        """Test that 'available' state object has expected properties."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {"drs": {"facets": {"variable": "tas"}, "state": "available"}}
        drs_obj.fill_facets_from_serialisable(serialised)

        assert drs_obj.state.name() == "available"
        assert drs_obj.state.mass_dir() == "available"
        assert hasattr(drs_obj.state, "can_be_put")
        assert hasattr(drs_obj.state, "inform")

    def test_state_withdrawn_has_expected_properties(self, minimal_config_file):
        """Test that 'withdrawn' state object has expected properties."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {"drs": {"facets": {"variable": "tas"}, "state": "withdrawn"}}
        drs_obj.fill_facets_from_serialisable(serialised)

        assert drs_obj.state.name() == "withdrawn"
        assert drs_obj.state.mass_dir() == "withdrawn"
        assert hasattr(drs_obj.state, "can_be_put")
        assert hasattr(drs_obj.state, "inform")

    def test_state_embargoed_has_expected_properties(self, minimal_config_file):
        """Test that 'embargoed' state object has expected properties."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {"drs": {"facets": {"variable": "tas"}, "state": "embargoed"}}
        drs_obj.fill_facets_from_serialisable(serialised)

        assert drs_obj.state.name() == "embargoed"
        assert drs_obj.state.mass_dir() == "embargoed"
        assert hasattr(drs_obj.state, "can_be_put")
        assert hasattr(drs_obj.state, "inform")

    def test_state_superseded_has_expected_properties(self, minimal_config_file):
        """Test that 'superseded' state object has expected properties."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {"drs": {"facets": {"variable": "tas"}, "state": "superseded"}}
        drs_obj.fill_facets_from_serialisable(serialised)

        assert drs_obj.state.name() == "superseded"
        assert drs_obj.state.mass_dir() == "superseded"
        assert hasattr(drs_obj.state, "can_be_put")
        assert hasattr(drs_obj.state, "inform")

    def test_state_can_be_compared_for_identity(self, minimal_config_file):
        """Test that state objects can be compared for identity."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {"drs": {"facets": {"variable": "tas"}, "state": "available"}}
        drs_obj.fill_facets_from_serialisable(serialised)

        state1 = drs_obj.state
        state2 = drs_obj.state

        # Should be the same object
        assert state1 is state2

    def test_state_different_objects_different_states(self, minimal_config_file):
        """Test that different DRS objects can have different state objects."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        serialised1 = {"drs": {"facets": {"variable": "tas"}, "state": "available"}}
        serialised2 = {"drs": {"facets": {"variable": "tas"}, "state": "available"}}

        drs_obj1.fill_facets_from_serialisable(serialised1)
        drs_obj2.fill_facets_from_serialisable(serialised2)

        # Same state name but different object instances
        assert drs_obj1.state.name() == drs_obj2.state.name()
        # They may or may not be the same object instance depending on implementation

    def test_state_provides_state_interface(self, minimal_config_file):
        """Test that state provides the expected State interface."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialised = {"drs": {"facets": {"variable": "tas"}, "state": "available"}}
        drs_obj.fill_facets_from_serialisable(serialised)

        # Check State interface methods are available
        assert callable(getattr(drs_obj.state, "name", None))
        assert callable(getattr(drs_obj.state, "mass_dir", None))
        assert callable(getattr(drs_obj.state, "can_be_put", None))
        assert callable(getattr(drs_obj.state, "inform", None))
        assert callable(getattr(drs_obj.state, "can_come_from", None))
        assert callable(getattr(drs_obj.state, "can_move_to", None))
