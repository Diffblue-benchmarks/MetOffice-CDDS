# (C) British Crown Copyright 2018-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.dds module.
"""
import pytest
import tempfile
import os
import json
from unittest.mock import Mock, MagicMock, patch, call
from datetime import date

from cdds.deprecated.transfer import dds, drs, state, moo, moo_cmd, msg


class TestSearchLocalDirectories:
    """Tests for search_local_directories function"""

    def test_search_local_directories_basic(self, tmp_path):
        """Test basic search in local directories with sublocal structure"""
        # Create directory structure
        subdir = tmp_path / "stream1" / "table1"
        subdir.mkdir(parents=True)
        (subdir / "file1.nc").write_text("data")
        (subdir / "file2.nc").write_text("data")

        # Create mock drs_fixed_facet_builder
        mock_builder = Mock()
        mock_builder._project_config = {'sublocal': 'stream|table_id'}

        files, streams = dds.search_local_directories(mock_builder, str(tmp_path))

        assert "file1.nc" in files
        assert "file2.nc" in files
        assert files["file1.nc"] == str(subdir)
        assert "table1" in streams

    def test_search_local_directories_skip_wrong_depth(self, tmp_path):
        """Test that directories with wrong depth are skipped"""
        # Create directory with wrong number of levels
        subdir = tmp_path / "only_one_level"
        subdir.mkdir(parents=True)
        (subdir / "file.nc").write_text("data")

        mock_builder = Mock()
        mock_builder._project_config = {'sublocal': 'stream|table_id'}

        files, streams = dds.search_local_directories(mock_builder, str(tmp_path))

        # Should be empty or not contain the file since depth is wrong
        assert "file.nc" not in files or len(files) == 0

    def test_search_local_directories_empty_directory(self, tmp_path):
        """Test search in empty directory"""
        mock_builder = Mock()
        mock_builder._project_config = {'sublocal': 'stream'}

        files, streams = dds.search_local_directories(mock_builder, str(tmp_path))

        assert files == {}
        assert streams == {}


class TestLsHandler:
    """Tests for LsHandler class"""

    def test_init(self):
        """Test LsHandler initialization"""
        handler = dds.LsHandler()
        assert handler.url == []

    def test_url_property(self):
        """Test url property returns internal list"""
        handler = dds.LsHandler()
        handler._url.append("test_url")
        assert handler.url == ["test_url"]

    def test_start_element_node(self):
        """Test startElement with node element"""
        handler = dds.LsHandler()
        attrs = {"url": "mass://path/to/file"}

        handler.startElement("node", attrs)

        assert "mass://path/to/file" in handler.url

    def test_start_element_non_node(self):
        """Test startElement with non-node element"""
        handler = dds.LsHandler()
        attrs = {"url": "mass://path/to/file"}

        handler.startElement("other", attrs)

        assert handler.url == []

    def test_start_element_no_url_attr(self):
        """Test startElement when url attribute is missing"""
        handler = dds.LsHandler()
        attrs = {}

        handler.startElement("node", attrs)

        assert None in handler.url


class TestDataTransferInit:
    """Tests for DataTransfer.__init__ method"""

    def test_init_basic(self):
        """Test basic initialization of DataTransfer"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"

        dt = dds.DataTransfer(mock_config, "test_project", simulation=False)

        assert dt._config == mock_config
        assert dt._project == "test_project"
        assert dt._simulation is False
        assert dt._moo_top == "/mass/top"
        assert dt._comm is None
        assert dt._stream == {}

    def test_init_with_simulation(self):
        """Test initialization with simulation mode"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"

        dt = dds.DataTransfer(mock_config, "project", simulation=True)

        assert dt._simulation is True


class TestSendToMass:
    """Tests for DataTransfer.send_to_mass method"""

    def test_send_to_mass_valid_state(self):
        """Test sending files to MASS with valid state"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_state = Mock()
        mock_state.can_be_put.return_value = True

        mock_fileset1 = Mock()
        mock_fileset2 = Mock()
        mock_filesets = [mock_fileset1, mock_fileset2]

        with patch.object(dt, '_run_put') as mock_run_put:
            dt.send_to_mass("/local/top", mock_filesets, mock_state)

            assert mock_run_put.call_count == 2
            mock_run_put.assert_any_call("/local/top", mock_fileset1, mock_state, moo_cmd.put)
            mock_run_put.assert_any_call("/local/top", mock_fileset2, mock_state, moo_cmd.put)

    def test_send_to_mass_invalid_state(self):
        """Test sending files to MASS with invalid state raises error"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_state = Mock()
        mock_state.can_be_put.return_value = False
        mock_state.__str__ = Mock(return_value="invalid_state")

        mock_filesets = [Mock()]

        with pytest.raises(ValueError, match="Cannot send files to MASS"):
            dt.send_to_mass("/local/top", mock_filesets, mock_state)


class TestRerunSendToMass:
    """Tests for DataTransfer.rerun_send_to_mass method"""

    def test_rerun_send_to_mass_no_previous_success(self):
        """Test rerun when no previous successful send"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_state = Mock()
        mock_state.can_be_put.return_value = True

        mock_filesets = Mock()

        with patch.object(dt, '_find_last_successful', return_value=(None, None)):
            with patch.object(dt, 'send_to_mass') as mock_send:
                dt.rerun_send_to_mass("/local/top", mock_filesets, mock_state, "20250101")

                mock_send.assert_called_once_with("/local/top", mock_filesets, mock_state)

    def test_rerun_send_to_mass_invalid_state(self):
        """Test rerun with invalid state raises error"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_state = Mock()
        mock_state.can_be_put.return_value = False
        mock_state.__str__ = Mock(return_value="invalid_state")

        with pytest.raises(ValueError, match="Cannot send files to MASS"):
            dt.rerun_send_to_mass("/local/top", [], mock_state, "20250101")


class TestChangeMassState:
    """Tests for DataTransfer.change_mass_state method"""

    def test_change_mass_state_valid_transition(self):
        """Test changing MASS state with valid transition"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_old_state = Mock()
        mock_new_state = Mock()
        mock_old_state.can_move_to.return_value = True

        mock_fileset = Mock()
        mock_filesets = [mock_fileset]

        with patch.object(dt, '_run_move', return_value="/new/dir") as mock_run_move:
            with patch.object(dt, 'inform') as mock_inform:
                dt.change_mass_state(mock_filesets, mock_old_state, mock_new_state)

                mock_run_move.assert_called_once_with(mock_fileset, mock_old_state, mock_new_state, timestamp=None)
                mock_inform.assert_called_once_with(mock_fileset, "/new/dir", mock_new_state)

    def test_change_mass_state_invalid_transition(self):
        """Test changing MASS state with invalid transition raises error"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_old_state = Mock()
        mock_old_state.__str__ = Mock(return_value="old")
        mock_new_state = Mock()
        mock_new_state.__str__ = Mock(return_value="new")
        mock_old_state.can_move_to.return_value = False

        with pytest.raises(ValueError, match="Cannot move from"):
            dt.change_mass_state([], mock_old_state, mock_new_state)


class TestCopyFromMass:
    """Tests for DataTransfer.copy_from_mass method"""

    def test_copy_from_mass(self):
        """Test copying data from MASS to local"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet_builder = Mock()
        mock_facet_builder.facet_var = "tas"

        with patch.object(dt, '_mass_path_to_match_drs_var', return_value="/mass/path"):
            with patch.object(dt, '_local_path_to_facet', return_value="/local/path"):
                with patch.object(dt, '_get_atom') as mock_get:
                    dt.copy_from_mass("/local/top", "/mass/dir", mock_facet_builder)

                    mock_get.assert_called_once_with("/mass/path", "/local/path")


