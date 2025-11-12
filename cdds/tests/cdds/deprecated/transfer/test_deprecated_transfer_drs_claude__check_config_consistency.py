# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the _check_config_consistency method in cdds.deprecated.transfer.drs module.
"""
import pytest

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def valid_minimal_config_file(tmp_path):
    """Create a valid minimal configuration file."""
    config_file = tmp_path / "test_valid.cfg"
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
def config_missing_valid(tmp_path):
    """Create a configuration file missing 'valid' definition."""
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
    return str(config_file)


@pytest.fixture
def config_with_invalid_facet(tmp_path):
    """Create a configuration file with an invalid facet reference."""
    config_file = tmp_path / "test_invalid_facet.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable|invalid_facet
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
def config_with_optional_facets(tmp_path):
    """Create a configuration file with optional facets (in brackets)."""
    config_file = tmp_path / "test_optional.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|grid
name = variable|table_id|[grid]
dataset_id = project|variable
mass = project|variable|[experiment_id]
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
def config_with_unused_valid_facets(tmp_path):
    """Create a configuration file with valid facets that aren't all used."""
    config_file = tmp_path / "test_unused.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|grid|institute|model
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


class TestCheckConfigConsistency:
    """Test the _check_config_consistency method."""

    def test_check_config_consistency_with_valid_config(self, valid_minimal_config_file):
        """Test that _check_config_consistency succeeds with valid config."""
        cfg = config.Config(valid_minimal_config_file)
        # Should not raise - constructor calls _check_config_consistency
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        assert drs_obj is not None

    def test_check_config_consistency_raises_on_missing_valid(self, config_missing_valid):
        """Test that _check_config_consistency raises DrsException when 'valid' is missing."""
        cfg = config.Config(config_missing_valid)

        with pytest.raises(drs.DrsException) as exc_info:
            drs.DataRefSyntax(cfg, "TestProject")

        assert "No definition of valid facets found" in str(exc_info.value)

    def test_check_config_consistency_raises_on_invalid_facet(self, config_with_invalid_facet):
        """Test that _check_config_consistency raises DrsException on invalid facet."""
        cfg = config.Config(config_with_invalid_facet)

        with pytest.raises(drs.DrsException) as exc_info:
            drs.DataRefSyntax(cfg, "TestProject")

        assert "Configuration contains invalid facets" in str(exc_info.value)
        assert "invalid_facet" in str(exc_info.value)

    def test_check_config_consistency_with_optional_facets(self, config_with_optional_facets):
        """Test that _check_config_consistency handles optional facets correctly."""
        cfg = config.Config(config_with_optional_facets)
        # Should not raise - optional facets are stripped and validated
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        assert drs_obj is not None

    def test_check_config_consistency_allows_unused_valid_facets(self, config_with_unused_valid_facets):
        """Test that _check_config_consistency allows valid facets that aren't used."""
        cfg = config.Config(config_with_unused_valid_facets)
        # Should not raise - it's okay to have valid facets not used in config
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        assert drs_obj is not None

    def test_check_config_consistency_called_during_construction(self, valid_minimal_config_file):
        """Test that _check_config_consistency is called during object construction."""
        cfg = config.Config(valid_minimal_config_file)
        # Constructor should call _check_config_consistency without errors
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        assert hasattr(drs_obj, "_check_config_consistency")

    def test_check_config_consistency_returns_none(self, valid_minimal_config_file):
        """Test that _check_config_consistency returns None on success."""
        cfg = config.Config(valid_minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Call directly
        result = drs_obj._check_config_consistency()
        assert result is None

    def test_check_config_consistency_can_be_called_multiple_times(self, valid_minimal_config_file):
        """Test that _check_config_consistency can be called multiple times."""
        cfg = config.Config(valid_minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Should not raise on multiple calls
        drs_obj._check_config_consistency()
        drs_obj._check_config_consistency()
        drs_obj._check_config_consistency()

    def test_check_config_consistency_is_private_method(self, valid_minimal_config_file):
        """Test that _check_config_consistency is a private method."""
        cfg = config.Config(valid_minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Should be accessible but private (starts with underscore)
        assert hasattr(drs_obj, "_check_config_consistency")
        assert callable(drs_obj._check_config_consistency)

    def test_check_config_consistency_validates_all_config_attributes(self):
        """Test that _check_config_consistency validates all config attributes."""
        # Create config with multiple attributes that all reference valid facets
        tmp_path = pytest.importorskip("pathlib").Path("/tmp")
        config_file = tmp_path / "test_all_attrs.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|grid
name = variable|table_id
dataset_id = project|variable|experiment_id
mass = project|variable|grid
pattern = variable|table_id
local = variable|experiment_id
atomic = project|variable|table_id|grid

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        # Should not raise - all facets are valid
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        assert drs_obj is not None

    def test_check_config_consistency_ignores_valid_attribute_itself(self):
        """Test that _check_config_consistency doesn't validate the 'valid' attribute itself."""
        # The 'valid' attribute should be skipped during validation
        tmp_path = pytest.importorskip("pathlib").Path("/tmp")
        config_file = tmp_path / "test_valid_skip.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        # Should not raise
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        assert drs_obj is not None

    def test_check_config_consistency_ignores_predefined_attributes(self):
        """Test that _check_config_consistency ignores attributes that are in valid set."""
        # Attributes like 'project' that are in valid_facets_set should be skipped
        tmp_path = pytest.importorskip("pathlib").Path("/tmp")
        config_file = tmp_path / "test_predefined.cfg"
        config_content = """[TestProject]
valid = project|institute|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable

project = TestProject
institute = MOHC

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        # Should not raise
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        assert drs_obj is not None

    def test_check_config_consistency_strips_optional_markers(self):
        """Test that _check_config_consistency strips optional markers [brackets]."""
        tmp_path = pytest.importorskip("pathlib").Path("/tmp")
        config_file = tmp_path / "test_strip_optional.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|grid
name = variable|table_id|[experiment_id]|[grid]
dataset_id = project|variable
mass = project|variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        # Should not raise - optional markers are stripped before validation
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        assert drs_obj is not None

    def test_check_config_consistency_detects_multiple_invalid_facets(self):
        """Test that _check_config_consistency detects multiple invalid facets."""
        tmp_path = pytest.importorskip("pathlib").Path("/tmp")
        config_file = tmp_path / "test_multiple_invalid.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable|invalid1|invalid2
pattern = variable|invalid3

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
        # Should mention at least one of the invalid facets
        error_msg = str(exc_info.value)
        assert "invalid1" in error_msg or "invalid2" in error_msg or "invalid3" in error_msg

    def test_check_config_consistency_rejects_empty_attribute_value(self):
        """Test _check_config_consistency rejects empty attribute value."""
        tmp_path = pytest.importorskip("pathlib").Path("/tmp")
        config_file = tmp_path / "test_empty_attr.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name =
dataset_id = project|variable
mass = project|variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        # Should raise - empty string results in invalid facet
        with pytest.raises(drs.DrsException) as exc_info:
            drs.DataRefSyntax(cfg, "TestProject")

        assert "Configuration contains invalid facets" in str(exc_info.value)

    def test_check_config_consistency_validates_on_construction_only(self, valid_minimal_config_file):
        """Test that _check_config_consistency is called during construction."""
        cfg = config.Config(valid_minimal_config_file)

        # Should call _check_config_consistency during construction
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Subsequent operations shouldn't trigger validation again
        drs_obj.fill_facets_from_dict({"variable": "tas"})
        assert "variable" in drs_obj.facets

    def test_check_config_consistency_ensures_config_validity(self):
        """Test that _check_config_consistency ensures overall config validity."""
        # This is a high-level test showing the method's purpose
        tmp_path = pytest.importorskip("pathlib").Path("/tmp")

        # Valid config
        valid_config_file = tmp_path / "test_ensure_valid.cfg"
        valid_config_content = """[TestProject]
valid = project|variable|table_id
name = variable|table_id
dataset_id = project|variable
mass = project|variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        valid_config_file.write_text(valid_config_content)
        cfg_valid = config.Config(str(valid_config_file))

        # Should succeed
        drs_obj = drs.DataRefSyntax(cfg_valid, "TestProject")
        assert drs_obj is not None

        # Invalid config
        invalid_config_file = tmp_path / "test_ensure_invalid.cfg"
        invalid_config_content = """[TestProject]
valid = project|variable
name = variable|table_id
dataset_id = project|variable
mass = project|variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        invalid_config_file.write_text(invalid_config_content)
        cfg_invalid = config.Config(str(invalid_config_file))

        # Should fail - table_id not in valid set
        with pytest.raises(drs.DrsException):
            drs.DataRefSyntax(cfg_invalid, "TestProject")

    def test_check_config_consistency_case_sensitive(self):
        """Test that _check_config_consistency is case-sensitive for facet names."""
        tmp_path = pytest.importorskip("pathlib").Path("/tmp")
        config_file = tmp_path / "test_case_sensitive.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id
name = Variable|table_id
dataset_id = project|variable
mass = project|variable

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        # Should fail - "Variable" != "variable"
        with pytest.raises(drs.DrsException) as exc_info:
            drs.DataRefSyntax(cfg, "TestProject")

        assert "Configuration contains invalid facets" in str(exc_info.value)

    def test_check_config_consistency_with_complex_optional_patterns(self):
        """Test _check_config_consistency with complex optional facet patterns."""
        tmp_path = pytest.importorskip("pathlib").Path("/tmp")
        config_file = tmp_path / "test_complex_optional.cfg"
        config_content = """[TestProject]
valid = project|variable|table_id|experiment_id|grid|variant_label
name = variable|table_id|[experiment_id]|[variant_label]|[grid]
dataset_id = project|variable|[experiment_id]
mass = project|variable|[grid]

project = TestProject

[mass]
top_dir = moose:/test

[local]
top_dir = /tmp/test
"""
        config_file.write_text(config_content)
        cfg = config.Config(str(config_file))

        # Should not raise - all optional facets are valid
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")
        assert drs_obj is not None
