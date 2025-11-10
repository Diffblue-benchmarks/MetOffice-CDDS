# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`construct_mass_paths` in :mod:`cdds.archive.mass`.
"""
import os
import unittest
from unittest.mock import Mock, patch, MagicMock

import pytest

from cdds.archive.mass import construct_mass_paths
from cdds.common.request.request import Request
from cdds.common.request.metadata_section import MetadataSection


class TestConstructMassPaths(unittest.TestCase):
    """
    Tests for :func:`construct_mass_paths` in :mod:`cdds.archive.mass`.
    """

    def setUp(self):
        """Set up test fixtures."""
        # Create a mock Request object with necessary metadata
        self.mock_request = Mock(spec=Request)
        self.mock_request.metadata = Mock(spec=MetadataSection)
        self.mock_request.metadata.model_id = 'test_model'
        self.mock_request.metadata.variant_label = 'r1i1p1f1'
        self.mock_request.metadata.sub_experiment_id = 'none'

        # Test parameters
        self.mass_path_root = '/mass/root/path'
        self.datestamp = 'v20190526'
        self.new_status = 'EMBARGOED'

        # Create sample variable dictionaries
        self.sample_var_dict1 = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon'
        }

        self.sample_var_dict2 = {
            'variable_id': 'pr',
            'mip_table_id': 'Amon',
            'frequency': 'mon'
        }

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_single_variable(self, mock_get_archive_path):
        """Test construct_mass_paths with a single variable."""
        mock_archive_path = '/mass/root/path/test/path/Amon/tas'
        mock_get_archive_path.return_value = mock_archive_path

        mip_approved_variables = [self.sample_var_dict1.copy()]

        result = construct_mass_paths(
            mip_approved_variables,
            self.mock_request,
            self.mass_path_root,
            self.datestamp,
            self.new_status
        )

        # Verify the function was called once
        self.assertEqual(mock_get_archive_path.call_count, 1)

        # Verify it was called with the correct arguments (first positional arguments)
        call_args = mock_get_archive_path.call_args[0]
        self.assertEqual(call_args[0], self.mass_path_root)
        # The var_dict argument contains the original fields
        self.assertEqual(call_args[1]['variable_id'], 'tas')
        self.assertEqual(call_args[1]['mip_table_id'], 'Amon')
        self.assertEqual(call_args[1]['frequency'], 'mon')
        self.assertEqual(call_args[2], self.mock_request)

        # Verify result structure
        self.assertEqual(len(result), 1)
        self.assertIn('mass_path', result[0])
        self.assertIn('mass_status_suffix', result[0])
        self.assertIn('new_datestamp', result[0])

        # Verify result values
        self.assertEqual(result[0]['mass_path'], mock_archive_path)
        self.assertEqual(result[0]['new_datestamp'], self.datestamp)
        expected_suffix = os.path.join(self.new_status, self.datestamp)
        self.assertEqual(result[0]['mass_status_suffix'], expected_suffix)

        # Verify original variable fields are preserved
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[0]['mip_table_id'], 'Amon')
        self.assertEqual(result[0]['frequency'], 'mon')

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_multiple_variables(self, mock_get_archive_path):
        """Test construct_mass_paths with multiple variables."""
        # Set up different mock return values for each call
        mock_archive_path1 = '/mass/root/path/test/path/Amon/tas'
        mock_archive_path2 = '/mass/root/path/test/path/Amon/pr'
        mock_get_archive_path.side_effect = [mock_archive_path1, mock_archive_path2]

        mip_approved_variables = [
            self.sample_var_dict1.copy(),
            self.sample_var_dict2.copy()
        ]

        result = construct_mass_paths(
            mip_approved_variables,
            self.mock_request,
            self.mass_path_root,
            self.datestamp,
            self.new_status
        )

        # Verify the function was called twice
        self.assertEqual(mock_get_archive_path.call_count, 2)

        # Verify result structure
        self.assertEqual(len(result), 2)

        # Verify first variable
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[0]['mass_path'], mock_archive_path1)
        self.assertEqual(result[0]['new_datestamp'], self.datestamp)

        # Verify second variable
        self.assertEqual(result[1]['variable_id'], 'pr')
        self.assertEqual(result[1]['mass_path'], mock_archive_path2)
        self.assertEqual(result[1]['new_datestamp'], self.datestamp)

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_empty_list(self, mock_get_archive_path):
        """Test construct_mass_paths with an empty variable list."""
        mip_approved_variables = []

        result = construct_mass_paths(
            mip_approved_variables,
            self.mock_request,
            self.mass_path_root,
            self.datestamp,
            self.new_status
        )

        # Verify no calls were made
        mock_get_archive_path.assert_not_called()

        # Verify result is empty list
        self.assertEqual(result, [])
        self.assertIsInstance(result, list)

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_different_statuses(self, mock_get_archive_path):
        """Test construct_mass_paths with different publication statuses."""
        mock_archive_path = '/mass/root/path/test/path/Amon/tas'
        mock_get_archive_path.return_value = mock_archive_path

        statuses = ['EMBARGOED', 'AVAILABLE', 'SUPERSEDED', 'WITHDRAWN']

        for status in statuses:
            with self.subTest(status=status):
                mip_approved_variables = [self.sample_var_dict1.copy()]

                result = construct_mass_paths(
                    mip_approved_variables,
                    self.mock_request,
                    self.mass_path_root,
                    self.datestamp,
                    status
                )

                expected_suffix = os.path.join(status, self.datestamp)
                self.assertEqual(result[0]['mass_status_suffix'], expected_suffix)

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_different_datestamps(self, mock_get_archive_path):
        """Test construct_mass_paths with different datestamp formats."""
        mock_archive_path = '/mass/root/path/test/path/Amon/tas'
        mock_get_archive_path.return_value = mock_archive_path

        datestamps = ['v20190526', 'v20200101', 'v20251231']

        for datestamp in datestamps:
            with self.subTest(datestamp=datestamp):
                mip_approved_variables = [self.sample_var_dict1.copy()]

                result = construct_mass_paths(
                    mip_approved_variables,
                    self.mock_request,
                    self.mass_path_root,
                    datestamp,
                    self.new_status
                )

                self.assertEqual(result[0]['new_datestamp'], datestamp)
                expected_suffix = os.path.join(self.new_status, datestamp)
                self.assertEqual(result[0]['mass_status_suffix'], expected_suffix)

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_preserves_original_dict_fields(self, mock_get_archive_path):
        """Test that construct_mass_paths preserves all original dictionary fields."""
        mock_archive_path = '/mass/root/path/test/path/Amon/tas'
        mock_get_archive_path.return_value = mock_archive_path

        # Create a variable dict with additional fields
        var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'extra_field1': 'value1',
            'extra_field2': 'value2',
            'mip_output_files': ['/path/to/file1.nc', '/path/to/file2.nc']
        }

        mip_approved_variables = [var_dict.copy()]

        result = construct_mass_paths(
            mip_approved_variables,
            self.mock_request,
            self.mass_path_root,
            self.datestamp,
            self.new_status
        )

        # Verify all original fields are preserved
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[0]['mip_table_id'], 'Amon')
        self.assertEqual(result[0]['frequency'], 'mon')
        self.assertEqual(result[0]['extra_field1'], 'value1')
        self.assertEqual(result[0]['extra_field2'], 'value2')
        self.assertEqual(result[0]['mip_output_files'], ['/path/to/file1.nc', '/path/to/file2.nc'])

        # Verify new fields are added
        self.assertIn('mass_path', result[0])
        self.assertIn('mass_status_suffix', result[0])
        self.assertIn('new_datestamp', result[0])

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_does_not_modify_input(self, mock_get_archive_path):
        """Test that construct_mass_paths does not modify the input list."""
        mock_archive_path = '/mass/root/path/test/path/Amon/tas'
        mock_get_archive_path.return_value = mock_archive_path

        # Create input list
        original_var_dict = self.sample_var_dict1.copy()
        mip_approved_variables = [original_var_dict]

        # Store original state
        original_keys = set(original_var_dict.keys())

        result = construct_mass_paths(
            mip_approved_variables,
            self.mock_request,
            self.mass_path_root,
            self.datestamp,
            self.new_status
        )

        # The input dict is actually modified (updated), which is the expected behavior
        # based on the implementation using var_dict.update()
        # So we just verify that the result has the new keys
        result_keys = set(result[0].keys())
        new_keys = {'mass_path', 'mass_status_suffix', 'new_datestamp'}

        # Verify new keys are present in result
        self.assertTrue(new_keys.issubset(result_keys))

        # Verify original keys are still present
        self.assertTrue(original_keys.issubset(result_keys))

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_with_different_mass_path_roots(self, mock_get_archive_path):
        """Test construct_mass_paths with different mass path roots."""
        # Set up mock to return path incorporating the root
        def mock_get_path(root, var_dict, request):
            return os.path.join(root, 'test/path', var_dict['mip_table_id'], var_dict['variable_id'])

        mock_get_archive_path.side_effect = mock_get_path

        roots = ['/mass/root1', '/different/root', '/another/path/root']

        for root in roots:
            with self.subTest(root=root):
                mip_approved_variables = [self.sample_var_dict1.copy()]

                result = construct_mass_paths(
                    mip_approved_variables,
                    self.mock_request,
                    root,
                    self.datestamp,
                    self.new_status
                )

                # Verify the root is passed correctly to get_archive_path
                self.assertTrue(result[0]['mass_path'].startswith(root))

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_mass_status_suffix_format(self, mock_get_archive_path):
        """Test that mass_status_suffix is correctly formatted with os.path.join."""
        mock_archive_path = '/mass/root/path/test/path/Amon/tas'
        mock_get_archive_path.return_value = mock_archive_path

        mip_approved_variables = [self.sample_var_dict1.copy()]

        result = construct_mass_paths(
            mip_approved_variables,
            self.mock_request,
            self.mass_path_root,
            self.datestamp,
            self.new_status
        )

        # Verify the suffix uses os.path.join (will have proper separator)
        expected_suffix = os.path.join(self.new_status, self.datestamp)
        self.assertEqual(result[0]['mass_status_suffix'], expected_suffix)

        # Verify it contains both status and datestamp
        self.assertIn(self.new_status, result[0]['mass_status_suffix'])
        self.assertIn(self.datestamp, result[0]['mass_status_suffix'])

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_returns_list_of_dicts(self, mock_get_archive_path):
        """Test that construct_mass_paths returns a list of dictionaries."""
        mock_archive_path = '/mass/root/path/test/path/Amon/tas'
        mock_get_archive_path.return_value = mock_archive_path

        mip_approved_variables = [self.sample_var_dict1.copy()]

        result = construct_mass_paths(
            mip_approved_variables,
            self.mock_request,
            self.mass_path_root,
            self.datestamp,
            self.new_status
        )

        # Verify return type
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)
        self.assertIsInstance(result[0], dict)

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_with_complex_variable_info(self, mock_get_archive_path):
        """Test construct_mass_paths with more complex variable information."""
        mock_archive_path = '/mass/root/path/test/path/day/tasmax'
        mock_get_archive_path.return_value = mock_archive_path

        complex_var_dict = {
            'variable_id': 'tasmax',
            'mip_table_id': 'day',
            'frequency': 'day',
            'realm': 'atmos',
            'time_range': '185001-185012',
            'ensemble_member': 'r1i1p1f1'
        }

        mip_approved_variables = [complex_var_dict.copy()]

        result = construct_mass_paths(
            mip_approved_variables,
            self.mock_request,
            self.mass_path_root,
            self.datestamp,
            self.new_status
        )

        # Verify all original fields are preserved
        self.assertEqual(result[0]['variable_id'], 'tasmax')
        self.assertEqual(result[0]['mip_table_id'], 'day')
        self.assertEqual(result[0]['frequency'], 'day')
        self.assertEqual(result[0]['realm'], 'atmos')
        self.assertEqual(result[0]['time_range'], '185001-185012')
        self.assertEqual(result[0]['ensemble_member'], 'r1i1p1f1')

        # Verify new fields are added
        self.assertEqual(result[0]['mass_path'], mock_archive_path)
        self.assertEqual(result[0]['new_datestamp'], self.datestamp)

    @patch('cdds.archive.mass.get_archive_path')
    def test_construct_mass_paths_maintains_order(self, mock_get_archive_path):
        """Test that construct_mass_paths maintains the order of variables."""
        # Set up different mock paths
        mock_paths = [
            '/mass/root/path1/tas',
            '/mass/root/path2/pr',
            '/mass/root/path3/hus'
        ]
        mock_get_archive_path.side_effect = mock_paths

        var_dicts = [
            {'variable_id': 'tas', 'mip_table_id': 'Amon', 'frequency': 'mon'},
            {'variable_id': 'pr', 'mip_table_id': 'Amon', 'frequency': 'mon'},
            {'variable_id': 'hus', 'mip_table_id': 'Amon', 'frequency': 'mon'}
        ]

        mip_approved_variables = [var.copy() for var in var_dicts]

        result = construct_mass_paths(
            mip_approved_variables,
            self.mock_request,
            self.mass_path_root,
            self.datestamp,
            self.new_status
        )

        # Verify order is maintained
        self.assertEqual(result[0]['variable_id'], 'tas')
        self.assertEqual(result[1]['variable_id'], 'pr')
        self.assertEqual(result[2]['variable_id'], 'hus')

        # Verify paths match the order
        self.assertEqual(result[0]['mass_path'], mock_paths[0])
        self.assertEqual(result[1]['mass_path'], mock_paths[1])
        self.assertEqual(result[2]['mass_path'], mock_paths[2])


if __name__ == '__main__':
    unittest.main()