class TestFindLocalFacets:
    """Tests for DataTransfer.find_local_facets method"""

    def test_find_local_facets_basic(self):
        """Test finding local facets without filters"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_result = Mock()

        with patch.object(dt, '_check_constraints_valid'):
            with patch.object(dt, '_find_all_local_facets', return_value=mock_result):
                result = dt.find_local_facets("/local", mock_fixed)

                assert result == mock_result

    def test_find_local_facets_with_include(self):
        """Test finding local facets with include filter"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_all_facets = Mock()
        mock_filtered = Mock()
        mock_include = [Mock()]

        with patch.object(dt, '_check_constraints_valid'):
            with patch.object(dt, '_find_all_local_facets', return_value=mock_all_facets):
                with patch.object(dt, '_find_matches', return_value=mock_filtered):
                    result = dt.find_local_facets("/local", mock_fixed, include_drs_facet_builder_list=mock_include)

                    assert result == mock_filtered

    def test_find_local_facets_with_exclude(self):
        """Test finding local facets with exclude filter"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_all_facets = Mock()
        mock_filtered = Mock()
        mock_exclude = [Mock()]

        with patch.object(dt, '_check_constraints_valid'):
            with patch.object(dt, '_find_all_local_facets', return_value=mock_all_facets):
                with patch.object(dt, '_remove_excluded', return_value=mock_filtered):
                    result = dt.find_local_facets("/local", mock_fixed, exclude_drs_facet_builder_list=mock_exclude)

                    assert result == mock_filtered


class TestFindMassFacets:
    """Tests for DataTransfer.find_mass_facets method"""

    def test_find_mass_facets_basic(self):
        """Test finding MASS facets without filters"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_state = Mock()
        mock_result = Mock()

        with patch.object(dt, '_check_constraints_valid'):
            with patch.object(dt, '_find_all_mass_facets', return_value=mock_result):
                result = dt.find_mass_facets(mock_fixed, mock_state)

                assert result == mock_result

    def test_find_mass_facets_with_include(self):
        """Test finding MASS facets with include filter"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_state = Mock()
        mock_all_facets = Mock()
        mock_filtered = Mock()
        mock_include = [Mock()]

        with patch.object(dt, '_check_constraints_valid'):
            with patch.object(dt, '_find_all_mass_facets', return_value=mock_all_facets):
                with patch.object(dt, '_add_state', return_value=mock_include):
                    with patch.object(dt, '_find_matches', return_value=mock_filtered):
                        result = dt.find_mass_facets(mock_fixed, mock_state, include_drs_facet_builder_list=mock_include)

                        assert result == mock_filtered


class TestFilterFacets:
    """Tests for DataTransfer.filter_facets method"""

    def test_filter_facets_basic(self):
        """Test filtering filesets with basic fixed facets"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_fileset1 = Mock()
        mock_fileset1.matches.return_value = True
        mock_fileset2 = Mock()
        mock_fileset2.matches.return_value = False
        mock_filesets = [mock_fileset1, mock_fileset2]

        with patch.object(dt, '_check_constraints_valid'):
            with patch('cdds.deprecated.transfer.drs.AtomicDatasetCollection') as mock_collection_class:
                mock_collection = Mock()
                mock_collection_class.return_value = mock_collection

                result = dt.filter_facets(mock_filesets, mock_fixed)

                # Should add only matching fileset
                mock_collection.add.assert_called_once_with(mock_fileset1)


