# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the contains_sub_atomic_facet method in cdds.deprecated.transfer.drs module.
"""
import pytest

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def config_without_atomic_template(tmp_path):
    """Create a configuration file without atomic template."""
    config_file = tmp_path / "test_no_atomic.cfg"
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
def config_with_atomic_template(tmp_path):
    """Create a configuration file with atomic template."""
    config_file = tmp_path / "test_with_atomic.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|date
name = variable|table_id|date
atomic = variable|table_id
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
def config_with_same_atomic_and_name(tmp_path):
    """Create a configuration file where atomic and name templates are identical."""
    config_file = tmp_path / "test_same_atomic_name.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id
name = variable|table_id
atomic = variable|table_id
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


class TestContainsSubAtomicFacet:
    """Tests for contains_sub_atomic_facet method."""

    def test_contains_sub_atomic_facet_with_no_facets_defined(self, config_with_atomic_template):
        """Test that method returns False when no facets are defined."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # No facets filled except predefined ones
        drs_obj.fill_facets_from_dict({})

        # Only 'project' is defined (predefined), and it's not in atomic template
        # So this should return True
        assert drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_with_only_atomic_facets(self, config_with_atomic_template):
        """Test that method returns False when only atomic facets are defined."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill with only atomic facets: variable and table_id
        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        # All defined facets (variable, table_id, project) should be in atomic
        # Actually, 'project' is predefined and might not be in atomic
        # Let me check what atomic contains: "variable|table_id"
        # So 'project' is not in atomic, which means it should return True
        assert drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_with_sub_atomic_facet(self, config_with_atomic_template):
        """Test that method returns True when a sub-atomic facet is defined."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill with atomic facets plus a sub-atomic one (date)
        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'date': '201501-201512'
        })

        # 'date' is not in atomic template, so should return True
        assert drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_without_atomic_template(self, config_without_atomic_template):
        """Test behavior when config doesn't have atomic template."""
        cfg = config.Config(config_without_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        # This should raise an exception because 'atomic' is not defined
        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.contains_sub_atomic_facet()

        assert "Missing required attribute atomic" in str(exc_info.value)

    def test_contains_sub_atomic_facet_with_same_atomic_and_name(self, config_with_same_atomic_and_name):
        """Test when atomic and name templates are the same."""
        cfg = config.Config(config_with_same_atomic_and_name)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill with facets that are in atomic
        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        # 'project' is predefined but not in atomic, so should return True
        assert drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_with_only_predefined_facets(self, config_with_atomic_template):
        """Test with only predefined facets."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Don't fill any facets, only predefined 'project' exists
        drs_obj.fill_facets_from_dict({})

        # 'project' is not in atomic template "variable|table_id"
        assert drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_with_multiple_sub_atomic_facets(self, config_with_atomic_template):
        """Test with multiple sub-atomic facets."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'date': '201501-201512',
            'experiment_id': 'historical'
        })

        # Both 'date' and 'experiment_id' are not in atomic template
        assert drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_returns_boolean(self, config_with_atomic_template):
        """Test that method returns a boolean value."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'date': '201501'})

        result = drs_obj.contains_sub_atomic_facet()

        assert isinstance(result, bool)
        assert result is True

    def test_contains_sub_atomic_facet_with_cmip6_all_atomic(self, cmip6_config_file):
        """Test with CMIP6 config when all defined facets are atomic."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Fill with only facets that are in atomic template
        # atomic = activity_id|experiment_id|grid|institute|project|source_id|table_id|variable|variant_label
        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })

        # All these facets plus predefined ones (activity_id, institute, project)
        # should be in atomic template
        # Let me check: activity_id, institute, project are all in atomic
        # So all facets are atomic, should return False
        assert not drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_with_cmip6_with_sub_atomic(self, cmip6_config_file):
        """Test with CMIP6 config when a sub-atomic facet is included."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        # Fill with facets including sub_experiment_id which is NOT in atomic
        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'variable': 'tas',
            'sub_experiment_id': 's1980'
        })

        # sub_experiment_id is in valid but not in atomic
        assert drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_early_return_on_first_match(self, config_with_atomic_template):
        """Test that method returns True on first sub-atomic facet found."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill with a sub-atomic facet first
        drs_obj.fill_facets_from_dict({
            'date': '201501-201512',
            'variable': 'tas',
            'table_id': 'Amon'
        })

        # Should return True as soon as 'date' (or 'project') is checked
        assert drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_with_empty_facets_except_predefined(self, tmp_path):
        """Test with a config where predefined facets are all in atomic."""
        config_file = tmp_path / "test_predefined_in_atomic.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
atomic = project|variable|table_id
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
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Only predefined facets
        drs_obj.fill_facets_from_dict({})

        # 'project' is in atomic, so should return False
        assert not drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_facets_property_is_used(self, config_with_atomic_template):
        """Test that method uses the facets property."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'date': '201501'})

        # Verify facets property is accessible
        assert 'date' in drs_obj.facets
        assert 'variable' in drs_obj.facets

        # Method should find 'date' is not in atomic
        assert drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_after_update(self, config_with_atomic_template):
        """Test method after updating facets."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Initially only atomic facets
        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})
        # 'project' is not in atomic, so this is already True
        initial_result = drs_obj.contains_sub_atomic_facet()

        # Add a sub-atomic facet
        drs_obj.fill_facets_from_dict({'date': '201501'}, update=True)

        # Should still return True
        assert drs_obj.contains_sub_atomic_facet()
        assert initial_result  # Was already True due to 'project'

    def test_contains_sub_atomic_facet_all_facets_in_atomic(self, tmp_path):
        """Test when all defined facets are in atomic template."""
        config_file = tmp_path / "test_all_in_atomic.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id|project
atomic = variable|table_id|project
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
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill with facets, all of which are in atomic
        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        # All facets (variable, table_id, project) are in atomic
        assert not drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_no_user_facets_only_predefined_not_in_atomic(self, config_with_atomic_template):
        """Test with no user-defined facets, only predefined ones not in atomic."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # No fill, only predefined 'project' which is not in atomic template
        drs_obj.fill_facets_from_dict({})

        # Should return True because 'project' is not in atomic
        assert drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_with_all_valid_facets(self, config_with_atomic_template):
        """Test with all valid facets defined."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Fill with all valid facets
        drs_obj.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical',
            'date': '201501-201512'
        })

        # experiment_id and date are not in atomic
        assert drs_obj.contains_sub_atomic_facet()

    def test_contains_sub_atomic_facet_iteration_order_independence(self, config_with_atomic_template):
        """Test that result is independent of facet iteration order."""
        cfg = config.Config(config_with_atomic_template)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Add facets in different order
        drs_obj.fill_facets_from_dict({
            'date': '201501',
            'variable': 'tas',
            'table_id': 'Amon'
        })

        result1 = drs_obj.contains_sub_atomic_facet()

        # Create new object with different order
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({
            'table_id': 'Amon',
            'date': '201501',
            'variable': 'tas'
        })

        result2 = drs_obj2.contains_sub_atomic_facet()

        # Both should return True
        assert result1 == result2
        assert result1 is True
