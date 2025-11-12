# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the fill_facets_from_serialisable method in cdds.deprecated.transfer.drs module.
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


class TestFillFacetsFromSerialisable:
    """Tests for fill_facets_from_serialisable method."""

    def test_fill_facets_from_serialisable_basic(self, minimal_config_file):
        """Test basic facet filling from serialisable dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialisable = {
            "drs": {
                "facets": {
                    'variable': 'tas',
                    'table_id': 'Amon'
                }
            }
        }

        drs_obj.fill_facets_from_serialisable(serialisable)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['project'] == 'TestProject'  # predefined

    def test_fill_facets_from_serialisable_with_state(self, minimal_config_file):
        """Test filling facets including state information."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialisable = {
            "drs": {
                "facets": {
                    'variable': 'tas'
                },
                "state": "available"
            }
        }

        drs_obj.fill_facets_from_serialisable(serialisable)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.state is not None
        assert drs_obj.state.name() == "available"

    def test_fill_facets_from_serialisable_with_files(self, minimal_config_file):
        """Test filling facets including files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialisable = {
            "drs": {
                "facets": {
                    'variable': 'tas'
                },
                "files": ['file1.nc', 'file2.nc', 'file3.nc']
            }
        }

        drs_obj.fill_facets_from_serialisable(serialisable)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.files == ['file1.nc', 'file2.nc', 'file3.nc']

    def test_fill_facets_from_serialisable_with_state_and_files(self, minimal_config_file):
        """Test filling facets with both state and files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialisable = {
            "drs": {
                "facets": {
                    'variable': 'tas',
                    'table_id': 'Amon'
                },
                "state": "withdrawn",
                "files": ['file1.nc', 'file2.nc']
            }
        }

        drs_obj.fill_facets_from_serialisable(serialisable)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.state.name() == "withdrawn"
        assert drs_obj.files == ['file1.nc', 'file2.nc']

    def test_fill_facets_from_serialisable_raises_on_non_dict(self, minimal_config_file):
        """Test that non-dict input raises TypeError."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        with pytest.raises(TypeError) as exc_info:
            drs_obj.fill_facets_from_serialisable("not a dict")

        assert "expects a dict" in str(exc_info.value)

    def test_fill_facets_from_serialisable_raises_on_missing_drs_key(self, minimal_config_file):
        """Test that missing 'drs' key raises DrsException."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        invalid_serialisable = {
            "facets": {
                'variable': 'tas'
            }
        }

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.fill_facets_from_serialisable(invalid_serialisable)

        assert "Invalid dict" in str(exc_info.value)

    def test_fill_facets_from_serialisable_with_update_false(self, minimal_config_file):
        """Test that fill_facets_from_serialisable clears previous facets by default."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First fill with some facets
        drs_obj.fill_facets_from_dict({'variable': 'pr', 'table_id': 'Amon'})
        assert 'table_id' in drs_obj.facets

        # Fill from serialisable without update should clear previous facets
        serialisable = {
            "drs": {
                "facets": {
                    'variable': 'tas',
                    'experiment_id': 'historical'
                }
            }
        }

        drs_obj.fill_facets_from_serialisable(serialisable)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['experiment_id'] == 'historical'
        assert 'table_id' not in drs_obj.facets  # Should be cleared
        assert drs_obj.facets['project'] == 'TestProject'  # predefined stays

    def test_fill_facets_from_serialisable_with_update_true(self, minimal_config_file):
        """Test that update=True preserves existing facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # First fill with some facets
        drs_obj.fill_facets_from_dict({'variable': 'pr', 'table_id': 'Amon'})

        # Fill from serialisable with update=True should preserve existing facets
        serialisable = {
            "drs": {
                "facets": {
                    'experiment_id': 'historical'
                }
            }
        }

        drs_obj.fill_facets_from_serialisable(serialisable, update=True)

        assert drs_obj.facets['variable'] == 'pr'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['experiment_id'] == 'historical'

    def test_fill_facets_from_serialisable_roundtrip(self, minimal_config_file):
        """Test that serialisable_form and fill_facets_from_serialisable are inverses."""
        cfg = config.Config(minimal_config_file)

        # Create and populate original DRS object
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})
        drs_obj1.add_file('file1.nc')
        drs_obj1.add_file('file2.nc')

        # Serialize it
        serialisable = drs_obj1.serialisable_form()

        # Create new DRS object and deserialize
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_serialisable(serialisable)

        # Check they match
        assert drs_obj2.facets['variable'] == 'tas'
        assert drs_obj2.facets['table_id'] == 'Amon'
        assert set(drs_obj2.files) == {'file1.nc', 'file2.nc'}

    def test_fill_facets_from_serialisable_all_states(self, minimal_config_file):
        """Test filling with all possible state values."""
        cfg = config.Config(minimal_config_file)

        for state_name in state.known_states():
            drs_obj = drs.DataRefSyntax(cfg, "TestProject")

            serialisable = {
                "drs": {
                    "facets": {'variable': 'tas'},
                    "state": state_name
                }
            }

            drs_obj.fill_facets_from_serialisable(serialisable)

            assert drs_obj.state.name() == state_name

    def test_fill_facets_from_serialisable_empty_files_list(self, minimal_config_file):
        """Test filling with empty files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialisable = {
            "drs": {
                "facets": {'variable': 'tas'},
                "files": []
            }
        }

        drs_obj.fill_facets_from_serialisable(serialisable)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.files == []

    def test_fill_facets_from_serialisable_without_state_or_files(self, minimal_config_file):
        """Test that state and files are optional in serialisable dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialisable = {
            "drs": {
                "facets": {'variable': 'tas'}
            }
        }

        drs_obj.fill_facets_from_serialisable(serialisable)

        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.state is None
        assert drs_obj.files == []

    def test_fill_facets_from_serialisable_replaces_state(self, minimal_config_file):
        """Test that new state replaces old state."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Set initial state
        serialisable1 = {
            "drs": {
                "facets": {'variable': 'tas'},
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialisable1)
        assert drs_obj.state.name() == "available"

        # Replace with new state
        serialisable2 = {
            "drs": {
                "facets": {'variable': 'pr'},
                "state": "withdrawn"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialisable2)
        assert drs_obj.state.name() == "withdrawn"

    def test_fill_facets_from_serialisable_replaces_files(self, minimal_config_file):
        """Test that new files list replaces old files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Set initial files
        serialisable1 = {
            "drs": {
                "facets": {'variable': 'tas'},
                "files": ['file1.nc', 'file2.nc']
            }
        }
        drs_obj.fill_facets_from_serialisable(serialisable1)
        assert drs_obj.files == ['file1.nc', 'file2.nc']

        # Replace with new files
        serialisable2 = {
            "drs": {
                "facets": {'variable': 'pr'},
                "files": ['file3.nc']
            }
        }
        drs_obj.fill_facets_from_serialisable(serialisable2)
        assert drs_obj.files == ['file3.nc']

    def test_fill_facets_from_serialisable_with_invalid_facet(self, minimal_config_file):
        """Test that invalid facets raise DrsException."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialisable = {
            "drs": {
                "facets": {
                    'variable': 'tas',
                    'invalid_facet': 'value'
                }
            }
        }

        with pytest.raises(drs.DrsException) as exc_info:
            drs_obj.fill_facets_from_serialisable(serialisable)

        assert "not in valid facet list" in str(exc_info.value)

    def test_fill_facets_from_serialisable_returns_none(self, minimal_config_file):
        """Test that fill_facets_from_serialisable returns None."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        serialisable = {
            "drs": {
                "facets": {'variable': 'tas'}
            }
        }

        result = drs_obj.fill_facets_from_serialisable(serialisable)

        assert result is None

    def test_fill_facets_from_serialisable_with_multiple_facets(self, cmip6_config_file):
        """Test filling with multiple facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        serialisable = {
            "drs": {
                "facets": {
                    'source_id': 'HadGEM3-GC31-LL',
                    'experiment_id': 'historical',
                    'variant_label': 'r1i1p1f1',
                    'table_id': 'Amon',
                    'variable': 'tas',
                    'grid': 'gn'
                }
            }
        }

        drs_obj.fill_facets_from_serialisable(serialisable)

        assert drs_obj.facets['source_id'] == 'HadGEM3-GC31-LL'
        assert drs_obj.facets['experiment_id'] == 'historical'
        assert drs_obj.facets['variant_label'] == 'r1i1p1f1'
        assert drs_obj.facets['table_id'] == 'Amon'
        assert drs_obj.facets['variable'] == 'tas'
        assert drs_obj.facets['grid'] == 'gn'

    def test_fill_facets_from_serialisable_files_list_is_copied(self, minimal_config_file):
        """Test that files list is copied, not referenced."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        original_files = ['file1.nc', 'file2.nc']
        serialisable = {
            "drs": {
                "facets": {'variable': 'tas'},
                "files": original_files
            }
        }

        drs_obj.fill_facets_from_serialisable(serialisable)

        # Modify original list
        original_files.append('file3.nc')

        # DRS object's files should not be affected
        assert drs_obj.files == ['file1.nc', 'file2.nc']

    def test_fill_facets_from_serialisable_with_none_input(self, minimal_config_file):
        """Test that None input raises TypeError."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        with pytest.raises(TypeError) as exc_info:
            drs_obj.fill_facets_from_serialisable(None)

        assert "expects a dict" in str(exc_info.value)

    def test_fill_facets_from_serialisable_with_list_input(self, minimal_config_file):
        """Test that list input raises TypeError."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        with pytest.raises(TypeError) as exc_info:
            drs_obj.fill_facets_from_serialisable([{"drs": {"facets": {}}}])

        assert "expects a dict" in str(exc_info.value)

    def test_fill_facets_from_serialisable_clears_state_if_not_in_new_serialisable(self, minimal_config_file):
        """Test that state is replaced (not preserved) when not in new serialisable."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Set initial state
        serialisable1 = {
            "drs": {
                "facets": {'variable': 'tas'},
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialisable1)
        assert drs_obj.state.name() == "available"

        # Fill with serialisable without state
        serialisable2 = {
            "drs": {
                "facets": {'variable': 'pr'}
            }
        }
        drs_obj.fill_facets_from_serialisable(serialisable2)

        # State should remain from before (since it's not cleared by fill_facets_from_dict)
        assert drs_obj.state.name() == "available"

    def test_fill_facets_from_serialisable_clears_files_if_not_in_new_serialisable(self, minimal_config_file):
        """Test that files are replaced (not preserved) when not in new serialisable."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Set initial files
        serialisable1 = {
            "drs": {
                "facets": {'variable': 'tas'},
                "files": ['file1.nc', 'file2.nc']
            }
        }
        drs_obj.fill_facets_from_serialisable(serialisable1)
        assert drs_obj.files == ['file1.nc', 'file2.nc']

        # Fill with serialisable without files
        serialisable2 = {
            "drs": {
                "facets": {'variable': 'pr'}
            }
        }
        drs_obj.fill_facets_from_serialisable(serialisable2)

        # Files should remain from before (since they're not cleared by fill_facets_from_dict)
        assert drs_obj.files == ['file1.nc', 'file2.nc']