class TestInform:
    """Tests for DataTransfer.inform method"""

    def test_inform_with_state_that_informs(self):
        """Test inform sends message when state requires it"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project", simulation=False)

        mock_facet = Mock()
        mock_state = Mock()
        mock_state.inform.return_value = True
        mock_message = Mock()

        mock_comm = Mock()
        mock_comm.publish_message.return_value = True

        with patch.object(dt, '_prepare_message', return_value=mock_message):
            with patch('cdds.deprecated.transfer.msg.Communication', return_value=mock_comm):
                dt.inform(mock_facet, "/mass/dir", mock_state)

                mock_comm.publish_message.assert_called_once_with(mock_message)

    def test_inform_with_state_that_does_not_inform(self):
        """Test inform does not send message when state doesn't require it"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_state = Mock()
        mock_state.inform.return_value = False

        dt.inform(mock_facet, "/mass/dir", mock_state)

        # Should not create communication object
        assert dt._comm is None

    def test_inform_simulation_mode(self):
        """Test inform in simulation mode logs instead of sending"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project", simulation=True)

        mock_facet = Mock()
        mock_state = Mock()
        mock_state.inform.return_value = True
        mock_state.__str__ = Mock(return_value="available")
        mock_message = Mock()
        mock_message.content = {"test": "content"}

        with patch.object(dt, '_prepare_message', return_value=mock_message):
            dt.inform(mock_facet, "/mass/dir", mock_state)

            # Should not create communication object in simulation
            assert dt._comm is None


class TestSerialiseFacets:
    """Tests for DataTransfer.serialise_facets method"""

    def test_serialise_facets_empty(self):
        """Test serialising empty fileset collection"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        result = dt.serialise_facets([])

        assert result == "[]"

    def test_serialise_facets_single(self):
        """Test serialising single fileset"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fileset = Mock()
        mock_fileset.serialisable_form.return_value = {"facet": "data"}

        result = dt.serialise_facets([mock_fileset])

        assert json.loads(result) == [{"facet": "data"}]

    def test_serialise_facets_multiple(self):
        """Test serialising multiple filesets"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fileset1 = Mock()
        mock_fileset1.serialisable_form.return_value = {"facet": "data1"}
        mock_fileset2 = Mock()
        mock_fileset2.serialisable_form.return_value = {"facet": "data2"}

        result = dt.serialise_facets([mock_fileset1, mock_fileset2])

        assert json.loads(result) == [{"facet": "data1"}, {"facet": "data2"}]


class TestExpandFacets:
    """Tests for DataTransfer.expand_facets method"""

    def test_expand_facets_empty(self):
        """Test expanding empty serialised facets"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        with patch('cdds.deprecated.transfer.drs.AtomicDatasetCollection') as mock_collection_class:
            mock_collection = Mock()
            mock_collection_class.return_value = mock_collection

            result = dt.expand_facets("[]")

            # Should not add anything
            mock_collection.add.assert_not_called()

    def test_expand_facets_single(self):
        """Test expanding single serialised facet"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        serialised = json.dumps([{"facet": "data"}])

        with patch('cdds.deprecated.transfer.drs.AtomicDatasetCollection') as mock_collection_class:
            with patch('cdds.deprecated.transfer.drs.DataRefSyntax') as mock_drs_class:
                mock_collection = Mock()
                mock_collection_class.return_value = mock_collection
                mock_drs = Mock()
                mock_drs_class.return_value = mock_drs

                result = dt.expand_facets(serialised)

                mock_drs.fill_facets_from_serialisable.assert_called_once_with({"facet": "data"})
                mock_collection.add.assert_called_once_with(mock_drs)


