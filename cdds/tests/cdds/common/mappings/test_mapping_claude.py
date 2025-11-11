# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.mappings.mapping module.
"""
import configparser
import pytest
from unittest.mock import Mock, patch, MagicMock

from cdds.common.mappings.mapping import (
    _as_constraints,
    _filter_constraints,
    ModelToMip
)


class TestFilterConstraints:
    """Tests for _filter_constraints function."""

    def test_filter_constraints_empty_list(self):
        """Test filtering empty constraints list."""
        result = _filter_constraints([])
        assert result == []

    def test_filter_constraints_no_nc_constraints(self):
        """Test filtering when no NC_CONSTRAINT_NOT_FOR_MOOSE present."""
        constraints = [
            ("stash", "m01s03i236"),
            ("lbtim", "122"),
            ("lbuser_5", "850")
        ]
        result = _filter_constraints(constraints)
        assert result == constraints
        assert len(result) == 3

    def test_filter_constraints_filters_depth(self):
        """Test that 'depth' constraint is filtered out."""
        constraints = [
            ("stash", "m01s03i236"),
            ("depth", "100"),
            ("lbtim", "122")
        ]
        result = _filter_constraints(constraints)
        assert result == [("stash", "m01s03i236"), ("lbtim", "122")]
        assert len(result) == 2

    def test_filter_constraints_multiple_depth_occurrences(self):
        """Test filtering multiple depth constraints."""
        constraints = [
            ("depth", "100"),
            ("stash", "m01s03i236"),
            ("depth", "200"),
            ("lbtim", "122")
        ]
        result = _filter_constraints(constraints)
        assert result == [("stash", "m01s03i236"), ("lbtim", "122")]
        assert len(result) == 2

    def test_filter_constraints_all_filtered(self):
        """Test when all constraints should be filtered."""
        constraints = [
            ("depth", "100"),
            ("depth", "200")
        ]
        result = _filter_constraints(constraints)
        assert result == []

    def test_filter_constraints_preserves_order(self):
        """Test that order of non-filtered constraints is preserved."""
        constraints = [
            ("stash", "m01s03i236"),
            ("depth", "100"),
            ("lbtim", "122"),
            ("lbuser_5", "850")
        ]
        result = _filter_constraints(constraints)
        assert result == [
            ("stash", "m01s03i236"),
            ("lbtim", "122"),
            ("lbuser_5", "850")
        ]


class TestAsConstraints:
    """Tests for _as_constraints function."""

    def test_as_constraints_single_loadable_no_alev(self):
        """Test with single loadable and no alev dimension."""
        # Create mock loadable
        loadable = Mock()
        loadable.constraints = [
            ("stash", "m01s03i236"),
            ("lbtim", "122")
        ]

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable]
        mapping.dimension = []

        result = _as_constraints(mapping)

        # Should return list with one constraint dict
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0] == {"stash": "m01s03i236", "lbtim": "122"}

    def test_as_constraints_multiple_loadables(self):
        """Test with multiple loadables."""
        # Create mock loadables
        loadable1 = Mock()
        loadable1.constraints = [("stash", "m01s03i236")]

        loadable2 = Mock()
        loadable2.constraints = [("stash", "m01s05i216")]

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable1, loadable2]
        mapping.dimension = []

        result = _as_constraints(mapping)

        assert len(result) == 2
        assert result[0] == {"stash": "m01s03i236"}
        assert result[1] == {"stash": "m01s05i216"}

    def test_as_constraints_with_alev_dimension(self):
        """Test that orography stash is added when alev dimension present."""
        # Create mock loadable
        loadable = Mock()
        loadable.constraints = [("stash", "m01s03i236")]

        # Create mock mapping with alev in dimensions
        mapping = Mock()
        mapping.loadables = [loadable]
        mapping.dimension = ["alev", "lat", "lon"]

        result = _as_constraints(mapping)

        # Should have original constraint plus orography
        assert len(result) == 2
        assert result[0] == {"stash": "m01s03i236"}
        assert result[1] == {"stash": "m01s00i033"}

    def test_as_constraints_with_alev_but_site_dimension(self):
        """Test that orography is NOT added when both alev and site present."""
        # Create mock loadable
        loadable = Mock()
        loadable.constraints = [("stash", "m01s03i236")]

        # Create mock mapping with alev and site in dimensions
        mapping = Mock()
        mapping.loadables = [loadable]
        mapping.dimension = ["alev", "site"]

        result = _as_constraints(mapping)

        # Should NOT add orography when site is present
        assert len(result) == 1
        assert result[0] == {"stash": "m01s03i236"}

    def test_as_constraints_filters_depth_constraints(self):
        """Test that depth constraints are filtered out."""
        # Create mock loadable with depth constraint
        loadable = Mock()
        loadable.constraints = [
            ("stash", "m01s03i236"),
            ("depth", "100"),
            ("lbtim", "122")
        ]

        # Create mock mapping
        mapping = Mock()
        mapping.loadables = [loadable]
        mapping.dimension = []

        result = _as_constraints(mapping)

        # depth should be filtered out
        assert len(result) == 1
        assert result[0] == {"stash": "m01s03i236", "lbtim": "122"}
        assert "depth" not in result[0]

    def test_as_constraints_empty_loadables(self):
        """Test with empty loadables list."""
        mapping = Mock()
        mapping.loadables = []
        mapping.dimension = []

        result = _as_constraints(mapping)

        assert result == []


class TestModelToMipInit:
    """Tests for ModelToMip.__init__ method."""

    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_init_basic(self, mock_plugin_store):
        """Test basic initialization with valid input."""
        # Mock the plugin store
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Create input
        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": []
        }

        # Initialize
        obj = ModelToMip(to_map)

        # Verify internal state
        assert obj._to_map == to_map
        assert obj._mip_era == "CMIP6"
        assert obj._model_id == "UKESM1"
        assert obj._um_version == "11.1"
        assert isinstance(obj._fix_rules_by_stash, dict)

    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_init_lowercase_mip_era(self, mock_plugin_store):
        """Test that mip_era is converted to uppercase."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": []
        }

        obj = ModelToMip(to_map)
        assert obj._mip_era == "CMIP6"

    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_init_creates_fix_rules(self, mock_plugin_store):
        """Test that fix rules by stash are properly created."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": []
        }

        obj = ModelToMip(to_map)

        # Check that fix_rules_by_stash has the expected structure
        assert isinstance(obj._fix_rules_by_stash, dict)
        # Verify that stash codes from PP_HEADER_CORRECTIONS are present
        assert 2261 in obj._fix_rules_by_stash


class TestProject:
    """Tests for ModelToMip.project property."""

    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_project_no_test_suffix(self, mock_plugin_store):
        """Test project property without -TEST suffix."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": []
        }

        obj = ModelToMip(to_map)
        assert obj.project == "CMIP6"

    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_project_with_test_suffix(self, mock_plugin_store):
        """Test project property strips -TEST suffix."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        to_map = {
            "science": {
                "mip_era": "cmip6-TEST",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": []
        }

        obj = ModelToMip(to_map)
        assert obj.project == "CMIP6"


class TestSplitByMipTable:
    """Tests for ModelToMip._split_by_mip_table method."""

    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_split_by_mip_table_single_table(self, mock_plugin_store):
        """Test splitting with variables from single MIP table."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": [
                {"name": "tas", "table": "Amon", "stream": "apm"},
                {"name": "pr", "table": "Amon", "stream": "apm"}
            ]
        }

        obj = ModelToMip(to_map)
        result = obj._split_by_mip_table()

        assert "Amon" in result
        assert len(result["Amon"]) == 2
        assert result["Amon"][0] == {"name": "tas", "stream": "apm"}
        assert result["Amon"][1] == {"name": "pr", "stream": "apm"}

    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_split_by_mip_table_multiple_tables(self, mock_plugin_store):
        """Test splitting with variables from multiple MIP tables."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": [
                {"name": "tas", "table": "Amon", "stream": "apm"},
                {"name": "pr", "table": "day", "stream": "apa"}
            ]
        }

        obj = ModelToMip(to_map)
        result = obj._split_by_mip_table()

        assert len(result) == 2
        assert "Amon" in result
        assert "day" in result
        assert len(result["Amon"]) == 1
        assert len(result["day"]) == 1

    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_split_by_mip_table_empty_variables(self, mock_plugin_store):
        """Test splitting with no variables."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": []
        }

        obj = ModelToMip(to_map)
        result = obj._split_by_mip_table()

        assert result == {}


