# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.configure_workflow.stream_model_parameters module.
"""
import logging
import pytest
from unittest.mock import Mock, patch

from metomi.isodatetime.data import Duration
from metomi.isodatetime.parsers import DurationParser, TimePointParser

from cdds.convert.configure_workflow.stream_model_parameters import StreamModelParameters
from cdds.common.request.request import Request
from cdds.convert.configure_workflow.stream_components import StreamComponents


class TestStreamModelParametersInit:
    """Tests for StreamModelParameters.__init__ method."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock(spec=Request)
        mock_req.metadata = Mock()
        mock_req.metadata.model_id = 'test-model'
        return mock_req

    @pytest.fixture
    def mock_components(self):
        """Provide mock StreamComponents."""
        mock_comp = Mock(spec=StreamComponents)
        mock_comp.stream_components = {'ap4': ['grid-01', 'grid-02']}
        mock_comp.stream_substreams = {'ap4': {'grid-01': '', 'grid-02': 'sub1'}}
        return mock_comp

    @pytest.fixture
    def mock_plugin(self):
        """Provide mock plugin with model parameters."""
        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_plugin.models_parameters.return_value = mock_model_params
        return mock_plugin, mock_model_params

    def test_init_stores_request(self, mock_request, mock_components, mock_plugin):
        """Test that __init__ stores the request."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin[0]
            instance = StreamModelParameters(mock_request, 'ap4', mock_components)

            assert instance._request is mock_request

    def test_init_stores_stream(self, mock_request, mock_components, mock_plugin):
        """Test that __init__ stores the stream."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin[0]
            instance = StreamModelParameters(mock_request, 'ap4', mock_components)

            assert instance.stream == 'ap4'

    def test_init_stores_stream_components(self, mock_request, mock_components, mock_plugin):
        """Test that __init__ stores stream_components from components."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin[0]
            instance = StreamModelParameters(mock_request, 'ap4', mock_components)

            assert instance.stream_components == {'ap4': ['grid-01', 'grid-02']}

    def test_init_stores_stream_substreams(self, mock_request, mock_components, mock_plugin):
        """Test that __init__ stores stream_substreams from components."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin[0]
            instance = StreamModelParameters(mock_request, 'ap4', mock_components)

            assert instance.stream_substreams == {'ap4': {'grid-01': '', 'grid-02': 'sub1'}}

    def test_init_retrieves_plugin(self, mock_request, mock_components, mock_plugin):
        """Test that __init__ retrieves the plugin from PluginStore."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin[0]
            instance = StreamModelParameters(mock_request, 'ap4', mock_components)

            assert instance._plugin is mock_plugin[0]
            mock_store.instance.return_value.get_plugin.assert_called_once()

    def test_init_retrieves_model_parameters(self, mock_request, mock_components, mock_plugin):
        """Test that __init__ retrieves model parameters from plugin."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin[0]
            instance = StreamModelParameters(mock_request, 'ap4', mock_components)

            assert instance._model_params is mock_plugin[1]
            mock_plugin[0].models_parameters.assert_called_once_with('test-model')

    def test_init_creates_logger(self, mock_request, mock_components, mock_plugin):
        """Test that __init__ creates a logger."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin[0]
            instance = StreamModelParameters(mock_request, 'ap4', mock_components)

            assert instance.logger is not None
            assert isinstance(instance.logger, logging.Logger)


class TestConcatenationPeriod:
    """Tests for StreamModelParameters.concatenation_period method."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock(spec=Request)
        mock_req.metadata = Mock()
        mock_req.metadata.model_id = 'test-model'
        return mock_req

    @pytest.fixture
    def mock_components(self):
        """Provide mock StreamComponents."""
        mock_comp = Mock(spec=StreamComponents)
        mock_comp.stream_components = {'ap4': ['grid-01']}
        mock_comp.stream_substreams = {'ap4': {'grid-01': ''}}
        return mock_comp

    def test_concatenation_period_returns_duration(self, mock_request, mock_components):
        """Test that concatenation_period returns a Duration object."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.full_sizing_info.return_value = {'freq1': {'shape1': 5}}
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.concatenation_period()

            assert isinstance(result, Duration)

    def test_concatenation_period_uses_max_from_sizing_info(self, mock_request, mock_components):
        """Test that concatenation_period uses max value from sizing info."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.full_sizing_info.return_value = {
                'freq1': {'shape1': 3, 'shape2': 7},
                'freq2': {'shape3': 5}
            }
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.concatenation_period()

            # Should use max value (7)
            assert result == Duration(years=7)

    def test_concatenation_period_defaults_to_10_when_sizing_info_none(self, mock_request, mock_components):
        """Test that concatenation_period defaults to 10 years when sizing_info is None."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.full_sizing_info.return_value = None
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.concatenation_period()

            assert result == Duration(years=10)

    def test_concatenation_period_defaults_to_10_when_sizing_info_empty(self, mock_request, mock_components):
        """Test that concatenation_period defaults to 10 years when sizing_info is empty dict."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.full_sizing_info.return_value = {}
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.concatenation_period()

            assert result == Duration(years=10)

    def test_concatenation_period_with_single_value(self, mock_request, mock_components):
        """Test concatenation_period with single sizing value."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.full_sizing_info.return_value = {'freq1': {'shape1': 15}}
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.concatenation_period()

            assert result == Duration(years=15)


class TestCyclingFrequency:
    """Tests for StreamModelParameters.cycling_frequency method."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock(spec=Request)
        mock_req.metadata = Mock()
        mock_req.metadata.model_id = 'test-model'
        mock_req.conversion = Mock()
        mock_req.conversion.override_cycling_frequency = []
        mock_req.data = Mock()
        mock_req.data.start_date = TimePointParser().parse('20000101T000000Z')
        mock_req.data.end_date = TimePointParser().parse('20101231T235959Z')
        return mock_req

    @pytest.fixture
    def mock_components(self):
        """Provide mock StreamComponents."""
        mock_comp = Mock(spec=StreamComponents)
        mock_comp.stream_components = {'ap4': ['grid-01']}
        mock_comp.stream_substreams = {'ap4': {'grid-01': ''}}
        return mock_comp

    def test_cycling_frequency_returns_duration(self, mock_request, mock_components):
        """Test that cycling_frequency returns a Duration object."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.cycle_length.return_value = 'P1Y'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.cycling_frequency()

            assert isinstance(result, Duration)

    def test_cycling_frequency_uses_default_from_model_params(self, mock_request, mock_components):
        """Test that cycling_frequency uses default from model parameters."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.cycle_length.return_value = 'P5Y'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.cycling_frequency()

            assert result == DurationParser().parse('P5Y')
            mock_model_params.cycle_length.assert_called_once_with('ap4')

    def test_cycling_frequency_applies_override(self, mock_request, mock_components):
        """Test that cycling_frequency applies command-line override."""
        mock_request.conversion.override_cycling_frequency = ['ap4=P2Y']

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.cycle_length.return_value = 'P5Y'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.cycling_frequency()

            assert result == DurationParser().parse('P2Y')

    def test_cycling_frequency_logs_override_info(self, mock_request, mock_components, caplog):
        """Test that cycling_frequency logs info message when override is applied."""
        mock_request.conversion.override_cycling_frequency = ['ap4=P2Y']

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.cycle_length.return_value = 'P5Y'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)

            with caplog.at_level(logging.INFO):
                result = instance.cycling_frequency()

            assert any('Overriding cycling frequency' in record.message for record in caplog.records)

    def test_cycling_frequency_ignores_override_for_different_stream(self, mock_request, mock_components):
        """Test that cycling_frequency ignores override for different stream."""
        mock_request.conversion.override_cycling_frequency = ['ap5=P2Y']

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.cycle_length.return_value = 'P5Y'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.cycling_frequency()

            # Should use default, not override
            assert result == DurationParser().parse('P5Y')

    def test_cycling_frequency_handles_multiple_overrides(self, mock_request, mock_components):
        """Test that cycling_frequency handles multiple overrides correctly."""
        mock_request.conversion.override_cycling_frequency = ['ap4=P2Y', 'ap5=P3Y', 'ap6=P1Y']

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.cycle_length.return_value = 'P5Y'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.cycling_frequency()

            assert result == DurationParser().parse('P2Y')

    def test_cycling_frequency_calls_check_cycle_freq_exceeds_run_bounds(self, mock_request, mock_components):
        """Test that cycling_frequency calls check_cycle_freq_exceeds_run_bounds."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.cycle_length.return_value = 'P1Y'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)

            with patch.object(instance, 'check_cycle_freq_exceeds_run_bounds', return_value=Duration(years=1)) as mock_check:
                result = instance.cycling_frequency()

                mock_check.assert_called_once()


class TestCheckCycleFreqExceedsRunBounds:
    """Tests for StreamModelParameters.check_cycle_freq_exceeds_run_bounds method."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock(spec=Request)
        mock_req.metadata = Mock()
        mock_req.metadata.model_id = 'test-model'
        mock_req.conversion = Mock()
        mock_req.conversion.override_cycling_frequency = []
        mock_req.data = Mock()
        return mock_req

    @pytest.fixture
    def mock_components(self):
        """Provide mock StreamComponents."""
        mock_comp = Mock(spec=StreamComponents)
        mock_comp.stream_components = {'ap4': ['grid-01']}
        mock_comp.stream_substreams = {'ap4': {'grid-01': ''}}
        return mock_comp

    def test_check_cycle_freq_returns_original_when_within_bounds(self, mock_request, mock_components):
        """Test that method returns original frequency when within run bounds."""
        mock_request.data.start_date = TimePointParser().parse('20000101T000000Z')
        mock_request.data.end_date = TimePointParser().parse('20101231T235959Z')

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            cycle_freq = Duration(years=5)
            result = instance.check_cycle_freq_exceeds_run_bounds(cycle_freq)

            assert result == cycle_freq

    def test_check_cycle_freq_returns_1_year_when_exceeds_bounds(self, mock_request, mock_components):
        """Test that method returns 1 year when frequency exceeds run bounds."""
        mock_request.data.start_date = TimePointParser().parse('20000101T000000Z')
        mock_request.data.end_date = TimePointParser().parse('20051231T235959Z')

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            cycle_freq = Duration(years=10)
            result = instance.check_cycle_freq_exceeds_run_bounds(cycle_freq)

            assert result == Duration(years=1)

    def test_check_cycle_freq_returns_1_month_when_1_year_exceeds_bounds(self, mock_request, mock_components):
        """Test that method returns 1 month when even 1 year exceeds run bounds."""
        mock_request.data.start_date = TimePointParser().parse('20000101T000000Z')
        mock_request.data.end_date = TimePointParser().parse('20000630T235959Z')

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            cycle_freq = Duration(years=5)
            result = instance.check_cycle_freq_exceeds_run_bounds(cycle_freq)

            assert result == Duration(months=1)

    def test_check_cycle_freq_handles_exact_boundary(self, mock_request, mock_components):
        """Test that method handles exact boundary case correctly."""
        mock_request.data.start_date = TimePointParser().parse('20000101T000000Z')
        mock_request.data.end_date = TimePointParser().parse('20050101T000000Z')

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            cycle_freq = Duration(years=5)
            result = instance.check_cycle_freq_exceeds_run_bounds(cycle_freq)

            # start_date + 5Y = end_date, so it should return original
            assert result == cycle_freq