class TestPrivateMethods:
    """Tests for private helper methods"""

    def test_mass_join(self):
        """Test _mass_join combines path elements"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        result = dt._mass_join(["part1", "part2", "part3"])

        assert result == "part1/part2/part3"

    def test_mass_basename(self):
        """Test _mass_basename returns last path component"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        result = dt._mass_basename("path/to/file")

        assert result == "file"

    def test_mass_path_to_facet(self):
        """Test _mass_path_to_facet constructs path to facet"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_facet.mass_dir.return_value = "facet/dir"

        result = dt._mass_path_to_facet(mock_facet)

        assert result == "/mass/top/facet/dir"

    def test_mass_path_to_state(self):
        """Test _mass_path_to_state constructs path including state"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_facet.mass_dir.return_value = "facet/dir"
        mock_state = Mock()
        mock_state.mass_dir.return_value = "embargoed"

        result = dt._mass_path_to_state(mock_facet, mock_state)

        assert result == "/mass/top/facet/dir/embargoed"

    def test_mass_path_to_timestamp_with_timestamp(self):
        """Test _mass_path_to_timestamp with explicit timestamp"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_facet.mass_dir.return_value = "facet/dir"
        mock_state = Mock()
        mock_state.mass_dir.return_value = "embargoed"

        result = dt._mass_path_to_timestamp(mock_facet, mock_state, timestamp="20250101")

        assert "v20250101" in result

    def test_mass_path_to_timestamp_without_timestamp(self):
        """Test _mass_path_to_timestamp defaults to today"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_facet.mass_dir.return_value = "facet/dir"
        mock_state = Mock()
        mock_state.mass_dir.return_value = "embargoed"

        result = dt._mass_path_to_timestamp(mock_facet, mock_state)

        # Should contain today's date in v format
        today = date.today().strftime(dds.VERSION_FORMAT_DATETIME)
        assert today in result

    def test_mass_path_to_match_drs_var(self):
        """Test _mass_path_to_match_drs_var creates wildcard pattern"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        result = dt._mass_path_to_match_drs_var("/mass/dir", "tas")

        assert result == "/mass/dir/*"

    def test_ts_from_dir_valid(self):
        """Test _ts_from_dir extracts timestamp from path"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        # _ts_from_dir uses os.path.split which only splits into (head, tail)
        # So we need a simpler path where the timestamp is in the basename
        result = dt._ts_from_dir("v20250101")

        assert result == "20250101"

    def test_ts_from_dir_invalid(self):
        """Test _ts_from_dir raises error when no timestamp found"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        with pytest.raises(RuntimeError, match="Could not retrieve timestamp"):
            dt._ts_from_dir("/path/with/no/timestamp")

    def test_transfer_threads_from_config(self):
        """Test _transfer_threads reads from config"""
        mock_config = Mock()
        mock_config.attr.side_effect = lambda section, key: "5" if key == "max_transfer_threads" else "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        result = dt._transfer_threads()

        assert result == 5

    def test_transfer_threads_default(self):
        """Test _transfer_threads uses default when config fails"""
        mock_config = Mock()
        mock_config.attr.side_effect = lambda section, key: "/mass/top" if key == "top_dir" else Exception("error")
        dt = dds.DataTransfer(mock_config, "project")

        result = dt._transfer_threads()

        assert result == 10

    def test_local_path_to_facet(self):
        """Test _local_path_to_facet constructs local path"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_facet.local_dir.return_value = "/local/facet/dir"

        result = dt._local_path_to_facet("/local/top", mock_facet)

        assert result == "/local/facet/dir"

    def test_local_dir_exists_true(self, tmp_path):
        """Test _local_dir_exists returns True for existing directory"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        assert dt._local_dir_exists(str(tmp_path)) is True

    def test_local_dir_exists_false(self):
        """Test _local_dir_exists returns False for non-existing directory"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        assert dt._local_dir_exists("/nonexistent/path") is False

    def test_make_local_dir(self, tmp_path):
        """Test _make_local_dir creates directory"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        new_dir = tmp_path / "new" / "directory"
        dt._make_local_dir(str(new_dir))

        assert new_dir.exists()

    def test_sorted_ts(self):
        """Test _sorted_ts sorts timestamps"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        dirs = ["/path/to/v20250103", "/path/to/v20250101", "/path/to/v20250102"]

        result = dt._sorted_ts(dirs)

        assert result == [20250101, 20250102, 20250103]

    def test_add_state(self):
        """Test _add_state adds state to facet builders"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet1 = Mock()
        mock_facet2 = Mock()
        mock_state = Mock()

        with patch('copy.deepcopy', side_effect=lambda x: Mock()):
            result = dt._add_state([mock_facet1, mock_facet2], mock_state)

            assert len(result) == 2
            for item in result:
                assert hasattr(item, '_state')

    def test_check_constraints_valid_overlapping(self):
        """Test _check_constraints_valid raises error for overlapping constraints"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_include = [Mock()]
        mock_exclude = [Mock()]

        with patch.object(dt, '_constraints_overlap', return_value=True):
            with pytest.raises(ValueError, match="Include and exclude cannot contain the same facet"):
                dt._check_constraints_valid(mock_fixed, mock_include, mock_exclude)

    def test_check_constraints_valid_filter_within_fileset(self):
        """Test _check_constraints_valid raises error for filtering within fileset"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_include = [Mock()]
        mock_exclude = [Mock()]

        with patch.object(dt, '_constraints_overlap', return_value=False):
            with patch.object(dt, '_filter_within_fileset', return_value=True):
                with pytest.raises(ValueError, match="Cannot filter within a file-set"):
                    dt._check_constraints_valid(mock_fixed, mock_include, mock_exclude)

    def test_constraints_overlap_true(self):
        """Test _constraints_overlap returns True when constraints overlap"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_include = [Mock()]
        mock_exclude = [Mock()]

        with patch.object(dt, '_distinct_constraints') as mock_distinct:
            mock_distinct.side_effect = [{"var1"}, {"var1"}]

            result = dt._constraints_overlap(mock_fixed, mock_include, mock_exclude)

            assert result is True

    def test_constraints_overlap_false(self):
        """Test _constraints_overlap returns False when constraints don't overlap"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_include = [Mock()]
        mock_exclude = [Mock()]

        with patch.object(dt, '_distinct_constraints') as mock_distinct:
            mock_distinct.side_effect = [{"var1"}, {"var2"}]

            result = dt._constraints_overlap(mock_fixed, mock_include, mock_exclude)

            assert result is False

    def test_filter_within_fileset_true(self):
        """Test _filter_within_fileset returns True when filtering within fileset"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_fixed.contains_sub_atomic_facet.return_value = True

        result = dt._filter_within_fileset(mock_fixed, None, None)

        assert result is True

    def test_filter_within_fileset_false(self):
        """Test _filter_within_fileset returns False when not filtering within fileset"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_fixed.contains_sub_atomic_facet.return_value = False

        result = dt._filter_within_fileset(mock_fixed, None, None)

        assert result is False

    def test_distinct_constraints_empty(self):
        """Test _distinct_constraints with no constraining facets"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_fixed.facets = {}

        result = dt._distinct_constraints(mock_fixed, None)

        assert result == set()

    def test_distinct_constraints_with_facets(self):
        """Test _distinct_constraints extracts distinct constraints"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_fixed.facets = {"fixed_var": "value"}

        mock_constraining = Mock()
        mock_constraining.facets = {"var1": "val1", "var2": "val2"}

        result = dt._distinct_constraints(mock_fixed, [mock_constraining])

        assert result == {"var1", "var2"}

    def test_is_any_facet_sub_atomic_none(self):
        """Test _is_any_facet_sub_atomic with None list"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        result = dt._is_any_facet_sub_atomic(None)

        assert result is False

    def test_is_any_facet_sub_atomic_true(self):
        """Test _is_any_facet_sub_atomic returns True when sub-atomic facet found"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet1 = Mock()
        mock_facet1.contains_sub_atomic_facet.return_value = False
        mock_facet2 = Mock()
        mock_facet2.contains_sub_atomic_facet.return_value = True

        result = dt._is_any_facet_sub_atomic([mock_facet1, mock_facet2])

        assert result is True

    def test_is_any_facet_sub_atomic_false(self):
        """Test _is_any_facet_sub_atomic returns False when no sub-atomic facets"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet1 = Mock()
        mock_facet1.contains_sub_atomic_facet.return_value = False
        mock_facet2 = Mock()
        mock_facet2.contains_sub_atomic_facet.return_value = False

        result = dt._is_any_facet_sub_atomic([mock_facet1, mock_facet2])

        assert result is False


