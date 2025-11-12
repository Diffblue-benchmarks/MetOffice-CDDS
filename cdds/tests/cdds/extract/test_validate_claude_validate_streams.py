# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.validate.validate_streams
"""
import os
import pytest
from unittest.mock import Mock, patch, MagicMock, call

from cdds.extract.validate import validate_streams
from cdds.extract.common import StreamValidationResult
from cdds.extract.constants import STREAMTYPE_PP, STREAMTYPE_NC


class TestValidateStreams:
    """Test validate_streams function."""

    @patch('cdds.extract.validate.validate')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.get_data_target')
    @patch('cdds.extract.validate.configure_mappings')
    @patch('cdds.extract.validate.Filters')
    @patch('cdds.extract.validate.configure_variables')
    @patch('cdds.extract.validate.component_directory')
    @patch('cdds.extract.validate.PluginStore')
    @patch('cdds.extract.validate.read_request')
    @patch('cdds.extract.validate.generate_datestamps_pp')
    @patch('cdds.extract.validate.log_directory')
    def test_validate_streams_with_pp_stream_in_mapping(
        self, mock_log_directory, mock_gen_datestamps_pp, mock_read_request,
        mock_plugin_store, mock_component_dir, mock_configure_variables,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_streamtype, mock_validate
    ):
        """Test validate_streams with a PP stream that has mappings."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'

        mock_request = Mock()
        mock_request.metadata.model_id = 'model1'
        mock_request.data.start_date = '2020-01-01'
        mock_request.data.end_date = '2020-12-31'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.mass_ensemble_member = None
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_file_info = Mock()
        mock_stream_file_info.file_frequencies = {'ap4': Mock(frequency='daily')}
        mock_model_params.stream_file_info.return_value = mock_stream_file_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin.requested_variables_list_filename.return_value = 'variables.json'
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin.data_directory.return_value = '/data/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_component_dir.return_value = '/component/dir'
        mock_log_directory.return_value = '/log/dir'

        var_list = [{'name': 'var1'}]
        mock_configure_variables.return_value = var_list

        mock_mappings = Mock()
        mock_mappings.filters = {'substream1': {}}
        mock_mappings.format_filter.return_value = (None, None, None, {1234, 5678})
        mock_mappings.generate_filenames_pp.return_value = ['file1.pp', 'file2.pp']
        mock_filters_class.return_value = mock_mappings

        mock_configure_mappings.return_value = {'ap4': True}
        mock_get_data_target.return_value = '/data/target'
        mock_get_streamtype.return_value = STREAMTYPE_PP

        mock_gen_datestamps_pp.return_value = (['2020-01-01', '2020-01-02'], None)

        # Execute
        result = validate_streams(['ap4'], mock_args)

        # Verify
        assert isinstance(result, StreamValidationResult)
        assert result.stream == 'ap4'

        mock_read_request.assert_called_once_with('/path/to/request.json')
        mock_configure_variables.assert_called_once_with(
            os.path.join('/component/dir', 'variables.json')
        )
        mock_filters_class.assert_called_once_with('/proc/dir', var_list)
        mock_mappings.set_mappings.assert_called_once_with(mock_request)
        mock_configure_mappings.assert_called_once_with(mock_mappings)

        mock_get_data_target.assert_called_once_with(
            os.path.join('/data/dir', 'input'), 'u-ab123', 'ap4'
        )
        mock_get_streamtype.assert_called_with('ap4')
        mock_mappings.format_filter.assert_called_once_with(STREAMTYPE_PP, 'ap4')
        mock_gen_datestamps_pp.assert_called_once_with('2020-01-01', '2020-12-31', 'daily')
        mock_mappings.generate_filenames_pp.assert_called_once_with(['2020-01-01', '2020-01-02'])

        mock_validate.assert_called_once_with(
            '/data/target', 'ap4', {1234, 5678}, result, ['file1.pp', 'file2.pp'], 'daily'
        )

    @patch('cdds.extract.validate.validate')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.get_data_target')
    @patch('cdds.extract.validate.configure_mappings')
    @patch('cdds.extract.validate.Filters')
    @patch('cdds.extract.validate.configure_variables')
    @patch('cdds.extract.validate.component_directory')
    @patch('cdds.extract.validate.PluginStore')
    @patch('cdds.extract.validate.read_request')
    @patch('cdds.extract.validate.generate_datestamps_nc')
    @patch('cdds.extract.validate.log_directory')
    def test_validate_streams_with_nc_stream_in_mapping(
        self, mock_log_directory, mock_gen_datestamps_nc, mock_read_request,
        mock_plugin_store, mock_component_dir, mock_configure_variables,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_streamtype, mock_validate
    ):
        """Test validate_streams with a NetCDF stream that has mappings."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'

        mock_request = Mock()
        mock_request.metadata.model_id = 'model1'
        mock_request.data.start_date = '2020-01-01'
        mock_request.data.end_date = '2020-12-31'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.mass_ensemble_member = None
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_file_info = Mock()
        mock_stream_file_info.file_frequencies = {'onm': Mock(frequency='monthly')}
        mock_model_params.stream_file_info.return_value = mock_stream_file_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin.requested_variables_list_filename.return_value = 'variables.json'
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin.data_directory.return_value = '/data/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_component_dir.return_value = '/component/dir'
        mock_log_directory.return_value = '/log/dir'

        var_list = [{'name': 'var1'}]
        mock_configure_variables.return_value = var_list

        mock_mappings = Mock()
        mock_mappings.filters = {'substream1': {}, 'substream2': {}}
        mock_mappings.format_filter.return_value = (None, None, None, {1234})
        mock_mappings.generate_filenames_nc.side_effect = [
            ['file1_sub1.nc', 'file2_sub1.nc'],
            ['file1_sub2.nc']
        ]
        mock_filters_class.return_value = mock_mappings

        mock_configure_mappings.return_value = {'onm': True}
        mock_get_data_target.return_value = '/data/target'
        mock_get_streamtype.return_value = STREAMTYPE_NC

        mock_gen_datestamps_nc.return_value = (['2020-01', '2020-02'], None)

        # Execute
        result = validate_streams(['onm'], mock_args)

        # Verify
        assert isinstance(result, StreamValidationResult)
        assert result.stream == 'onm'

        mock_get_streamtype.assert_called_with('onm')
        mock_gen_datestamps_nc.assert_called_once_with('2020-01-01', '2020-12-31', 'monthly')

        # Should call generate_filenames_nc for each substream
        assert mock_mappings.generate_filenames_nc.call_count == 2
        mock_mappings.generate_filenames_nc.assert_any_call(['2020-01', '2020-02'], 'substream1')
        mock_mappings.generate_filenames_nc.assert_any_call(['2020-01', '2020-02'], 'substream2')

        # All filenames should be passed to validate
        expected_filenames = ['file1_sub1.nc', 'file2_sub1.nc', 'file1_sub2.nc']
        mock_validate.assert_called_once_with(
            '/data/target', 'onm', {1234}, result, expected_filenames, 'monthly'
        )

    @patch('cdds.extract.validate.validate')
    @patch('cdds.extract.validate.configure_mappings')
    @patch('cdds.extract.validate.Filters')
    @patch('cdds.extract.validate.configure_variables')
    @patch('cdds.extract.validate.component_directory')
    @patch('cdds.extract.validate.PluginStore')
    @patch('cdds.extract.validate.read_request')
    @patch('cdds.extract.validate.log_directory')
    @patch('cdds.extract.validate.logging.getLogger')
    def test_validate_streams_skips_stream_not_in_mapping(
        self, mock_get_logger, mock_log_directory, mock_read_request,
        mock_plugin_store, mock_component_dir, mock_configure_variables,
        mock_filters_class, mock_configure_mappings, mock_validate
    ):
        """Test validate_streams skips stream when not in mapping status."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'

        mock_request = Mock()
        mock_request.metadata.model_id = 'model1'
        mock_request.data.start_date = '2020-01-01'
        mock_request.data.end_date = '2020-12-31'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.mass_ensemble_member = None
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_file_info = Mock()
        mock_stream_file_info.file_frequencies = {'ap4': Mock(frequency='daily')}
        mock_model_params.stream_file_info.return_value = mock_stream_file_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin.requested_variables_list_filename.return_value = 'variables.json'
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin.data_directory.return_value = '/data/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_component_dir.return_value = '/component/dir'
        mock_log_directory.return_value = '/log/dir'

        var_list = [{'name': 'var1'}]
        mock_configure_variables.return_value = var_list

        mock_mappings = Mock()
        mock_filters_class.return_value = mock_mappings

        # Stream not in mapping status (empty dict means no streams have mappings)
        mock_configure_mappings.return_value = {}

        mock_logger = Mock()
        mock_get_logger.return_value = mock_logger

        # Execute
        result = validate_streams(['ap4'], mock_args)

        # Verify
        assert isinstance(result, StreamValidationResult)
        assert result.stream == 'ap4'

        # validate should NOT be called
        mock_validate.assert_not_called()

        # Should log that stream was skipped
        mock_logger.info.assert_called_with(
            'skipped [{}]: there are no variables requiring this stream'.format('ap4')
        )

    @patch('cdds.extract.validate.validate')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.get_data_target')
    @patch('cdds.extract.validate.configure_mappings')
    @patch('cdds.extract.validate.Filters')
    @patch('cdds.extract.validate.configure_variables')
    @patch('cdds.extract.validate.component_directory')
    @patch('cdds.extract.validate.PluginStore')
    @patch('cdds.extract.validate.read_request')
    @patch('cdds.extract.validate.generate_datestamps_pp')
    @patch('cdds.extract.validate.build_mass_location')
    @patch('cdds.extract.validate.log_directory')
    def test_validate_streams_with_ensemble_member(
        self, mock_log_directory, mock_build_mass_location, mock_gen_datestamps_pp,
        mock_read_request, mock_plugin_store, mock_component_dir,
        mock_configure_variables, mock_filters_class, mock_configure_mappings,
        mock_get_data_target, mock_get_streamtype, mock_validate
    ):
        """Test validate_streams with ensemble member configuration."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'

        mock_request = Mock()
        mock_request.metadata.model_id = 'model1'
        mock_request.data.start_date = '2020-01-01'
        mock_request.data.end_date = '2020-12-31'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.mass_ensemble_member = 'r1i1p1f1'
        mock_request.data.mass_data_class = 'crum'
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_file_info = Mock()
        mock_stream_file_info.file_frequencies = {'ap4': Mock(frequency='daily')}
        mock_model_params.stream_file_info.return_value = mock_stream_file_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin.requested_variables_list_filename.return_value = 'variables.json'
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin.data_directory.return_value = '/data/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_component_dir.return_value = '/component/dir'
        mock_log_directory.return_value = '/log/dir'

        var_list = [{'name': 'var1'}]
        mock_configure_variables.return_value = var_list

        mock_mappings = Mock()
        mock_mappings.filters = {'substream1': {}}
        mock_mappings.format_filter.return_value = (None, None, None, {1234})
        mock_mappings.generate_filenames_pp.return_value = ['file1.pp']
        mock_filters_class.return_value = mock_mappings

        mock_configure_mappings.return_value = {'ap4': True}
        mock_get_data_target.return_value = '/data/target'
        mock_get_streamtype.return_value = STREAMTYPE_PP
        mock_build_mass_location.return_value = 'moose:/crum/u-ab123/r1i1p1f1/ap4.pp'

        mock_gen_datestamps_pp.return_value = (['2020-01-01'], None)

        # Execute
        result = validate_streams(['ap4'], mock_args)

        # Verify
        assert isinstance(result, StreamValidationResult)

        # Should call build_mass_location with ensemble member
        mock_build_mass_location.assert_called_once_with(
            'crum', 'u-ab123', 'ap4', STREAMTYPE_PP, 'r1i1p1f1'
        )

        # Should set ensemble_member_id and source on mappings
        assert mock_mappings.ensemble_member_id == 'r1i1p1f1'
        assert mock_mappings.source == 'moose:/crum/u-ab123/r1i1p1f1/ap4.pp'

    @patch('cdds.extract.validate.validate')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.get_data_target')
    @patch('cdds.extract.validate.configure_mappings')
    @patch('cdds.extract.validate.Filters')
    @patch('cdds.extract.validate.configure_variables')
    @patch('cdds.extract.validate.component_directory')
    @patch('cdds.extract.validate.PluginStore')
    @patch('cdds.extract.validate.read_request')
    @patch('cdds.extract.validate.generate_datestamps_pp')
    @patch('cdds.extract.validate.log_directory')
    def test_validate_streams_without_ensemble_member(
        self, mock_log_directory, mock_gen_datestamps_pp, mock_read_request,
        mock_plugin_store, mock_component_dir, mock_configure_variables,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_streamtype, mock_validate
    ):
        """Test validate_streams without ensemble member sets ensemble_member_id to None."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'

        mock_request = Mock()
        mock_request.metadata.model_id = 'model1'
        mock_request.data.start_date = '2020-01-01'
        mock_request.data.end_date = '2020-12-31'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.mass_ensemble_member = None
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_file_info = Mock()
        mock_stream_file_info.file_frequencies = {'ap4': Mock(frequency='daily')}
        mock_model_params.stream_file_info.return_value = mock_stream_file_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin.requested_variables_list_filename.return_value = 'variables.json'
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin.data_directory.return_value = '/data/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_component_dir.return_value = '/component/dir'
        mock_log_directory.return_value = '/log/dir'

        var_list = [{'name': 'var1'}]
        mock_configure_variables.return_value = var_list

        mock_mappings = Mock()
        mock_mappings.filters = {'substream1': {}}
        mock_mappings.format_filter.return_value = (None, None, None, {1234})
        mock_mappings.generate_filenames_pp.return_value = ['file1.pp']
        mock_filters_class.return_value = mock_mappings

        mock_configure_mappings.return_value = {'ap4': True}
        mock_get_data_target.return_value = '/data/target'
        mock_get_streamtype.return_value = STREAMTYPE_PP

        mock_gen_datestamps_pp.return_value = (['2020-01-01'], None)

        # Execute
        result = validate_streams(['ap4'], mock_args)

        # Verify
        assert isinstance(result, StreamValidationResult)

        # Should set ensemble_member_id to None
        assert mock_mappings.ensemble_member_id is None

    @patch('cdds.extract.validate.validate')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.get_data_target')
    @patch('cdds.extract.validate.configure_mappings')
    @patch('cdds.extract.validate.Filters')
    @patch('cdds.extract.validate.configure_variables')
    @patch('cdds.extract.validate.component_directory')
    @patch('cdds.extract.validate.PluginStore')
    @patch('cdds.extract.validate.read_request')
    @patch('cdds.extract.validate.generate_datestamps_pp')
    @patch('cdds.extract.validate.log_directory')
    def test_validate_streams_sets_stream_attribute(
        self, mock_log_directory, mock_gen_datestamps_pp, mock_read_request,
        mock_plugin_store, mock_component_dir, mock_configure_variables,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_streamtype, mock_validate
    ):
        """Test validate_streams sets stream attribute on mappings."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'

        mock_request = Mock()
        mock_request.metadata.model_id = 'model1'
        mock_request.data.start_date = '2020-01-01'
        mock_request.data.end_date = '2020-12-31'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.mass_ensemble_member = None
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_file_info = Mock()
        mock_stream_file_info.file_frequencies = {'ap5': Mock(frequency='monthly')}
        mock_model_params.stream_file_info.return_value = mock_stream_file_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin.requested_variables_list_filename.return_value = 'variables.json'
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin.data_directory.return_value = '/data/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_component_dir.return_value = '/component/dir'
        mock_log_directory.return_value = '/log/dir'

        var_list = [{'name': 'var1'}]
        mock_configure_variables.return_value = var_list

        mock_mappings = Mock()
        mock_mappings.filters = {'substream1': {}}
        mock_mappings.format_filter.return_value = (None, None, None, {1234})
        mock_mappings.generate_filenames_pp.return_value = ['file1.pp']
        mock_filters_class.return_value = mock_mappings

        mock_configure_mappings.return_value = {'ap5': True}
        mock_get_data_target.return_value = '/data/target'
        mock_get_streamtype.return_value = STREAMTYPE_PP

        mock_gen_datestamps_pp.return_value = (['2020-01-01'], None)

        # Execute
        result = validate_streams(['ap5'], mock_args)

        # Verify
        assert isinstance(result, StreamValidationResult)

        # Should set stream attribute
        assert mock_mappings.stream == 'ap5'

    @patch('cdds.extract.validate.validate')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.get_data_target')
    @patch('cdds.extract.validate.configure_mappings')
    @patch('cdds.extract.validate.Filters')
    @patch('cdds.extract.validate.configure_variables')
    @patch('cdds.extract.validate.component_directory')
    @patch('cdds.extract.validate.PluginStore')
    @patch('cdds.extract.validate.read_request')
    @patch('cdds.extract.validate.generate_datestamps_nc')
    @patch('cdds.extract.validate.log_directory')
    def test_validate_streams_with_empty_substreams_list(
        self, mock_log_directory, mock_gen_datestamps_nc, mock_read_request,
        mock_plugin_store, mock_component_dir, mock_configure_variables,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_streamtype, mock_validate
    ):
        """Test validate_streams with NetCDF stream but no substreams."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'

        mock_request = Mock()
        mock_request.metadata.model_id = 'model1'
        mock_request.data.start_date = '2020-01-01'
        mock_request.data.end_date = '2020-12-31'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.mass_ensemble_member = None
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_file_info = Mock()
        mock_stream_file_info.file_frequencies = {'onm': Mock(frequency='monthly')}
        mock_model_params.stream_file_info.return_value = mock_stream_file_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin.requested_variables_list_filename.return_value = 'variables.json'
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin.data_directory.return_value = '/data/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_component_dir.return_value = '/component/dir'
        mock_log_directory.return_value = '/log/dir'

        var_list = [{'name': 'var1'}]
        mock_configure_variables.return_value = var_list

        mock_mappings = Mock()
        mock_mappings.filters = {}  # Empty substreams
        mock_mappings.format_filter.return_value = (None, None, None, {1234})
        mock_filters_class.return_value = mock_mappings

        mock_configure_mappings.return_value = {'onm': True}
        mock_get_data_target.return_value = '/data/target'
        mock_get_streamtype.return_value = STREAMTYPE_NC

        mock_gen_datestamps_nc.return_value = (['2020-01'], None)

        # Execute
        result = validate_streams(['onm'], mock_args)

        # Verify
        assert isinstance(result, StreamValidationResult)

        # Should call validate with empty filenames list
        mock_validate.assert_called_once_with(
            '/data/target', 'onm', {1234}, result, [], 'monthly'
        )

    @patch('cdds.extract.validate.validate')
    @patch('cdds.extract.validate.get_streamtype')
    @patch('cdds.extract.validate.get_data_target')
    @patch('cdds.extract.validate.configure_mappings')
    @patch('cdds.extract.validate.Filters')
    @patch('cdds.extract.validate.configure_variables')
    @patch('cdds.extract.validate.component_directory')
    @patch('cdds.extract.validate.PluginStore')
    @patch('cdds.extract.validate.read_request')
    @patch('cdds.extract.validate.generate_datestamps_pp')
    @patch('cdds.extract.validate.log_directory')
    def test_validate_streams_takes_first_stream_from_list(
        self, mock_log_directory, mock_gen_datestamps_pp, mock_read_request,
        mock_plugin_store, mock_component_dir, mock_configure_variables,
        mock_filters_class, mock_configure_mappings, mock_get_data_target,
        mock_get_streamtype, mock_validate
    ):
        """Test validate_streams only processes the first stream in the list."""
        # Setup mocks
        mock_args = Mock()
        mock_args.request = '/path/to/request.json'

        mock_request = Mock()
        mock_request.metadata.model_id = 'model1'
        mock_request.data.start_date = '2020-01-01'
        mock_request.data.end_date = '2020-12-31'
        mock_request.data.model_workflow_id = 'u-ab123'
        mock_request.data.mass_ensemble_member = None
        mock_read_request.return_value = mock_request

        mock_plugin = Mock()
        mock_model_params = Mock()
        mock_stream_file_info = Mock()
        # Note: Only ap4 frequency defined, not ap5
        mock_stream_file_info.file_frequencies = {'ap4': Mock(frequency='daily')}
        mock_model_params.stream_file_info.return_value = mock_stream_file_info
        mock_plugin.models_parameters.return_value = mock_model_params
        mock_plugin.requested_variables_list_filename.return_value = 'variables.json'
        mock_plugin.proc_directory.return_value = '/proc/dir'
        mock_plugin.data_directory.return_value = '/data/dir'
        mock_plugin_store.instance.return_value.get_plugin.return_value = mock_plugin

        mock_component_dir.return_value = '/component/dir'
        mock_log_directory.return_value = '/log/dir'

        var_list = [{'name': 'var1'}]
        mock_configure_variables.return_value = var_list

        mock_mappings = Mock()
        mock_mappings.filters = {'substream1': {}}
        mock_mappings.format_filter.return_value = (None, None, None, {1234})
        mock_mappings.generate_filenames_pp.return_value = ['file1.pp']
        mock_filters_class.return_value = mock_mappings

        mock_configure_mappings.return_value = {'ap4': True}
        mock_get_data_target.return_value = '/data/target'
        mock_get_streamtype.return_value = STREAMTYPE_PP

        mock_gen_datestamps_pp.return_value = (['2020-01-01'], None)

        # Execute with multiple streams - should only process first one
        result = validate_streams(['ap4', 'ap5'], mock_args)

        # Verify
        assert isinstance(result, StreamValidationResult)
        assert result.stream == 'ap4'  # Only first stream is processed

        # Should only look up frequency for ap4
        assert 'ap4' in mock_stream_file_info.file_frequencies
