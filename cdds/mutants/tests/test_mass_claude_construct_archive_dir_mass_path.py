# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`construct_archive_dir_mass_path` in :mod:`cdds.archive.mass`.
"""
import os
import unittest
from unittest.mock import Mock, patch

import pytest

from cdds.archive.mass import construct_archive_dir_mass_path
from cdds.common.request.request import Request
from cdds.common.request.metadata_section import MetadataSection
from cdds.common.plugins.plugins import PluginStore
from cdds.common.plugins.plugin_loader import load_plugin


class TestConstructArchiveDirMassPath(unittest.TestCase):
    """
    Tests for :func:`construct_archive_dir_mass_path` in :mod:`cdds.archive.mass`.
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

        # Test parameter
        self.mass_path_root = '/mass/root/path'

    def tearDown(self):
        """Clean up after each test."""
        PluginStore.clean_instance()

    @patch('cdds.archive.mass.PluginStore')
    def test_construct_archive_dir_mass_path_basic(self, mock_plugin_store):
        """Test construct_archive_dir_mass_path with basic parameters."""
        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_root_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        result = construct_archive_dir_mass_path(self.mass_path_root, self.mock_request)

        # Verify the plugin methods were called correctly
        mock_plugin_store.instance.assert_called_once()
        mock_instance.get_plugin.assert_called_once()
        mock_plugin.model_file_info.assert_called_once()
        mock_model_file_info.mass_root_location_suffix.assert_called_once_with(self.mock_request)

        # Verify the result is correctly constructed
        expected_path = os.path.join(self.mass_path_root, mock_suffix)
        self.assertEqual(result, expected_path)

    @patch('cdds.archive.mass.PluginStore')
    def test_construct_archive_dir_mass_path_with_different_roots(self, mock_plugin_store):
        """Test construct_archive_dir_mass_path with different mass path roots."""
        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_root_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        roots = ['/mass/root1', '/different/root', '/another/path/root']

        for root in roots:
            with self.subTest(root=root):
                result = construct_archive_dir_mass_path(root, self.mock_request)
                expected_path = os.path.join(root, mock_suffix)
                self.assertEqual(result, expected_path)
                self.assertTrue(result.startswith(root))

    @patch('cdds.archive.mass.PluginStore')
    def test_construct_archive_dir_mass_path_uses_os_path_join(self, mock_plugin_store):
        """Test that construct_archive_dir_mass_path uses os.path.join correctly."""
        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_root_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        result = construct_archive_dir_mass_path(self.mass_path_root, self.mock_request)

        # Verify the path separator is used correctly
        expected_path = os.path.join(self.mass_path_root, mock_suffix)
        self.assertEqual(result, expected_path)
        self.assertIn(self.mass_path_root, result)
        self.assertIn(mock_suffix, result)

    @patch('cdds.archive.mass.update_memberid_if_needed')
    @patch('cdds.archive.mass.PluginStore')
    def test_construct_archive_dir_mass_path_calls_update_memberid(
            self, mock_plugin_store, mock_update_memberid):
        """Test that construct_archive_dir_mass_path calls update_memberid_if_needed."""
        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_root_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        result = construct_archive_dir_mass_path(self.mass_path_root, self.mock_request)

        # Verify update_memberid_if_needed was called
        mock_update_memberid.assert_called_once_with(self.mock_request)

        # Verify result is still correct
        expected_path = os.path.join(self.mass_path_root, mock_suffix)
        self.assertEqual(result, expected_path)

    @patch('cdds.archive.mass.PluginStore')
    def test_construct_archive_dir_mass_path_returns_string(self, mock_plugin_store):
        """Test that construct_archive_dir_mass_path returns a string."""
        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_root_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        result = construct_archive_dir_mass_path(self.mass_path_root, self.mock_request)

        # Verify return type
        self.assertIsInstance(result, str)

    @patch('cdds.archive.mass.PluginStore')
    def test_construct_archive_dir_mass_path_with_complex_suffix(self, mock_plugin_store):
        """Test construct_archive_dir_mass_path with a complex suffix path."""
        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        # Simulate a complex suffix with multiple directory levels
        mock_suffix = 'CMIP6/CMIP/MOHC/UKESM1-0-LL/historical/r1i1p1f1'
        mock_model_file_info.mass_root_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        result = construct_archive_dir_mass_path(self.mass_path_root, self.mock_request)

        # Verify the result contains both root and suffix
        expected_path = os.path.join(self.mass_path_root, mock_suffix)
        self.assertEqual(result, expected_path)
        self.assertTrue(result.startswith(self.mass_path_root))
        self.assertTrue(result.endswith('r1i1p1f1'))

    @patch('cdds.archive.mass.PluginStore')
    def test_construct_archive_dir_mass_path_with_trailing_slash_in_root(self, mock_plugin_store):
        """Test construct_archive_dir_mass_path handles trailing slash in root correctly."""
        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_root_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        # Test with trailing slash
        root_with_slash = '/mass/root/path/'
        result = construct_archive_dir_mass_path(root_with_slash, self.mock_request)

        # os.path.join should handle this correctly
        expected_path = os.path.join(root_with_slash, mock_suffix)
        self.assertEqual(result, expected_path)

    @patch('cdds.archive.mass.PluginStore')
    def test_construct_archive_dir_mass_path_with_empty_suffix(self, mock_plugin_store):
        """Test construct_archive_dir_mass_path when suffix is empty."""
        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = ''
        mock_model_file_info.mass_root_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        result = construct_archive_dir_mass_path(self.mass_path_root, self.mock_request)

        # When suffix is empty, result should be the root path
        expected_path = os.path.join(self.mass_path_root, mock_suffix)
        self.assertEqual(result, expected_path)

    @patch('cdds.archive.mass.update_memberid_if_needed')
    @patch('cdds.archive.mass.PluginStore')
    def test_construct_archive_dir_mass_path_update_memberid_called_first(
            self, mock_plugin_store, mock_update_memberid):
        """Test that update_memberid_if_needed is called before getting the plugin."""
        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_root_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        # Track call order
        call_order = []
        mock_update_memberid.side_effect = lambda x: call_order.append('update_memberid')
        original_instance = mock_plugin_store.instance
        mock_plugin_store.instance = lambda: (call_order.append('plugin_instance'), original_instance())[1]

        result = construct_archive_dir_mass_path(self.mass_path_root, self.mock_request)

        # Verify update_memberid was called first
        self.assertEqual(call_order[0], 'update_memberid')

    @patch('cdds.archive.mass.PluginStore')
    def test_construct_archive_dir_mass_path_with_different_requests(self, mock_plugin_store):
        """Test construct_archive_dir_mass_path with different request objects."""
        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()

        # Return different suffixes based on request
        def suffix_side_effect(request):
            return f'path/for/{request.metadata.model_id}'

        mock_model_file_info.mass_root_location_suffix.side_effect = suffix_side_effect
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        # Create different request objects
        request1 = Mock(spec=Request)
        request1.metadata = Mock(spec=MetadataSection)
        request1.metadata.model_id = 'Model1'
        request1.metadata.variant_label = 'r1i1p1f1'
        request1.metadata.sub_experiment_id = 'none'

        request2 = Mock(spec=Request)
        request2.metadata = Mock(spec=MetadataSection)
        request2.metadata.model_id = 'Model2'
        request2.metadata.variant_label = 'r2i1p1f1'
        request2.metadata.sub_experiment_id = 'none'

        result1 = construct_archive_dir_mass_path(self.mass_path_root, request1)
        result2 = construct_archive_dir_mass_path(self.mass_path_root, request2)

        # Verify different results for different requests
        self.assertNotEqual(result1, result2)
        self.assertIn('Model1', result1)
        self.assertIn('Model2', result2)

    @patch('cdds.archive.mass.PluginStore')
    def test_construct_archive_dir_mass_path_with_absolute_root_path(self, mock_plugin_store):
        """Test construct_archive_dir_mass_path with an absolute root path."""
        # Set up mock plugin
        mock_plugin = Mock()
        mock_model_file_info = Mock()
        mock_suffix = 'test/suffix/path'
        mock_model_file_info.mass_root_location_suffix.return_value = mock_suffix
        mock_plugin.model_file_info.return_value = mock_model_file_info

        mock_instance = Mock()
        mock_instance.get_plugin.return_value = mock_plugin
        mock_plugin_store.instance.return_value = mock_instance

        absolute_root = '/mass/absolute/root/path'
        result = construct_archive_dir_mass_path(absolute_root, self.mock_request)

        # Verify the result is an absolute path
        self.assertTrue(os.path.isabs(result))
        expected_path = os.path.join(absolute_root, mock_suffix)
        self.assertEqual(result, expected_path)


if __name__ == '__main__':
    unittest.main()