class TestFindMatches:
    """Tests for DataTransfer._find_matches method"""

    def test_find_matches_empty_filesets(self):
        """Test _find_matches with empty filesets"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        with patch('cdds.deprecated.transfer.drs.AtomicDatasetCollection') as mock_collection_class:
            mock_collection = Mock()
            mock_collection_class.return_value = mock_collection

            result = dt._find_matches([], [])

            mock_collection.add.assert_not_called()

    def test_find_matches_matching_filesets(self):
        """Test _find_matches adds matching filesets"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fileset = Mock()
        mock_fileset.matches.return_value = True
        mock_include = [Mock()]

        with patch('cdds.deprecated.transfer.drs.AtomicDatasetCollection') as mock_collection_class:
            mock_collection = Mock()
            mock_collection_class.return_value = mock_collection

            result = dt._find_matches([mock_fileset], mock_include)

            mock_collection.add.assert_called_once_with(mock_fileset)


class TestRemoveExcluded:
    """Tests for DataTransfer._remove_excluded method"""

    def test_remove_excluded_no_matches(self):
        """Test _remove_excluded keeps filesets that don't match"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fileset = Mock()
        mock_fileset.matches.return_value = False
        mock_exclude = [Mock()]

        with patch('copy.deepcopy') as mock_deepcopy:
            mock_filtered = Mock()
            mock_deepcopy.return_value = mock_filtered

            result = dt._remove_excluded([mock_fileset], mock_exclude)

            mock_filtered.discard.assert_not_called()

    def test_remove_excluded_with_matches(self):
        """Test _remove_excluded removes matching filesets"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fileset = Mock()
        mock_fileset.matches.return_value = True
        mock_exclude = [Mock()]

        with patch('copy.deepcopy') as mock_deepcopy:
            mock_filtered = Mock()
            mock_deepcopy.return_value = mock_filtered

            result = dt._remove_excluded([mock_fileset], mock_exclude)

            mock_filtered.discard.assert_called_once_with(mock_fileset)


class TestPrepareMessage:
    """Tests for DataTransfer._prepare_message method"""

    def test_prepare_message_with_mip_era(self):
        """Test _prepare_message uses mip_era when available"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_facet.facets = {"mip_era": "CMIP6", "other": "value"}
        mock_facet.dataset_id.return_value = "test_dataset"
        mock_state = Mock()
        mock_state.name.return_value = "available"

        with patch('cdds.deprecated.transfer.msg.MooseMessage') as mock_message_class:
            result = dt._prepare_message(mock_facet, "/mass/dir", mock_state)

            call_args = mock_message_class.call_args
            content = call_args[1]['content']
            assert content['mip_era'] == "CMIP6"

    def test_prepare_message_without_mip_era(self):
        """Test _prepare_message falls back to project"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_facet.facets = {"project": "CMIP5", "other": "value"}
        mock_facet.dataset_id.return_value = "test_dataset"
        mock_state = Mock()
        mock_state.name.return_value = "available"

        with patch('cdds.deprecated.transfer.msg.MooseMessage') as mock_message_class:
            result = dt._prepare_message(mock_facet, "/mass/dir", mock_state)

            call_args = mock_message_class.call_args
            content = call_args[1]['content']
            assert content['mip_era'] == "CMIP5"


class TestLatestTsForState:
    """Tests for DataTransfer._latest_ts_for_state method"""

    def test_latest_ts_for_state_success(self):
        """Test _latest_ts_for_state returns latest timestamp"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_facet.facet_var = "tas"
        mock_state = Mock()

        with patch.object(dt, '_mass_path_to_state', return_value="/mass/path"):
            with patch.object(dt, '_list_atoms', return_value=["/path/v20250101", "/path/v20250103", "/path/v20250102"]):
                with patch.object(dt, '_sorted_ts', return_value=[20250101, 20250102, 20250103]):
                    result = dt._latest_ts_for_state(mock_facet, mock_state)

                    assert result == "20250103"

    def test_latest_ts_for_state_no_directories(self):
        """Test _latest_ts_for_state raises error when no directories found"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_facet.facet_var = "tas"
        mock_state = Mock()

        with patch.object(dt, '_mass_path_to_state', return_value="/mass/path"):
            with patch.object(dt, '_list_atoms', return_value=[]):
                with pytest.raises(ValueError, match="No directories found"):
                    dt._latest_ts_for_state(mock_facet, mock_state)