class TestMemoryProperty:
    """Tests for StreamModelParameters.memory property."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock(spec=Request)
        mock_req.metadata = Mock()
        mock_req.metadata.model_id = 'test-model'
        mock_req.conversion = Mock()
        mock_req.conversion.scale_memory_limits = None
        return mock_req

    @pytest.fixture
    def mock_components(self):
        """Provide mock StreamComponents."""
        mock_comp = Mock(spec=StreamComponents)
        mock_comp.stream_components = {'ap4': ['grid-01', 'grid-02']}
        mock_comp.stream_substreams = {'ap4': {'grid-01': '', 'grid-02': ''}}
        return mock_comp

    def test_memory_returns_dict(self, mock_request, mock_components):
        """Test that memory property returns a dictionary."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.memory

            assert isinstance(result, dict)

    def test_memory_includes_all_components(self, mock_request, mock_components):
        """Test that memory property includes all stream components."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.memory

            assert 'grid-01' in result
            assert 'grid-02' in result

    def test_memory_calls_model_params_memory(self, mock_request, mock_components):
        """Test that memory property calls model_params.memory for each component."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.memory

            # Should be called once for each component
            assert mock_model_params.memory.call_count == 2
            mock_model_params.memory.assert_any_call('ap4')

    def test_memory_without_scaling(self, mock_request, mock_components):
        """Test memory property returns unscaled values when no scaling factor."""
        mock_request.conversion.scale_memory_limits = None

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.memory

            assert result == {'grid-01': '4G', 'grid-02': '4G'}

    def test_memory_with_scaling(self, mock_request, mock_components):
        """Test memory property returns scaled values when scaling factor provided."""
        mock_request.conversion.scale_memory_limits = 2.0

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            with patch('cdds.convert.configure_workflow.stream_model_parameters.scale_memory') as mock_scale:
                mock_scale.return_value = '8192M'

                instance = StreamModelParameters(mock_request, 'ap4', mock_components)
                result = instance.memory

                assert result == {'grid-01': '8192M', 'grid-02': '8192M'}
                assert mock_scale.call_count == 2
                mock_scale.assert_any_call('4G', 2.0)

    def test_memory_with_zero_scaling_factor(self, mock_request, mock_components):
        """Test memory property with zero scaling factor (treated as falsy)."""
        mock_request.conversion.scale_memory_limits = 0

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.memory

            # Zero is falsy, so should return unscaled
            assert result == {'grid-01': '4G', 'grid-02': '4G'}


