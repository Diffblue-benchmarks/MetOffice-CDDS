# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the DataRefSyntax._passes_cv_check method in cdds.deprecated.transfer.drs module.

NOTE: _passes_cv_check is currently a stub method that always returns True.
The implementation comment states: "Stub - waiting on controlled vocabs to be finalised."
These tests verify the current stub behavior and will need to be expanded when
the actual CV check functionality is implemented.
"""
import pytest

from cdds.deprecated.transfer import drs, config


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal valid configuration file for testing."""
    config_file = tmp_path / "test_minimal.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id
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
def config_with_check_vocab(tmp_path):
    """Create a configuration file with check_vocab option enabled."""
    config_file = tmp_path / "test_check_vocab.cfg"
    config_content = """[TestProject]
valid = project|variable|table_id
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

[options]
check_vocab = True
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestPassesCvCheck:
    """Tests for DataRefSyntax._passes_cv_check method."""

    def test_passes_cv_check_returns_true(self, minimal_config_file):
        """Test that _passes_cv_check returns True (stub implementation)."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._passes_cv_check()

        # Current stub implementation always returns True
        assert result is True

    def test_passes_cv_check_returns_boolean(self, minimal_config_file):
        """Test that _passes_cv_check returns a boolean type."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._passes_cv_check()

        assert isinstance(result, bool)

    def test_passes_cv_check_with_no_facets(self, minimal_config_file):
        """Test _passes_cv_check with no facets defined."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # No facets are defined yet
        assert drs_obj._facets == {}

        result = drs_obj._passes_cv_check()

        # Should still return True (stub always returns True)
        assert result is True

    def test_passes_cv_check_with_facets_defined(self, minimal_config_file):
        """Test _passes_cv_check with facets defined."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Add some facets
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        result = drs_obj._passes_cv_check()

        # Should still return True (stub always returns True)
        assert result is True

    def test_passes_cv_check_multiple_calls_consistent(self, minimal_config_file):
        """Test that _passes_cv_check returns consistent result across multiple calls."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._passes_cv_check()
        result2 = drs_obj._passes_cv_check()
        result3 = drs_obj._passes_cv_check()

        # All calls should return True
        assert result1 is True
        assert result2 is True
        assert result3 is True

    def test_passes_cv_check_independent_of_check_vocab_option(self, config_with_check_vocab):
        """Test that _passes_cv_check behavior is independent of check_vocab option.

        Note: The check_vocab option controls whether _passes_cv_check is called,
        but doesn't affect what _passes_cv_check returns.
        """
        cfg = config.Config(config_with_check_vocab)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._passes_cv_check()

        # Should return True regardless of check_vocab setting
        assert result is True

    def test_passes_cv_check_used_in_fill_facets_from_dict(self, config_with_check_vocab):
        """Test that _passes_cv_check is called during fill_facets_from_dict when check_vocab is True.

        Since _passes_cv_check currently always returns True, fill_facets_from_dict should succeed.
        """
        cfg = config.Config(config_with_check_vocab)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # This should succeed because _passes_cv_check returns True
        drs_obj.fill_facets_from_dict({"variable": "tas", "table_id": "Amon"})

        # Verify facets were set
        assert drs_obj._facets["variable"] == "tas"
        assert drs_obj._facets["table_id"] == "Amon"

    def test_passes_cv_check_stub_comment_indicates_future_implementation(self, minimal_config_file):
        """Test documenting that _passes_cv_check is a stub awaiting implementation.

        This test serves as documentation that the current implementation is a placeholder.
        When controlled vocabularies are implemented, this method will need actual CV checking logic.
        """
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Current stub implementation
        result = drs_obj._passes_cv_check()
        assert result is True

        # TODO: When CV checking is implemented, this test should be updated to verify:
        # - Valid facet values pass CV check
        # - Invalid facet values fail CV check
        # - Appropriate controlled vocabularies are consulted