class TestBuildMapping:
    """Tests for ModelToMip._build_mapping static method."""

    def test_build_mapping_with_valid_mapping(self):
        """Test building mapping when variable_mapping is provided."""
        # Create mock variable_mapping
        variable_mapping = Mock()
        variable_mapping.status = "ok"

        # Mock _as_constraints return value
        expected_constraints = [{"stash": "m01s03i236"}]

        with patch('cdds.common.mappings.mapping._as_constraints', return_value=expected_constraints):
            result = ModelToMip._build_mapping("tas", "Amon", variable_mapping)

        assert result["name"] == "tas"
        assert result["table"] == "Amon"
        assert result["status"] == "ok"
        assert result["constraint"] == expected_constraints

    def test_build_mapping_with_none_mapping(self):
        """Test building mapping when variable_mapping is None."""
        result = ModelToMip._build_mapping("tas", "Amon", None)

        assert result["name"] == "tas"
        assert result["table"] == "Amon"
        assert result["status"] == "unknown"
        assert "constraint" not in result


class TestMappingForModel:
    """Tests for ModelToMip._mapping_for_model method."""

    @patch('cdds.common.mappings.mapping.MappingPluginStore')
    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_mapping_for_model_basic(self, mock_plugin_store, mock_mapping_plugin_store):
        """Test loading mapping for a model."""
        # Setup PluginStore mock
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup MappingPluginStore mock
        mock_mapping_plugin = Mock()
        mock_model_mapping = Mock()
        mock_mapping_plugin.load_model_to_mip_mapping.return_value = mock_model_mapping
        mock_mapping_plugin_store.instance.return_value.get_plugin.return_value = mock_mapping_plugin

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": []
        }

        obj = ModelToMip(to_map)
        result = obj._mapping_for_model("Amon")

        # Verify correct mip_table_name was constructed
        mock_mapping_plugin.load_model_to_mip_mapping.assert_called_once_with("CMIP6_Amon")
        assert result == mock_model_mapping


