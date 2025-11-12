"""
Tests for cdds.deprecated.transfer.drs.__ne__ method.

The __ne__ method is the inverse of __eq__. It returns True when two
DataRefSyntax objects are not equal, and False when they are equal.
It's implemented as: return not self.__eq__(other)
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


class TestNe:
    """Tests for the __ne__ method."""

    def test_ne_same_object_not_unequal(self, minimal_config_file):
        """Test that an object is not unequal to itself."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert not (drs_obj != drs_obj)

    def test_ne_two_empty_objects_not_unequal(self, minimal_config_file):
        """Test two objects with same config and no data are not unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        assert not (drs_obj1 != drs_obj2)

    def test_ne_with_same_facets_not_unequal(self, minimal_config_file):
        """Test objects with same facets are not unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        assert not (drs_obj1 != drs_obj2)

    def test_ne_with_different_facets_are_unequal(self, minimal_config_file):
        """Test objects with different facets are unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject", "variable": "pr"})

        assert drs_obj1 != drs_obj2

    def test_ne_with_different_state_are_unequal(self, minimal_config_file):
        """Test objects with different state are unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._state = state.make_state("available")
        drs_obj2._state = state.make_state("withdrawn")

        assert drs_obj1 != drs_obj2

    def test_ne_with_same_state_not_unequal(self, minimal_config_file):
        """Test objects with same state are not unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._state = state.make_state("available")
        drs_obj2._state = state.make_state("available")

        assert not (drs_obj1 != drs_obj2)

    def test_ne_with_different_files_are_unequal(self, minimal_config_file):
        """Test objects with different files list are unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._files = ["file1.nc", "file2.nc"]
        drs_obj2._files = ["file1.nc", "file3.nc"]

        assert drs_obj1 != drs_obj2

    def test_ne_with_same_files_not_unequal(self, minimal_config_file):
        """Test objects with same files list are not unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        files = ["file1.nc", "file2.nc"]
        drs_obj1._files = files.copy()
        drs_obj2._files = files.copy()

        assert not (drs_obj1 != drs_obj2)

    def test_ne_with_different_project_config_are_unequal(self, minimal_config_file, alternate_config_file):
        """Test objects with different project configs are unequal."""
        cfg1 = config.Config(minimal_config_file)
        cfg2 = config.Config(alternate_config_file)

        drs_obj1 = drs.DataRefSyntax(cfg1, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg2, "AltProject")

        assert drs_obj1 != drs_obj2

    def test_ne_returns_true_for_non_drs_object(self, minimal_config_file):
        """Test inequality returns True when compared to non-DRS object."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        assert drs_obj != "not a DRS object"
        assert drs_obj != 42
        assert drs_obj != None
        assert drs_obj != []
        assert drs_obj != {}

    def test_ne_returns_true_for_different_class(self, minimal_config_file):
        """Test inequality returns True for object of different class."""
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

    def test_ne_is_opposite_of_eq_when_equal(self, minimal_config_file):
        """Test != is opposite of == when objects are equal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        # If ==, then not !=
        if drs_obj1 == drs_obj2:
            assert not (drs_obj1 != drs_obj2)

    def test_ne_is_opposite_of_eq_when_unequal(self, minimal_config_file):
        """Test != is opposite of == when objects are unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject", "variable": "pr"})

        # If not ==, then !=
        if not (drs_obj1 == drs_obj2):
            assert drs_obj1 != drs_obj2

    def test_ne_symmetric(self, minimal_config_file):
        """Test inequality is symmetric: if a != b then b != a."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject", "variable": "pr"})

        assert drs_obj1 != drs_obj2
        assert drs_obj2 != drs_obj1

    def test_ne_reflexive_false(self, minimal_config_file):
        """Test inequality is not reflexive: a != a is False."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj._state = state.make_state("available")
        drs_obj._files = ["file1.nc"]

        assert not (drs_obj != drs_obj)

    def test_ne_consistent(self, minimal_config_file):
        """Test inequality is consistent: multiple calls return same result."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject", "variable": "pr"})

        # Multiple comparisons should give same result
        results = [drs_obj1 != drs_obj2 for _ in range(5)]
        assert all(results)

    def test_ne_complete_objects_different(self, cmip6_config_file):
        """Test fully populated objects with different data are unequal."""
        cfg = config.Config(cmip6_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "CMIP6")
        drs_obj2 = drs.DataRefSyntax(cfg, "CMIP6")

        facets1 = {
            "project": "CMIP6",
            "institute": "MOHC",
            "source_id": "HadGEM3-GC31-LL",
            "experiment_id": "historical",
            "variant_label": "r1i1p1f3",
            "table_id": "Amon",
            "grid": "gn",
            "variable": "tas"
        }
        facets2 = facets1.copy()
        facets2["variable"] = "pr"  # Different variable

        drs_obj1.fill_facets_from_dict(facets1)
        drs_obj2.fill_facets_from_dict(facets2)

        assert drs_obj1 != drs_obj2

    def test_ne_complete_objects_same(self, cmip6_config_file):
        """Test fully populated objects with same data are not unequal."""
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

        assert not (drs_obj1 != drs_obj2)

    def test_ne_with_one_state_none(self, minimal_config_file):
        """Test objects where one has state and other is None are unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._state = state.make_state("available")
        drs_obj2._state = None

        assert drs_obj1 != drs_obj2

    def test_ne_with_different_file_order(self, minimal_config_file):
        """Test objects with same files in different order are unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._files = ["file1.nc", "file2.nc"]
        drs_obj2._files = ["file2.nc", "file1.nc"]

        assert drs_obj1 != drs_obj2

    def test_ne_with_additional_facets(self, minimal_config_file):
        """Test objects where one has extra facets are unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject"})

        assert drs_obj1 != drs_obj2

    def test_ne_after_modification(self, minimal_config_file):
        """Test inequality changes after modifying one object."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        # Initially not unequal (equal)
        assert not (drs_obj1 != drs_obj2)

        # Modify one
        drs_obj1._files.append("file1.nc")

        # Now unequal
        assert drs_obj1 != drs_obj2

    def test_ne_different_states_all_combinations(self, minimal_config_file):
        """Test inequality with different state combinations."""
        cfg = config.Config(minimal_config_file)
        states_to_test = ["available", "embargoed", "withdrawn", "superseded"]

        for state1 in states_to_test:
            for state2 in states_to_test:
                drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
                drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

                drs_obj1._state = state.make_state(state1)
                drs_obj2._state = state.make_state(state2)

                if state1 == state2:
                    assert not (drs_obj1 != drs_obj2)
                else:
                    assert drs_obj1 != drs_obj2

    def test_ne_implements_not_eq(self, minimal_config_file):
        """Test that __ne__ is implemented as not __eq__."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        # __ne__ should be opposite of __eq__
        assert (drs_obj1 != drs_obj2) == (not (drs_obj1 == drs_obj2))

    def test_ne_true_when_eq_false(self, minimal_config_file):
        """Test != returns True when == returns False."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject", "variable": "pr"})

        eq_result = (drs_obj1 == drs_obj2)
        ne_result = (drs_obj1 != drs_obj2)

        assert eq_result is False
        assert ne_result is True
        assert ne_result == (not eq_result)

    def test_ne_false_when_eq_true(self, minimal_config_file):
        """Test != returns False when == returns True."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        facets = {"project": "TestProject", "variable": "tas"}
        drs_obj1.fill_facets_from_dict(facets)
        drs_obj2.fill_facets_from_dict(facets)

        eq_result = (drs_obj1 == drs_obj2)
        ne_result = (drs_obj1 != drs_obj2)

        assert eq_result is True
        assert ne_result is False
        assert ne_result == (not eq_result)

    def test_ne_with_special_characters_in_facets(self, minimal_config_file):
        """Test inequality with special characters in facet values."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1.fill_facets_from_dict({"project": "TestProject", "variable": "tas-with-dashes"})
        drs_obj2.fill_facets_from_dict({"project": "TestProject", "variable": "pr-with-dashes"})

        assert drs_obj1 != drs_obj2

    def test_ne_with_paths_in_files_different(self, minimal_config_file):
        """Test inequality with different full paths in files list."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._files = ["/tmp/test/data1.nc"]
        drs_obj2._files = ["/tmp/test/data2.nc"]

        assert drs_obj1 != drs_obj2

    def test_ne_with_paths_in_files_same(self, minimal_config_file):
        """Test objects with same full paths in files are not unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        files = ["/tmp/test/data1.nc", "/tmp/test/data2.nc"]
        drs_obj1._files = files.copy()
        drs_obj2._files = files.copy()

        assert not (drs_obj1 != drs_obj2)

    def test_ne_always_opposite_of_eq(self, minimal_config_file):
        """Test that for any two objects, (a != b) == not (a == b)."""
        cfg = config.Config(minimal_config_file)

        # Test with various configurations
        test_cases = [
            # Both empty
            (drs.DataRefSyntax(cfg, "TestProject"),
             drs.DataRefSyntax(cfg, "TestProject")),
        ]

        # Add case with facets
        drs1 = drs.DataRefSyntax(cfg, "TestProject")
        drs2 = drs.DataRefSyntax(cfg, "TestProject")
        drs1.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs2.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        test_cases.append((drs1, drs2))

        # Add case with different facets
        drs3 = drs.DataRefSyntax(cfg, "TestProject")
        drs4 = drs.DataRefSyntax(cfg, "TestProject")
        drs3.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})
        drs4.fill_facets_from_dict({"project": "TestProject", "variable": "pr"})
        test_cases.append((drs3, drs4))

        for obj1, obj2 in test_cases:
            eq_result = (obj1 == obj2)
            ne_result = (obj1 != obj2)
            assert ne_result == (not eq_result), \
                f"Failed: (obj1 != obj2) should equal not (obj1 == obj2)"

    def test_ne_with_empty_vs_populated_files(self, minimal_config_file):
        """Test objects with empty vs populated files are unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._files = []
        drs_obj2._files = ["file1.nc"]

        assert drs_obj1 != drs_obj2

    def test_ne_with_empty_vs_empty_files_not_unequal(self, minimal_config_file):
        """Test objects with both empty files are not unequal."""
        cfg = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        drs_obj1._files = []
        drs_obj2._files = []

        assert not (drs_obj1 != drs_obj2)