class TestMipConvertTempSizesProperty:
    """Tests for StreamModelParameters.mip_convert_temp_sizes property."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock(spec=Request)
        mock_req.metadata = Mock()
        mock_req.metadata.model_id = 'test-model'
        return mock_req

    @pytest.fixture
    def mock_components(self):
        """Provide mock StreamComponents."""
        mock_comp = Mock(spec=StreamComponents)
        mock_comp.stream_components = {'ap4': ['grid-01']}
        mock_comp.stream_substreams = {'ap4': {'grid-01': ''}}
        return mock_comp

    def test_mip_convert_temp_sizes_returns_int(self, mock_request, mock_components):
        """Test that mip_convert_temp_sizes returns an integer."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.temp_space.return_value = 1024
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.mip_convert_temp_sizes

            assert isinstance(result, int)

    def test_mip_convert_temp_sizes_calls_model_params_temp_space(self, mock_request, mock_components):
        """Test that mip_convert_temp_sizes calls model_params.temp_space."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.temp_space.return_value = 2048
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.mip_convert_temp_sizes

            assert result == 2048
            mock_model_params.temp_space.assert_called_once_with('ap4')

    def test_mip_convert_temp_sizes_with_different_streams(self, mock_request, mock_components):
        """Test mip_convert_temp_sizes with different stream names."""
        mock_components.stream_components = {'ap5': ['grid-01']}
        mock_components.stream_substreams = {'ap5': {'grid-01': ''}}

        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.temp_space.return_value = 512
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap5', mock_components)
            result = instance.mip_convert_temp_sizes

            assert result == 512
            mock_model_params.temp_space.assert_called_once_with('ap5')


class TestAsJinja2:
    """Tests for StreamModelParameters.as_jinja2 method."""

    @pytest.fixture
    def mock_request(self):
        """Provide mock Request."""
        mock_req = Mock(spec=Request)
        mock_req.metadata = Mock()
        mock_req.metadata.model_id = 'test-model'
        mock_req.conversion = Mock()
        mock_req.conversion.scale_memory_limits = None
        return mock_req

    @pytest.fixture
    def mock_components(self):
        """Provide mock StreamComponents."""
        mock_comp = Mock(spec=StreamComponents)
        mock_comp.stream_components = {'ap4': ['grid-01', 'grid-02']}
        mock_comp.stream_substreams = {'ap4': {'grid-01': '', 'grid-02': 'sub1'}}
        return mock_comp

    def test_as_jinja2_returns_dict(self, mock_request, mock_components):
        """Test that as_jinja2 returns a dictionary."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_model_params.temp_space.return_value = 1024
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.as_jinja2()

            assert isinstance(result, dict)

    def test_as_jinja2_includes_streams_key(self, mock_request, mock_components):
        """Test that as_jinja2 includes STREAMS key."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_model_params.temp_space.return_value = 1024
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.as_jinja2()

            assert 'STREAMS' in result
            assert result['STREAMS'] == 'ap4'

    def test_as_jinja2_includes_memory_convert_key(self, mock_request, mock_components):
        """Test that as_jinja2 includes MEMORY_CONVERT key."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_model_params.temp_space.return_value = 1024
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.as_jinja2()

            assert 'MEMORY_CONVERT' in result
            assert result['MEMORY_CONVERT'] == {'grid-01': '4G', 'grid-02': '4G'}

    def test_as_jinja2_includes_mip_convert_tmp_space_key(self, mock_request, mock_components):
        """Test that as_jinja2 includes MIP_CONVERT_TMP_SPACE key."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_model_params.temp_space.return_value = 1024
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.as_jinja2()

            assert 'MIP_CONVERT_TMP_SPACE' in result
            assert result['MIP_CONVERT_TMP_SPACE'] == 1024

    def test_as_jinja2_includes_stream_components_key(self, mock_request, mock_components):
        """Test that as_jinja2 includes STREAM_COMPONENTS key."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_model_params.temp_space.return_value = 1024
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.as_jinja2()

            assert 'STREAM_COMPONENTS' in result
            assert result['STREAM_COMPONENTS'] == ['grid-01', 'grid-02']

    def test_as_jinja2_includes_stream_substreams_key(self, mock_request, mock_components):
        """Test that as_jinja2 includes STREAM_SUBSTREAMS key."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_model_params.temp_space.return_value = 1024
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.as_jinja2()

            assert 'STREAM_SUBSTREAMS' in result
            assert result['STREAM_SUBSTREAMS'] == {'grid-01': '', 'grid-02': 'sub1'}

    def test_as_jinja2_has_exactly_five_keys(self, mock_request, mock_components):
        """Test that as_jinja2 returns exactly 5 keys."""
        with patch('cdds.convert.configure_workflow.stream_model_parameters.PluginStore') as mock_store:
            mock_plugin = Mock()
            mock_model_params = Mock()
            mock_model_params.memory.return_value = '4G'
            mock_model_params.temp_space.return_value = 1024
            mock_plugin.models_parameters.return_value = mock_model_params
            mock_store.instance.return_value.get_plugin.return_value = mock_plugin

            instance = StreamModelParameters(mock_request, 'ap4', mock_components)
            result = instance.as_jinja2()

            assert len(result) == 5
            expected_keys = {'STREAMS', 'MEMORY_CONVERT', 'MIP_CONVERT_TMP_SPACE',
                           'STREAM_COMPONENTS', 'STREAM_SUBSTREAMS'}
            assert set(result.keys()) == expected_keys
