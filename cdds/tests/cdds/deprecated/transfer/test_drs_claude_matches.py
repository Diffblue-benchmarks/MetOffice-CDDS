# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the matches method in cdds.deprecated.transfer.drs module.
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

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestMatches:
    """Tests for matches method."""

    def test_matches_with_identical_facets(self, minimal_config_file):
        """Test that two DRS objects with identical facets match."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        assert drs_obj1.matches(drs_obj2)

    def test_matches_with_subset_of_facets(self, minimal_config_file):
        """Test that matching works when supplied object has subset of facets."""
        cfg = config.Config(minimal_config_file)

        # Object with more facets
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({
            'variable': 'tas',
            'table_id': 'Amon',
            'experiment_id': 'historical'
        })

        # Object with fewer facets (subset)
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        # obj1 should match obj2 (obj2 is a subset)
        assert drs_obj1.matches(drs_obj2)

    def test_matches_fails_with_different_facet_values(self, minimal_config_file):
        """Test that matching fails when facet values differ."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'pr', 'table_id': 'Amon'})

        assert not drs_obj1.matches(drs_obj2)

    def test_matches_fails_when_object_to_match_has_more_facets(self, minimal_config_file):
        """Test that matching fails when object to match has facets not in self."""
        cfg = config.Config(minimal_config_file)

        # Object with fewer facets
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas'})

        # Object with more facets
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        # obj1 should not match obj2 (obj2 has table_id which obj1 doesn't have)
        # This will raise KeyError when trying to access self._facets['table_id']
        with pytest.raises(KeyError):
            drs_obj1.matches(drs_obj2)

    def test_matches_with_predefined_facets(self, minimal_config_file):
        """Test matching includes predefined facets from config."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas'})

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas', 'project': 'TestProject'})

        # Both have project='TestProject' (predefined), so should match
        assert drs_obj1.matches(drs_obj2)

    def test_matches_with_same_state(self, minimal_config_file):
        """Test that matching succeeds when both objects have the same state."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas'})
        serialisable1 = {
            "drs": {
                "facets": drs_obj1.facets,
                "state": "available"
            }
        }
        drs_obj1.fill_facets_from_serialisable(serialisable1)

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas'})
        serialisable2 = {
            "drs": {
                "facets": drs_obj2.facets,
                "state": "available"
            }
        }
        drs_obj2.fill_facets_from_serialisable(serialisable2)

        assert drs_obj1.matches(drs_obj2)

    def test_matches_fails_with_different_states(self, minimal_config_file):
        """Test that matching fails when states differ."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas'})
        serialisable1 = {
            "drs": {
                "facets": drs_obj1.facets,
                "state": "available"
            }
        }
        drs_obj1.fill_facets_from_serialisable(serialisable1)

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas'})
        serialisable2 = {
            "drs": {
                "facets": drs_obj2.facets,
                "state": "withdrawn"
            }
        }
        drs_obj2.fill_facets_from_serialisable(serialisable2)

        assert not drs_obj1.matches(drs_obj2)

    def test_matches_with_both_states_none(self, minimal_config_file):
        """Test that matching succeeds when both objects have None state."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas'})

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas'})

        # Both have None state
        assert drs_obj1.state is None
        assert drs_obj2.state is None
        assert drs_obj1.matches(drs_obj2)

    def test_matches_fails_when_one_has_state_other_none(self, minimal_config_file):
        """Test that matching fails when one has state and other has None."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas'})
        serialisable1 = {
            "drs": {
                "facets": drs_obj1.facets,
                "state": "available"
            }
        }
        drs_obj1.fill_facets_from_serialisable(serialisable1)

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas'})

        # obj1 has state, obj2 doesn't
        assert not drs_obj1.matches(drs_obj2)

    def test_matches_returns_true_with_empty_facets_to_match(self, minimal_config_file):
        """Test that matching succeeds when object to match has only predefined facets."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({})  # Only has predefined facets

        # obj2 only has 'project' facet, which obj1 also has
        assert drs_obj1.matches(drs_obj2)

    def test_matches_with_multiple_facets(self, cmip6_config_file):
        """Test matching with multiple facets."""
        cfg = config.Config(cmip6_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj1.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })

        drs_obj2 = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj2.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variable': 'tas'
        })

        # obj1 should match obj2 (obj2 is a subset)
        assert drs_obj1.matches(drs_obj2)

    def test_matches_fails_on_first_mismatch(self, cmip6_config_file):
        """Test that matching fails immediately on first mismatched facet."""
        cfg = config.Config(cmip6_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj1.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variable': 'tas'
        })

        drs_obj2 = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj2.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'piControl',  # Different!
            'variable': 'tas'
        })

        assert not drs_obj1.matches(drs_obj2)

    def test_matches_is_not_commutative_with_different_facet_counts(self, minimal_config_file):
        """Test that matches is not necessarily commutative."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas'})

        # obj1.matches(obj2) should be True (obj2 is subset)
        assert drs_obj1.matches(drs_obj2)

        # obj2.matches(obj1) should raise KeyError (obj1 has table_id which obj2 doesn't)
        with pytest.raises(KeyError):
            drs_obj2.matches(drs_obj1)

    def test_matches_with_special_characters_in_facet_values(self, minimal_config_file):
        """Test matching with special characters in facet values."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas-mean', 'table_id': 'E3hr_2d'})

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas-mean'})

        assert drs_obj1.matches(drs_obj2)

    def test_matches_returns_boolean(self, minimal_config_file):
        """Test that matches returns a boolean value."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas'})

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj1.matches(drs_obj2)

        assert isinstance(result, bool)
        assert result is True

    def test_matches_with_all_known_states(self, minimal_config_file):
        """Test matching with all possible state values."""
        cfg = config.Config(minimal_config_file)

        for state_name in state.known_states():
            drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
            drs_obj1.fill_facets_from_dict({'variable': 'tas'})
            serialisable1 = {
                "drs": {
                    "facets": drs_obj1.facets,
                    "state": state_name
                }
            }
            drs_obj1.fill_facets_from_serialisable(serialisable1)

            drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
            drs_obj2.fill_facets_from_dict({'variable': 'tas'})
            serialisable2 = {
                "drs": {
                    "facets": drs_obj2.facets,
                    "state": state_name
                }
            }
            drs_obj2.fill_facets_from_serialisable(serialisable2)

            assert drs_obj1.matches(drs_obj2)

    def test_matches_ignores_files_list(self, minimal_config_file):
        """Test that matching ignores the files list (only checks facets and state)."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas'})
        drs_obj1.add_file('file1.nc')
        drs_obj1.add_file('file2.nc')

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'tas'})
        # No files added

        # Files should not affect matching
        assert drs_obj1.matches(drs_obj2)

    def test_matches_with_case_sensitive_values(self, minimal_config_file):
        """Test that matching is case-sensitive."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas'})

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'TAS'})

        assert not drs_obj1.matches(drs_obj2)

    def test_matches_with_same_object(self, minimal_config_file):
        """Test that an object matches itself."""
        cfg = config.Config(minimal_config_file)

        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        assert drs_obj.matches(drs_obj)

    def test_matches_state_checked_before_facets(self, minimal_config_file):
        """Test that state is checked before facets (optimization check)."""
        cfg = config.Config(minimal_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas'})
        serialisable1 = {
            "drs": {
                "facets": drs_obj1.facets,
                "state": "available"
            }
        }
        drs_obj1.fill_facets_from_serialisable(serialisable1)

        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_dict({'variable': 'pr'})  # Different variable
        serialisable2 = {
            "drs": {
                "facets": drs_obj2.facets,
                "state": "withdrawn"  # Different state
            }
        }
        drs_obj2.fill_facets_from_serialisable(serialisable2)

        # Should fail on state check before even comparing facets
        assert not drs_obj1.matches(drs_obj2)