class TestMassToFacets:
    """Tests for DataTransfer._mass_to_facets method"""

    def test_mass_to_facets_basic(self):
        """Test _mass_to_facets converts MASS tree to facets"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_tree = "<xml>test</xml>"
        mock_state = Mock()

        with patch.object(dt, '_parse_urls_from_xml', return_value=["mass://url1", "mass://url2"]):
            with patch('cdds.deprecated.transfer.drs.AtomicDatasetCollection') as mock_collection_class:
                with patch('cdds.deprecated.transfer.drs.DataRefSyntax') as mock_drs_class:
                    mock_collection = Mock()
                    mock_collection_class.return_value = mock_collection

                    mock_drs1 = Mock()
                    mock_drs1.mass_dir_contains_var_dir.return_value = True
                    mock_drs1.state = mock_state
                    mock_drs1.mass_dir_includes_file.return_value = False

                    mock_drs2 = Mock()
                    mock_drs2.mass_dir_contains_var_dir.return_value = True
                    mock_drs2.state = mock_state
                    mock_drs2.mass_dir_includes_file.return_value = True

                    mock_drs_class.side_effect = [mock_drs1, mock_drs2]

                    result = dt._mass_to_facets(mock_tree, mock_state)

                    assert mock_collection.add.call_count == 2


class TestParseUrlsFromXml:
    """Tests for DataTransfer._parse_urls_from_xml method"""

    def test_parse_urls_from_xml(self):
        """Test _parse_urls_from_xml extracts URLs"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_tree = "<xml>test</xml>"
        mock_handler = Mock()
        mock_handler.url = ["url1", "url2"]

        with patch('cdds.deprecated.transfer.moo.parse_xml_output'):
            with patch('cdds.deprecated.transfer.dds.LsHandler', return_value=mock_handler):
                result = dt._parse_urls_from_xml(mock_tree)

                assert result == ["url1", "url2"]


class TestFindFiles:
    """Tests for DataTransfer._find_files method"""

    def test_find_files_no_sublocal(self, tmp_path):
        """Test _find_files when no sublocal config"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        # Create some files
        (tmp_path / "file1.nc").write_text("data")
        (tmp_path / "file2.nc").write_text("data")

        mock_facet = Mock()
        mock_facet.local_dir.return_value = str(tmp_path)
        mock_facet._project_config = {}

        result = dt._find_files(str(tmp_path), mock_facet)

        assert "file1.nc" in result
        assert "file2.nc" in result

    def test_find_files_with_sublocal(self, tmp_path):
        """Test _find_files with sublocal configuration"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        # Create sublocal structure
        subdir = tmp_path / "stream1" / "table1"
        subdir.mkdir(parents=True)
        (subdir / "file1.nc").write_text("data")

        mock_facet = Mock()
        mock_facet.local_dir.return_value = str(tmp_path)
        mock_facet._project_config = {'sublocal': 'stream|table_id'}

        with patch('cdds.deprecated.transfer.dds.search_local_directories') as mock_search:
            mock_search.return_value = ({"file1.nc": str(subdir)}, {"table1": "stream1"})

            result = dt._find_files(str(tmp_path), mock_facet)

            assert "file1.nc" in result
            assert dt._stream == {"table1": "stream1"}


class TestLogMethods:
    """Tests for logging methods"""

    def test_log_put_files(self, tmp_path):
        """Test _log_put_files logs file information"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        file1 = tmp_path / "file1.nc"
        file2 = tmp_path / "file2.nc"
        file1.write_text("data1")
        file2.write_text("data2")

        files = [str(file1), str(file2)]

        # Should not raise any exceptions
        dt._log_put_files(files, str(tmp_path), "/mass/dir")

    def test_log_get_files(self, tmp_path):
        """Test _log_get_files logs file information"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        file1 = tmp_path / "file1.nc"
        file1.write_text("data1")

        # Should not raise any exceptions
        dt._log_get_files(str(tmp_path / "*.nc"), str(tmp_path))


class TestPutAtom:
    """Tests for DataTransfer._put_atom method"""

    def test_put_atom_local_dir_not_exists(self):
        """Test _put_atom raises error when local directory doesn't exist"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()

        with patch.object(dt, '_local_dir_exists', return_value=False):
            with pytest.raises(IOError, match="Local directory"):
                dt._put_atom(mock_facet, "/nonexistent", "/mass/dir", Mock())

    def test_put_atom_success(self):
        """Test _put_atom successful operation"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_put_cmd = Mock()

        with patch.object(dt, '_local_dir_exists', return_value=True):
            with patch('cdds.deprecated.transfer.moo_cmd.dir_exists', return_value=True):
                with patch.object(dt, '_put_var'):
                    dt._put_atom(mock_facet, "/local", "/mass", mock_put_cmd)

    def test_put_atom_creates_mass_dir(self):
        """Test _put_atom creates MASS directory if it doesn't exist"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_put_cmd = Mock()

        with patch.object(dt, '_local_dir_exists', return_value=True):
            with patch('cdds.deprecated.transfer.moo_cmd.dir_exists', return_value=False):
                with patch('cdds.deprecated.transfer.moo_cmd.mkdir') as mock_mkdir:
                    with patch.object(dt, '_put_var'):
                        dt._put_atom(mock_facet, "/local", "/mass", mock_put_cmd)

                        mock_mkdir.assert_called_once()

    def test_put_atom_rollback_on_error(self):
        """Test _put_atom attempts rollback when put fails"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_put_cmd = Mock()

        with patch.object(dt, '_local_dir_exists', return_value=True):
            with patch('cdds.deprecated.transfer.moo_cmd.dir_exists', return_value=True):
                with patch.object(dt, '_put_var', side_effect=moo.MassError("error")):
                    with patch('cdds.deprecated.transfer.moo_cmd.rmdir') as mock_rmdir:
                        # _put_atom catches MassError and doesn't re-raise it
                        # It just tries to clean up
                        dt._put_atom(mock_facet, "/local", "/mass", mock_put_cmd)

                        # Should attempt to remove the directory
                        mock_rmdir.assert_called_once()


