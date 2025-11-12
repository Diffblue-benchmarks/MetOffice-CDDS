"""
Tests for cdds.deprecated.transfer.drs.__eq__ method.

The __eq__ method compares two DataRefSyntax objects for equality based on:
- project_config (project configuration section)
- facets (dictionary of facet values)
- state (state object)
- files (list of file names)
"""

import pytest
from cdds.deprecated.transfer import drs, config, state


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal valid config file."""
    config_file = tmp_path / "minimal_config.ini"
    config_content = """[TestProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = TestProject

[mass]
top_dir = moose:/crum

[local]
top_dir = /tmp/test
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def cmip6_config_file(tmp_path):
    """Create a CMIP6-style config file."""
    config_file = tmp_path / "cmip6_config.ini"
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
def alternate_config_file(tmp_path):
    """Create an alternate config file with different project."""
    config_file = tmp_path / "alternate_config.ini"
    config_content = """[AltProject]
valid = project|variable
name = variable
dataset_id = project|variable
mass = project|variable
pattern = variable
local = variable

project = AltProject

[mass]
top_dir = moose:/alt

[local]
top_dir = /tmp/alt
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestEq:
    """Tests for the __eq__ method."""

    def test_eq_same_object_equals_itself(self, minimal_config_file):
        """Test that an object equals itself."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj == drs_obj

    def test_eq_two_empty_objects_equal(self, minimal_config_file):
        """Test two objects with same config and no data are equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj1 == drs_obj2

    def test_eq_with_same_facets(self, minimal_config_file):
        """Test objects with same facets are equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        assert drs_obj1 == drs_obj2

    def test_eq_with_different_facets(self, minimal_config_file):
        """Test objects with different facets are not equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject", "variable": "pr"})

        assert drs_obj1 != drs_obj2

    def test_eq_with_same_state(self, minimal_config_file):
        """Test objects with same state are equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._state = state.make_state("available")
        drs_obj2._state = state.make_state("available")

        assert drs_obj1 == drs_obj2

    def test_eq_with_different_state(self, minimal_config_file):
        """Test objects with different state are not equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._state = state.make_state("available")
        drs_obj2._state = state.make_state("withdrawn")

        assert drs_obj1 != drs_obj2

    def test_eq_with_one_state_none(self, minimal_config_file):
        """Test objects where one has state and other is None are not equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._state = state.make_state("available")
        drs_obj2._state = None

        assert drs_obj1 != drs_obj2

    def test_eq_with_same_files(self, minimal_config_file):
        """Test objects with same files list are equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        files = ["file1.nc", "file2.nc"]
        drs_obj1._files = files.copy()
        drs_obj2._files = files.copy()

        assert drs_obj1 == drs_obj2

    def test_eq_with_different_files(self, minimal_config_file):
        """Test objects with different files list are not equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._files = ["file1.nc", "file2.nc"]
        drs_obj2._files = ["file1.nc", "file3.nc"]

        assert drs_obj1 != drs_obj2

    def test_eq_with_different_file_order(self, minimal_config_file):
        """Test objects with same files in different order are not equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._files = ["file1.nc", "file2.nc"]
        drs_obj2._files = ["file2.nc", "file1.nc"]

        # List equality is order-sensitive
        assert drs_obj1 != drs_obj2

    def test_eq_complete_objects_equal(self, cmip6_config_file):
        """Test fully populated objects with same data are equal."""
        cfg = config.Config(cmip6_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj2 = drs.DataRefSyntax(cfg, "CMIP6")

        facets = {
            "project": "CMIP6",
            "institute": "MOHC",
            "source_id": "HadGEM3-GC31-LL",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f3",
            "table_id": "Amon",
            "grid": "gn",
            "variable": "tas"
        }
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)
        drs_obj1._state = state.make_state("available")
        drs_obj2._state = state.make_state("available")
        drs_obj1._files = ["tas_Amon_HadGEM3_r1i1p1.nc"]
        drs_obj2._files = ["tas_Amon_HadGEM3_r1i1p1.nc"]

        assert drs_obj1 == drs_obj2

    def test_eq_with_different_project_config(self, minimal_config_file, alternate_config_file):
        """Test objects with different project configs are not equal."""
        cfg1 = config.Config(minimal_config_file)
        cfg2 = config.Config(alternate_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg1, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg2, "AltProject")

        assert drs_obj1 != drs_obj2

    def test_eq_returns_false_for_non_drs_object(self, minimal_config_file):
        """Test equality returns False when compared to non-DRS object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj != "not a DRS object"
        assert drs_obj != 42
        assert drs_obj != None
        assert drs_obj != []
        assert drs_obj != {}

    def test_eq_returns_false_for_different_class(self, minimal_config_file):
        """Test equality returns False for object of different class."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        class FakeDataRefSyntax:
            def __init__(self):
                self._project_config = {}
                self.facets = {}
                self.state = None
                self.files = []

        fake_obj = FakeDataRefSyntax()
        assert drs_obj != fake_obj

    def test_eq_symmetric(self, minimal_config_file):
        """Test equality is symmetric: if a == b then b == a."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        assert drs_obj1 == drs_obj2
        assert drs_obj2 == drs_obj1

    def test_eq_transitive(self, minimal_config_file):
        """Test equality is transitive: if a == b and b == c then a == c."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj3 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)
        drs_obj3.fill_facets_from_dict(facets)

        assert drs_obj1 == drs_obj2
        assert drs_obj2 == drs_obj3
        assert drs_obj1 == drs_obj3

    def test_eq_reflexive(self, minimal_config_file):
        """Test equality is reflexive: a == a."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj._state = state.make_state("available")
        drs_obj._files = ["file1.nc"]

        assert drs_obj == drs_obj

    def test_eq_consistent(self, minimal_config_file):
        """Test equality is consistent: multiple calls return same result."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        # Multiple comparisons should give same result
        results = [drs_obj1 == drs_obj2 for _ in range(5)]
        assert all(results)

    def test_eq_with_empty_files_vs_no_files(self, minimal_config_file):
        """Test objects with empty files list are equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        # Both have empty files list by default
        assert drs_obj1.files == []
        assert drs_obj2.files == []
        assert drs_obj1 == drs_obj2

    def test_eq_with_none_state_vs_none_state(self, minimal_config_file):
        """Test objects with both None state are equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        # Both have None state by default
        assert drs_obj1.state is None
        assert drs_obj2.state is None
        assert drs_obj1 == drs_obj2

    def test_eq_checks_project_config(self, minimal_config_file):
        """Test that project_config is checked in equality."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        # Both should have same project config
        assert drs_obj1._project_config == drs_obj2._project_config
        assert drs_obj1 == drs_obj2

    def test_eq_checks_facets(self, minimal_config_file):
        """Test that facets dictionary is checked in equality."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

        assert drs_obj1.facets == drs_obj2.facets
        assert drs_obj1 == drs_obj2

    def test_eq_checks_state_object(self, minimal_config_file):
        """Test that state object is checked in equality."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._state = state.make_state("available")
        drs_obj2._state = state.make_state("available")

        # State objects are different instances but have same name
        assert drs_obj1._state is not drs_obj2._state
        assert drs_obj1.state.name() == drs_obj2.state.name()
        assert drs_obj1 == drs_obj2

    def test_eq_checks_files_list(self, minimal_config_file):
        """Test that files list is checked in equality."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        files = ["file1.nc", "file2.nc"]
        drs_obj1._files = files.copy()
        drs_obj2._files = files.copy()

        # Files lists are different instances but have same content
        assert drs_obj1._files is not drs_obj2._files
        assert drs_obj1.files == drs_obj2.files
        assert drs_obj1 == drs_obj2

    def test_eq_with_additional_facets(self, minimal_config_file):
        """Test objects where one has extra facets are not equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject"})

        assert drs_obj1 != drs_obj2

    def test_eq_after_modification(self, minimal_config_file):
        """Test equality changes after modifying one object."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        # Initially equal
        assert drs_obj1 == drs_obj2

        # Modify one
        drs_obj1._files.append("file1.nc")

        # No longer equal
        assert drs_obj1 != drs_obj2

    def test_eq_different_states_all_combinations(self, minimal_config_file):
        """Test equality with different state combinations."""
        cfg = config.Config(minimal_config_file)
        states_to_test = ["available", "embargoed", "withdrawn", "superseded"]

        for state1 in states_to_test:
            for state2 in states_to_test:
                drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
                drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

                drs_obj1._state = state.make_state(state1)
                drs_obj2._state = state.make_state(state2)

                if state1 == state2:
                    assert drs_obj1 == drs_obj2
                else:
                    assert drs_obj1 != drs_obj2

    def test_eq_with_complex_facets(self, cmip6_config_file):
        """Test equality with many facets."""
        cfg = config.Config(cmip6_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj2 = drs.DataRefSyntax(cfg, "CMIP6")

        facets = {
            "project": "CMIP6",
            "institute": "MOHC",
            "source_id": "HadGEM3-GC31-LL",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f3",
            "table_id": "Amon",
            "grid": "gn",
            "variable": "tas"
        }
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets.copy())

        assert drs_obj1 == drs_obj2

    def test_eq_with_many_files(self, minimal_config_file):
        """Test equality with many files."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        files = [f"file{i}.nc" for i in range(10)]
        drs_obj1._files = files.copy()
        drs_obj2._files = files.copy()

        assert drs_obj1 == drs_obj2

    def test_eq_not_equal_implies_ne(self, minimal_config_file):
        """Test that not equal via == means True via !=."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject", "variable": "pr"})

        assert not (drs_obj1 == drs_obj2)
        assert drs_obj1 != drs_obj2

    def test_eq_equal_implies_not_ne(self, minimal_config_file):
        """Test that equal via == means False via !=."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        assert drs_obj1 == drs_obj2
        assert not (drs_obj1 != drs_obj2)

    def test_eq_uses_properties_not_private_attrs(self, minimal_config_file):
        """Test that __eq__ uses public properties (facets, state, files)."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        # Set using public properties
        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

        # Should be equal
        assert drs_obj1 == drs_obj2

    def test_eq_with_special_characters_in_facets(self, minimal_config_file):
        """Test equality with special characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas-with-dashes"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        assert drs_obj1 == drs_obj2

    def test_eq_with_paths_in_files(self, minimal_config_file):
        """Test equality with full paths in files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        files = ["/tmp/test/data1.nc", "/tmp/test/data2.nc"]
        drs_obj1._files = files.copy()
        drs_obj2._files = files.copy()

        assert drs_obj1 == drs_obj2
