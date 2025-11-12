# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the fill_facets_from_message method in cdds.deprecated.transfer.drs module.
"""
import pytest

from cdds.deprecated.transfer import drs, config, msg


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

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestFillFacetsFromMessage:
    """Tests for fill_facets_from_message method."""

    def test_fill_facets_from_message_basic(self, minimal_config_file):
        """Test basic facet filling from a MooseMessage."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Create a message with facets
        message_content = {
            "facets": {
                'variable': 'tas',
                'table_id': 'Amon'
            },
            "mip_era": "CMIP6",
            "state": "available"
        }
        message = msg.MooseMessage(content=message_content)

        drs_obj.fill_facets_from_message(message)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['project'] == 'TestProject'  # predefined

    def test_fill_facets_from_message_with_update_false(self, minimal_config_file):
        """Test that fill_facets_from_message clears previous facets by default."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First fill with some facets
        drs_obj.fill_facets_from_dict({'variable': 'pr', 'table_id': 'Amon'})
        assert 'table_id' in drs_obj.facets

        # Create message with different facets
        message_content = {
            "facets": {
                'variable': 'tas',
                'experiment_id': 'historical'
            },
            "mip_era": "CMIP6",
            "state": "available"
        }
        message = msg.MooseMessage(content=message_content)

        # Fill from message without update should clear previous facets
        drs_obj.fill_facets_from_message(message)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['experiment_id'] == 'historical'
        assert 'table_id' not in drs_obj.facets  # Should be cleared
        assert drs_obj.facets['project'] == 'TestProject'  # predefined stays

    def test_fill_facets_from_message_with_update_true(self, minimal_config_file):
        """Test that update=True preserves existing facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First fill with some facets
        drs_obj.fill_facets_from_dict({'variable': 'pr', 'table_id': 'Amon'})

        # Create message with additional facets
        message_content = {
            "facets": {
                'experiment_id': 'historical'
            },
            "mip_era": "CMIP6",
            "state": "available"
        }
        message = msg.MooseMessage(content=message_content)

        # Fill from message with update=True should preserve existing facets
        drs_obj.fill_facets_from_message(message, update=True)

        assert drs_obj.facets['variable'] == 'pr'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['experiment_id'] == 'historical'

    def test_fill_facets_from_message_empty_facets(self, minimal_config_file):
        """Test filling from message with empty facets dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Create message with empty facets
        message_content = {
            "facets": {},
            "mip_era": "CMIP6",
            "state": "available"
        }
        message = msg.MooseMessage(content=message_content)

        drs_obj.fill_facets_from_message(message)

        # Only predefined facets should be present
        assert drs_obj.facets['project'] == 'TestProject'
        assert len([k for k in drs_obj.facets if k != 'project']) == 0

    def test_fill_facets_from_message_multiple_facets(self, cmip6_config_file):
        """Test filling multiple facets from a message."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        message_content = {
            "facets": {
                'source_id': 'HadGEM3-GC31-LL',
                'experiment_id': 'historical',
                'variant_label': 'r1i1p1f1',
                'table_id': 'Amon',
                'variable': 'tas',
                'grid': 'gn'
            },
            "mip_era": "CMIP6",
            "state": "available"
        }
        message = msg.MooseMessage(content=message_content)

        drs_obj.fill_facets_from_message(message)

        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'
        assert drs_obj.facets['experiment_id'] == 'historical'
        assert drs_obj.facets['variant_label'] == 'r1i1p1f1'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['grid'] == 'gn'

    def test_fill_facets_from_message_with_invalid_facet(self, minimal_config_file):
        """Test that invalid facets in message raise DrsException."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Create message with invalid facet
        message_content = {
            "facets": {
                'variable': 'tas',
                'invalid_facet': 'value'
            },
            "mip_era": "CMIP6",
            "state": "available"
        }
        message = msg.MooseMessage(content=message_content)

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.fill_facets_from_message(message)

        assert "not in valid facet list" in str(exc_info.value)
        assert "invalid_facet" in str(exc_info.value)

    def test_fill_facets_from_message_overwrites_same_key_with_update(self, minimal_config_file):
        """Test that update=True overwrites facet with same key."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First fill
        drs_obj.fill_facets_from_dict({'variable': 'pr'})

        # Create message with different value for same key
        message_content = {
            "facets": {
                'variable': 'tas'
            },
            "mip_era": "CMIP6",
            "state": "available"
        }
        message = msg.MooseMessage(content=message_content)

        # Update with different value for same key
        drs_obj.fill_facets_from_message(message, update=True)

        # Variable should be updated
        assert drs_obj.facets['variable'] == 'tas'

    def test_fill_facets_from_message_returns_none(self, minimal_config_file):
        """Test that fill_facets_from_message returns None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        message_content = {
            "facets": {
                'variable': 'tas'
            },
            "mip_era": "CMIP6",
            "state": "available"
        }
        message = msg.MooseMessage(content=message_content)

        result = drs_obj.fill_facets_from_message(message)

        assert result is None

    def test_fill_facets_from_message_with_sub_experiment_id(self, cmip6_config_file):
        """Test that sub_experiment_id in message is handled correctly."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        message_content = {
            "facets": {
                'variant_label': 'r1i1p1f1',
                'sub_experiment_id': 's1980',
                'variable': 'tas'
            },
            "mip_era": "CMIP6",
            "state": "available"
        }
        message = msg.MooseMessage(content=message_content)

        drs_obj.fill_facets_from_message(message)

        # variant_label should be modified to include sub_experiment_id
        assert drs_obj.facets['variant_label'] == 's1980-r1i1p1f1'

    def test_fill_facets_from_message_preserves_facet_types(self, minimal_config_file):
        """Test that facet values preserve their types from message."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        message_content = {
            "facets": {
                'variable': 'tas',
                'table_id': 'Amon'
            },
            "mip_era": "CMIP6",
            "state": "available"
        }
        message = msg.MooseMessage(content=message_content)

        drs_obj.fill_facets_from_message(message)

        assert isinstance(drs_obj.facets['variable'], str)
        assert isinstance(drs_obj.facets['table_id'], str)

    def test_fill_facets_from_message_with_mass_dir(self, minimal_config_file):
        """Test that message can contain mass_dir (not used by fill_facets_from_message)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Message with both facets and mass_dir
        message_content = {
            "facets": {
                'variable': 'tas'
            },
            "mass_dir": "moose:/test/TestProject/tas",
            "mip_era": "CMIP6",
            "state": "available"
        }
        message = msg.MooseMessage(content=message_content)

        drs_obj.fill_facets_from_message(message)

        # Only facets should be used, not mass_dir
        assert drs_obj.facets['variable'] == 'tas'