class TestGetAtom:
    """Tests for DataTransfer._get_atom method"""

    def test_get_atom_creates_dest_dir(self, tmp_path):
        """Test _get_atom creates destination directory"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        dest_dir = tmp_path / "new_dir"

        with patch.object(dt, '_local_dir_exists', return_value=False):
            with patch.object(dt, '_make_local_dir') as mock_mkdir:
                with patch.object(dt, '_transfer_threads', return_value=5):
                    with patch('cdds.deprecated.transfer.moo_cmd.get'):
                        with patch.object(dt, '_log_get_files'):
                            dt._get_atom("/mass/path", str(dest_dir))

                            mock_mkdir.assert_called_once_with(str(dest_dir))

    def test_get_atom_uses_transfer_threads(self):
        """Test _get_atom uses configured transfer threads"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        with patch.object(dt, '_local_dir_exists', return_value=True):
            with patch.object(dt, '_transfer_threads', return_value=7):
                with patch('cdds.deprecated.transfer.moo_cmd.get') as mock_get:
                    with patch.object(dt, '_log_get_files'):
                        dt._get_atom("/mass/path", "/local/dir")

                        call_args = mock_get.call_args
                        assert call_args[0][2] == 7


class TestMoveAtom:
    """Tests for DataTransfer._move_atom method"""

    def test_move_atom_creates_new_dir(self):
        """Test _move_atom creates new directory if needed"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        with patch('cdds.deprecated.transfer.moo_cmd.dir_exists', return_value=False):
            with patch('cdds.deprecated.transfer.moo_cmd.mkdir') as mock_mkdir:
                with patch('cdds.deprecated.transfer.moo_cmd.mv'):
                    with patch('cdds.deprecated.transfer.moo_cmd.rmdir'):
                        dt._move_atom("/old", "/new")

                        mock_mkdir.assert_called_once_with("/new", simulation=False)

    def test_move_atom_moves_files(self):
        """Test _move_atom moves files and removes old directory"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        with patch('cdds.deprecated.transfer.moo_cmd.dir_exists', return_value=True):
            with patch('cdds.deprecated.transfer.moo_cmd.mv') as mock_mv:
                with patch('cdds.deprecated.transfer.moo_cmd.rmdir') as mock_rmdir:
                    dt._move_atom("/old", "/new")

                    mock_mv.assert_called_once_with("/old/*", "/new", simulation=False)
                    mock_rmdir.assert_called_once_with("/old", simulation=False)


class TestListAtoms:
    """Tests for DataTransfer._list_atoms method"""

    def test_list_atoms(self):
        """Test _list_atoms lists directories"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        with patch.object(dt, '_mass_path_to_match_drs_var', return_value="/mass/pattern"):
            with patch('cdds.deprecated.transfer.moo_cmd.ls', return_value=["dir1", "dir2"]) as mock_ls:
                result = dt._list_atoms("/mass/base", "tas")

                assert result == ["dir1", "dir2"]
                mock_ls.assert_called_once_with("/mass/pattern", simulation=False)


class TestPutVar:
    """Tests for DataTransfer._put_var method"""

    def test_put_var(self, tmp_path):
        """Test _put_var finds and sends files"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        file1 = tmp_path / "file1.nc"
        file2 = tmp_path / "file2.nc"
        file1.write_text("data1")
        file2.write_text("data2")

        mock_facet = Mock()
        mock_cmd = Mock()

        with patch.object(dt, '_local_path_to_match_drs_var', return_value=str(tmp_path / "*.nc")):
            with patch.object(dt, '_log_put_files'):
                dt._put_var(str(tmp_path), mock_facet, "/mass/dir", mock_cmd)

                # Should call the command with the files
                assert mock_cmd.called


class TestDirsForFacet:
    """Tests for DataTransfer._dirs_for_facet method"""

    def test_dirs_for_facet(self):
        """Test _dirs_for_facet returns local and mass paths"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_state = Mock()

        with patch.object(dt, '_local_path_to_facet', return_value="/local/path"):
            with patch.object(dt, '_mass_path_to_timestamp', return_value="/mass/path"):
                local, mass = dt._dirs_for_facet("/local/top", mock_facet, mock_state, timestamp="20250101")

                assert local == "/local/path"
                assert mass == "/mass/path"


class TestFindLastSuccessful:
    """Tests for DataTransfer._find_last_successful method"""

    def test_find_last_successful_none_found(self):
        """Test _find_last_successful when none exist"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fileset = Mock()
        mock_fileset.dataset_id.return_value = "id1"
        mock_fileset.facet_var = "tas"

        with patch.object(dt, '_mass_path_to_timestamp', return_value="/mass/path"):
            with patch('cdds.deprecated.transfer.moo_cmd.dir_exists', return_value=False):
                result = dt._find_last_successful([mock_fileset], Mock(), "20250101")

                assert result == (None, None)

    def test_find_last_successful_found(self):
        """Test _find_last_successful when directories exist"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fileset = Mock()
        mock_fileset.dataset_id.return_value = "id1"
        mock_fileset.facet_var = "tas"

        with patch.object(dt, '_mass_path_to_timestamp', return_value="/mass/path"):
            with patch('cdds.deprecated.transfer.moo_cmd.dir_exists', return_value=True):
                result = dt._find_last_successful([mock_fileset], Mock(), "20250101")

                assert result == ("id1", "tas")


class TestRunPut:
    """Tests for DataTransfer._run_put method"""

    def test_run_put(self):
        """Test _run_put orchestrates put operation"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_state = Mock()
        mock_putter = Mock()

        with patch.object(dt, '_dirs_for_facet', return_value=("/local", "/mass")):
            with patch.object(dt, '_put_atom') as mock_put:
                with patch.object(dt, 'inform') as mock_inform:
                    dt._run_put("/local/top", mock_facet, mock_state, mock_putter, timestamp="20250101")

                    mock_put.assert_called_once_with(mock_facet, "/local", "/mass", mock_putter)
                    mock_inform.assert_called_once_with(mock_facet, "/mass", mock_state)


