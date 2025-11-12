# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the serialisable_form method in cdds.deprecated.transfer.drs module.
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


class TestSerialisableForm:
    """Tests for serialisable_form method."""

    def test_serialisable_form_basic(self, minimal_config_file):
        """Test basic serialisation with only facets."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        result = drs_obj.serialisable_form()

        assert 'drs' in result
        assert 'facets' in result['drs']
        assert result['drs']['facets']['variable'] == 'tas'
        assert result['drs']['facets']['table_id'] == 'Amon'
        assert result['drs']['facets']['project'] == 'TestProject'

    def test_serialisable_form_with_state(self, minimal_config_file):
        """Test serialisation with state included."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        serialisable_input = {
            "drs": {
                "facets": drs_obj.facets,
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialisable_input)

        result = drs_obj.serialisable_form()

        assert 'drs' in result
        assert 'facets' in result['drs']
        assert 'state' in result['drs']
        assert result['drs']['state'] == 'available'

    def test_serialisable_form_with_files(self, minimal_config_file):
        """Test serialisation with files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        drs_obj.add_file('file1.nc')
        drs_obj.add_file('file2.nc')

        result = drs_obj.serialisable_form()

        assert 'drs' in result
        assert 'facets' in result['drs']
        assert 'files' in result['drs']
        assert 'file1.nc' in result['drs']['files']
        assert 'file2.nc' in result['drs']['files']

    def test_serialisable_form_with_state_and_files(self, minimal_config_file):
        """Test serialisation with both state and files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})
        serialisable_input = {
            "drs": {
                "facets": drs_obj.facets,
                "state": "withdrawn"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialisable_input)
        drs_obj.add_file('file1.nc')
        drs_obj.add_file('file2.nc')

        result = drs_obj.serialisable_form()

        assert result['drs']['facets']['variable'] == 'tas'
        assert result['drs']['state'] == 'withdrawn'
        assert result['drs']['files'] == ['file1.nc', 'file2.nc']

    def test_serialisable_form_without_state(self, minimal_config_file):
        """Test that state is not in result when not set."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.serialisable_form()

        assert 'state' not in result['drs']
        assert drs_obj.state is None

    def test_serialisable_form_without_files(self, minimal_config_file):
        """Test that files is not in result when no files added."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.serialisable_form()

        assert 'files' not in result['drs']
        assert drs_obj.files == []

    def test_serialisable_form_returns_dict(self, minimal_config_file):
        """Test that method returns a dict."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.serialisable_form()

        assert isinstance(result, dict)

    def test_serialisable_form_with_all_known_states(self, minimal_config_file):
        """Test serialisation with all possible state values."""
        cfg = config.Config(minimal_config_file)

        for state_name in state.known_states():
            drs_obj = drs.DataRefSyntax(cfg, "TestProject")
            drs_obj.fill_facets_from_dict({'variable': 'tas'})
            serialisable_input = {
                "drs": {
                    "facets": drs_obj.facets,
                    "state": state_name
                }
            }
            drs_obj.fill_facets_from_serialisable(serialisable_input)

            result = drs_obj.serialisable_form()

            assert result['drs']['state'] == state_name

    def test_serialisable_form_with_multiple_facets(self, cmip6_config_file):
        """Test serialisation with many facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "CMIP6")

        drs_obj.fill_facets_from_dict({
            'source_id': 'HadGEM3-GC31-LL',
            'experiment_id': 'historical',
            'variant_label': 'r1i1p1f1',
            'table_id': 'Amon',
            'variable': 'tas',
            'grid': 'gn'
        })

        result = drs_obj.serialisable_form()

        assert result['drs']['facets']['source_id'] == 'HadGEM3-GC31-LL'
        assert result['drs']['facets']['experiment_id'] == 'historical'
        assert result['drs']['facets']['variant_label'] == 'r1i1p1f1'
        assert result['drs']['facets']['table_id'] == 'Amon'
        assert result['drs']['facets']['variable'] == 'tas'
        assert result['drs']['facets']['grid'] == 'gn'

    def test_serialisable_form_with_empty_files_list(self, minimal_config_file):
        """Test that empty files list is not included."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        # Don't add any files, files list remains empty

        result = drs_obj.serialisable_form()

        # Empty list should not be included
        assert 'files' not in result['drs']

    def test_serialisable_form_with_single_file(self, minimal_config_file):
        """Test serialisation with single file."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        drs_obj.add_file('single_file.nc')

        result = drs_obj.serialisable_form()

        assert 'files' in result['drs']
        assert result['drs']['files'] == ['single_file.nc']

    def test_serialisable_form_with_many_files(self, minimal_config_file):
        """Test serialisation with many files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        files = [f'file{i}.nc' for i in range(10)]
        for f in files:
            drs_obj.add_file(f)

        result = drs_obj.serialisable_form()

        assert 'files' in result['drs']
        assert len(result['drs']['files']) == 10
        assert result['drs']['files'] == files

    def test_serialisable_form_facets_includes_predefined(self, minimal_config_file):
        """Test that predefined facets are included in serialisation."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.serialisable_form()

        # Predefined 'project' should be in facets
        assert 'project' in result['drs']['facets']
        assert result['drs']['facets']['project'] == 'TestProject'

    def test_serialisable_form_roundtrip(self, minimal_config_file):
        """Test that serialise and deserialise are inverses."""
        cfg = config.Config(minimal_config_file)

        # Create and populate original object
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj1.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})
        serialisable_input = {
            "drs": {
                "facets": drs_obj1.facets,
                "state": "available"
            }
        }
        drs_obj1.fill_facets_from_serialisable(serialisable_input)
        drs_obj1.add_file('file1.nc')
        drs_obj1.add_file('file2.nc')

        # Serialise
        serialised = drs_obj1.serialisable_form()

        # Create new object and deserialise
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2.fill_facets_from_serialisable(serialised)

        # Verify they match
        assert drs_obj2.facets == drs_obj1.facets
        assert drs_obj2.state.name() == drs_obj1.state.name()
        assert set(drs_obj2.files) == set(drs_obj1.files)

    def test_serialisable_form_structure(self, minimal_config_file):
        """Test the exact structure of the serialised form."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.serialisable_form()

        # Check structure
        assert isinstance(result, dict)
        assert 'drs' in result
        assert isinstance(result['drs'], dict)
        assert 'facets' in result['drs']
        assert isinstance(result['drs']['facets'], dict)

    def test_serialisable_form_with_special_characters_in_facets(self, minimal_config_file):
        """Test serialisation with special characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({
            'variable': 'tas-mean',
            'table_id': 'E3hr_2d'
        })

        result = drs_obj.serialisable_form()

        assert result['drs']['facets']['variable'] == 'tas-mean'
        assert result['drs']['facets']['table_id'] == 'E3hr_2d'

    def test_serialisable_form_with_special_characters_in_filenames(self, minimal_config_file):
        """Test serialisation with special characters in filenames."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        drs_obj.add_file('tas_Amon_201501-201512.nc')

        result = drs_obj.serialisable_form()

        assert 'tas_Amon_201501-201512.nc' in result['drs']['files']

    def test_serialisable_form_does_not_include_internal_state_members(self, minimal_config_file):
        """Test that only public attributes are serialised."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result = drs_obj.serialisable_form()

        # Should not contain internal attributes like _cfg, _project, etc.
        assert '_cfg' not in result
        assert '_project' not in result
        assert '_facets' not in result

    def test_serialisable_form_after_file_removal(self, minimal_config_file):
        """Test serialisation after removing files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        drs_obj.add_file('file1.nc')
        drs_obj.add_file('file2.nc')
        drs_obj.remove_file('file1.nc')

        result = drs_obj.serialisable_form()

        assert 'files' in result['drs']
        assert result['drs']['files'] == ['file2.nc']

    def test_serialisable_form_after_removing_all_files(self, minimal_config_file):
        """Test that files key is not present after removing all files."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        drs_obj.add_file('file1.nc')
        drs_obj.remove_file('file1.nc')

        result = drs_obj.serialisable_form()

        # Empty files list should not be included
        assert 'files' not in result['drs']

    def test_serialisable_form_facets_is_reference_to_property(self, minimal_config_file):
        """Test that facets in result come from the facets property."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})

        result = drs_obj.serialisable_form()

        # The facets in result should match the facets property
        assert result['drs']['facets'] == drs_obj.facets

    def test_serialisable_form_files_is_direct_list(self, minimal_config_file):
        """Test that files list in result is the files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        drs_obj.add_file('file1.nc')

        result = drs_obj.serialisable_form()

        # Files in result should be the same as files property
        assert result['drs']['files'] == drs_obj.files

    def test_serialisable_form_state_uses_name_method(self, minimal_config_file):
        """Test that state is serialised using its name() method."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})
        serialisable_input = {
            "drs": {
                "facets": drs_obj.facets,
                "state": "available"
            }
        }
        drs_obj.fill_facets_from_serialisable(serialisable_input)

        result = drs_obj.serialisable_form()

        # State should be a string (the result of state.name())
        assert isinstance(result['drs']['state'], str)
        assert result['drs']['state'] == drs_obj.state.name()

    def test_serialisable_form_with_minimal_facets(self, minimal_config_file):
        """Test serialisation with minimal facets (only predefined)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({})

        result = drs_obj.serialisable_form()

        # Should have at least predefined facets
        assert 'facets' in result['drs']
        assert 'project' in result['drs']['facets']

    def test_serialisable_form_does_not_modify_object(self, minimal_config_file):
        """Test that calling serialisable_form doesn't modify the object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas', 'table_id': 'Amon'})
        drs_obj.add_file('file1.nc')

        # Store original state
        original_facets = dict(drs_obj.facets)
        original_files = list(drs_obj.files)

        # Call serialisable_form
        result = drs_obj.serialisable_form()

        # Verify object unchanged
        assert drs_obj.facets == original_facets
        assert drs_obj.files == original_files

    def test_serialisable_form_multiple_calls_consistent(self, minimal_config_file):
        """Test that multiple calls to serialisable_form return consistent results."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj.fill_facets_from_dict({'variable': 'tas'})

        result1 = drs_obj.serialisable_form()
        result2 = drs_obj.serialisable_form()

        assert result1 == result2
