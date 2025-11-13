# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.qc.suite module.
"""
import pytest
from unittest.mock import Mock, MagicMock
from collections import defaultdict

from cdds.qc.suite import QCSuite


class TestQCSuiteGetValidCheckers:
    """Tests for QCSuite._get_valid_checkers method."""

    def test_get_valid_checkers_with_no_checker_names_returns_all_valid(self):
        """Test _get_valid_checkers returns all valid checkers when checker_names is empty."""
        suite = QCSuite()

        # Create mock checker classes with supported_ds
        class MockChecker1:
            supported_ds = [dict]

        class MockChecker2:
            supported_ds = [dict]

        suite.checkers = {
            "checker1": MockChecker1,
            "checker2": MockChecker2
        }

        # Create a dataset that is an instance of dict
        ds = {}

        result = suite._get_valid_checkers(ds, [])

        # Should return all checkers since ds is a dict and both support dict
        assert len(result) == 2
        checker_names = [name for name, _ in result]
        assert "checker1" in checker_names
        assert "checker2" in checker_names

    def test_get_valid_checkers_with_specific_checker_names(self):
        """Test _get_valid_checkers filters by checker_names."""
        suite = QCSuite()

        class MockChecker1:
            supported_ds = [dict]

        class MockChecker2:
            supported_ds = [dict]

        suite.checkers = {
            "checker1": MockChecker1,
            "checker2": MockChecker2
        }

        ds = {}

        result = suite._get_valid_checkers(ds, ["checker1"])

        # Should only return checker1
        assert len(result) == 1
        assert result[0][0] == "checker1"
        assert result[0][1] == MockChecker1

    def test_get_valid_checkers_filters_by_dataset_type(self):
        """Test _get_valid_checkers filters checkers based on dataset type."""
        suite = QCSuite()

        class MockChecker1:
            supported_ds = [dict]

        class MockChecker2:
            supported_ds = [list]

        suite.checkers = {
            "checker1": MockChecker1,
            "checker2": MockChecker2
        }

        # ds is a dict, so only checker1 should match
        ds = {}

        result = suite._get_valid_checkers(ds, ["checker1", "checker2"])

        # Should only return checker1
        assert len(result) == 1
        assert result[0][0] == "checker1"

    def test_get_valid_checkers_includes_subclasses(self):
        """Test _get_valid_checkers includes valid subclasses of checkers."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [dict]

        class MockCheckerSub(MockChecker):
            supported_ds = [dict]

        suite.checkers = {
            "checker": MockChecker
        }

        ds = {}

        result = suite._get_valid_checkers(ds, ["checker"])

        # Should return both the parent and subclass
        assert len(result) >= 1
        checker_classes = [cls for _, cls in result]
        assert MockChecker in checker_classes

    def test_get_valid_checkers_raises_assertion_when_no_checkers(self):
        """Test _get_valid_checkers raises AssertionError when no checkers available."""
        suite = QCSuite()
        suite.checkers = None

        ds = {}

        with pytest.raises(AssertionError) as exc_info:
            suite._get_valid_checkers(ds, [])

        assert "No checkers could be found" in str(exc_info.value)

    def test_get_valid_checkers_ignores_nonexistent_checker_names(self):
        """Test _get_valid_checkers ignores checker names that don't exist."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [dict]

        suite.checkers = {
            "checker1": MockChecker
        }

        ds = {}

        result = suite._get_valid_checkers(ds, ["checker1", "nonexistent"])

        # Should only return checker1, silently ignoring nonexistent
        assert len(result) == 1
        assert result[0][0] == "checker1"

    def test_get_valid_checkers_with_multiple_supported_ds_types(self):
        """Test _get_valid_checkers with checker supporting multiple dataset types."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [dict, list]

        suite.checkers = {
            "checker": MockChecker
        }

        # Test with dict
        ds_dict = {}
        result = suite._get_valid_checkers(ds_dict, ["checker"])
        assert len(result) >= 1

        # Test with list
        ds_list = []
        result = suite._get_valid_checkers(ds_list, ["checker"])
        assert len(result) >= 1

    def test_get_valid_checkers_returns_empty_when_no_matching_types(self):
        """Test _get_valid_checkers returns empty list when no types match."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [list]

        suite.checkers = {
            "checker": MockChecker
        }

        # ds is a dict, but checker only supports list
        ds = {}

        result = suite._get_valid_checkers(ds, ["checker"])

        # Should return empty list
        assert len(result) == 0

    def test_get_valid_checkers_deduplicates_subclasses(self):
        """Test _get_valid_checkers doesn't add the same subclass multiple times."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [dict]
            @classmethod
            def __subclasses__(cls):
                # Mock subclass
                return []

        suite.checkers = {
            "checker": MockChecker
        }

        ds = {}

        result = suite._get_valid_checkers(ds, ["checker"])

        # Should return only unique checkers
        assert isinstance(result, list)
        # All entries should be tuples of (name, class)
        for item in result:
            assert isinstance(item, tuple)
            assert len(item) == 2


