# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.misc.cice_coordinates_files.make_eORCA_cice_u_grid module.
"""
import pytest
import tempfile
import os
import argparse
from unittest.mock import Mock, patch, MagicMock
import numpy as np
from netCDF4 import Dataset

from cdds.misc.cice_coordinates_files.make_eORCA_cice_u_grid import (
    build_u_coord_from_t,
    parse_args,
    main
)


class TestBuildUCoordFromT:
    """Tests for build_u_coord_from_t function."""

    def test_build_u_coord_from_t_basic_2x2(self):
        """Test build_u_coord_from_t with a basic 2x2 grid."""
        # Create a mock rootgrp with test data
        rootgrp = Mock()

        # Create simple test data for a 2x2 grid
        tp = np.array([[1.0, 2.0], [3.0, 4.0]])
        tb = np.array([
            [[0.5, 1.5, 2.5, 3.5], [1.5, 2.5, 3.5, 4.5]],
            [[2.5, 3.5, 4.5, 5.5], [3.5, 4.5, 5.5, 6.5]]
        ])

        rootgrp.__getitem__ = Mock(side_effect=lambda x:
            Mock(__getitem__=Mock(return_value=Mock(copy=Mock(return_value=tp if x == "coord" else tb))))
        )

        u_points, u_bounds = build_u_coord_from_t(rootgrp, "coord", "bounds")

        # Verify u_points are taken from the first index of bounds
        assert u_points.shape == (2, 2)
        np.testing.assert_array_equal(u_points, tb[:, :, 0])

        # Verify u_bounds shape
        assert u_bounds.shape == tb.shape

    def test_build_u_coord_from_t_3x3(self):
        """Test build_u_coord_from_t with a 3x3 grid."""
        rootgrp = Mock()

        # Create 3x3 test data
        tp = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]])
        tb = np.zeros((3, 3, 4))

        rootgrp.__getitem__ = Mock(side_effect=lambda x:
            Mock(__getitem__=Mock(return_value=Mock(copy=Mock(return_value=tp if x == "coord" else tb))))
        )

        u_points, u_bounds = build_u_coord_from_t(rootgrp, "coord", "bounds")

        # Verify shapes
        assert u_points.shape == (3, 3)
        assert u_bounds.shape == (3, 3, 4)

    def test_build_u_coord_from_t_bounds_structure(self):
        """Test that u_bounds are constructed correctly with rolled values."""
        rootgrp = Mock()

        tp = np.array([[10.0, 20.0], [30.0, 40.0]])
        tb = np.array([
            [[1.0, 2.0, 3.0, 4.0], [5.0, 6.0, 7.0, 8.0]],
            [[9.0, 10.0, 11.0, 12.0], [13.0, 14.0, 15.0, 16.0]]
        ])

        rootgrp.__getitem__ = Mock(side_effect=lambda x:
            Mock(__getitem__=Mock(return_value=Mock(copy=Mock(return_value=tp if x == "coord" else tb))))
        )

        u_points, u_bounds = build_u_coord_from_t(rootgrp, "coord", "bounds")

        # Verify u_bounds[:, :, 2] is tp
        np.testing.assert_array_equal(u_bounds[:, :, 2], tp)

        # Verify u_bounds[:, :, 3] is tp rolled along axis 1
        expected_3 = np.roll(tp, 1, axis=1)
        np.testing.assert_array_equal(u_bounds[:, :, 3], expected_3)

        # Verify u_bounds[:, :, 1] is tp rolled along axis 0
        expected_1 = np.roll(tp, 1, axis=0)
        np.testing.assert_array_equal(u_bounds[:, :, 1], expected_1)

        # Verify u_bounds[:, :, 0] is tp rolled along both axes
        expected_0 = np.roll(np.roll(tp, 1, axis=0), 1, axis=1)
        np.testing.assert_array_equal(u_bounds[:, :, 0], expected_0)

    def test_build_u_coord_from_t_with_negative_values(self):
        """Test build_u_coord_from_t with negative coordinate values."""
        rootgrp = Mock()

        tp = np.array([[-10.0, -5.0], [5.0, 10.0]])
        tb = np.zeros((2, 2, 4))

        rootgrp.__getitem__ = Mock(side_effect=lambda x:
            Mock(__getitem__=Mock(return_value=Mock(copy=Mock(return_value=tp if x == "coord" else tb))))
        )

        u_points, u_bounds = build_u_coord_from_t(rootgrp, "coord", "bounds")

        # Should handle negative values correctly
        assert u_points.shape == (2, 2)
        assert u_bounds.shape == (2, 2, 4)
        assert np.any(u_bounds[:, :, 2] < 0)

    def test_build_u_coord_from_t_single_row(self):
        """Test build_u_coord_from_t with a single row grid."""
        rootgrp = Mock()

        tp = np.array([[1.0, 2.0, 3.0]])
        tb = np.zeros((1, 3, 4))

        rootgrp.__getitem__ = Mock(side_effect=lambda x:
            Mock(__getitem__=Mock(return_value=Mock(copy=Mock(return_value=tp if x == "coord" else tb))))
        )

        u_points, u_bounds = build_u_coord_from_t(rootgrp, "coord", "bounds")

        assert u_points.shape == (1, 3)
        assert u_bounds.shape == (1, 3, 4)

    def test_build_u_coord_from_t_single_column(self):
        """Test build_u_coord_from_t with a single column grid."""
        rootgrp = Mock()

        tp = np.array([[1.0], [2.0], [3.0]])
        tb = np.zeros((3, 1, 4))

        rootgrp.__getitem__ = Mock(side_effect=lambda x:
            Mock(__getitem__=Mock(return_value=Mock(copy=Mock(return_value=tp if x == "coord" else tb))))
        )

        u_points, u_bounds = build_u_coord_from_t(rootgrp, "coord", "bounds")

        assert u_points.shape == (3, 1)
        assert u_bounds.shape == (3, 1, 4)

    def test_build_u_coord_from_t_large_grid(self):
        """Test build_u_coord_from_t with a larger grid."""
        rootgrp = Mock()

        tp = np.random.rand(10, 15)
        tb = np.random.rand(10, 15, 4)

        rootgrp.__getitem__ = Mock(side_effect=lambda x:
            Mock(__getitem__=Mock(return_value=Mock(copy=Mock(return_value=tp if x == "coord" else tb))))
        )

        u_points, u_bounds = build_u_coord_from_t(rootgrp, "coord", "bounds")

        assert u_points.shape == (10, 15)
        assert u_bounds.shape == (10, 15, 4)


class TestParseArgs:
    """Tests for parse_args function."""

    def test_parse_args_with_valid_file(self):
        """Test parse_args with a valid file path."""
        test_args = ["script.py", "/path/to/coords.nc"]
        with patch("sys.argv", test_args):
            args = parse_args()
            assert args.coords_file == "/path/to/coords.nc"

    def test_parse_args_with_relative_path(self):
        """Test parse_args with a relative file path."""
        test_args = ["script.py", "coords.nc"]
        with patch("sys.argv", test_args):
            args = parse_args()
            assert args.coords_file == "coords.nc"

    def test_parse_args_with_space_in_path(self):
        """Test parse_args with a path containing spaces."""
        test_args = ["script.py", "/path/to/my coords.nc"]
        with patch("sys.argv", test_args):
            args = parse_args()
            assert args.coords_file == "/path/to/my coords.nc"

    def test_parse_args_missing_argument(self):
        """Test parse_args fails when coords_file argument is missing."""
        test_args = ["script.py"]
        with patch("sys.argv", test_args):
            with pytest.raises(SystemExit):
                parse_args()

    def test_parse_args_returns_namespace(self):
        """Test parse_args returns an argparse.Namespace object."""
        test_args = ["script.py", "/path/to/coords.nc"]
        with patch("sys.argv", test_args):
            args = parse_args()
            assert isinstance(args, argparse.Namespace)


class TestMain:
    """Tests for main function."""

    def test_main_creates_ulat_and_ulon_variables(self):
        """Test that main creates ULAT and ULON variables with correct attributes."""
        # Create a temporary netCDF file
        with tempfile.NamedTemporaryFile(suffix='.nc', delete=False) as f:
            temp_file = f.name

        try:
            # Create a test netCDF file with required dimensions and variables
            with Dataset(temp_file, 'w') as rootgrp:
                # Create dimensions
                rootgrp.createDimension('nj', 3)
                rootgrp.createDimension('ni', 3)
                rootgrp.createDimension('nvertices', 4)

                # Create TLAT variable
                tlat = rootgrp.createVariable('TLAT', 'f4', ('nj', 'ni'))
                tlat[:] = np.array([[10.0, 20.0, 30.0],
                                    [15.0, 25.0, 35.0],
                                    [20.0, 30.0, 40.0]])

                # Create TLON variable
                tlon = rootgrp.createVariable('TLON', 'f4', ('nj', 'ni'))
                tlon[:] = np.array([[100.0, 110.0, 120.0],
                                    [105.0, 115.0, 125.0],
                                    [110.0, 120.0, 130.0]])

                # Create bounds variables
                latt_bounds = rootgrp.createVariable('latt_bounds', 'f4', ('nj', 'ni', 'nvertices'))
                latt_bounds[:] = np.random.rand(3, 3, 4) * 50

                lont_bounds = rootgrp.createVariable('lont_bounds', 'f4', ('nj', 'ni', 'nvertices'))
                lont_bounds[:] = np.random.rand(3, 3, 4) * 180

            # Create mock args
            args = Mock()
            args.coords_file = temp_file

            # Run main
            main(args)

            # Verify the file was updated correctly
            with Dataset(temp_file, 'r') as rootgrp:
                # Check ULAT variable exists and has correct attributes
                assert 'ULAT' in rootgrp.variables
                ulat = rootgrp.variables['ULAT']
                assert ulat.long_name == "U grid center latitude"
                assert ulat.standard_name == "latitude"
                assert ulat.units == "degrees_north"
                assert ulat.nav_model == "grid_U"
                assert ulat.bounds == "latu_bounds"
                assert ulat.shape == (3, 3)

                # Check ULON variable exists and has correct attributes
                assert 'ULON' in rootgrp.variables
                ulon = rootgrp.variables['ULON']
                assert ulon.long_name == "U grid center longitude"
                assert ulon.standard_name == "longitude"
                assert ulon.units == "degrees_east"
                assert ulon.nav_model == "grid_U"
                assert ulon.bounds == "lonu_bounds"
                assert ulon.shape == (3, 3)

                # Check bounds variables exist
                assert 'latu_bounds' in rootgrp.variables
                assert rootgrp.variables['latu_bounds'].shape == (3, 3, 4)

                assert 'lonu_bounds' in rootgrp.variables
                assert rootgrp.variables['lonu_bounds'].shape == (3, 3, 4)

        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)

    def test_main_uses_build_u_coord_from_t(self):
        """Test that main correctly uses build_u_coord_from_t for both lat and lon."""
        with tempfile.NamedTemporaryFile(suffix='.nc', delete=False) as f:
            temp_file = f.name

        try:
            # Create a test netCDF file
            with Dataset(temp_file, 'w') as rootgrp:
                rootgrp.createDimension('nj', 2)
                rootgrp.createDimension('ni', 2)
                rootgrp.createDimension('nvertices', 4)

                tlat = rootgrp.createVariable('TLAT', 'f4', ('nj', 'ni'))
                tlat[:] = np.array([[1.0, 2.0], [3.0, 4.0]])

                tlon = rootgrp.createVariable('TLON', 'f4', ('nj', 'ni'))
                tlon[:] = np.array([[10.0, 20.0], [30.0, 40.0]])

                latt_bounds = rootgrp.createVariable('latt_bounds', 'f4', ('nj', 'ni', 'nvertices'))
                latt_bounds[:] = np.array([
                    [[0.0, 1.0, 2.0, 3.0], [1.0, 2.0, 3.0, 4.0]],
                    [[2.0, 3.0, 4.0, 5.0], [3.0, 4.0, 5.0, 6.0]]
                ])

                lont_bounds = rootgrp.createVariable('lont_bounds', 'f4', ('nj', 'ni', 'nvertices'))
                lont_bounds[:] = np.array([
                    [[0.0, 10.0, 20.0, 30.0], [10.0, 20.0, 30.0, 40.0]],
                    [[20.0, 30.0, 40.0, 50.0], [30.0, 40.0, 50.0, 60.0]]
                ])

            args = Mock()
            args.coords_file = temp_file

            main(args)

            # Verify ULAT values come from latt_bounds[:, :, 0]
            with Dataset(temp_file, 'r') as rootgrp:
                ulat = rootgrp.variables['ULAT'][:]
                expected_ulat = np.array([[0.0, 1.0], [2.0, 3.0]])
                np.testing.assert_array_equal(ulat, expected_ulat)

                # Verify ULON values come from lont_bounds[:, :, 0]
                ulon = rootgrp.variables['ULON'][:]
                expected_ulon = np.array([[0.0, 10.0], [20.0, 30.0]])
                np.testing.assert_array_equal(ulon, expected_ulon)

        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)

    def test_main_closes_file(self):
        """Test that main properly closes the netCDF file."""
        with tempfile.NamedTemporaryFile(suffix='.nc', delete=False) as f:
            temp_file = f.name

        try:
            # Create a minimal test netCDF file
            with Dataset(temp_file, 'w') as rootgrp:
                rootgrp.createDimension('nj', 2)
                rootgrp.createDimension('ni', 2)
                rootgrp.createDimension('nvertices', 4)

                tlat = rootgrp.createVariable('TLAT', 'f4', ('nj', 'ni'))
                tlat[:] = np.ones((2, 2))

                tlon = rootgrp.createVariable('TLON', 'f4', ('nj', 'ni'))
                tlon[:] = np.ones((2, 2))

                latt_bounds = rootgrp.createVariable('latt_bounds', 'f4', ('nj', 'ni', 'nvertices'))
                latt_bounds[:] = np.ones((2, 2, 4))

                lont_bounds = rootgrp.createVariable('lont_bounds', 'f4', ('nj', 'ni', 'nvertices'))
                lont_bounds[:] = np.ones((2, 2, 4))

            args = Mock()
            args.coords_file = temp_file

            main(args)

            # If the file is properly closed, we should be able to open it again
            with Dataset(temp_file, 'r') as rootgrp:
                assert 'ULAT' in rootgrp.variables
                assert 'ULON' in rootgrp.variables

        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)

    def test_main_with_different_grid_sizes(self):
        """Test main with different grid dimensions."""
        with tempfile.NamedTemporaryFile(suffix='.nc', delete=False) as f:
            temp_file = f.name

        try:
            # Create a 5x7 grid
            with Dataset(temp_file, 'w') as rootgrp:
                rootgrp.createDimension('nj', 5)
                rootgrp.createDimension('ni', 7)
                rootgrp.createDimension('nvertices', 4)

                tlat = rootgrp.createVariable('TLAT', 'f4', ('nj', 'ni'))
                tlat[:] = np.random.rand(5, 7) * 90

                tlon = rootgrp.createVariable('TLON', 'f4', ('nj', 'ni'))
                tlon[:] = np.random.rand(5, 7) * 360

                latt_bounds = rootgrp.createVariable('latt_bounds', 'f4', ('nj', 'ni', 'nvertices'))
                latt_bounds[:] = np.random.rand(5, 7, 4) * 90

                lont_bounds = rootgrp.createVariable('lont_bounds', 'f4', ('nj', 'ni', 'nvertices'))
                lont_bounds[:] = np.random.rand(5, 7, 4) * 360

            args = Mock()
            args.coords_file = temp_file

            main(args)

            with Dataset(temp_file, 'r') as rootgrp:
                assert rootgrp.variables['ULAT'].shape == (5, 7)
                assert rootgrp.variables['ULON'].shape == (5, 7)
                assert rootgrp.variables['latu_bounds'].shape == (5, 7, 4)
                assert rootgrp.variables['lonu_bounds'].shape == (5, 7, 4)

        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
