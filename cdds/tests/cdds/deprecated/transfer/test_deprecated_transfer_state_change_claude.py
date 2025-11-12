# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.state_change module.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock, call
from argparse import Namespace

from cdds.deprecated.transfer import state_change, state, dds, drs


class TestReadVariablesListFile:
    """Tests for the read_variables_list_file function."""

    def test_read_variables_basic_format(self, tmp_path):
        """Test reading variables in basic format (mip_table/var_name)."""
        variables_file = tmp_path / "variables.txt"
        variables_file.write_text("Amon/tas\nOmon/tos\nLmon/mrso\n")

        result = state_change.read_variables_list_file(str(variables_file))

        assert result == [("Amon", "tas"), ("Omon", "tos"), ("Lmon", "mrso")]

    def test_read_variables_extended_format(self, tmp_path):
        """Test reading variables in extended format with dataset paths."""
        variables_file = tmp_path / "variables.txt"
        variables_file.write_text(
            "Amon/tas;/path/to/Amon/tas\n"
            "Omon/tos;/path/to/Omon/tos\n"
        )

        result = state_change.read_variables_list_file(str(variables_file))

        assert result == [("Amon", "tas"), ("Omon", "tos")]

    def test_read_variables_mixed_format(self, tmp_path):
        """Test reading variables with mixed format (basic and extended)."""
        variables_file = tmp_path / "variables.txt"
        variables_file.write_text(
            "Amon/tas\n"
            "Omon/tos;/some/path/Omon/tos\n"
            "Lmon/mrso\n"
        )

        result = state_change.read_variables_list_file(str(variables_file))

        assert result == [("Amon", "tas"), ("Omon", "tos"), ("Lmon", "mrso")]

    def test_read_variables_extended_format_replaces_var_name(self, tmp_path):
        """Test that extended format replaces var name with out_name from path."""
        variables_file = tmp_path / "variables.txt"
        # Variable name is "wrong" but path has "correct" - should use path
        variables_file.write_text("Amon/wrong;/path/to/Amon/correct\n")

        result = state_change.read_variables_list_file(str(variables_file))

        # Should use "correct" from the path, not "wrong"
        assert result == [("Amon", "correct")]

    def test_read_variables_extended_format_mip_table_consistent(self, tmp_path):
        """Test that extended format works when mip_table matches path."""
        variables_file = tmp_path / "variables.txt"
        variables_file.write_text("Amon/tas;/path/to/Amon/tas\n")

        result = state_change.read_variables_list_file(str(variables_file))

        assert result == [("Amon", "tas")]

    def test_read_variables_extended_format_mip_table_mismatch_raises_error(self, tmp_path):
        """Test that mismatch between mip_table and path raises RuntimeError."""
        variables_file = tmp_path / "variables.txt"
        # MIP table is "Amon" but path has "Omon"
        variables_file.write_text("Amon/tas;/path/to/Omon/tas\n")

        with pytest.raises(RuntimeError, match="MIP table and data path inconsistent"):
            state_change.read_variables_list_file(str(variables_file))

    def test_read_variables_invalid_format_no_slash(self, tmp_path):
        """Test that invalid format (no slash) raises RuntimeError."""
        variables_file = tmp_path / "variables.txt"
        variables_file.write_text("Amon_tas\n")

        with pytest.raises(RuntimeError, match="Could not interpret line"):
            state_change.read_variables_list_file(str(variables_file))

    def test_read_variables_invalid_format_too_many_slashes(self, tmp_path):
        """Test that invalid format (too many slashes) raises RuntimeError."""
        variables_file = tmp_path / "variables.txt"
        variables_file.write_text("Amon/tas/extra\n")

        with pytest.raises(RuntimeError, match="Could not interpret line"):
            state_change.read_variables_list_file(str(variables_file))

    def test_read_variables_empty_file(self, tmp_path):
        """Test reading an empty file returns empty list."""
        variables_file = tmp_path / "variables.txt"
        variables_file.write_text("")

        result = state_change.read_variables_list_file(str(variables_file))

        assert result == []

    def test_read_variables_whitespace_handling(self, tmp_path):
        """Test that leading/trailing whitespace is properly handled."""
        variables_file = tmp_path / "variables.txt"
        variables_file.write_text("  Amon/tas  \n  Omon/tos  \n")

        result = state_change.read_variables_list_file(str(variables_file))

        assert result == [("Amon", "tas"), ("Omon", "tos")]

    def test_read_variables_extended_format_whitespace(self, tmp_path):
        """Test whitespace handling in extended format."""
        variables_file = tmp_path / "variables.txt"
        variables_file.write_text("  Amon/tas  ;  /path/to/Amon/tas  \n")

        result = state_change.read_variables_list_file(str(variables_file))

        assert result == [("Amon", "tas")]

    def test_read_variables_extended_format_insufficient_path_elements(self, tmp_path):
        """Test that extended format with insufficient path elements raises error."""
        variables_file = tmp_path / "variables.txt"
        # Path doesn't have enough directories
        variables_file.write_text("Amon/tas;tas\n")

        with pytest.raises(RuntimeError, match="Could not interpret line"):
            state_change.read_variables_list_file(str(variables_file))

    def test_read_variables_file_does_not_exist(self):
        """Test that non-existent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            state_change.read_variables_list_file("/nonexistent/file.txt")

    def test_read_variables_multiple_semicolons(self, tmp_path):
        """Test handling of multiple semicolons in extended format."""
        variables_file = tmp_path / "variables.txt"
        # Multiple semicolons should only split on first one
        variables_file.write_text("Amon/tas;/path/to/Amon/tas;extra\n")

        # This should raise an error when splitting the path
        with pytest.raises(RuntimeError, match="Could not interpret line"):
            state_change.read_variables_list_file(str(variables_file))


class TestMoveInMass:
    """Tests for the move_in_mass function."""

    def test_move_in_mass_basic(self):
        """Test basic move_in_mass operation."""
        # Setup mocks
        filesets = Mock()
        transfer_service = Mock()
        original_state = "embargoed"
        new_state = "available"

        # Mock state.make_state to return state objects
        with patch('cdds.deprecated.transfer.state_change.state.make_state') as mock_make_state:
            mock_start_state = Mock()
            mock_end_state = Mock()
            mock_make_state.side_effect = [mock_start_state, mock_end_state]

            # Call the function
            state_change.move_in_mass(filesets, transfer_service, original_state, new_state)

            # Verify state objects were created
            assert mock_make_state.call_count == 2
            mock_make_state.assert_any_call(original_state)
            mock_make_state.assert_any_call(new_state)

            # Verify change_mass_state was called
            transfer_service.change_mass_state.assert_called_once_with(
                filesets, mock_start_state, mock_end_state
            )

    def test_move_in_mass_embargoed_to_available(self):
        """Test moving from embargoed to available state."""
        filesets = Mock()
        transfer_service = Mock()

        with patch('cdds.deprecated.transfer.state_change.state.make_state') as mock_make_state:
            mock_embargoed = Mock()
            mock_available = Mock()
            mock_make_state.side_effect = [mock_embargoed, mock_available]

            state_change.move_in_mass(filesets, transfer_service, "embargoed", "available")

            transfer_service.change_mass_state.assert_called_once_with(
                filesets, mock_embargoed, mock_available
            )

    def test_move_in_mass_available_to_withdrawn(self):
        """Test moving from available to withdrawn state."""
        filesets = Mock()
        transfer_service = Mock()

        with patch('cdds.deprecated.transfer.state_change.state.make_state') as mock_make_state:
            mock_available = Mock()
            mock_withdrawn = Mock()
            mock_make_state.side_effect = [mock_available, mock_withdrawn]

            state_change.move_in_mass(filesets, transfer_service, "available", "withdrawn")

            transfer_service.change_mass_state.assert_called_once_with(
                filesets, mock_available, mock_withdrawn
            )

    def test_move_in_mass_invalid_state_propagates_error(self):
        """Test that invalid state names raise ValueError through make_state."""
        filesets = Mock()
        transfer_service = Mock()

        with patch('cdds.deprecated.transfer.state_change.state.make_state') as mock_make_state:
            mock_make_state.side_effect = ValueError("Unknown state invalid_state")

            with pytest.raises(ValueError, match="Unknown state"):
                state_change.move_in_mass(filesets, transfer_service, "invalid_state", "available")

    def test_move_in_mass_change_mass_state_failure_propagates(self):
        """Test that failures in change_mass_state propagate."""
        filesets = Mock()
        transfer_service = Mock()
        transfer_service.change_mass_state.side_effect = ValueError("Cannot move from embargoed to withdrawn")

        with patch('cdds.deprecated.transfer.state_change.state.make_state') as mock_make_state:
            mock_start = Mock()
            mock_end = Mock()
            mock_make_state.side_effect = [mock_start, mock_end]

            with pytest.raises(ValueError, match="Cannot move"):
                state_change.move_in_mass(filesets, transfer_service, "embargoed", "withdrawn")


class TestRunMoveInMass:
    """Tests for the run_move_in_mass function."""

    def test_run_move_in_mass_basic_flow(self):
        """Test the basic flow of run_move_in_mass."""
        # Create request and args
        request = Mock()
        request.common.simulation = False
        request.metadata.mip_era = "CMIP6"

        args = Namespace(
            original_state="embargoed",
            new_state="available",
            approved_variables_path="/path/to/variables.txt"
        )

        # Mock all dependencies
        with patch('cdds.deprecated.transfer.state_change.CDDSConfigGeneral') as mock_config_general, \
             patch('cdds.deprecated.transfer.state_change.cfg_from_cdds_general_config') as mock_cfg_from, \
             patch('cdds.deprecated.transfer.state_change.load_rabbit_mq_credentials') as mock_load_rabbit, \
             patch('cdds.deprecated.transfer.state_change.drs_facet_builder_from_request') as mock_drs_builder, \
             patch('cdds.deprecated.transfer.state_change.dds.DataTransfer') as mock_data_transfer, \
             patch('cdds.deprecated.transfer.state_change.find_mass') as mock_find_mass, \
             patch('cdds.deprecated.transfer.state_change.read_variables_list_file') as mock_read_vars, \
             patch('cdds.deprecated.transfer.state_change.filter_filesets') as mock_filter, \
             patch('cdds.deprecated.transfer.state_change.log_filesets') as mock_log, \
             patch('cdds.deprecated.transfer.state_change.move_in_mass') as mock_move:

            # Setup mocks
            mock_config_obj = Mock()
            mock_config_general.return_value = mock_config_obj
            mock_transfer_cfg = Mock()
            mock_cfg_from.return_value = mock_transfer_cfg
            mock_load_rabbit.return_value = True
            mock_drs_facet_obj = Mock()
            mock_drs_facet_obj.facets = {"test": "value"}
            mock_drs_builder.return_value = mock_drs_facet_obj
            mock_transfer_service = Mock()
            mock_data_transfer.return_value = mock_transfer_service
            mock_filesets = Mock()
            mock_find_mass.return_value = mock_filesets
            mock_variables = [("Amon", "tas")]
            mock_read_vars.return_value = mock_variables

            # Execute
            state_change.run_move_in_mass(request, args)

            # Verify the flow
            mock_config_general.assert_called_once_with(request)
            mock_cfg_from.assert_called_once_with(mock_config_obj, request)
            mock_load_rabbit.assert_called_once_with(mock_transfer_cfg)
            mock_drs_builder.assert_called_once_with(request, mock_transfer_cfg)
            mock_data_transfer.assert_called_once_with(mock_transfer_cfg, "CMIP6")
            mock_find_mass.assert_called_once_with(mock_drs_facet_obj, "embargoed", mock_transfer_service)
            mock_read_vars.assert_called_once_with("/path/to/variables.txt")
            mock_filter.assert_called_once_with(mock_filesets, mock_variables)
            mock_log.assert_called_once_with(mock_filesets)
            mock_move.assert_called_once_with(mock_filesets, mock_transfer_service, "embargoed", "available")

    def test_run_move_in_mass_simulation_mode(self):
        """Test run_move_in_mass in simulation mode."""
        request = Mock()
        request.common.simulation = True
        request.metadata.mip_era = "CMIP6"

        args = Namespace(
            original_state="embargoed",
            new_state="available",
            approved_variables_path="/path/to/vars.txt"
        )

        with patch('cdds.deprecated.transfer.state_change.CDDSConfigGeneral') as mock_config_general, \
             patch('cdds.deprecated.transfer.state_change.cfg_from_cdds_general_config') as mock_cfg_from, \
             patch('cdds.deprecated.transfer.state_change.load_rabbit_mq_credentials') as mock_load_rabbit, \
             patch('cdds.deprecated.transfer.state_change.drs_facet_builder_from_request') as mock_drs_builder, \
             patch('cdds.deprecated.transfer.state_change.dds.DataTransfer') as mock_data_transfer, \
             patch('cdds.deprecated.transfer.state_change.find_mass') as mock_find_mass, \
             patch('cdds.deprecated.transfer.state_change.read_variables_list_file') as mock_read_vars, \
             patch('cdds.deprecated.transfer.state_change.filter_filesets') as mock_filter, \
             patch('cdds.deprecated.transfer.state_change.log_filesets') as mock_log, \
             patch('cdds.deprecated.transfer.state_change.move_in_mass') as mock_move, \
             patch('cdds.deprecated.transfer.state_change.LS_ONLY') as mock_ls_only:

            # Setup mocks
            mock_config_obj = Mock()
            mock_config_general.return_value = mock_config_obj
            mock_transfer_cfg = Mock()
            mock_cfg_from.return_value = mock_transfer_cfg
            mock_load_rabbit.return_value = False  # Rabbit connection fails in simulation
            mock_drs_facet_obj = Mock()
            mock_drs_facet_obj.facets = {}
            mock_drs_builder.return_value = mock_drs_facet_obj
            mock_transfer_service = Mock()
            mock_data_transfer.return_value = mock_transfer_service
            mock_filesets = Mock()
            mock_find_mass.return_value = mock_filesets
            mock_read_vars.return_value = []

            # Execute - should not raise error even though rabbit connection failed
            state_change.run_move_in_mass(request, args)

            # Verify simulation mode was set
            assert mock_transfer_service._simulation == mock_ls_only

    def test_run_move_in_mass_rabbit_connection_failure_non_simulation(self):
        """Test that RabbitMQ connection failure raises error in non-simulation mode."""
        request = Mock()
        request.common.simulation = False
        request.metadata.mip_era = "CMIP6"

        args = Namespace(
            original_state="embargoed",
            new_state="available",
            approved_variables_path="/path/to/vars.txt"
        )

        with patch('cdds.deprecated.transfer.state_change.CDDSConfigGeneral'), \
             patch('cdds.deprecated.transfer.state_change.cfg_from_cdds_general_config') as mock_cfg_from, \
             patch('cdds.deprecated.transfer.state_change.load_rabbit_mq_credentials') as mock_load_rabbit:

            mock_transfer_cfg = Mock()
            mock_cfg_from.return_value = mock_transfer_cfg
            mock_load_rabbit.return_value = False  # Rabbit connection fails

            with pytest.raises(RuntimeError, match="Rabbit MQ server cannot be contacted"):
                state_change.run_move_in_mass(request, args)

    def test_run_move_in_mass_move_failure_propagates(self):
        """Test that exceptions during move are logged and re-raised."""
        request = Mock()
        request.common.simulation = False
        request.metadata.mip_era = "CMIP6"

        args = Namespace(
            original_state="embargoed",
            new_state="available",
            approved_variables_path="/path/to/vars.txt"
        )

        with patch('cdds.deprecated.transfer.state_change.CDDSConfigGeneral'), \
             patch('cdds.deprecated.transfer.state_change.cfg_from_cdds_general_config') as mock_cfg_from, \
             patch('cdds.deprecated.transfer.state_change.load_rabbit_mq_credentials') as mock_load_rabbit, \
             patch('cdds.deprecated.transfer.state_change.drs_facet_builder_from_request') as mock_drs_builder, \
             patch('cdds.deprecated.transfer.state_change.dds.DataTransfer') as mock_data_transfer, \
             patch('cdds.deprecated.transfer.state_change.find_mass') as mock_find_mass, \
             patch('cdds.deprecated.transfer.state_change.read_variables_list_file') as mock_read_vars, \
             patch('cdds.deprecated.transfer.state_change.filter_filesets'), \
             patch('cdds.deprecated.transfer.state_change.log_filesets'), \
             patch('cdds.deprecated.transfer.state_change.move_in_mass') as mock_move:

            # Setup mocks
            mock_transfer_cfg = Mock()
            mock_cfg_from.return_value = mock_transfer_cfg
            mock_load_rabbit.return_value = True
            mock_drs_facet_obj = Mock()
            mock_drs_facet_obj.facets = {}
            mock_drs_builder.return_value = mock_drs_facet_obj
            mock_transfer_service = Mock()
            mock_data_transfer.return_value = mock_transfer_service
            mock_filesets = Mock()
            mock_find_mass.return_value = mock_filesets
            mock_read_vars.return_value = []

            # Make move_in_mass raise an exception
            mock_move.side_effect = ValueError("Invalid state transition")

            # Should propagate the exception
            with pytest.raises(ValueError, match="Invalid state transition"):
                state_change.run_move_in_mass(request, args)

    def test_run_move_in_mass_different_states(self):
        """Test run_move_in_mass with different state transitions."""
        request = Mock()
        request.common.simulation = False
        request.metadata.mip_era = "CMIP6"

        args = Namespace(
            original_state="available",
            new_state="withdrawn",
            approved_variables_path="/path/to/vars.txt"
        )

        with patch('cdds.deprecated.transfer.state_change.CDDSConfigGeneral'), \
             patch('cdds.deprecated.transfer.state_change.cfg_from_cdds_general_config') as mock_cfg_from, \
             patch('cdds.deprecated.transfer.state_change.load_rabbit_mq_credentials') as mock_load_rabbit, \
             patch('cdds.deprecated.transfer.state_change.drs_facet_builder_from_request') as mock_drs_builder, \
             patch('cdds.deprecated.transfer.state_change.dds.DataTransfer') as mock_data_transfer, \
             patch('cdds.deprecated.transfer.state_change.find_mass') as mock_find_mass, \
             patch('cdds.deprecated.transfer.state_change.read_variables_list_file') as mock_read_vars, \
             patch('cdds.deprecated.transfer.state_change.filter_filesets'), \
             patch('cdds.deprecated.transfer.state_change.log_filesets'), \
             patch('cdds.deprecated.transfer.state_change.move_in_mass') as mock_move:

            # Setup mocks
            mock_transfer_cfg = Mock()
            mock_cfg_from.return_value = mock_transfer_cfg
            mock_load_rabbit.return_value = True
            mock_drs_facet_obj = Mock()
            mock_drs_facet_obj.facets = {}
            mock_drs_builder.return_value = mock_drs_facet_obj
            mock_transfer_service = Mock()
            mock_data_transfer.return_value = mock_transfer_service
            mock_filesets = Mock()
            mock_find_mass.return_value = mock_filesets
            mock_read_vars.return_value = []

            # Execute
            state_change.run_move_in_mass(request, args)

            # Verify move was called with correct states
            mock_move.assert_called_once_with(mock_filesets, mock_transfer_service, "available", "withdrawn")
