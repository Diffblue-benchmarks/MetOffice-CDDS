# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.runner.__init__ method.

Tests the ExtractRunner class initialization including:
- __init__
"""

import pytest
from unittest.mock import Mock

from cdds.extract.runner import ExtractRunner


def create_mock_args(request_name="test_request", streams=None):
    """Helper to create mock args object."""
    args = Mock()
    args.request = request_name
    args.streams = streams
    return args


def create_mock_lang():
    """Helper to create mock language strings dictionary."""
    return {
        "user_settings": "User: {}",
        "stream_not_selected": "No streams selected",
        "stream_ancil": "Skipping ancil stream",
        "stream_start": "Processing stream {} from {} to {}",
        "stream_skip_data": "Skipping stream {}: {}",
        "block_start": "Block {} for stream {} from {} to {}",
        "block_success": "Block {} succeeded",
        "block_fail": "Block {} failed: {}",
        "extract_failed": "Extract failed",
        "moose_fail": "MOOSE failure: code {}, output {}",
        "script_end": "Script ending",
        "extract_success": "Extract successful",
        "extract_failed": "Extract failed",
        "extract_quality": "Extract completed with quality issues",
    }


class TestExtractRunnerInit:
    """Test ExtractRunner.__init__ method."""

    def test_init_with_basic_args_and_language(self):
        """Test basic initialization of ExtractRunner object."""
        args = create_mock_args()
        language = create_mock_lang()

        runner = ExtractRunner(args, language)

        assert runner.args is args
        assert runner.lang is language
        assert runner.args.request == "test_request"
        assert runner.args.streams is None

    def test_init_with_streams_in_args(self):
        """Test initialization when args contains streams."""
        streams = ["ap4", "o2", "ap6"]
        args = create_mock_args(streams=streams)
        language = create_mock_lang()

        runner = ExtractRunner(args, language)

        assert runner.args is args
        assert runner.lang is language
        assert runner.args.streams == streams

    def test_init_with_different_request_name(self):
        """Test initialization with different request name."""
        args = create_mock_args(request_name="custom_request_name.json")
        language = create_mock_lang()

        runner = ExtractRunner(args, language)

        assert runner.args.request == "custom_request_name.json"
        assert runner.lang is language

    def test_init_with_empty_language_dict(self):
        """Test initialization with empty language dictionary."""
        args = create_mock_args()
        language = {}

        runner = ExtractRunner(args, language)

        assert runner.args is args
        assert runner.lang == {}

    def test_init_with_minimal_args(self):
        """Test initialization with minimal args object."""
        args = Mock()
        args.request = "minimal.json"
        language = create_mock_lang()

        runner = ExtractRunner(args, language)

        assert runner.args is args
        assert runner.args.request == "minimal.json"

    def test_init_preserves_args_attributes(self):
        """Test that initialization preserves all args attributes."""
        args = Mock()
        args.request = "test.json"
        args.streams = ["ap4"]
        args.some_other_attribute = "value"
        args.numeric_attribute = 42
        language = create_mock_lang()

        runner = ExtractRunner(args, language)

        assert runner.args.request == "test.json"
        assert runner.args.streams == ["ap4"]
        assert runner.args.some_other_attribute == "value"
        assert runner.args.numeric_attribute == 42

    def test_init_preserves_language_entries(self):
        """Test that initialization preserves all language dictionary entries."""
        args = create_mock_args()
        language = {
            "key1": "value1",
            "key2": "value2",
            "nested": {"inner_key": "inner_value"},
        }

        runner = ExtractRunner(args, language)

        assert runner.lang["key1"] == "value1"
        assert runner.lang["key2"] == "value2"
        assert runner.lang["nested"]["inner_key"] == "inner_value"

    def test_init_args_and_lang_are_separate_attributes(self):
        """Test that args and lang are stored as separate attributes."""
        args = create_mock_args()
        language = create_mock_lang()

        runner = ExtractRunner(args, language)

        assert hasattr(runner, 'args')
        assert hasattr(runner, 'lang')
        assert runner.args is not runner.lang

    def test_init_with_none_streams(self):
        """Test initialization when streams is explicitly None."""
        args = create_mock_args(streams=None)
        language = create_mock_lang()

        runner = ExtractRunner(args, language)

        assert runner.args.streams is None

    def test_init_with_empty_streams_list(self):
        """Test initialization when streams is an empty list."""
        args = create_mock_args(streams=[])
        language = create_mock_lang()

        runner = ExtractRunner(args, language)

        assert runner.args.streams == []

    def test_init_with_single_stream(self):
        """Test initialization with a single stream."""
        args = create_mock_args(streams=["ap4"])
        language = create_mock_lang()

        runner = ExtractRunner(args, language)

        assert runner.args.streams == ["ap4"]
        assert len(runner.args.streams) == 1
