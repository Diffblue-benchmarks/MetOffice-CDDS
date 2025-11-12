# (C) British Crown Copyright 2016-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.extract.command_line.identify_files
"""
import pytest
from pathlib import Path

from cdds.extract.command_line import identify_files


class TestIdentifyFiles:
    """Test identify_files function."""

    def test_identify_files_with_empty_directory(self, tmp_path):
        """Test with empty directory returns empty list."""
        search_dir = tmp_path / "empty"
        search_dir.mkdir()

        result = identify_files(str(search_dir), 'ab123')

        assert result == []

    def test_identify_files_with_no_matching_jobid(self, tmp_path):
        """Test that files with non-matching jobid are not returned."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        # Create files with different jobid
        (search_dir / "xy999a.p12024jan.pp").touch()
        (search_dir / "nemo_xy999o_1m_20240101-20240131_grid.nc").touch()

        result = identify_files(str(search_dir), 'ab123')

        assert result == []

    def test_identify_files_atmosphere_monthly_file(self, tmp_path):
        """Test identifying atmosphere monthly .pp file."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        # Create atmosphere monthly file
        filename = "ab123a.p12024jan.pp"
        (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 1
        assert result[0] == ('ab123', 'ap1', str(search_dir), filename)

    def test_identify_files_atmosphere_with_variant_label(self, tmp_path):
        """Test atmosphere file with variant label (ripf notation)."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        # Create atmosphere file with variant label
        filename = "ab123-r1i1p1f1a.p22024feb.pp"
        (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 1
        assert result[0] == ('ab123', 'ap2', str(search_dir), filename)

    def test_identify_files_atmosphere_different_stream_numbers(self, tmp_path):
        """Test atmosphere files with different stream numbers."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        # Create multiple atmosphere files with different streams
        files = [
            "ab123a.p12024jan.pp",
            "ab123a.p22024jan.pp",
            "ab123a.p32024jan.pp",
            "ab123a.pa2024jan.pp",  # alphanumeric stream
        ]
        for filename in files:
            (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 4
        streams = [r[1] for r in result]
        assert 'ap1' in streams
        assert 'ap2' in streams
        assert 'ap3' in streams
        assert 'apa' in streams

    def test_identify_files_nemo_1m_file(self, tmp_path):
        """Test identifying NEMO 1 month ocean file."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        filename = "nemo_ab123o_1m_20240101-20240131_grid-T.nc"
        (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 1
        assert result[0] == ('ab123', 'onm', str(search_dir), filename)

    def test_identify_files_nemo_1d_file(self, tmp_path):
        """Test identifying NEMO 1 day ocean file."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        filename = "nemo_ab123o_1d_20240101-20240102_grid-U.nc"
        (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 1
        assert result[0] == ('ab123', 'ond', str(search_dir), filename)

    def test_identify_files_medusa_files(self, tmp_path):
        """Test identifying MEDUSA ocean files."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        files = [
            "medusa_ab123o_1m_20240101-20240131_grid-T.nc",
            "medusa_ab123o_1d_20240101-20240102_grid-U.nc",
        ]
        for filename in files:
            (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 2
        streams = [r[1] for r in result]
        assert 'onm' in streams
        assert 'ond' in streams

    def test_identify_files_cice_files(self, tmp_path):
        """Test identifying CICE ice files."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        files = [
            "cice_ab123i_1m_20240101-20240131.nc",
            "cice_ab123i_1d_20240101-20240102_grid-T.nc",
        ]
        for filename in files:
            (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 2
        streams = [r[1] for r in result]
        assert 'inm' in streams
        assert 'ind' in streams

    def test_identify_files_si3_files(self, tmp_path):
        """Test identifying SI3 ice files."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        files = [
            "si3_ab123i_1m_20240101-20240131_icemod.nc",
            "si3_ab123i_1d_20240101-20240102.nc",
        ]
        for filename in files:
            (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 2
        streams = [r[1] for r in result]
        assert 'inm' in streams
        assert 'ind' in streams

    def test_identify_files_mixed_file_types(self, tmp_path):
        """Test identifying mix of atmosphere, ocean, and ice files."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        files = [
            "ab123a.p12024jan.pp",
            "nemo_ab123o_1m_20240101-20240131_grid-T.nc",
            "cice_ab123i_1m_20240101-20240131.nc",
        ]
        for filename in files:
            (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 3
        streams = [r[1] for r in result]
        assert 'ap1' in streams
        assert 'onm' in streams
        assert 'inm' in streams

    def test_identify_files_in_nested_directories(self, tmp_path):
        """Test identifying files in nested directory structure."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        subdir1 = search_dir / "subdir1"
        subdir2 = search_dir / "subdir2"
        subdir1.mkdir()
        subdir2.mkdir()

        file1 = "ab123a.p12024jan.pp"
        file2 = "nemo_ab123o_1m_20240101-20240131_grid-T.nc"
        (subdir1 / file1).touch()
        (subdir2 / file2).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 2
        # Check that root paths are different
        roots = [r[2] for r in result]
        assert str(subdir1) in roots
        assert str(subdir2) in roots

    def test_identify_files_ignores_non_matching_files(self, tmp_path):
        """Test that non-matching files are ignored."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        # Create matching file
        (search_dir / "ab123a.p12024jan.pp").touch()

        # Create non-matching files
        (search_dir / "readme.txt").touch()
        (search_dir / "data.csv").touch()
        (search_dir / "random_file.nc").touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 1
        assert result[0][3] == "ab123a.p12024jan.pp"

    def test_identify_files_atmosphere_submonthly(self, tmp_path):
        """Test identifying atmosphere submonthly file."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        filename = "ab123a.p120240115.pp"
        (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 1
        assert result[0] == ('ab123', 'ap1', str(search_dir), filename)

    def test_identify_files_atmosphere_hourly(self, tmp_path):
        """Test identifying atmosphere hourly file."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        filename = "ab123a.p120240115_12.pp"
        (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 1
        assert result[0] == ('ab123', 'ap1', str(search_dir), filename)

    def test_identify_files_with_variant_label_ocean(self, tmp_path):
        """Test ocean file with variant label."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        filename = "nemo_ab123-r1i1p1f1o_1m_20240101-20240131_grid-T.nc"
        (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 1
        assert result[0] == ('ab123', 'onm', str(search_dir), filename)

    def test_identify_files_with_variant_label_ice(self, tmp_path):
        """Test ice file with variant label."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        filename = "cice_ab123-r1i1p1f1i_1m_20240101-20240131.nc"
        (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 1
        assert result[0] == ('ab123', 'inm', str(search_dir), filename)

    def test_identify_files_multiple_files_same_stream(self, tmp_path):
        """Test multiple files in the same stream (different time periods)."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        files = [
            "ab123a.p12024jan.pp",
            "ab123a.p12024feb.pp",
            "ab123a.p12024mar.pp",
        ]
        for filename in files:
            (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 3
        # All should be in ap1 stream
        streams = [r[1] for r in result]
        assert all(s == 'ap1' for s in streams)

    def test_identify_files_returns_correct_tuple_structure(self, tmp_path):
        """Test that returned tuples have correct structure."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        filename = "ab123a.p12024jan.pp"
        (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 1
        suite_id, stream, root, file = result[0]

        assert suite_id == 'ab123'
        assert stream == 'ap1'
        assert root == str(search_dir)
        assert file == filename

    def test_identify_files_different_jobid_formats(self, tmp_path):
        """Test with different jobid formats (2 letters + 3 digits)."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        # Create files with different jobids
        (search_dir / "xy999a.p12024jan.pp").touch()
        (search_dir / "zz001a.p12024jan.pp").touch()

        result_xy = identify_files(str(search_dir), 'xy999')
        result_zz = identify_files(str(search_dir), 'zz001')

        assert len(result_xy) == 1
        assert result_xy[0][0] == 'xy999'

        assert len(result_zz) == 1
        assert result_zz[0][0] == 'zz001'

    def test_identify_files_atmosphere_breaks_after_first_match(self, tmp_path):
        """Test that atmosphere file matching breaks after first pattern match.

        This tests the 'break' statement in the atmosphere matching logic.
        Since the function breaks after the first match, a file should only
        appear once even if it could match multiple patterns.
        """
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        # Create atmosphere file that could match multiple patterns
        filename = "ab123a.p12024jan.pp"
        (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        # Should only appear once despite potentially matching multiple patterns
        assert len(result) == 1
        assert result[0][3] == filename

    def test_identify_files_requires_lowercase_model_names(self, tmp_path):
        """Test that model names must be lowercase in destination lookup.

        The regex allows a-zA-Z but the destination dict has lowercase keys,
        so only lowercase model names will match successfully.
        """
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        # Only lowercase model names work
        (search_dir / "nemo_ab123o_1m_20240101-20240131_grid-T.nc").touch()

        result = identify_files(str(search_dir), 'ab123')

        # Only lowercase should be identified
        assert len(result) == 1
        assert result[0][3] == "nemo_ab123o_1m_20240101-20240131_grid-T.nc"

    def test_identify_files_uppercase_model_name_causes_keyerror(self, tmp_path):
        """Test that uppercase model names cause KeyError (not in destination dict)."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        # Uppercase model name
        (search_dir / "NEMO_ab123o_1m_20240101-20240131_grid-T.nc").touch()

        # This will raise KeyError because 'NEMO' is not in destination dict
        with pytest.raises(KeyError, match="NEMO"):
            identify_files(str(search_dir), 'ab123')

    def test_identify_files_with_optional_grid_suffix_in_ice_files(self, tmp_path):
        """Test ice files with optional grid suffix."""
        search_dir = tmp_path / "search"
        search_dir.mkdir()

        files = [
            "cice_ab123i_1m_20240101-20240131.nc",  # no grid suffix
            "cice_ab123i_1m_20240101-20240131_grid-T.nc",  # with grid suffix
        ]
        for filename in files:
            (search_dir / filename).touch()

        result = identify_files(str(search_dir), 'ab123')

        assert len(result) == 2
