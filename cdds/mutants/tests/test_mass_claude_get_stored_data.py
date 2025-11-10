# (C) British Crown Copyright 2017-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = missing-docstring, invalid-name
"""
Tests for :func:`get_stored_data` in :mod:`cdds.archive.mass`.
"""
import os
import unittest
from unittest.mock import Mock

import pytest

from cdds.archive.mass import get_stored_data
from cdds.archive.constants import DATA_PUBLICATION_STATUS_DICT
from cdds.common.mass_record import MassRecord


class TestGetStoredData(unittest.TestCase):
    """
    Tests for :func:`get_stored_data` in :mod:`cdds.archive.mass`.
    """

    def setUp(self):
        """Set up test fixtures."""
        self.var_dict = {
            'variable_id': 'tas',
            'mip_table_id': 'Amon',
            'frequency': 'mon',
            'mass_path': '/mass/path/to/variable'
        }

    def test_get_stored_data_empty_mass_records(self):
        """Test get_stored_data with empty mass_records."""
        mass_records = {}

        result = get_stored_data(self.var_dict, mass_records)

        # Verify result is empty dict
        self.assertEqual(result, {})
        self.assertIsInstance(result, dict)

    def test_get_stored_data_no_status_directories(self):
        """Test get_stored_data when no status directories exist in mass_records."""
        # Create mass_records that don't contain status directories
        mass_records = {
            '/other/path': MassRecord('/other/path', 'D'),
            '/another/path': MassRecord('/another/path', 'F')
        }

        result = get_stored_data(self.var_dict, mass_records)

        # Verify result is empty dict
        self.assertEqual(result, {})

    def test_get_stored_data_single_status_with_datestamp(self):
        """Test get_stored_data with one status directory containing valid datestamp."""
        root_path = self.var_dict['mass_path']
        embargoed_path = os.path.join(root_path, 'embargoed')
        datestamp_path = os.path.join(embargoed_path, 'v20190526')
        file_path = os.path.join(datestamp_path, 'file1.nc')

        # Create mass_records
        mass_records = {
            embargoed_path: MassRecord(embargoed_path, 'D'),
            datestamp_path: MassRecord(datestamp_path, 'D'),
            file_path: MassRecord(file_path, 'F')
        }

        result = get_stored_data(self.var_dict, mass_records)

        # Verify structure
        self.assertIn('EMBARGOED', result)
        self.assertIn('v20190526', result['EMBARGOED'])
        self.assertEqual(result['EMBARGOED']['v20190526'], [file_path])

    def test_get_stored_data_multiple_files_same_datestamp(self):
        """Test get_stored_data with multiple files in the same datestamp."""
        root_path = self.var_dict['mass_path']
        embargoed_path = os.path.join(root_path, 'embargoed')
        datestamp_path = os.path.join(embargoed_path, 'v20190526')
        file1_path = os.path.join(datestamp_path, 'file1.nc')
        file2_path = os.path.join(datestamp_path, 'file2.nc')
        file3_path = os.path.join(datestamp_path, 'file3.nc')

        # Create mass_records
        mass_records = {
            embargoed_path: MassRecord(embargoed_path, 'D'),
            datestamp_path: MassRecord(datestamp_path, 'D'),
            file1_path: MassRecord(file1_path, 'F'),
            file2_path: MassRecord(file2_path, 'F'),
            file3_path: MassRecord(file3_path, 'F')
        }

        result = get_stored_data(self.var_dict, mass_records)

        # Verify all files are included
        self.assertIn('EMBARGOED', result)
        self.assertIn('v20190526', result['EMBARGOED'])
        self.assertEqual(len(result['EMBARGOED']['v20190526']), 3)
        self.assertIn(file1_path, result['EMBARGOED']['v20190526'])
        self.assertIn(file2_path, result['EMBARGOED']['v20190526'])
        self.assertIn(file3_path, result['EMBARGOED']['v20190526'])

    def test_get_stored_data_multiple_datestamps_same_status(self):
        """Test get_stored_data with multiple datestamps in the same status."""
        root_path = self.var_dict['mass_path']
        embargoed_path = os.path.join(root_path, 'embargoed')
        datestamp1_path = os.path.join(embargoed_path, 'v20190526')
        datestamp2_path = os.path.join(embargoed_path, 'v20200101')
        file1_path = os.path.join(datestamp1_path, 'file1.nc')
        file2_path = os.path.join(datestamp2_path, 'file2.nc')

        # Create mass_records
        mass_records = {
            embargoed_path: MassRecord(embargoed_path, 'D'),
            datestamp1_path: MassRecord(datestamp1_path, 'D'),
            datestamp2_path: MassRecord(datestamp2_path, 'D'),
            file1_path: MassRecord(file1_path, 'F'),
            file2_path: MassRecord(file2_path, 'F')
        }

        result = get_stored_data(self.var_dict, mass_records)

        # Verify both datestamps are included
        self.assertIn('EMBARGOED', result)
        self.assertIn('v20190526', result['EMBARGOED'])
        self.assertIn('v20200101', result['EMBARGOED'])
        self.assertEqual(result['EMBARGOED']['v20190526'], [file1_path])
        self.assertEqual(result['EMBARGOED']['v20200101'], [file2_path])

    def test_get_stored_data_multiple_statuses(self):
        """Test get_stored_data with multiple status directories."""
        root_path = self.var_dict['mass_path']
        embargoed_path = os.path.join(root_path, 'embargoed')
        available_path = os.path.join(root_path, 'available')
        datestamp1_path = os.path.join(embargoed_path, 'v20190526')
        datestamp2_path = os.path.join(available_path, 'v20200101')
        file1_path = os.path.join(datestamp1_path, 'file1.nc')
        file2_path = os.path.join(datestamp2_path, 'file2.nc')

        # Create mass_records
        mass_records = {
            embargoed_path: MassRecord(embargoed_path, 'D'),
            available_path: MassRecord(available_path, 'D'),
            datestamp1_path: MassRecord(datestamp1_path, 'D'),
            datestamp2_path: MassRecord(datestamp2_path, 'D'),
            file1_path: MassRecord(file1_path, 'F'),
            file2_path: MassRecord(file2_path, 'F')
        }

        result = get_stored_data(self.var_dict, mass_records)

        # Verify both statuses are included
        self.assertIn('EMBARGOED', result)
        self.assertIn('AVAILABLE', result)
        self.assertEqual(result['EMBARGOED']['v20190526'], [file1_path])
        self.assertEqual(result['AVAILABLE']['v20200101'], [file2_path])

    def test_get_stored_data_all_statuses(self):
        """Test get_stored_data with all status directories from DATA_PUBLICATION_STATUS_DICT."""
        root_path = self.var_dict['mass_path']
        mass_records = {}

        # Create a datestamp and file for each status
        for status_id, pub_status in DATA_PUBLICATION_STATUS_DICT.items():
            status_path = os.path.join(root_path, pub_status)
            datestamp_path = os.path.join(status_path, 'v20190526')
            file_path = os.path.join(datestamp_path, f'file_{status_id}.nc')

            mass_records[status_path] = MassRecord(status_path, 'D')
            mass_records[datestamp_path] = MassRecord(datestamp_path, 'D')
            mass_records[file_path] = MassRecord(file_path, 'F')

        result = get_stored_data(self.var_dict, mass_records)

        # Verify all statuses are included
        for status_id in DATA_PUBLICATION_STATUS_DICT.keys():
            self.assertIn(status_id, result)
            self.assertIn('v20190526', result[status_id])

    def test_get_stored_data_invalid_datestamp_ignored(self):
        """Test get_stored_data ignores directories with invalid datestamp format."""
        root_path = self.var_dict['mass_path']
        embargoed_path = os.path.join(root_path, 'embargoed')
        valid_datestamp_path = os.path.join(embargoed_path, 'v20190526')
        invalid_datestamp_path = os.path.join(embargoed_path, 'invalid_date')
        file1_path = os.path.join(valid_datestamp_path, 'file1.nc')
        file2_path = os.path.join(invalid_datestamp_path, 'file2.nc')

        # Create mass_records
        mass_records = {
            embargoed_path: MassRecord(embargoed_path, 'D'),
            valid_datestamp_path: MassRecord(valid_datestamp_path, 'D'),
            invalid_datestamp_path: MassRecord(invalid_datestamp_path, 'D'),
            file1_path: MassRecord(file1_path, 'F'),
            file2_path: MassRecord(file2_path, 'F')
        }

        result = get_stored_data(self.var_dict, mass_records)

        # Verify only valid datestamp is included
        self.assertIn('EMBARGOED', result)
        self.assertIn('v20190526', result['EMBARGOED'])
        self.assertNotIn('invalid_date', result['EMBARGOED'])
        self.assertEqual(len(result['EMBARGOED']), 1)

    def test_get_stored_data_status_not_directory_ignored(self):
        """Test get_stored_data ignores status paths that are not directories."""
        root_path = self.var_dict['mass_path']
        embargoed_path = os.path.join(root_path, 'embargoed')

        # Create mass_records where embargoed is a file, not directory
        mass_records = {
            embargoed_path: MassRecord(embargoed_path, 'F')  # 'F' for file
        }

        result = get_stored_data(self.var_dict, mass_records)

        # Verify status is not included when it's not a directory
        self.assertNotIn('EMBARGOED', result)
        self.assertEqual(result, {})

    def test_get_stored_data_returns_dict(self):
        """Test that get_stored_data returns a dictionary."""
        mass_records = {}

        result = get_stored_data(self.var_dict, mass_records)

        # Verify return type
        self.assertIsInstance(result, dict)

    def test_get_stored_data_datestamp_format_v_prefix(self):
        """Test get_stored_data correctly handles datestamp with 'v' prefix."""
        root_path = self.var_dict['mass_path']
        embargoed_path = os.path.join(root_path, 'embargoed')

        # Test various valid datestamp formats
        valid_datestamps = ['v20190526', 'v20200101', 'v20251231']

        for datestamp in valid_datestamps:
            with self.subTest(datestamp=datestamp):
                datestamp_path = os.path.join(embargoed_path, datestamp)
                file_path = os.path.join(datestamp_path, 'file.nc')

                mass_records = {
                    embargoed_path: MassRecord(embargoed_path, 'D'),
                    datestamp_path: MassRecord(datestamp_path, 'D'),
                    file_path: MassRecord(file_path, 'F')
                }

                result = get_stored_data(self.var_dict, mass_records)

                # Verify datestamp is included
                self.assertIn('EMBARGOED', result)
                self.assertIn(datestamp, result['EMBARGOED'])

    def test_get_stored_data_datestamp_without_v_prefix_ignored(self):
        """Test get_stored_data ignores datestamps without 'v' prefix."""
        root_path = self.var_dict['mass_path']
        embargoed_path = os.path.join(root_path, 'embargoed')
        invalid_datestamp_path = os.path.join(embargoed_path, '20190526')  # No 'v' prefix
        file_path = os.path.join(invalid_datestamp_path, 'file.nc')

        mass_records = {
            embargoed_path: MassRecord(embargoed_path, 'D'),
            invalid_datestamp_path: MassRecord(invalid_datestamp_path, 'D'),
            file_path: MassRecord(file_path, 'F')
        }

        result = get_stored_data(self.var_dict, mass_records)

        # Verify datestamp without 'v' is ignored
        self.assertIn('EMBARGOED', result)
        self.assertNotIn('20190526', result['EMBARGOED'])
        self.assertEqual(len(result['EMBARGOED']), 0)

    def test_get_stored_data_uses_mass_path_from_var_dict(self):
        """Test that get_stored_data uses mass_path from var_dict."""
        # Create var_dict with specific mass_path
        var_dict = {
            'variable_id': 'pr',
            'mass_path': '/custom/mass/path'
        }

        root_path = '/custom/mass/path'
        embargoed_path = os.path.join(root_path, 'embargoed')
        datestamp_path = os.path.join(embargoed_path, 'v20190526')
        file_path = os.path.join(datestamp_path, 'file.nc')

        mass_records = {
            embargoed_path: MassRecord(embargoed_path, 'D'),
            datestamp_path: MassRecord(datestamp_path, 'D'),
            file_path: MassRecord(file_path, 'F')
        }

        result = get_stored_data(var_dict, mass_records)

        # Verify it found the data using the custom mass_path
        self.assertIn('EMBARGOED', result)
        self.assertIn('v20190526', result['EMBARGOED'])

    def test_get_stored_data_empty_datestamp_directory(self):
        """Test get_stored_data with datestamp directory containing no files."""
        root_path = self.var_dict['mass_path']
        embargoed_path = os.path.join(root_path, 'embargoed')
        datestamp_path = os.path.join(embargoed_path, 'v20190526')

        # Create mass_records with datestamp but no files
        mass_records = {
            embargoed_path: MassRecord(embargoed_path, 'D'),
            datestamp_path: MassRecord(datestamp_path, 'D')
        }

        result = get_stored_data(self.var_dict, mass_records)

        # Verify datestamp is included with empty list
        self.assertIn('EMBARGOED', result)
        self.assertIn('v20190526', result['EMBARGOED'])
        self.assertEqual(result['EMBARGOED']['v20190526'], [])

    def test_get_stored_data_nested_structure(self):
        """Test get_stored_data correctly identifies parent-child relationships."""
        root_path = self.var_dict['mass_path']
        embargoed_path = os.path.join(root_path, 'embargoed')
        datestamp_path = os.path.join(embargoed_path, 'v20190526')
        file_path = os.path.join(datestamp_path, 'file.nc')

        # Create mass_records
        mass_records = {
            embargoed_path: MassRecord(embargoed_path, 'D'),
            datestamp_path: MassRecord(datestamp_path, 'D'),
            file_path: MassRecord(file_path, 'F')
        }

        result = get_stored_data(self.var_dict, mass_records)

        # Verify correct nesting: status -> datestamp -> files
        self.assertIsInstance(result, dict)
        self.assertIsInstance(result['EMBARGOED'], dict)
        self.assertIsInstance(result['EMBARGOED']['v20190526'], list)

    def test_get_stored_data_complex_scenario(self):
        """Test get_stored_data with a complex realistic scenario."""
        root_path = self.var_dict['mass_path']

        # Create complex structure:
        # - embargoed/v20190526 with 2 files
        # - embargoed/v20200101 with 1 file
        # - available/v20180101 with 3 files
        # - superseded/v20170101 with 1 file
        # - Invalid: embargoed/invalid_dir with 1 file (should be ignored)

        embargoed_path = os.path.join(root_path, 'embargoed')
        available_path = os.path.join(root_path, 'available')
        superseded_path = os.path.join(root_path, 'superseded')

        embargoed_v2019 = os.path.join(embargoed_path, 'v20190526')
        embargoed_v2020 = os.path.join(embargoed_path, 'v20200101')
        available_v2018 = os.path.join(available_path, 'v20180101')
        superseded_v2017 = os.path.join(superseded_path, 'v20170101')
        invalid_dir = os.path.join(embargoed_path, 'invalid_dir')

        mass_records = {
            embargoed_path: MassRecord(embargoed_path, 'D'),
            available_path: MassRecord(available_path, 'D'),
            superseded_path: MassRecord(superseded_path, 'D'),
            embargoed_v2019: MassRecord(embargoed_v2019, 'D'),
            embargoed_v2020: MassRecord(embargoed_v2020, 'D'),
            available_v2018: MassRecord(available_v2018, 'D'),
            superseded_v2017: MassRecord(superseded_v2017, 'D'),
            invalid_dir: MassRecord(invalid_dir, 'D'),
            os.path.join(embargoed_v2019, 'file1.nc'): MassRecord(os.path.join(embargoed_v2019, 'file1.nc'), 'F'),
            os.path.join(embargoed_v2019, 'file2.nc'): MassRecord(os.path.join(embargoed_v2019, 'file2.nc'), 'F'),
            os.path.join(embargoed_v2020, 'file3.nc'): MassRecord(os.path.join(embargoed_v2020, 'file3.nc'), 'F'),
            os.path.join(available_v2018, 'file4.nc'): MassRecord(os.path.join(available_v2018, 'file4.nc'), 'F'),
            os.path.join(available_v2018, 'file5.nc'): MassRecord(os.path.join(available_v2018, 'file5.nc'), 'F'),
            os.path.join(available_v2018, 'file6.nc'): MassRecord(os.path.join(available_v2018, 'file6.nc'), 'F'),
            os.path.join(superseded_v2017, 'file7.nc'): MassRecord(os.path.join(superseded_v2017, 'file7.nc'), 'F'),
            os.path.join(invalid_dir, 'file8.nc'): MassRecord(os.path.join(invalid_dir, 'file8.nc'), 'F'),
        }

        result = get_stored_data(self.var_dict, mass_records)

        # Verify structure
        self.assertIn('EMBARGOED', result)
        self.assertIn('AVAILABLE', result)
        self.assertIn('SUPERSEDED', result)

        # Verify embargoed datestamps
        self.assertIn('v20190526', result['EMBARGOED'])
        self.assertIn('v20200101', result['EMBARGOED'])
        self.assertNotIn('invalid_dir', result['EMBARGOED'])
        self.assertEqual(len(result['EMBARGOED']['v20190526']), 2)
        self.assertEqual(len(result['EMBARGOED']['v20200101']), 1)

        # Verify available datestamp
        self.assertIn('v20180101', result['AVAILABLE'])
        self.assertEqual(len(result['AVAILABLE']['v20180101']), 3)

        # Verify superseded datestamp
        self.assertIn('v20170101', result['SUPERSEDED'])
        self.assertEqual(len(result['SUPERSEDED']['v20170101']), 1)


if __name__ == '__main__':
    unittest.main()