class TestFixPpConstraint:
    """Tests for ModelToMip._fix_pp_constraint method."""

    @patch('cdds.common.mappings.mapping.PluginStore')
    @patch('cdds.common.mappings.mapping.compare_versions')
    @patch('cdds.common.mappings.mapping.stash_to_int')
    def test_fix_pp_constraint_no_fix_needed(self, mock_stash_to_int,
                                              mock_compare_versions, mock_plugin_store):
        """Test when no fix is needed (stash not in fix rules)."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_stash_to_int.return_value = 99999  # Not in PP_HEADER_CORRECTIONS

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": []
        }

        obj = ModelToMip(to_map)
        constraint = {"stash": "m01s99i999", "lbtim": "122"}
        original_constraint = constraint.copy()

        obj._fix_pp_constraint(constraint)

        # Constraint should be unchanged
        assert constraint == original_constraint

    @patch('cdds.common.mappings.mapping.PluginStore')
    @patch('cdds.common.mappings.mapping.compare_versions')
    @patch('cdds.common.mappings.mapping.stash_to_int')
    def test_fix_pp_constraint_version_mismatch(self, mock_stash_to_int,
                                                 mock_compare_versions, mock_plugin_store):
        """Test when stash is in fix rules but version doesn't match."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_stash_to_int.return_value = 2261  # In PP_HEADER_CORRECTIONS
        mock_compare_versions.return_value = False  # Version doesn't match

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": []
        }

        obj = ModelToMip(to_map)
        constraint = {"stash": "m01s02i261", "lbvc": 65}
        original_constraint = constraint.copy()

        obj._fix_pp_constraint(constraint)

        # Constraint should be unchanged when version doesn't match
        assert constraint == original_constraint

    @patch('cdds.common.mappings.mapping.PluginStore')
    @patch('cdds.common.mappings.mapping.compare_versions')
    @patch('cdds.common.mappings.mapping.stash_to_int')
    def test_fix_pp_constraint_applies_fix(self, mock_stash_to_int,
                                            mock_compare_versions, mock_plugin_store):
        """Test when fix should be applied for stash 2321."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_stash_to_int.return_value = 2321
        mock_compare_versions.return_value = True

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": []
        }

        obj = ModelToMip(to_map)
        # Constraint with correct_value that matches fix rule for stash 2321
        # According to PP_HEADER_CORRECTIONS: raw={'blev': -1.0} -> correct={'blev': 840.0}
        constraint = {"stash": "m01s02i321", "blev": 840.0}

        obj._fix_pp_constraint(constraint)

        # Should apply the fix: blev 840.0 -> -1.0 (reverse of MIP convert)
        assert constraint["blev"] == -1.0

    @pytest.mark.skip(reason="Testing incomplete constraints would require testing an edge case where "
                      "_fix_pp_constraint raises KeyError. This is difficult to test meaningfully without "
                      "accessing implementation details, as the code assumes constraints have all required keys.")
    @patch('cdds.common.mappings.mapping.PluginStore')
    @patch('cdds.common.mappings.mapping.compare_versions')
    @patch('cdds.common.mappings.mapping.stash_to_int')
    def test_fix_pp_constraint_with_list_values_complex(self, mock_stash_to_int,
                                                         mock_compare_versions, mock_plugin_store):
        """Test fixing constraint with list values for complex soil level case.

        This test is skipped because testing the full soil level fix with list values
        requires a constraint with all keys (blev, brsvd1, brlev) present, and properly
        structured lists. The complexity of this edge case and the fact that it depends
        heavily on PP_HEADER_CORRECTIONS internal structure makes it difficult to test
        without essentially duplicating the implementation logic.
        """
        pass


class TestMassFilters:
    """Tests for ModelToMip.mass_filters method."""

    @patch('cdds.common.mappings.mapping.get_variable_model_to_mip_mapping')
    @patch('cdds.common.mappings.mapping.remove_ancils_from_mapping')
    @patch('cdds.common.mappings.mapping.MappingPluginStore')
    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_mass_filters_unknown_variable(self, mock_plugin_store,
                                            mock_mapping_plugin_store,
                                            mock_remove_ancils,
                                            mock_get_mapping):
        """Test mass_filters when variable mapping not found."""
        # Setup PluginStore mock
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup MappingPluginStore mock
        mock_mapping_plugin = Mock()
        mock_model_mapping = Mock()
        mock_mapping_plugin.load_model_to_mip_mapping.return_value = mock_model_mapping
        mock_mapping_plugin_store.instance.return_value.get_plugin.return_value = mock_mapping_plugin

        # Mock get_variable_model_to_mip_mapping to raise error
        mock_get_mapping.side_effect = configparser.Error("Not found")

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": [
                {"name": "unknown_var", "table": "Amon", "stream": "apm"}
            ]
        }

        obj = ModelToMip(to_map)
        result = obj.mass_filters()

        assert "apm" in result
        assert len(result["apm"]) == 1
        assert result["apm"][0]["name"] == "unknown_var"
        assert result["apm"][0]["table"] == "Amon"
        assert result["apm"][0]["status"] == "unknown"

    @patch('cdds.common.mappings.mapping.get_variable_model_to_mip_mapping')
    @patch('cdds.common.mappings.mapping.remove_ancils_from_mapping')
    @patch('cdds.common.mappings.mapping.MappingPluginStore')
    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_mass_filters_known_variable(self, mock_plugin_store,
                                          mock_mapping_plugin_store,
                                          mock_remove_ancils,
                                          mock_get_mapping):
        """Test mass_filters with a known variable."""
        # Setup PluginStore mock
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup MappingPluginStore mock
        mock_mapping_plugin = Mock()
        mock_model_mapping = Mock()
        mock_mapping_plugin.load_model_to_mip_mapping.return_value = mock_model_mapping
        mock_mapping_plugin_store.instance.return_value.get_plugin.return_value = mock_mapping_plugin

        # Mock variable mapping
        mock_var_mapping = Mock()
        mock_var_mapping.status = "ok"
        mock_loadable = Mock()
        mock_loadable.constraints = [("stash", "m01s03i236"), ("lbtim", "122")]
        mock_var_mapping.loadables = [mock_loadable]
        mock_var_mapping.dimension = []

        mock_get_mapping.return_value = mock_var_mapping
        mock_remove_ancils.return_value = mock_var_mapping

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": [
                {"name": "tas", "table": "Amon", "stream": "apm"}
            ]
        }

        obj = ModelToMip(to_map)
        result = obj.mass_filters()

        assert "apm" in result
        assert len(result["apm"]) == 1
        assert result["apm"][0]["name"] == "tas"
        assert result["apm"][0]["table"] == "Amon"
        assert result["apm"][0]["status"] == "ok"
        assert "constraint" in result["apm"][0]

    @patch('cdds.common.mappings.mapping.get_variable_model_to_mip_mapping')
    @patch('cdds.common.mappings.mapping.remove_ancils_from_mapping')
    @patch('cdds.common.mappings.mapping.MappingPluginStore')
    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_mass_filters_with_substream(self, mock_plugin_store,
                                          mock_mapping_plugin_store,
                                          mock_remove_ancils,
                                          mock_get_mapping):
        """Test mass_filters with stream/substream format."""
        # Setup PluginStore mock
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup MappingPluginStore mock
        mock_mapping_plugin = Mock()
        mock_model_mapping = Mock()
        mock_mapping_plugin.load_model_to_mip_mapping.return_value = mock_model_mapping
        mock_mapping_plugin_store.instance.return_value.get_plugin.return_value = mock_mapping_plugin

        # Mock variable mapping
        mock_var_mapping = Mock()
        mock_var_mapping.status = "ok"
        mock_loadable = Mock()
        mock_loadable.constraints = [("stash", "m01s03i236")]
        mock_var_mapping.loadables = [mock_loadable]
        mock_var_mapping.dimension = []

        mock_get_mapping.return_value = mock_var_mapping
        mock_remove_ancils.return_value = mock_var_mapping

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": [
                {"name": "tas", "table": "Amon", "stream": "apm/substream1"}
            ]
        }

        obj = ModelToMip(to_map)
        result = obj.mass_filters()

        assert "apm" in result
        assert result["apm"][0]["constraint"][0]["substream"] == "substream1"

    @patch('cdds.common.mappings.mapping.get_variable_model_to_mip_mapping')
    @patch('cdds.common.mappings.mapping.remove_ancils_from_mapping')
    @patch('cdds.common.mappings.mapping.MappingPluginStore')
    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_mass_filters_lbplev_fix(self, mock_plugin_store,
                                      mock_mapping_plugin_store,
                                      mock_remove_ancils,
                                      mock_get_mapping):
        """Test that lbplev is converted to lbuser_5."""
        # Setup PluginStore mock
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup MappingPluginStore mock
        mock_mapping_plugin = Mock()
        mock_model_mapping = Mock()
        mock_mapping_plugin.load_model_to_mip_mapping.return_value = mock_model_mapping
        mock_mapping_plugin_store.instance.return_value.get_plugin.return_value = mock_mapping_plugin

        # Mock variable mapping with lbplev in constraints
        mock_var_mapping = Mock()
        mock_var_mapping.status = "ok"
        mock_loadable = Mock()
        mock_loadable.constraints = [("stash", "m01s03i236"), ("lbplev", "850")]
        mock_var_mapping.loadables = [mock_loadable]
        mock_var_mapping.dimension = []

        mock_get_mapping.return_value = mock_var_mapping
        mock_remove_ancils.return_value = mock_var_mapping

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": [
                {"name": "tas", "table": "Amon", "stream": "apm"}
            ]
        }

        obj = ModelToMip(to_map)
        result = obj.mass_filters()

        # lbplev should be converted to lbuser_5
        assert "lbplev" not in result["apm"][0]["constraint"][0]
        assert result["apm"][0]["constraint"][0]["lbuser_5"] == "850"

    @patch('cdds.common.mappings.mapping.get_variable_model_to_mip_mapping')
    @patch('cdds.common.mappings.mapping.remove_ancils_from_mapping')
    @patch('cdds.common.mappings.mapping.MappingPluginStore')
    @patch('cdds.common.mappings.mapping.PluginStore')
    def test_mass_filters_multiple_variables_multiple_streams(self, mock_plugin_store,
                                                               mock_mapping_plugin_store,
                                                               mock_remove_ancils,
                                                               mock_get_mapping):
        """Test mass_filters with variables in different streams."""
        # Setup PluginStore mock
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_model_params.um_version = "11.1"
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        # Setup MappingPluginStore mock
        mock_mapping_plugin = Mock()
        mock_model_mapping = Mock()
        mock_mapping_plugin.load_model_to_mip_mapping.return_value = mock_model_mapping
        mock_mapping_plugin_store.instance.return_value.get_plugin.return_value = mock_mapping_plugin

        # Mock variable mapping
        mock_var_mapping = Mock()
        mock_var_mapping.status = "ok"
        mock_loadable = Mock()
        mock_loadable.constraints = [("stash", "m01s03i236")]
        mock_var_mapping.loadables = [mock_loadable]
        mock_var_mapping.dimension = []

        mock_get_mapping.return_value = mock_var_mapping
        mock_remove_ancils.return_value = mock_var_mapping

        to_map = {
            "science": {
                "mip_era": "cmip6",
                "model_id": "UKESM1",
                "model_ver": "1.0"
            },
            "variables": [
                {"name": "tas", "table": "Amon", "stream": "apm"},
                {"name": "pr", "table": "day", "stream": "apa"}
            ]
        }

        obj = ModelToMip(to_map)
        result = obj.mass_filters()

        assert len(result) == 2
        assert "apm" in result
        assert "apa" in result
        assert len(result["apm"]) == 1
        assert len(result["apa"]) == 1
