# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.command_line.populate_inventory_from_mass function.

Note: This function is a simple wrapper that calls walk_mass_dir with INVENTORY_FACET_LIST.
The walk_mass_dir function has already been comprehensively tested (16 test cases) in
test_command_line_claude_walk_mass_dir.py. Since this function adds no additional logic,
these tests primarily verify the correct delegation to walk_mass_dir.
"""
import pytest
from unittest.mock import patch, MagicMock
from cdds.inventory.command_line import populate_inventory_from_mass
from cdds.inventory.db_models import setup_db
from cdds.common.constants import INVENTORY_FACET_LIST


class TestPopulateInventoryFromMass:
    """Tests for populate_inventory_from_mass function."""

    @patch('cdds.inventory.command_line.walk_mass_dir')
    def test_populate_inventory_from_mass_calls_walk_mass_dir(self, mock_walk_mass_dir):
        """Test populate_inventory_from_mass calls walk_mass_dir."""
        # Setup
        db_connection = setup_db(':memory:')
        mass_dir = 'moose:/test/mass/path'

        # Execute
        populate_inventory_from_mass(db_connection, mass_dir)

        # Verify walk_mass_dir was called with correct arguments
        mock_walk_mass_dir.assert_called_once_with(
            mass_dir,
            INVENTORY_FACET_LIST,
            db_connection
        )
        db_connection.close()

    @patch('cdds.inventory.command_line.walk_mass_dir')
    def test_populate_inventory_from_mass_passes_db_connection(self, mock_walk_mass_dir):
        """Test populate_inventory_from_mass passes database connection to walk_mass_dir."""
        # Setup
        db_connection = setup_db(':memory:')
        mass_dir = 'moose:/path'

        # Execute
        populate_inventory_from_mass(db_connection, mass_dir)

        # Verify the same db_connection object was passed
        call_args = mock_walk_mass_dir.call_args
        assert call_args[0][2] is db_connection
        db_connection.close()

    @patch('cdds.inventory.command_line.walk_mass_dir')
    def test_populate_inventory_from_mass_passes_mass_dir(self, mock_walk_mass_dir):
        """Test populate_inventory_from_mass passes mass_dir to walk_mass_dir."""
        # Setup
        db_connection = setup_db(':memory:')
        mass_dir = 'moose:/custom/mass/location'

        # Execute
        populate_inventory_from_mass(db_connection, mass_dir)

        # Verify mass_dir was passed as first argument
        call_args = mock_walk_mass_dir.call_args
        assert call_args[0][0] == mass_dir
        db_connection.close()

    @patch('cdds.inventory.command_line.walk_mass_dir')
    def test_populate_inventory_from_mass_uses_inventory_facet_list(self, mock_walk_mass_dir):
        """Test populate_inventory_from_mass uses INVENTORY_FACET_LIST."""
        # Setup
        db_connection = setup_db(':memory:')
        mass_dir = 'moose:/path'

        # Execute
        populate_inventory_from_mass(db_connection, mass_dir)

        # Verify INVENTORY_FACET_LIST was passed as second argument
        call_args = mock_walk_mass_dir.call_args
        assert call_args[0][1] is INVENTORY_FACET_LIST
        db_connection.close()

    @patch('cdds.inventory.command_line.walk_mass_dir')
    def test_populate_inventory_from_mass_returns_none(self, mock_walk_mass_dir):
        """Test populate_inventory_from_mass returns None."""
        # Setup
        db_connection = setup_db(':memory:')
        mass_dir = 'moose:/path'
        mock_walk_mass_dir.return_value = None

        # Execute
        result = populate_inventory_from_mass(db_connection, mass_dir)

        # Verify
        assert result is None
        db_connection.close()

    @patch('cdds.inventory.command_line.walk_mass_dir')
    def test_populate_inventory_from_mass_with_different_mass_paths(self, mock_walk_mass_dir):
        """Test populate_inventory_from_mass works with different MASS paths."""
        # Setup
        db_connection = setup_db(':memory:')

        # Test with different paths
        test_paths = [
            'moose:/crum/a/b/c/CMIP6',
            'moose:/test/path',
            'moose:/archive/location/data'
        ]

        for mass_dir in test_paths:
            mock_walk_mass_dir.reset_mock()

            # Execute
            populate_inventory_from_mass(db_connection, mass_dir)

            # Verify correct path was passed
            mock_walk_mass_dir.assert_called_once_with(
                mass_dir,
                INVENTORY_FACET_LIST,
                db_connection
            )

        db_connection.close()

    @patch('cdds.inventory.command_line.walk_mass_dir')
    def test_populate_inventory_from_mass_argument_order(self, mock_walk_mass_dir):
        """Test populate_inventory_from_mass passes arguments in correct order to walk_mass_dir.

        walk_mass_dir expects: (root, facet_list, inventory)
        """
        # Setup
        db_connection = setup_db(':memory:')
        mass_dir = 'moose:/test/path'

        # Execute
        populate_inventory_from_mass(db_connection, mass_dir)

        # Verify argument order
        call_args = mock_walk_mass_dir.call_args[0]
        assert call_args[0] == mass_dir  # First argument: root
        assert call_args[1] is INVENTORY_FACET_LIST  # Second argument: facet_list
        assert call_args[2] is db_connection  # Third argument: inventory

        db_connection.close()

    @patch('cdds.inventory.command_line.walk_mass_dir')
    def test_populate_inventory_from_mass_is_thin_wrapper(self, mock_walk_mass_dir):
        """Test populate_inventory_from_mass is a thin wrapper with no additional logic.

        This function should only delegate to walk_mass_dir without any preprocessing
        or postprocessing of the arguments or results.
        """
        # Setup
        db_connection = setup_db(':memory:')
        mass_dir = 'moose:/path'

        # Execute
        populate_inventory_from_mass(db_connection, mass_dir)

        # Verify it was called exactly once with no other operations
        assert mock_walk_mass_dir.call_count == 1

        db_connection.close()
