# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.stream_components module.
"""
import collections
import logging
import os
import pytest
import tempfile
from unittest.mock import Mock, patch, MagicMock

from cdds.convert.configure_workflow.stream_components import StreamComponents
from cdds.convert.arguments import ConvertArguments
from cdds.common.request.request import Request


class TestStreamComponentsInit:
    """Tests for StreamComponents.__init__ method."""

    @pytest.fixture
    def mock_arguments(self):
        """Provide mock ConvertArguments."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.streams = []
        mock_args.user_config_template_name = 'mip_convert.cfg.{}'
        return mock_args

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock()
        mock_req.data = Mock()
        mock_req.data.streams = ['ap4', 'ap5']
        return mock_req

    def test_init_stores_arguments(self, mock_arguments, mock_request):
        """Test that __init__ stores the arguments."""
        instance = StreamComponents(mock_arguments, mock_request)

        assert instance._arguments is mock_arguments

    def test_init_stores_request(self, mock_arguments, mock_request):
        """Test that __init__ stores the request."""
        instance = StreamComponents(mock_arguments, mock_request)

        assert instance._request is mock_request

    def test_init_stores_streams_requested(self, mock_request):
        """Test that __init__ stores streams_requested from arguments."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.streams = ['ap4', 'ap5']
        mock_args.user_config_template_name = 'mip_convert.cfg.{}'

        instance = StreamComponents(mock_args, mock_request)

        assert instance.streams_requested == ['ap4', 'ap5']

    def test_init_creates_logger(self, mock_arguments, mock_request):
        """Test that __init__ creates a logger."""
        instance = StreamComponents(mock_arguments, mock_request)

        assert instance.logger is not None
        assert isinstance(instance.logger, logging.Logger)


class TestUserConfigs:
    """Tests for StreamComponents.user_configs method."""

    @pytest.fixture
    def mock_arguments(self):
        """Provide mock ConvertArguments."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.streams = []
        mock_args.user_config_template_name = 'mip_convert.cfg.{}'
        return mock_args

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock()
        mock_req.data = Mock()
        mock_req.data.streams = ['ap4']
        return mock_req

    def test_user_configs_no_files_found_raises_error(self, mock_arguments, mock_request):
        """Test that user_configs raises FileNotFoundError when no configs found."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch('cdds.convert.configure_workflow.stream_components.component_directory', return_value=tmpdir):
                instance = StreamComponents(mock_arguments, mock_request)

                with pytest.raises(FileNotFoundError) as exc_info:
                    instance.user_configs()

                assert "No configuration files were found" in str(exc_info.value)

    def test_user_configs_finds_matching_files(self, mock_arguments, mock_request):
        """Test that user_configs finds matching configuration files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a matching config file
            config_file = os.path.join(tmpdir, 'mip_convert.cfg.grid-01')
            with open(config_file, 'w') as f:
                f.write('[section]\nkey=value\n')

            with patch('cdds.convert.configure_workflow.stream_components.component_directory', return_value=tmpdir):
                with patch('cdds.convert.configure_workflow.stream_components.PythonConfig') as mock_config_class:
                    mock_config = Mock()
                    mock_config_class.return_value = mock_config

                    instance = StreamComponents(mock_arguments, mock_request)
                    result = instance.user_configs()

                    assert 'grid-01' in result
                    assert result['grid-01'] is mock_config
                    mock_config_class.assert_called_once_with(config_file)

    def test_user_configs_ignores_non_matching_files(self, mock_arguments, mock_request):
        """Test that user_configs ignores files that don't match the pattern."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create matching and non-matching files
            matching_file = os.path.join(tmpdir, 'mip_convert.cfg.grid-01')
            non_matching_file = os.path.join(tmpdir, 'other_file.txt')

            with open(matching_file, 'w') as f:
                f.write('[section]\nkey=value\n')
            with open(non_matching_file, 'w') as f:
                f.write('content')

            with patch('cdds.convert.configure_workflow.stream_components.component_directory', return_value=tmpdir):
                with patch('cdds.convert.configure_workflow.stream_components.PythonConfig') as mock_config_class:
                    mock_config = Mock()
                    mock_config_class.return_value = mock_config

                    instance = StreamComponents(mock_arguments, mock_request)
                    result = instance.user_configs()

                    assert len(result) == 1
                    assert 'grid-01' in result

    def test_user_configs_handles_multiple_files(self, mock_arguments, mock_request):
        """Test that user_configs handles multiple configuration files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            files = ['mip_convert.cfg.grid-01', 'mip_convert.cfg.grid-02', 'mip_convert.cfg.ocean-grid']
            for filename in files:
                filepath = os.path.join(tmpdir, filename)
                with open(filepath, 'w') as f:
                    f.write('[section]\nkey=value\n')

            with patch('cdds.convert.configure_workflow.stream_components.component_directory', return_value=tmpdir):
                with patch('cdds.convert.configure_workflow.stream_components.PythonConfig') as mock_config_class:
                    mock_config_class.return_value = Mock()

                    instance = StreamComponents(mock_arguments, mock_request)
                    result = instance.user_configs()

                    assert len(result) == 3
                    assert 'grid-01' in result
                    assert 'grid-02' in result
                    assert 'ocean-grid' in result


