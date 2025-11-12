# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.mip_convert_wrapper.actions.manage_logs function.
"""
import os
import pytest
import tempfile
import gzip

from cdds.convert.mip_convert_wrapper.actions import manage_logs
from cdds.common.constants import CDDS_DEFAULT_DIRECTORY_PERMISSIONS


class TestManageLogs:
    """Tests for manage_logs function."""

    def test_manage_logs_creates_directory_structure(self, tmp_path):
        """Test manage_logs creates the correct directory structure."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "teststream"
        component = "testcomp"
        cylc_task_cycle_point = "20240115T0000Z"

        # Change to working directory where files would be
        work_dir = tmp_path / "work"
        work_dir.mkdir()
        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute
            manage_logs(stream, component, str(mip_convert_config_dir),
                       cylc_task_cycle_point)

            # Verify directory structure
            expected_base = mip_convert_config_dir / "log" / "teststream_testcomp" / "20240115T0000Z"
            assert expected_base.exists()
            assert (expected_base / "cmor_logs").exists()
            assert (expected_base / "mip_convert_cfgs").exists()
            assert (expected_base / "mip_convert_logs").exists()

            # Verify directories have correct permissions
            assert (expected_base / "cmor_logs").stat().st_mode & 0o777 == CDDS_DEFAULT_DIRECTORY_PERMISSIONS
            assert (expected_base / "mip_convert_cfgs").stat().st_mode & 0o777 == CDDS_DEFAULT_DIRECTORY_PERMISSIONS
            assert (expected_base / "mip_convert_logs").stat().st_mode & 0o777 == CDDS_DEFAULT_DIRECTORY_PERMISSIONS

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_handles_existing_directories(self, tmp_path):
        """Test manage_logs handles pre-existing directories without error."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "stream1"
        component = "comp1"
        cylc_task_cycle_point = "20240101T0000Z"

        # Pre-create the directory structure
        expected_base = mip_convert_config_dir / "log" / "stream1_comp1" / "20240101T0000Z"
        (expected_base / "cmor_logs").mkdir(parents=True)
        (expected_base / "mip_convert_cfgs").mkdir(parents=True)
        (expected_base / "mip_convert_logs").mkdir(parents=True)

        work_dir = tmp_path / "work"
        work_dir.mkdir()
        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute - should not raise error
            manage_logs(stream, component, str(mip_convert_config_dir),
                       cylc_task_cycle_point)

            # Verify directories still exist
            assert (expected_base / "cmor_logs").exists()
            assert (expected_base / "mip_convert_cfgs").exists()
            assert (expected_base / "mip_convert_logs").exists()

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_raises_error_if_file_exists_instead_of_directory(self, tmp_path):
        """Test manage_logs raises RuntimeError if a file exists where directory is expected."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "stream1"
        component = "comp1"
        cylc_task_cycle_point = "20240101T0000Z"

        # Create a file where a directory should be
        expected_base = mip_convert_config_dir / "log" / "stream1_comp1" / "20240101T0000Z"
        expected_base.mkdir(parents=True)
        (expected_base / "cmor_logs").touch()  # Create file instead of directory

        work_dir = tmp_path / "work"
        work_dir.mkdir()
        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute - should raise RuntimeError
            with pytest.raises(RuntimeError) as excinfo:
                manage_logs(stream, component, str(mip_convert_config_dir),
                           cylc_task_cycle_point)

            assert 'Expected' in str(excinfo.value)
            assert 'to be a directory' in str(excinfo.value)

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_gzips_and_copies_cmor_log_files(self, tmp_path):
        """Test manage_logs gzips and copies cmor*.log files."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "teststream"
        component = "testcomp"
        cylc_task_cycle_point = "20240115T0000Z"

        # Create working directory with log files
        work_dir = tmp_path / "work"
        work_dir.mkdir()

        cmor_log1 = work_dir / "cmor_test.log"
        cmor_log2 = work_dir / "cmor_another.log"
        cmor_log1.write_text("CMOR log content 1")
        cmor_log2.write_text("CMOR log content 2")

        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute
            manage_logs(stream, component, str(mip_convert_config_dir),
                       cylc_task_cycle_point)

            # Verify files were gzipped and copied
            expected_base = mip_convert_config_dir / "log" / "teststream_testcomp" / "20240115T0000Z"
            dest1 = expected_base / "cmor_logs" / "cmor_test.log.gz"
            dest2 = expected_base / "cmor_logs" / "cmor_another.log.gz"

            assert dest1.exists()
            assert dest2.exists()

            # Verify content is correct (decompress and check)
            with gzip.open(dest1, 'rt') as f:
                assert f.read() == "CMOR log content 1"
            with gzip.open(dest2, 'rt') as f:
                assert f.read() == "CMOR log content 2"

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_gzips_and_copies_mip_convert_cfg_files(self, tmp_path):
        """Test manage_logs gzips and copies mip_convert.*.cfg files."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "stream1"
        component = "comp1"
        cylc_task_cycle_point = "20240101T0000Z"

        work_dir = tmp_path / "work"
        work_dir.mkdir()

        cfg1 = work_dir / "mip_convert.20240101.cfg"
        cfg2 = work_dir / "mip_convert.test.cfg"
        cfg1.write_text("[config]\noption=value")
        cfg2.write_text("[config]\nother=data")

        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute
            manage_logs(stream, component, str(mip_convert_config_dir),
                       cylc_task_cycle_point)

            # Verify files were gzipped and copied
            expected_base = mip_convert_config_dir / "log" / "stream1_comp1" / "20240101T0000Z"
            dest1 = expected_base / "mip_convert_cfgs" / "mip_convert.20240101.cfg.gz"
            dest2 = expected_base / "mip_convert_cfgs" / "mip_convert.test.cfg.gz"

            assert dest1.exists()
            assert dest2.exists()

            # Verify content
            with gzip.open(dest1, 'rt') as f:
                assert f.read() == "[config]\noption=value"
            with gzip.open(dest2, 'rt') as f:
                assert f.read() == "[config]\nother=data"

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_gzips_and_copies_mip_convert_log_files(self, tmp_path):
        """Test manage_logs gzips and copies mip_convert*.log files."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "stream1"
        component = "comp1"
        cylc_task_cycle_point = "20240101T0000Z"

        work_dir = tmp_path / "work"
        work_dir.mkdir()

        log1 = work_dir / "mip_convert.log"
        log2 = work_dir / "mip_convert_detailed.log"
        log1.write_text("MIP convert log 1")
        log2.write_text("MIP convert log 2")

        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute
            manage_logs(stream, component, str(mip_convert_config_dir),
                       cylc_task_cycle_point)

            # Verify files were gzipped and copied
            expected_base = mip_convert_config_dir / "log" / "stream1_comp1" / "20240101T0000Z"
            dest1 = expected_base / "mip_convert_logs" / "mip_convert.log.gz"
            dest2 = expected_base / "mip_convert_logs" / "mip_convert_detailed.log.gz"

            assert dest1.exists()
            assert dest2.exists()

            # Verify content
            with gzip.open(dest1, 'rt') as f:
                assert f.read() == "MIP convert log 1"
            with gzip.open(dest2, 'rt') as f:
                assert f.read() == "MIP convert log 2"

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_with_no_matching_files(self, tmp_path):
        """Test manage_logs when no files match the patterns."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "stream1"
        component = "comp1"
        cylc_task_cycle_point = "20240101T0000Z"

        work_dir = tmp_path / "work"
        work_dir.mkdir()

        # Create some files that don't match patterns
        (work_dir / "other.log").write_text("other log")
        (work_dir / "data.txt").write_text("data file")

        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute - should not raise error
            manage_logs(stream, component, str(mip_convert_config_dir),
                       cylc_task_cycle_point)

            # Verify directories were created but no files copied
            expected_base = mip_convert_config_dir / "log" / "stream1_comp1" / "20240101T0000Z"
            assert (expected_base / "cmor_logs").exists()
            assert (expected_base / "mip_convert_cfgs").exists()
            assert (expected_base / "mip_convert_logs").exists()

            # No files should be in the directories
            assert len(list((expected_base / "cmor_logs").iterdir())) == 0
            assert len(list((expected_base / "mip_convert_cfgs").iterdir())) == 0
            assert len(list((expected_base / "mip_convert_logs").iterdir())) == 0

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_skips_existing_destination_files(self, tmp_path):
        """Test manage_logs skips copying if destination file already exists."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "stream1"
        component = "comp1"
        cylc_task_cycle_point = "20240101T0000Z"

        work_dir = tmp_path / "work"
        work_dir.mkdir()

        cmor_log = work_dir / "cmor.log"
        cmor_log.write_text("new content")

        # Pre-create destination directory and file
        expected_base = mip_convert_config_dir / "log" / "stream1_comp1" / "20240101T0000Z"
        dest_dir = expected_base / "cmor_logs"
        dest_dir.mkdir(parents=True)

        dest_file = dest_dir / "cmor.log.gz"
        with gzip.open(dest_file, 'wt') as f:
            f.write("old content")

        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute
            manage_logs(stream, component, str(mip_convert_config_dir),
                       cylc_task_cycle_point)

            # Verify file was not overwritten (still has old content)
            with gzip.open(dest_file, 'rt') as f:
                content = f.read()
            assert content == "old content"

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_with_multiple_file_types(self, tmp_path):
        """Test manage_logs processes all three file types in one run."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "mystream"
        component = "mycomp"
        cylc_task_cycle_point = "20240201T1200Z"

        work_dir = tmp_path / "work"
        work_dir.mkdir()

        # Create files of all three types
        # Note: cfg pattern is mip_convert.*.cfg (requires something between dots)
        (work_dir / "cmor.log").write_text("cmor log")
        (work_dir / "mip_convert.test.cfg").write_text("config")
        (work_dir / "mip_convert.log").write_text("mip log")

        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute
            manage_logs(stream, component, str(mip_convert_config_dir),
                       cylc_task_cycle_point)

            # Verify all files were processed
            expected_base = mip_convert_config_dir / "log" / "mystream_mycomp" / "20240201T1200Z"

            assert (expected_base / "cmor_logs" / "cmor.log.gz").exists()
            assert (expected_base / "mip_convert_cfgs" / "mip_convert.test.cfg.gz").exists()
            assert (expected_base / "mip_convert_logs" / "mip_convert.log.gz").exists()

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_with_different_stream_component_combinations(self, tmp_path):
        """Test manage_logs with various stream and component names."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        test_cases = [
            ("stream_a", "comp_x"),
            ("s1", "c1"),
            ("longstreamname", "longcomponentname"),
        ]

        work_dir = tmp_path / "work"
        work_dir.mkdir()
        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            for stream, component in test_cases:
                cylc_task_cycle_point = "20240101T0000Z"

                # Execute
                manage_logs(stream, component, str(mip_convert_config_dir),
                           cylc_task_cycle_point)

                # Verify directory structure uses correct suffix
                suffix = f"{stream}_{component}"
                expected_base = mip_convert_config_dir / "log" / suffix / "20240101T0000Z"
                assert expected_base.exists()
                assert (expected_base / "cmor_logs").exists()
                assert (expected_base / "mip_convert_cfgs").exists()
                assert (expected_base / "mip_convert_logs").exists()

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_with_different_cycle_points(self, tmp_path):
        """Test manage_logs with various cycle point formats."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "stream1"
        component = "comp1"

        cycle_points = [
            "20240101T0000Z",
            "20241231T2359Z",
            "19990101T1200Z",
        ]

        work_dir = tmp_path / "work"
        work_dir.mkdir()
        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            for cycle_point in cycle_points:
                # Execute
                manage_logs(stream, component, str(mip_convert_config_dir),
                           cycle_point)

                # Verify directory uses cycle point correctly
                expected_base = mip_convert_config_dir / "log" / "stream1_comp1" / cycle_point
                assert expected_base.exists()

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_preserves_file_content_after_gzip(self, tmp_path):
        """Test manage_logs preserves exact file content including special characters."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "stream1"
        component = "comp1"
        cylc_task_cycle_point = "20240101T0000Z"

        work_dir = tmp_path / "work"
        work_dir.mkdir()

        # Create log with special characters and newlines
        special_content = "Line 1\nLine 2\tTab\nSpecial: !@#$%^&*()\n\n\n"
        cmor_log = work_dir / "cmor.log"
        cmor_log.write_text(special_content)

        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute
            manage_logs(stream, component, str(mip_convert_config_dir),
                       cylc_task_cycle_point)

            # Verify content is identical after decompression
            expected_base = mip_convert_config_dir / "log" / "stream1_comp1" / "20240101T0000Z"
            dest_file = expected_base / "cmor_logs" / "cmor.log.gz"

            with gzip.open(dest_file, 'rt') as f:
                decompressed_content = f.read()

            assert decompressed_content == special_content

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_with_empty_files(self, tmp_path):
        """Test manage_logs handles empty log files."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "stream1"
        component = "comp1"
        cylc_task_cycle_point = "20240101T0000Z"

        work_dir = tmp_path / "work"
        work_dir.mkdir()

        # Create empty file
        cmor_log = work_dir / "cmor.log"
        cmor_log.touch()

        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute
            manage_logs(stream, component, str(mip_convert_config_dir),
                       cylc_task_cycle_point)

            # Verify file was processed
            expected_base = mip_convert_config_dir / "log" / "stream1_comp1" / "20240101T0000Z"
            dest_file = expected_base / "cmor_logs" / "cmor.log.gz"

            assert dest_file.exists()

            # Verify decompressed content is empty
            with gzip.open(dest_file, 'rt') as f:
                assert f.read() == ""

        finally:
            os.chdir(original_cwd)

    def test_manage_logs_glob_pattern_matching(self, tmp_path):
        """Test manage_logs correctly matches glob patterns for different file types."""
        mip_convert_config_dir = tmp_path / "config"
        mip_convert_config_dir.mkdir()

        stream = "stream1"
        component = "comp1"
        cylc_task_cycle_point = "20240101T0000Z"

        work_dir = tmp_path / "work"
        work_dir.mkdir()

        # Create files that should match patterns
        (work_dir / "cmor.log").write_text("match")
        (work_dir / "cmor_test.log").write_text("match")
        (work_dir / "cmor123.log").write_text("match")

        # Create files that should NOT match cmor pattern
        (work_dir / "not_cmor.log").write_text("no match")
        (work_dir / "cmor.txt").write_text("no match")

        original_cwd = os.getcwd()

        try:
            os.chdir(work_dir)

            # Execute
            manage_logs(stream, component, str(mip_convert_config_dir),
                       cylc_task_cycle_point)

            # Verify only matching files were processed
            expected_base = mip_convert_config_dir / "log" / "stream1_comp1" / "20240101T0000Z"
            cmor_logs_dir = expected_base / "cmor_logs"

            assert (cmor_logs_dir / "cmor.log.gz").exists()
            assert (cmor_logs_dir / "cmor_test.log.gz").exists()
            assert (cmor_logs_dir / "cmor123.log.gz").exists()

            # Non-matching files should not be there
            assert not (cmor_logs_dir / "not_cmor.log.gz").exists()
            assert not (cmor_logs_dir / "cmor.txt.gz").exists()

        finally:
            os.chdir(original_cwd)
