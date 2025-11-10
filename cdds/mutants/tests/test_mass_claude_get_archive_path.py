# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`get_archive_path` in :mod:`cdds.archive.mass`.
"""
import os
import unittest
from unittest.mock import Mock, patch

import pytest

from cdds.archive.mass import get_archive_path
from cdds.common.request.request import Request
from cdds.common.request.metadata_section import MetadataSection
from cdds.common.plugins.plugins import PluginStore
from cdds.common.plugins.plugin_loader import load_plugin


class TestGetArchivePath(unittest.TestCase):
    """
    Tests for :func:`get_archive_path` in :mod:`cdds.archive.mass`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Load the plugin for each test
        load_plugin()

        # Create a mock Request object with necessary metadata
        self.mock_request = Mock(spec=Request)
        self.mock_request.metadata = Mock(spec=MetadataSection)
        self.mock_request.metadata.model_id = 'UKESM1-0-LL'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'
        self.mock_request.metadata.sub_experiment_id = 'none'
        self.mock_request.metadata.mip_era = 'CMIP6'
        self.mock_request.metadata.experiment_id = 'historical'
        self.mock_request.metadata.institution_id = 'MOHC'

        # Test parameters
        self.mass_path_root = '/mass/root/path'

    def tearDown(self):
        """Clean up after each test."""
        PluginStore.clean_instance()

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_basic(self, mock_plugin_store, mock_retrieve_grid_info):
        """Test get_archive_path with basic parameters."""
        # Set up mock for retrieve_grid_info
        mock_grid_info = ('atmos-native', 'Native N96 grid', 'gn', '250 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'CMIP6/CMIP/MOHC/UKESM1-0-LL/historical/r1i1p1f1/Amon/tas/gn'
        mock_model_file_info.mass_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        # Create variable dictionary
        var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon'
        }

        result = get_archive_path(self.mass_path_root, var_dict, self.mock_request)

        # Verify retrieve_grid_info was called correctly
        mock_retrieve_grid_info.assert_called_once_with(
            'tas',
            'Amon',
            'UKESM1-0-LL'
        )

        # Verify plugin methods were called
        mock_plugin_store.instance.assert_called_once()
        mock_model_file_info.mass_location_suffix.assert_called_once_with(
            self.mock_request, 'Amon', 'tas', 'gn', 'mon'
        )

        # Verify the result
        expected_path = os.path.join(self.mass_path_root, mock_suffix)
        self.assertEqual(result, expected_path)

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_with_different_variables(self, mock_plugin_store, mock_retrieve_grid_info):
        """Test get_archive_path with different variables."""
        # Set up mock for retrieve_grid_info
        mock_grid_info = ('atmos-native', 'Native N96 grid', 'gn', '250 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()

        def suffix_side_effect(request, mip_table, variable, grid_label, frequency):
            return f'path/to/{variable}/{mip_table}/{grid_label}/{frequency}'

        mock_model_file_info.mass_location_suffix.side_effect = suffix_side_effect
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        # Test with different variables
        test_vars = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon'},
            {'variable_id': 'pr', 'mip_table_id': 'Amon', 'frequency': 'mon'},
            {'variable_id': 'tasmax', 'mip_table_id': 'day', 'frequency': 'day'},
        ]

        for var_dict in test_vars:
            with self.subTest(variable=var_dict['variable_id']):
                result = get_archive_path(self.mass_path_root, var_dict, self.mock_request)

                # Verify the variable ID is in the result
                self.assertIn(var_dict['variable_id'], result)
                self.assertIn(var_dict['mip_table_id'], result)

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.update_memberid_if_needed')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_calls_update_memberid(
            self, mock_plugin_store, mock_update_memberid, mock_retrieve_grid_info):
        """Test that get_archive_path calls update_memberid_if_needed."""
        # Set up mocks
        mock_grid_info = ('atmos-native', 'Native N96 grid', 'gn', '250 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon'
        }

        result = get_archive_path(self.mass_path_root, var_dict, self.mock_request)

        # Verify update_memberid_if_needed was called
        mock_update_memberid.assert_called_once_with(self.mock_request)

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_extracts_grid_label_from_tuple(
            self, mock_plugin_store, mock_retrieve_grid_info):
        """Test that get_archive_path extracts the grid_label from retrieve_grid_info result."""
        # Set up mock with specific grid_label
        test_grid_label = 'gr'
        mock_grid_info = ('ocean-native', 'Native ocean grid', test_grid_label, '100 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        var_dict = {
            'variable_id': 'tos',
            'mip_table_id': 'Omon',
            'frequency': 'mon'
        }

        result = get_archive_path(self.mass_path_root, var_dict, self.mock_request)

        # Verify mass_location_suffix was called with the correct grid_label
        call_args = mock_model_file_info.mass_location_suffix.call_args[0]
        self.assertEqual(call_args[3], test_grid_label)  # grid_label is 4th positional arg

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_with_different_frequencies(self, mock_plugin_store, mock_retrieve_grid_info):
        """Test get_archive_path with different frequency values."""
        # Set up mocks
        mock_grid_info = ('atmos-native', 'Native N96 grid', 'gn', '250 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        mock_plugin = Mock()
        mock_model_file_info = Mock()

        def suffix_side_effect(request, mip_table, variable, grid_label, frequency):
            return f'path/{frequency}/{variable}'

        mock_model_file_info.mass_location_suffix.side_effect = suffix_side_effect
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        frequencies = ['mon', 'day', '6hr', '3hr', 'yr']

        for frequency in frequencies:
            with self.subTest(frequency=frequency):
                var_dict = {
                    'variable_id': 'tas',
                    'mip_table_id': 'Amon',
                    'frequency': frequency
                }

                result = get_archive_path(self.mass_path_root, var_dict, self.mock_request)

                # Verify frequency is in the result
                self.assertIn(frequency, result)

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_returns_string(self, mock_plugin_store, mock_retrieve_grid_info):
        """Test that get_archive_path returns a string."""
        # Set up mocks
        mock_grid_info = ('atmos-native', 'Native N96 grid', 'gn', '250 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon'
        }

        result = get_archive_path(self.mass_path_root, var_dict, self.mock_request)

        # Verify return type
        self.assertIsInstance(result, str)

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_uses_os_path_join(self, mock_plugin_store, mock_retrieve_grid_info):
        """Test that get_archive_path uses os.path.join correctly."""
        # Set up mocks
        mock_grid_info = ('atmos-native', 'Native N96 grid', 'gn', '250 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon'
        }

        result = get_archive_path(self.mass_path_root, var_dict, self.mock_request)

        # Verify the path is correctly joined
        expected_path = os.path.join(self.mass_path_root, mock_suffix)
        self.assertEqual(result, expected_path)
        self.assertTrue(result.startswith(self.mass_path_root))

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_with_different_mip_tables(self, mock_plugin_store, mock_retrieve_grid_info):
        """Test get_archive_path with different MIP tables."""
        # Set up mocks
        mock_grid_info = ('atmos-native', 'Native N96 grid', 'gn', '250 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        mock_plugin = Mock()
        mock_model_file_info = Mock()

        def suffix_side_effect(request, mip_table, variable, grid_label, frequency):
            return f'path/{mip_table}/{variable}'

        mock_model_file_info.mass_location_suffix.side_effect = suffix_side_effect
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        mip_tables = ['Amon', 'day', 'Omon', '6hrLev', 'SImon']

        for mip_table in mip_tables:
            with self.subTest(mip_table=mip_table):
                var_dict = {
                    'variable_id': 'tas',
                    'mip_table_id': mip_table,
                    'frequency': 'mon'
                }

                result = get_archive_path(self.mass_path_root, var_dict, self.mock_request)

                # Verify MIP table is in the result
                self.assertIn(mip_table, result)

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_with_different_mass_path_roots(self, mock_plugin_store, mock_retrieve_grid_info):
        """Test get_archive_path with different mass path roots."""
        # Set up mocks
        mock_grid_info = ('atmos-native', 'Native N96 grid', 'gn', '250 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon'
        }

        roots = ['/mass/root1', '/different/root', '/another/path/root']

        for root in roots:
            with self.subTest(root=root):
                result = get_archive_path(root, var_dict, self.mock_request)

                # Verify the root is in the result
                self.assertTrue(result.startswith(root))
                expected_path = os.path.join(root, mock_suffix)
                self.assertEqual(result, expected_path)

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_extracts_correct_var_dict_fields(
            self, mock_plugin_store, mock_retrieve_grid_info):
        """Test that get_archive_path extracts the correct fields from var_dict."""
        # Set up mocks
        mock_grid_info = ('atmos-native', 'Native N96 grid', 'gn', '250 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        # Create var_dict with extra fields
        var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'extra_field': 'should_not_affect',
            'another_field': 'also_not_used'
        }

        result = get_archive_path(self.mass_path_root, var_dict, self.mock_request)

        # Verify retrieve_grid_info was called with correct extracted fields
        mock_retrieve_grid_info.assert_called_once_with(
            'tas',  # variable_id
            'Amon',  # mip_table_id
            'UKESM1-0-LL'  # model from request
        )

        # Verify mass_location_suffix was called with correct extracted fields
        call_args = mock_model_file_info.mass_location_suffix.call_args[0]
        self.assertEqual(call_args[1], 'Amon')  # mip_table
        self.assertEqual(call_args[2], 'tas')  # variable
        self.assertEqual(call_args[4], 'mon')  # frequency

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_with_sub_experiment_id_not_none(
            self, mock_plugin_store, mock_retrieve_grid_info):
        """Test get_archive_path when sub_experiment_id is not 'none'."""
        # Set up mocks
        mock_grid_info = ('atmos-native', 'Native N96 grid', 'gn', '250 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        # Set up request with sub_experiment_id
        self.mock_request.metadata.sub_experiment_id = 's1960'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'

        var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon'
        }

        result = get_archive_path(self.mass_path_root, var_dict, self.mock_request)

        # Verify that the request's variant_label was updated by update_memberid_if_needed
        # (it gets called within get_archive_path)
        self.assertEqual(self.mock_request.metadata.variant_label, 's1960-r1i1p1f1')

    @patch('cdds.archive.mass.retrieve_grid_info')
    @patch('cdds.archive.mass.PluginStore')
    def test_get_archive_path_passes_request_to_mass_location_suffix(
            self, mock_plugin_store, mock_retrieve_grid_info):
        """Test that get_archive_path passes the request object to mass_location_suffix."""
        # Set up mocks
        mock_grid_info = ('atmos-native', 'Native N96 grid', 'gn', '250 km')
        mock_retrieve_grid_info.return_value = mock_grid_info

        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon'
        }

        result = get_archive_path(self.mass_path_root, var_dict, self.mock_request)

        # Verify mass_location_suffix was called with the request object
        call_args = mock_model_file_info.mass_location_suffix.call_args[0]
        self.assertEqual(call_args[0], self.mock_request)


if __name__ == '__main__':
    unittest.main()
