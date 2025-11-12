# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.mip_convert_wrapper.config_updater module.
"""
import errno
import os
import tempfile
import pytest
from unittest.mock import Mock, patch, MagicMock, mock_open

from metomi.isodatetime.data import TimePoint
from metomi.isodatetime.parsers import TimePointParser

from cdds.convert.mip_convert_wrapper.config_updater import (
    calculate_mip_convert_run_bounds,
    setup_cfg_file
)


class TestCalculateMipConvertRunBounds:
    """Tests for calculate_mip_convert_run_bounds function."""

    def test_basic_calculation_within_simulation_bounds(self):
        """Test basic date calculation where job end is before simulation end."""
        start_point = '20100101T000000Z'
        cycle_duration = 'P1Y'
        simulation_end = TimePointParser().parse('20200101T000000Z')

        job_start, job_end = calculate_mip_convert_run_bounds(
            start_point, cycle_duration, simulation_end
        )

        # Verify job_start matches start_point
        assert job_start.year == 2010
        assert job_start.month_of_year == 1
        assert job_start.day_of_month == 1

        # Verify job_end is start + cycle_duration
        assert job_end.year == 2011
        assert job_end.month_of_year == 1
        assert job_end.day_of_month == 1

    def test_job_end_exceeds_simulation_end(self):
        """Test that job_end is capped at simulation_end when it would exceed it."""
        start_point = '20100101T000000Z'
        cycle_duration = 'P20Y'  # 20 years - will exceed simulation end
        simulation_end = TimePointParser().parse('20150101T000000Z')

        job_start, job_end = calculate_mip_convert_run_bounds(
            start_point, cycle_duration, simulation_end
        )

        # job_end should be capped at simulation_end
        assert job_end.year == 2015
        assert job_end.month_of_year == 1
        assert job_end.day_of_month == 1

    def test_job_end_equals_simulation_end(self):
        """Test behavior when calculated job_end exactly equals simulation_end."""
        start_point = '20100101T000000Z'
        cycle_duration = 'P5Y'
        simulation_end = TimePointParser().parse('20150101T000000Z')

        job_start, job_end = calculate_mip_convert_run_bounds(
            start_point, cycle_duration, simulation_end
        )

        # job_end should equal simulation_end
        assert job_end.year == 2015
        assert job_end.month_of_year == 1
        assert job_end.day_of_month == 1

    def test_monthly_cycle_duration(self):
        """Test with a monthly cycle duration."""
        start_point = '20100101T000000Z'
        cycle_duration = 'P1M'
        simulation_end = TimePointParser().parse('20200101T000000Z')

        job_start, job_end = calculate_mip_convert_run_bounds(
            start_point, cycle_duration, simulation_end
        )

        assert job_start.year == 2010
        assert job_start.month_of_year == 1
        assert job_end.year == 2010
        assert job_end.month_of_year == 2

    def test_daily_cycle_duration(self):
        """Test with a daily cycle duration."""
        start_point = '20100101T000000Z'
        cycle_duration = 'P1D'
        simulation_end = TimePointParser().parse('20200101T000000Z')

        job_start, job_end = calculate_mip_convert_run_bounds(
            start_point, cycle_duration, simulation_end
        )

        assert job_start.year == 2010
        assert job_start.month_of_year == 1
        assert job_start.day_of_month == 1
        assert job_end.year == 2010
        assert job_end.month_of_year == 1
        assert job_end.day_of_month == 2

    def test_hourly_cycle_duration(self):
        """Test with an hourly cycle duration."""
        start_point = '20100101T120000Z'
        cycle_duration = 'PT6H'
        simulation_end = TimePointParser().parse('20200101T000000Z')

        job_start, job_end = calculate_mip_convert_run_bounds(
            start_point, cycle_duration, simulation_end
        )

        assert job_start.hour_of_day == 12
        assert job_end.hour_of_day == 18

    def test_returns_tuple_of_timepoints(self):
        """Test that function returns a tuple of two TimePoint objects."""
        start_point = '20100101T000000Z'
        cycle_duration = 'P1Y'
        simulation_end = TimePointParser().parse('20200101T000000Z')

        result = calculate_mip_convert_run_bounds(
            start_point, cycle_duration, simulation_end
        )

        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], TimePoint)
        assert isinstance(result[1], TimePoint)

    def test_start_time_preserved_with_time_components(self):
        """Test that time components (hours, minutes, seconds) are preserved in job_start."""
        start_point = '20100615T143022Z'
        cycle_duration = 'P1M'
        simulation_end = TimePointParser().parse('20200101T000000Z')

        job_start, job_end = calculate_mip_convert_run_bounds(
            start_point, cycle_duration, simulation_end
        )

        assert job_start.year == 2010
        assert job_start.month_of_year == 6
        assert job_start.day_of_month == 15
        assert job_start.hour_of_day == 14
        assert job_start.minute_of_hour == 30
        assert job_start.second_of_minute == 22


class TestSetupCfgFile:
    """Tests for setup_cfg_file function."""

    def test_creates_output_directory_when_missing(self, tmp_path, caplog):
        """Test that output directory is created when it doesn't exist."""
        import logging
        caplog.set_level(logging.INFO)

        # Setup temporary directories
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(config_dir)

        # Create a simple Jinja2 template
        template_content = "start_date: {{ start_date }}\nend_date: {{ end_date }}"
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        # Execute - Change to tmp_path to ensure output file is written there
        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            result = setup_cfg_file(
                input_dir=input_dir,
                output_dir=output_dir,
                mip_convert_config_dir=config_dir,
                component="ocean",
                start_time=start_time,
                end_time=end_time,
                timestamp="20100101T000000Z",
                user_config_template_name="mip_convert.{}.cfg",
                cmor_log_file="cmor.log"
            )
        finally:
            os.chdir(original_cwd)

        # Verify output directory was created
        assert os.path.isdir(output_dir)
        assert result is True
        assert 'Creating output directory' in caplog.text

    def test_creates_component_directory(self, tmp_path, caplog):
        """Test that component subdirectory is created within output directory."""
        import logging
        caplog.set_level(logging.INFO)

        # Setup
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(output_dir)
        os.makedirs(config_dir)

        template_content = "start_date: {{ start_date }}"
        template_file = os.path.join(config_dir, "mip_convert.atmos.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            result = setup_cfg_file(
                input_dir=input_dir,
                output_dir=output_dir,
                mip_convert_config_dir=config_dir,
                component="atmos",
                start_time=start_time,
                end_time=end_time,
                timestamp="20100101T000000Z",
                user_config_template_name="mip_convert.{}.cfg",
                cmor_log_file="cmor.log"
            )
        finally:
            os.chdir(original_cwd)

        component_dir = os.path.join(output_dir, "atmos")
        assert os.path.isdir(component_dir)
        assert result is True

    def test_writes_config_file_with_correct_interpolations(self, tmp_path):
        """Test that config file is written with correct template substitutions."""
        # Setup
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(output_dir)
        os.makedirs(config_dir)

        template_content = """start_date: {{ start_date }}
end_date: {{ end_date }}
input_dir: {{ input_dir }}
output_dir: {{ output_dir }}
cmor_log: {{ cmor_log }}"""
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            result = setup_cfg_file(
                input_dir=input_dir,
                output_dir=output_dir,
                mip_convert_config_dir=config_dir,
                component="ocean",
                start_time=start_time,
                end_time=end_time,
                timestamp="20100101T000000Z",
                user_config_template_name="mip_convert.{}.cfg",
                cmor_log_file="test_cmor.log"
            )
        finally:
            os.chdir(original_cwd)

        # Read the generated config file
        output_file = os.path.join(tmp_path, "mip_convert.20100101T000000Z.cfg")
        assert os.path.exists(output_file)

        with open(output_file, 'r') as f:
            content = f.read()

        assert "start_date: 2010-01-01T00:00:00" in content
        assert "end_date: 2011-01-01T00:00:00" in content
        assert f"input_dir: {input_dir}" in content
        assert f"output_dir: {os.path.join(output_dir, 'ocean')}" in content
        assert "cmor_log: test_cmor.log" in content
        assert result is True

    def test_uses_timestamp_for_output_filename(self, tmp_path):
        """Test that the timestamp parameter is used in the output filename."""
        # Setup
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(output_dir)
        os.makedirs(config_dir)

        template_content = "test"
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')
        timestamp = "20231215T120000Z"

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            setup_cfg_file(
                input_dir=input_dir,
                output_dir=output_dir,
                mip_convert_config_dir=config_dir,
                component="ocean",
                start_time=start_time,
                end_time=end_time,
                timestamp=timestamp,
                user_config_template_name="mip_convert.{}.cfg",
                cmor_log_file="cmor.log"
            )
        finally:
            os.chdir(original_cwd)

        # Check that file with timestamp in name was created
        expected_filename = f"mip_convert.{timestamp}.cfg"
        output_file = os.path.join(tmp_path, expected_filename)
        assert os.path.exists(output_file)

    def test_returns_true_on_success(self, tmp_path):
        """Test that function returns True upon successful completion."""
        # Setup
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(output_dir)
        os.makedirs(config_dir)

        template_content = "test"
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            result = setup_cfg_file(
                input_dir=input_dir,
                output_dir=output_dir,
                mip_convert_config_dir=config_dir,
                component="ocean",
                start_time=start_time,
                end_time=end_time,
                timestamp="20100101T000000Z",
                user_config_template_name="mip_convert.{}.cfg",
                cmor_log_file="cmor.log"
            )
        finally:
            os.chdir(original_cwd)

        assert result is True

    def test_handles_existing_output_directory(self, tmp_path, caplog):
        """Test behavior when output directory already exists."""
        import logging
        caplog.set_level(logging.INFO)

        # Setup with pre-existing directories
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(output_dir)
        os.makedirs(config_dir)

        template_content = "test"
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            result = setup_cfg_file(
                input_dir=input_dir,
                output_dir=output_dir,
                mip_convert_config_dir=config_dir,
                component="ocean",
                start_time=start_time,
                end_time=end_time,
                timestamp="20100101T000000Z",
                user_config_template_name="mip_convert.{}.cfg",
                cmor_log_file="cmor.log"
            )
        finally:
            os.chdir(original_cwd)

        # Should succeed without error
        assert result is True
        # Should not log about creating output directory
        assert 'Creating output directory' not in caplog.text

    def test_handles_existing_component_directory(self, tmp_path, caplog):
        """Test behavior when component directory already exists."""
        import logging
        caplog.set_level(logging.WARNING)

        # Setup with pre-existing component directory
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        component_dir = os.path.join(output_dir, "ocean")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(component_dir)
        os.makedirs(config_dir)

        template_content = "test"
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            result = setup_cfg_file(
                input_dir=input_dir,
                output_dir=output_dir,
                mip_convert_config_dir=config_dir,
                component="ocean",
                start_time=start_time,
                end_time=end_time,
                timestamp="20100101T000000Z",
                user_config_template_name="mip_convert.{}.cfg",
                cmor_log_file="cmor.log"
            )
        finally:
            os.chdir(original_cwd)

        # Should succeed
        assert result is True

    def test_raises_error_when_parent_of_output_dir_missing(self, tmp_path):
        """Test that RuntimeError is raised when parent directory doesn't exist."""
        # Setup
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "nonexistent" / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(config_dir)

        template_content = "test"
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            with pytest.raises(RuntimeError, match='Could not create output dir'):
                setup_cfg_file(
                    input_dir=input_dir,
                    output_dir=output_dir,
                    mip_convert_config_dir=config_dir,
                    component="ocean",
                    start_time=start_time,
                    end_time=end_time,
                    timestamp="20100101T000000Z",
                    user_config_template_name="mip_convert.{}.cfg",
                    cmor_log_file="cmor.log"
                )
        finally:
            os.chdir(original_cwd)

    def test_component_parameter_selects_correct_template(self, tmp_path):
        """Test that component parameter correctly selects the template file."""
        # Setup with multiple templates
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(output_dir)
        os.makedirs(config_dir)

        # Create templates for different components
        ocean_template = "ocean component: {{ start_date }}"
        atmos_template = "atmos component: {{ start_date }}"

        with open(os.path.join(config_dir, "mip_convert.ocean.cfg"), 'w') as f:
            f.write(ocean_template)
        with open(os.path.join(config_dir, "mip_convert.atmos.cfg"), 'w') as f:
            f.write(atmos_template)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            setup_cfg_file(
                input_dir=input_dir,
                output_dir=output_dir,
                mip_convert_config_dir=config_dir,
                component="atmos",
                start_time=start_time,
                end_time=end_time,
                timestamp="20100101T000000Z",
                user_config_template_name="mip_convert.{}.cfg",
                cmor_log_file="cmor.log"
            )
        finally:
            os.chdir(original_cwd)

        # Verify the atmos template was used
        output_file = os.path.join(tmp_path, "mip_convert.20100101T000000Z.cfg")
        with open(output_file, 'r') as f:
            content = f.read()

        assert "atmos component" in content
        assert "ocean component" not in content

    def test_logs_info_messages(self, tmp_path, caplog):
        """Test that appropriate info messages are logged during execution."""
        import logging
        caplog.set_level(logging.INFO)

        # Setup
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(config_dir)

        template_content = "test"
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            setup_cfg_file(
                input_dir=input_dir,
                output_dir=output_dir,
                mip_convert_config_dir=config_dir,
                component="ocean",
                start_time=start_time,
                end_time=end_time,
                timestamp="20100101T000000Z",
                user_config_template_name="mip_convert.{}.cfg",
                cmor_log_file="cmor.log"
            )
        finally:
            os.chdir(original_cwd)

        # Verify expected log messages are present
        assert 'Setting up mip_convert config file' in caplog.text
        assert 'Calculating time range to use' in caplog.text
        assert 'Config file written' in caplog.text

    def test_handles_race_condition_creating_output_directory(self, tmp_path, caplog):
        """Test handling of EEXIST error when creating output directory (race condition)."""
        import logging
        caplog.set_level(logging.WARNING)

        # Setup
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(config_dir)

        template_content = "test"
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            # Use mock to simulate a race condition where directory is created
            # between the exists check and makedirs call
            with patch('os.makedirs') as mock_makedirs:
                # First call raises EEXIST (race condition for output_dir)
                # Second call succeeds (for component_dir)
                eexist_error = OSError(errno.EEXIST, "File exists")
                eexist_error.errno = errno.EEXIST
                mock_makedirs.side_effect = [eexist_error, None]

                result = setup_cfg_file(
                    input_dir=input_dir,
                    output_dir=output_dir,
                    mip_convert_config_dir=config_dir,
                    component="ocean",
                    start_time=start_time,
                    end_time=end_time,
                    timestamp="20100101T000000Z",
                    user_config_template_name="mip_convert.{}.cfg",
                    cmor_log_file="cmor.log"
                )
        finally:
            os.chdir(original_cwd)

        # Should succeed despite EEXIST error
        assert result is True
        assert 'Output directory already exists' in caplog.text

    def test_handles_race_condition_creating_component_directory(self, tmp_path, caplog):
        """Test handling of EEXIST error when creating component directory (race condition)."""
        import logging
        caplog.set_level(logging.WARNING)

        # Setup
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(output_dir)
        os.makedirs(config_dir)

        template_content = "test"
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            # Use mock to simulate a race condition where component directory
            # is created between the exists check and makedirs call
            with patch('os.makedirs') as mock_makedirs:
                eexist_error = OSError(errno.EEXIST, "File exists")
                eexist_error.errno = errno.EEXIST
                mock_makedirs.side_effect = eexist_error

                result = setup_cfg_file(
                    input_dir=input_dir,
                    output_dir=output_dir,
                    mip_convert_config_dir=config_dir,
                    component="ocean",
                    start_time=start_time,
                    end_time=end_time,
                    timestamp="20100101T000000Z",
                    user_config_template_name="mip_convert.{}.cfg",
                    cmor_log_file="cmor.log"
                )
        finally:
            os.chdir(original_cwd)

        # Should succeed despite EEXIST error
        assert result is True
        assert 'Component directory already exists' in caplog.text

    def test_handles_other_oserror_creating_output_directory(self, tmp_path, caplog):
        """Test handling of non-EEXIST OSError when creating output directory."""
        import logging
        caplog.set_level(logging.CRITICAL)

        # Setup
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(config_dir)

        template_content = "test"
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            # Use mock to simulate permission denied error
            with patch('os.makedirs') as mock_makedirs:
                perm_error = OSError(errno.EACCES, "Permission denied")
                perm_error.errno = errno.EACCES
                perm_error.strerror = "Permission denied"
                mock_makedirs.side_effect = perm_error

                with pytest.raises(OSError):
                    setup_cfg_file(
                        input_dir=input_dir,
                        output_dir=output_dir,
                        mip_convert_config_dir=config_dir,
                        component="ocean",
                        start_time=start_time,
                        end_time=end_time,
                        timestamp="20100101T000000Z",
                        user_config_template_name="mip_convert.{}.cfg",
                        cmor_log_file="cmor.log"
                    )
        finally:
            os.chdir(original_cwd)

        # Verify critical error was logged
        assert 'Failed to create output directory' in caplog.text

    def test_handles_other_oserror_creating_component_directory(self, tmp_path, caplog):
        """Test handling of non-EEXIST OSError when creating component directory."""
        import logging
        caplog.set_level(logging.CRITICAL)

        # Setup
        input_dir = str(tmp_path / "input")
        output_dir = str(tmp_path / "output")
        config_dir = str(tmp_path / "config")
        os.makedirs(input_dir)
        os.makedirs(output_dir)
        os.makedirs(config_dir)

        template_content = "test"
        template_file = os.path.join(config_dir, "mip_convert.ocean.cfg")
        with open(template_file, 'w') as f:
            f.write(template_content)

        start_time = TimePointParser().parse('20100101T000000Z')
        end_time = TimePointParser().parse('20110101T000000Z')

        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            # Use mock to simulate permission denied error
            with patch('os.makedirs') as mock_makedirs:
                perm_error = OSError(errno.EACCES, "Permission denied")
                perm_error.errno = errno.EACCES
                perm_error.strerror = "Permission denied"
                mock_makedirs.side_effect = perm_error

                with pytest.raises(OSError):
                    setup_cfg_file(
                        input_dir=input_dir,
                        output_dir=output_dir,
                        mip_convert_config_dir=config_dir,
                        component="ocean",
                        start_time=start_time,
                        end_time=end_time,
                        timestamp="20100101T000000Z",
                        user_config_template_name="mip_convert.{}.cfg",
                        cmor_log_file="cmor.log"
                    )
        finally:
            os.chdir(original_cwd)

        # Verify critical error was logged
        assert 'Failed to create component directory' in caplog.text
