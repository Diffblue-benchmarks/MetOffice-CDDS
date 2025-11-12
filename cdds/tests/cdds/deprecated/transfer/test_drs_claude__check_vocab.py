"""
Tests for cdds.deprecated.transfer.drs._check_vocab method.

The _check_vocab method returns True if the check_vocab option is set to "True"
in the options section, and False otherwise. It's used to determine whether to
perform controlled vocabulary checking during facet filling operations.
"""

import pytest
from cdds.deprecated.transfer import drs, config


@pytest.fixture
def minimal_config_file(tmp_path):
    """Create a minimal config file without check_vocab option."""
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
def config_with_check_vocab_true(tmp_path):
    """Create a config file with check_vocab = True."""
    config_file = tmp_path / "config_check_vocab_true.ini"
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

[options]
check_vocab = True
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_check_vocab_false(tmp_path):
    """Create a config file with check_vocab = False."""
    config_file = tmp_path / "config_check_vocab_false.ini"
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

[options]
check_vocab = False
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_options_no_check_vocab(tmp_path):
    """Create a config file with options section but no check_vocab."""
    config_file = tmp_path / "config_options_no_check_vocab.ini"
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

[options]
some_other_option = value
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_check_vocab_lowercase_true(tmp_path):
    """Create a config file with check_vocab = true (lowercase)."""
    config_file = tmp_path / "config_check_vocab_lowercase.ini"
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

[options]
check_vocab = true
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestCheckVocab:
    """Tests for the _check_vocab method."""

    def test_check_vocab_returns_boolean(self, minimal_config_file):
        """Test _check_vocab returns a boolean value."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        assert isinstance(result, bool)

    def test_check_vocab_false_when_no_options_section(self, minimal_config_file):
        """Test _check_vocab returns False when options section missing."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        assert result is False

    def test_check_vocab_true_when_set_to_true(self, config_with_check_vocab_true):
        """Test _check_vocab returns True when check_vocab = True."""
        cfg = config.Config(config_with_check_vocab_true)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        assert result is True

    def test_check_vocab_false_when_set_to_false(self, config_with_check_vocab_false):
        """Test _check_vocab returns False when check_vocab = False."""
        cfg = config.Config(config_with_check_vocab_false)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        assert result is False

    def test_check_vocab_false_when_option_not_in_options(self, config_with_options_no_check_vocab):
        """Test _check_vocab returns False when check_vocab not in options section."""
        cfg = config.Config(config_with_options_no_check_vocab)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        assert result is False

    def test_check_vocab_false_for_lowercase_true(self, config_with_check_vocab_lowercase_true):
        """Test _check_vocab returns False for lowercase 'true' (case-sensitive)."""
        cfg = config.Config(config_with_check_vocab_lowercase_true)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        # Method checks for exact string "True", not "true"
        assert result is False

    def test_check_vocab_consistent_results(self, config_with_check_vocab_true):
        """Test _check_vocab returns consistent results."""
        cfg = config.Config(config_with_check_vocab_true)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj._check_vocab()
        result2 = drs_obj._check_vocab()

        assert result1 == result2

    def test_check_vocab_same_across_instances(self, config_with_check_vocab_true):
        """Test _check_vocab returns same result across different instances."""
        cfg = config.Config(config_with_check_vocab_true)
        drs_obj1 = drs.DataRefSyntax(cfg, "TestProject")
        drs_obj2 = drs.DataRefSyntax(cfg, "TestProject")

        result1 = drs_obj1._check_vocab()
        result2 = drs_obj2._check_vocab()

        assert result1 == result2

    def test_check_vocab_different_for_different_configs(self, minimal_config_file, config_with_check_vocab_true):
        """Test _check_vocab returns different results for different configs."""
        cfg1 = config.Config(minimal_config_file)
        drs_obj1 = drs.DataRefSyntax(cfg1, "TestProject")

        cfg2 = config.Config(config_with_check_vocab_true)
        drs_obj2 = drs.DataRefSyntax(cfg2, "TestProject")

        result1 = drs_obj1._check_vocab()
        result2 = drs_obj2._check_vocab()

        assert result1 is False
        assert result2 is True
        assert result1 != result2

    def test_check_vocab_checks_string_true(self, config_with_check_vocab_true):
        """Test _check_vocab specifically checks for string "True"."""
        cfg = config.Config(config_with_check_vocab_true)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # The method checks self._option["check_vocab"] == "True"
        result = drs_obj._check_vocab()

        assert result is True

    def test_check_vocab_integration_with_fill_facets_from_dict(self, config_with_check_vocab_true):
        """Test _check_vocab is used in fill_facets_from_dict for CV checking."""
        cfg = config.Config(config_with_check_vocab_true)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _check_vocab should return True, which means CV check would be performed
        assert drs_obj._check_vocab() is True

        # fill_facets_from_dict uses _check_vocab to decide whether to check vocab
        # Since _passes_cv_check is a stub that always returns True, this should work
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

    def test_check_vocab_integration_without_vocab_check(self, minimal_config_file):
        """Test fill_facets_from_dict works without vocab checking."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # _check_vocab should return False, so CV check is skipped
        assert drs_obj._check_vocab() is False

        # Should work without CV checking
        drs_obj.fill_facets_from_dict({"project": "TestProject", "variable": "tas"})

    def test_check_vocab_uses_optional_section(self, config_with_check_vocab_true):
        """Test _check_vocab uses the _option attribute from optional options section."""
        cfg = config.Config(config_with_check_vocab_true)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # The method checks self._option dictionary
        result = drs_obj._check_vocab()

        # Should be True because options section has check_vocab = True
        assert result is True

    def test_check_vocab_handles_empty_options(self, config_with_options_no_check_vocab):
        """Test _check_vocab handles options section with other keys."""
        cfg = config.Config(config_with_options_no_check_vocab)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        # check_vocab not in options, should return False
        assert result is False

    def test_check_vocab_false_by_default(self, minimal_config_file):
        """Test _check_vocab defaults to False when not configured."""
        cfg = config.Config(minimal_config_file)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        # Default behavior is False
        assert result is False

    def test_check_vocab_explicit_true_required(self, config_with_check_vocab_true):
        """Test _check_vocab requires explicit "True" string value."""
        cfg = config.Config(config_with_check_vocab_true)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        # Only exact string "True" makes it return True
        assert result is True

    def test_check_vocab_case_sensitive_check(self, config_with_check_vocab_lowercase_true):
        """Test _check_vocab check is case-sensitive."""
        cfg = config.Config(config_with_check_vocab_lowercase_true)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        # "true" != "True", should return False
        assert result is False


@pytest.fixture
def config_with_check_vocab_yes(tmp_path):
    """Create a config file with check_vocab = Yes."""
    config_file = tmp_path / "config_check_vocab_yes.ini"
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

[options]
check_vocab = Yes
"""
    config_file.write_text(config_content)
    return str(config_file)