class TestRunMove:
    """Tests for DataTransfer._run_move method"""

    def test_run_move_with_timestamp(self):
        """Test _run_move with explicit timestamp"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_old_state = Mock()
        mock_new_state = Mock()

        with patch.object(dt, '_mass_path_to_timestamp', side_effect=["/old/path", "/new/path"]):
            with patch.object(dt, '_move_atom'):
                result = dt._run_move(mock_facet, mock_old_state, mock_new_state, timestamp="20250101")

                assert result == "/new/path"

    def test_run_move_without_timestamp(self):
        """Test _run_move uses latest timestamp"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_old_state = Mock()
        mock_new_state = Mock()

        with patch.object(dt, '_latest_ts_for_state', return_value="20250103"):
            with patch.object(dt, '_mass_path_to_timestamp', side_effect=["/old/path", "/new/path"]):
                with patch.object(dt, '_move_atom'):
                    result = dt._run_move(mock_facet, mock_old_state, mock_new_state)

                    assert result == "/new/path"


class TestLocalPathToMatchDrsVar:
    """Tests for DataTransfer._local_path_to_match_drs_var method"""

    def test_local_path_to_match_drs_var_without_table_variable(self):
        """Test _local_path_to_match_drs_var when table_id or variable missing"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_facet = Mock()
        mock_facet.facets = {}
        mock_facet.pattern_for_var.return_value = "*.nc"

        result = dt._local_path_to_match_drs_var("/local/dir", mock_facet)

        assert result == "/local/dir/*.nc"

    def test_local_path_to_match_drs_var_with_sublocal(self):
        """Test _local_path_to_match_drs_var with sublocal configuration"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")
        dt._stream = {"Amon,tas": "stream1"}

        mock_facet = Mock()
        mock_facet.facets = {"table_id": "Amon", "variable": "tas", "model": "HadGEM"}
        mock_facet.pattern_for_var.return_value = "*.nc"
        mock_facet._project_config = {'sublocal': 'stream|model'}

        result = dt._local_path_to_match_drs_var("/local/dir", mock_facet)

        assert "stream1" in result
        assert "HadGEM" in result
        assert "*.nc" in result


class TestFindAllLocalFacets:
    """Tests for DataTransfer._find_all_local_facets method"""

    def test_find_all_local_facets(self, tmp_path):
        """Test _find_all_local_facets finds and creates facets"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()

        with patch.object(dt, '_find_files', return_value={"file1.nc": "/path", "file2.nc": "/path"}):
            with patch('cdds.deprecated.transfer.drs.AtomicDatasetCollection') as mock_collection_class:
                with patch('cdds.deprecated.transfer.drs.DataRefSyntax') as mock_drs_class:
                    mock_collection = Mock()
                    mock_collection_class.return_value = mock_collection

                    mock_drs = Mock()
                    mock_drs.is_drs_name.return_value = True
                    mock_drs.matches.return_value = True
                    mock_drs_class.return_value = mock_drs

                    result = dt._find_all_local_facets("/local", mock_fixed)

                    assert mock_collection.add.call_count == 2


class TestFindAllMassFacets:
    """Tests for DataTransfer._find_all_mass_facets method"""

    def test_find_all_mass_facets(self):
        """Test _find_all_mass_facets finds facets from MASS tree"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_fixed = Mock()
        mock_fixed.mass_max_path.return_value = "max/path"
        mock_state = Mock()

        mock_facet1 = Mock()
        mock_facet1.matches.return_value = True
        mock_facet2 = Mock()
        mock_facet2.matches.return_value = False

        with patch.object(dt, '_mass_join', return_value="/mass/top/max/path"):
            with patch('cdds.deprecated.transfer.moo_cmd.ls_tree', return_value="<xml>"):
                with patch.object(dt, '_mass_to_facets', return_value=[mock_facet1, mock_facet2]):
                    with patch('cdds.deprecated.transfer.drs.AtomicDatasetCollection') as mock_collection_class:
                        with patch('copy.deepcopy'):
                            mock_collection = Mock()
                            mock_collection_class.return_value = mock_collection

                            result = dt._find_all_mass_facets(mock_fixed, mock_state)

                            # Only matching facet should be added
                            mock_collection.add.assert_called_once_with(mock_facet1)


class TestRerunChangeMassState:
    """Tests for DataTransfer.rerun_change_mass_state method"""

    def test_rerun_change_mass_state_invalid_transition(self):
        """Test rerun_change_mass_state with invalid state transition"""
        mock_config = Mock()
        mock_config.attr.return_value = "/mass/top"
        dt = dds.DataTransfer(mock_config, "project")

        mock_old_state = Mock()
        mock_old_state.__str__ = Mock(return_value="old")
        mock_new_state = Mock()
        mock_new_state.__str__ = Mock(return_value="new")
        mock_old_state.can_move_to.return_value = False

        with pytest.raises(ValueError, match="Cannot move from"):
            dt.rerun_change_mass_state([], mock_old_state, mock_new_state, "20250101")