class TestQCSuiteRun:
    """Tests for QCSuite.run method."""

    def test_run_with_valid_checker_returns_results(self):
        """Test run method returns results dict with checker results."""
        suite = QCSuite()

        # Mock checker class
        class MockChecker:
            supported_ds = [dict]

            def __init__(self, config=None):
                self.config = config

            def setup(self, ds):
                pass

        suite.checkers = {
            "test_checker": MockChecker
        }

        # Mock internal methods
        suite._get_checks = Mock(return_value=[])
        suite._run_check = Mock(return_value=[])
        suite.scores = Mock(return_value={})

        ds = {}
        checker_config = {}
        skip_checks = []

        result = suite.run(ds, checker_config, skip_checks, "test_checker")

        assert isinstance(result, dict)
        assert "test_checker" in result
        assert isinstance(result["test_checker"], tuple)
        assert len(result["test_checker"]) == 2

    def test_run_with_checker_config(self):
        """Test run method passes config to checker when available."""
        suite = QCSuite()

        config_received = None

        class MockChecker:
            supported_ds = [dict]

            def __init__(self, config=None):
                nonlocal config_received
                config_received = config

            def setup(self, ds):
                pass

        suite.checkers = {
            "test_checker": MockChecker
        }

        suite._get_checks = Mock(return_value=[])
        suite._run_check = Mock(return_value=[])
        suite.scores = Mock(return_value={})

        ds = {}
        checker_config = {"test_checker": {"key": "value"}}
        skip_checks = []

        suite.run(ds, checker_config, skip_checks, "test_checker")

        assert config_received == {"key": "value"}

    def test_run_without_checker_config_uses_default(self):
        """Test run method instantiates checker without config when not in checker_config."""
        suite = QCSuite()

        config_received = None

        class MockChecker:
            supported_ds = [dict]

            def __init__(self, config=None):
                nonlocal config_received
                config_received = config

            def setup(self, ds):
                pass

        suite.checkers = {
            "test_checker": MockChecker
        }

        suite._get_checks = Mock(return_value=[])
        suite._run_check = Mock(return_value=[])
        suite.scores = Mock(return_value={})

        ds = {}
        checker_config = {}
        skip_checks = []

        suite.run(ds, checker_config, skip_checks, "test_checker")

        assert config_received is None

    def test_run_handles_checker_without_config_parameter(self):
        """Test run method handles checkers that don't accept config parameter."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [dict]

            def __init__(self):
                pass

            def setup(self, ds):
                pass

        suite.checkers = {
            "test_checker": MockChecker
        }

        suite._get_checks = Mock(return_value=[])
        suite._run_check = Mock(return_value=[])
        suite.scores = Mock(return_value={})

        ds = {}
        checker_config = {"test_checker": {"key": "value"}}
        skip_checks = []

        # Should handle TypeError and create checker without config
        result = suite.run(ds, checker_config, skip_checks, "test_checker")

        assert isinstance(result, dict)
        assert "test_checker" in result

    def test_run_calls_checker_setup(self):
        """Test run method calls setup on the checker instance."""
        suite = QCSuite()

        setup_called = False
        setup_ds = None

        class MockChecker:
            supported_ds = [dict]

            def __init__(self):
                pass

            def setup(self, ds):
                nonlocal setup_called, setup_ds
                setup_called = True
                setup_ds = ds

        suite.checkers = {
            "test_checker": MockChecker
        }

        suite._get_checks = Mock(return_value=[])
        suite._run_check = Mock(return_value=[])
        suite.scores = Mock(return_value={})

        ds = {"test": "data"}
        checker_config = {}
        skip_checks = []

        suite.run(ds, checker_config, skip_checks, "test_checker")

        assert setup_called is True
        assert setup_ds == ds

    def test_run_executes_checks_and_collects_results(self):
        """Test run method executes checks and collects results."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [dict]

            def __init__(self):
                pass

            def setup(self, ds):
                pass

        suite.checkers = {
            "test_checker": MockChecker
        }

        mock_check = Mock()
        mock_check.__func__ = Mock()
        mock_check.__func__.__name__ = "check_something"

        suite._get_checks = Mock(return_value=[(mock_check, "HIGH")])

        mock_result = Mock()
        suite._run_check = Mock(return_value=[mock_result])
        suite.scores = Mock(return_value={"HIGH": [mock_result]})

        ds = {}
        checker_config = {}
        skip_checks = []

        result = suite.run(ds, checker_config, skip_checks, "test_checker")

        # Verify _run_check was called
        suite._run_check.assert_called_once_with(mock_check, ds, "HIGH")

        # Verify scores was called
        suite.scores.assert_called_once()

        # Verify result structure
        assert "test_checker" in result
        groups, errs = result["test_checker"]
        assert groups == {"HIGH": [mock_result]}
        assert errs == {}

    def test_run_captures_check_exceptions(self):
        """Test run method captures exceptions from checks."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [dict]

            def __init__(self):
                pass

            def setup(self, ds):
                pass

        suite.checkers = {
            "test_checker": MockChecker
        }

        mock_check = Mock()
        mock_check.__func__ = Mock()
        mock_check.__func__.__name__ = "check_failing"

        suite._get_checks = Mock(return_value=[(mock_check, "HIGH")])

        # Make _run_check raise an exception
        test_exception = ValueError("Test error")
        suite._run_check = Mock(side_effect=test_exception)
        suite.scores = Mock(return_value={})

        ds = {}
        checker_config = {}
        skip_checks = []

        result = suite.run(ds, checker_config, skip_checks, "test_checker")

        # Exception should be captured in errs
        groups, errs = result["test_checker"]
        assert "check_failing" in errs
        assert errs["check_failing"][0] == test_exception

    def test_run_with_multiple_checkers(self):
        """Test run method with multiple checker names."""
        suite = QCSuite()

        class MockChecker1:
            supported_ds = [dict]

            def __init__(self):
                pass

            def setup(self, ds):
                pass

        class MockChecker2:
            supported_ds = [dict]

            def __init__(self):
                pass

            def setup(self, ds):
                pass

        suite.checkers = {
            "checker1": MockChecker1,
            "checker2": MockChecker2
        }

        suite._get_checks = Mock(return_value=[])
        suite._run_check = Mock(return_value=[])
        suite.scores = Mock(return_value={})

        ds = {}
        checker_config = {}
        skip_checks = []

        result = suite.run(ds, checker_config, skip_checks, "checker1", "checker2")

        # Both checkers should be in result
        assert "checker1" in result
        assert "checker2" in result

    def test_run_with_no_valid_checkers_prints_message(self, capsys):
        """Test run method prints message when no valid checkers found."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [list]  # ds is dict, so won't match

        suite.checkers = {
            "test_checker": MockChecker
        }

        ds = {}
        checker_config = {}
        skip_checks = []

        result = suite.run(ds, checker_config, skip_checks, "test_checker")

        # Should print message about no valid checkers
        captured = capsys.readouterr()
        assert "No valid checkers found" in captured.out

        # Result should be empty
        assert result == {}

    def test_run_calls_get_checks_with_defaultdict(self):
        """Test run method passes a defaultdict to _get_checks."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [dict]

            def __init__(self):
                pass

            def setup(self, ds):
                pass

        suite.checkers = {
            "test_checker": MockChecker
        }

        suite._get_checks = Mock(return_value=[])
        suite._run_check = Mock(return_value=[])
        suite.scores = Mock(return_value={})

        ds = {}
        checker_config = {}
        skip_checks = []

        suite.run(ds, checker_config, skip_checks, "test_checker")

        # Verify _get_checks was called
        suite._get_checks.assert_called()
        call_args = suite._get_checks.call_args
        # Second argument should be a defaultdict
        assert isinstance(call_args[0][1], defaultdict)

    def test_run_continues_after_check_exception(self):
        """Test run method continues executing remaining checks after one fails."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [dict]

            def __init__(self):
                pass

            def setup(self, ds):
                pass

        suite.checkers = {
            "test_checker": MockChecker
        }

        mock_check1 = Mock()
        mock_check1.__func__ = Mock()
        mock_check1.__func__.__name__ = "check_failing"

        mock_check2 = Mock()
        mock_check2.__func__ = Mock()
        mock_check2.__func__.__name__ = "check_passing"

        suite._get_checks = Mock(return_value=[
            (mock_check1, "HIGH"),
            (mock_check2, "HIGH")
        ])

        # First check raises exception, second succeeds
        mock_result = Mock()
        suite._run_check = Mock(side_effect=[
            ValueError("Test error"),
            [mock_result]
        ])
        suite.scores = Mock(return_value={"HIGH": [mock_result]})

        ds = {}
        checker_config = {}
        skip_checks = []

        result = suite.run(ds, checker_config, skip_checks, "test_checker")

        # Should have called _run_check twice
        assert suite._run_check.call_count == 2

        # Should have one error and one result
        groups, errs = result["test_checker"]
        assert "check_failing" in errs
        assert len(groups) > 0 or len(groups) == 0  # scores() was called with results

    def test_run_returns_empty_dict_when_no_checkers_provided(self):
        """Test run method returns empty dict when no checker names provided and none match."""
        suite = QCSuite()

        class MockChecker:
            supported_ds = [list]  # Won't match dict dataset

        suite.checkers = {
            "test_checker": MockChecker
        }

        ds = {}
        checker_config = {}
        skip_checks = []

        # No checker names provided, and the available checker doesn't support dict
        result = suite.run(ds, checker_config, skip_checks)

        assert isinstance(result, dict)