@pytest.fixture
def config_with_check_vocab_1(tmp_path):
    """Create a config file with check_vocab = 1."""
    config_file = tmp_path / "config_check_vocab_1.ini"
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

[options]
check_vocab = 1
"""
    config_file.write_text(config_content)
    return str(config_file)


class TestCheckVocabEdgeCases:
    """Additional edge case tests for _check_vocab method."""

    def test_check_vocab_false_for_yes(self, config_with_check_vocab_yes):
        """Test _check_vocab returns False for 'Yes' (not 'True')."""
        cfg = config.Config(config_with_check_vocab_yes)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        # Only "True" is recognized, not "Yes"
        assert result is False

    def test_check_vocab_false_for_numeric_1(self, config_with_check_vocab_1):
        """Test _check_vocab returns False for '1' (not 'True')."""
        cfg = config.Config(config_with_check_vocab_1)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        result = drs_obj._check_vocab()

        # Only "True" is recognized, not "1"
        assert result is False

    def test_check_vocab_same_result_multiple_calls(self, config_with_check_vocab_true):
        """Test _check_vocab returns same result on multiple calls."""
        cfg = config.Config(config_with_check_vocab_true)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        results = [drs_obj._check_vocab() for _ in range(5)]

        # All results should be True
        assert all(r is True for r in results)
        # All results should be identical
        assert len(set(results)) == 1

    def test_check_vocab_doesnt_modify_state(self, config_with_check_vocab_true):
        """Test _check_vocab doesn't modify object state."""
        cfg = config.Config(config_with_check_vocab_true)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Get initial state
        initial_option = drs_obj._option.copy()

        # Call _check_vocab
        _ = drs_obj._check_vocab()

        # State should be unchanged
        assert drs_obj._option == initial_option

    def test_check_vocab_read_only_operation(self, config_with_check_vocab_true):
        """Test _check_vocab is a read-only operation."""
        cfg = config.Config(config_with_check_vocab_true)
        drs_obj = drs.DataRefSyntax(cfg, "TestProject")

        # Store reference to options
        options_before = id(drs_obj._option)

        # Call _check_vocab multiple times
        for _ in range(3):
            _ = drs_obj._check_vocab()

        # Options object should be the same (not recreated)
        options_after = id(drs_obj._option)
        assert options_before == options_after