class TestBuildStreamComponents:
    """Tests for StreamComponents.build_stream_components method."""

    @pytest.fixture
    def mock_arguments(self):
        """Provide mock ConvertArguments."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.streams = []
        mock_args.user_config_template_name = 'mip_convert.cfg.{}'
        return mock_args

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock()
        mock_req.data = Mock()
        mock_req.data.streams = ['ap4', 'ap5']
        return mock_req

    def test_build_stream_components_creates_stream_substreams(self, mock_arguments, mock_request):
        """Test that build_stream_components creates stream_substreams attribute."""
        instance = StreamComponents(mock_arguments, mock_request)

        # Mock user_configs
        mock_config = Mock()
        mock_config.sections = ['stream_ap4', 'stream_ap5_substream1']

        with patch.object(instance, 'user_configs', return_value={'grid-01': mock_config}):
            instance.build_stream_components()

            assert hasattr(instance, 'stream_substreams')
            assert isinstance(instance.stream_substreams, dict)

    def test_build_stream_components_creates_stream_components(self, mock_arguments, mock_request):
        """Test that build_stream_components creates stream_components attribute."""
        instance = StreamComponents(mock_arguments, mock_request)

        mock_config = Mock()
        mock_config.sections = ['stream_ap4']

        with patch.object(instance, 'user_configs', return_value={'grid-01': mock_config}):
            instance.build_stream_components()

            assert hasattr(instance, 'stream_components')
            assert isinstance(instance.stream_components, dict)

    def test_build_stream_components_parses_stream_without_substream(self, mock_arguments, mock_request):
        """Test parsing stream sections without substreams."""
        instance = StreamComponents(mock_arguments, mock_request)

        mock_config = Mock()
        mock_config.sections = ['stream_ap4']

        with patch.object(instance, 'user_configs', return_value={'grid-01': mock_config}):
            instance.build_stream_components()

            assert 'ap4' in instance.stream_substreams
            assert 'grid-01' in instance.stream_substreams['ap4']
            assert instance.stream_substreams['ap4']['grid-01'] == ''

    def test_build_stream_components_parses_stream_with_substream(self, mock_arguments, mock_request):
        """Test parsing stream sections with substreams."""
        instance = StreamComponents(mock_arguments, mock_request)

        mock_config = Mock()
        mock_config.sections = ['stream_ap4_sub1']

        with patch.object(instance, 'user_configs', return_value={'grid-01': mock_config}):
            instance.build_stream_components()

            assert 'ap4' in instance.stream_substreams
            assert 'grid-01' in instance.stream_substreams['ap4']
            assert instance.stream_substreams['ap4']['grid-01'] == 'sub1'

    def test_build_stream_components_filters_by_streams_property(self, mock_arguments, mock_request):
        """Test that build_stream_components filters streams based on streams property."""
        # Mock request with only ap4 in streams
        mock_req = Mock()
        mock_req.data = Mock()
        mock_req.data.streams = ['ap4']

        instance = StreamComponents(mock_arguments, mock_req)

        mock_config = Mock()
        mock_config.sections = ['stream_ap4', 'stream_ap5', 'stream_ap6']

        with patch.object(instance, 'user_configs', return_value={'grid-01': mock_config}):
            instance.build_stream_components()

            # Only ap4 should remain
            assert 'ap4' in instance.stream_substreams
            assert 'ap5' not in instance.stream_substreams
            assert 'ap6' not in instance.stream_substreams

    def test_build_stream_components_handles_multiple_components(self, mock_arguments, mock_request):
        """Test handling multiple component files for same stream."""
        instance = StreamComponents(mock_arguments, mock_request)

        mock_config1 = Mock()
        mock_config1.sections = ['stream_ap4']

        mock_config2 = Mock()
        mock_config2.sections = ['stream_ap4']

        user_configs = {
            'grid-01': mock_config1,
            'grid-02': mock_config2
        }

        with patch.object(instance, 'user_configs', return_value=user_configs):
            instance.build_stream_components()

            assert 'ap4' in instance.stream_components
            assert 'grid-01' in instance.stream_components['ap4']
            assert 'grid-02' in instance.stream_components['ap4']

    def test_build_stream_components_ignores_non_stream_sections(self, mock_arguments, mock_request):
        """Test that non-stream sections are ignored."""
        instance = StreamComponents(mock_arguments, mock_request)

        mock_config = Mock()
        mock_config.sections = ['stream_ap4', 'other_section', 'random_section']

        with patch.object(instance, 'user_configs', return_value={'grid-01': mock_config}):
            instance.build_stream_components()

            # Only ap4 should be present
            assert len(instance.stream_substreams) == 1
            assert 'ap4' in instance.stream_substreams


class TestValidateStreams:
    """Tests for StreamComponents.validate_streams method."""

    @pytest.fixture
    def mock_arguments(self):
        """Provide mock ConvertArguments."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.streams = []
        mock_args.user_config_template_name = 'mip_convert.cfg.{}'
        return mock_args

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock()
        mock_req.data = Mock()
        mock_req.data.streams = ['ap4', 'ap5']
        return mock_req

    def test_validate_streams_raises_error_when_no_active_streams(self, mock_arguments, mock_request):
        """Test that validate_streams raises RuntimeError when no active streams."""
        instance = StreamComponents(mock_arguments, mock_request)
        instance.stream_components = {}

        with pytest.raises(RuntimeError) as exc_info:
            instance.validate_streams()

        assert "No streams to process" in str(exc_info.value)

    def test_validate_streams_succeeds_with_active_streams(self, mock_arguments, mock_request, caplog):
        """Test that validate_streams succeeds when there are active streams."""
        instance = StreamComponents(mock_arguments, mock_request)
        instance.stream_components = {'ap4': ['grid-01']}

        with caplog.at_level(logging.WARNING):
            instance.validate_streams()

        # Should not raise an error

    def test_validate_streams_warns_about_inactive_streams(self, mock_arguments, mock_request, caplog):
        """Test that validate_streams warns about inactive streams."""
        # Request has ap4 and ap5, but only ap4 is active
        instance = StreamComponents(mock_arguments, mock_request)
        instance.stream_components = {'ap4': ['grid-01']}

        with caplog.at_level(logging.WARNING):
            instance.validate_streams()

        # Should log warning about ap5
        assert any("Skipping streams" in record.message for record in caplog.records)

    def test_validate_streams_no_warning_when_all_streams_active(self, mock_arguments, mock_request, caplog):
        """Test no warning when all streams are active."""
        instance = StreamComponents(mock_arguments, mock_request)
        instance.stream_components = {'ap4': ['grid-01'], 'ap5': ['grid-02']}

        with caplog.at_level(logging.WARNING):
            instance.validate_streams()

        # Should not log any warnings about skipping streams
        assert not any("Skipping streams" in record.message for record in caplog.records)


class TestStreamsProperty:
    """Tests for StreamComponents.streams property."""

    @pytest.fixture
    def mock_arguments(self):
        """Provide mock ConvertArguments with no stream filter."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.streams = []
        mock_args.user_config_template_name = 'mip_convert.cfg.{}'
        return mock_args

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock()
        mock_req.data = Mock()
        mock_req.data.streams = ['ap4', 'ap5', 'ap6']
        return mock_req

    def test_streams_returns_all_streams_from_request_when_no_filter(self, mock_arguments, mock_request):
        """Test that streams returns all streams from request when no command-line filter."""
        instance = StreamComponents(mock_arguments, mock_request)

        result = instance.streams

        assert result == ['ap4', 'ap5', 'ap6']

    def test_streams_filters_by_command_line_streams(self, mock_request):
        """Test that streams filters by command-line specified streams."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.streams = ['ap4', 'ap5']
        mock_args.user_config_template_name = 'mip_convert.cfg.{}'

        instance = StreamComponents(mock_args, mock_request)

        result = instance.streams

        assert result == ['ap4', 'ap5']
        assert 'ap6' not in result

    def test_streams_logs_info_for_rejected_cli_streams(self, mock_request, caplog):
        """Test that streams logs info for command-line streams not in request."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.streams = ['ap4', 'ap7']  # ap7 not in request
        mock_args.user_config_template_name = 'mip_convert.cfg.{}'

        instance = StreamComponents(mock_args, mock_request)

        with caplog.at_level(logging.INFO):
            result = instance.streams

        assert 'ap7' not in result
        # Check that we logged about ap7
        assert any("specified on the command line" in record.message for record in caplog.records)

    def test_streams_logs_info_for_rejected_request_streams(self, mock_request, caplog):
        """Test that streams logs info for request streams not on command-line."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.streams = ['ap4']
        mock_args.user_config_template_name = 'mip_convert.cfg.{}'

        instance = StreamComponents(mock_args, mock_request)

        with caplog.at_level(logging.INFO):
            result = instance.streams

        assert result == ['ap4']
        # Check that we logged about ap5, ap6 not being processed
        assert any("present in the JSON request file" in record.message for record in caplog.records)

    def test_streams_returns_list(self, mock_arguments, mock_request):
        """Test that streams property returns a list."""
        instance = StreamComponents(mock_arguments, mock_request)

        result = instance.streams

        assert isinstance(result, list)

    def test_streams_preserves_order_from_request(self, mock_arguments, mock_request):
        """Test that streams preserves the order from the request."""
        instance = StreamComponents(mock_arguments, mock_request)

        result = instance.streams

        # Should maintain the order from request
        assert result == ['ap4', 'ap5', 'ap6']


class TestActiveStreamsProperty:
    """Tests for StreamComponents.active_streams property."""

    @pytest.fixture
    def mock_arguments(self):
        """Provide mock ConvertArguments."""
        mock_args = Mock(spec=ConvertArguments)
        mock_args.streams = []
        mock_args.user_config_template_name = 'mip_convert.cfg.{}'
        return mock_args

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock()
        mock_req.data = Mock()
        mock_req.data.streams = ['ap4', 'ap5']
        return mock_req

    def test_active_streams_returns_empty_list_before_build(self, mock_arguments, mock_request):
        """Test that active_streams returns empty list before build_stream_components."""
        instance = StreamComponents(mock_arguments, mock_request)

        result = instance.active_streams

        assert result == []

    def test_active_streams_returns_stream_list_after_build(self, mock_arguments, mock_request):
        """Test that active_streams returns stream list after build_stream_components."""
        instance = StreamComponents(mock_arguments, mock_request)

        # Manually set stream_components as if build was called
        instance.stream_components = {'ap4': ['grid-01'], 'ap5': ['grid-02']}

        result = instance.active_streams

        assert set(result) == {'ap4', 'ap5'}

    def test_active_streams_returns_list(self, mock_arguments, mock_request):
        """Test that active_streams returns a list."""
        instance = StreamComponents(mock_arguments, mock_request)
        instance.stream_components = {'ap4': ['grid-01']}

        result = instance.active_streams

        assert isinstance(result, list)

    def test_active_streams_handles_empty_stream_components(self, mock_arguments, mock_request):
        """Test that active_streams handles empty stream_components dict."""
        instance = StreamComponents(mock_arguments, mock_request)
        instance.stream_components = {}

        result = instance.active_streams

        assert result == []

    def test_active_streams_returns_keys_only(self, mock_arguments, mock_request):
        """Test that active_streams returns only the keys from stream_components."""
        instance = StreamComponents(mock_arguments, mock_request)
        instance.stream_components = {
            'ap4': ['grid-01', 'grid-02'],
            'ap5': ['grid-03']
        }

        result = instance.active_streams

        # Should only have stream names, not component lists
        assert set(result) == {'ap4', 'ap5'}
        assert 'grid-01' not in result
