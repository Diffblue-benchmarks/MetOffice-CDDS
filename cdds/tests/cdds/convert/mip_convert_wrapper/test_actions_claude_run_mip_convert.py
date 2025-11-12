# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.convert.mip_convert_wrapper.actions.run_mip_convert function.
"""
import os
import pytest
import tempfile
import stat
import logging

from cdds.convert.mip_convert_wrapper.actions import run_mip_convert


class TestRunMipConvert:
    """Tests for run_mip_convert function."""

    def test_run_mip_convert_dummy_run_returns_zero(self, tmp_path, caplog):
        """Test run_mip_convert with dummy_run=True returns 0."""
        caplog.set_level(logging.INFO)

        stream = "teststream"
        dummy_run = True
        timestamp = "20240115T0000Z"
        user_config_template_name = "config_{}.cfg"
        mip_convert_log = "mip_convert.log"
        plugin_id = "test_plugin"
        external_plugin = None
        external_plugin_path = None
        relaxed_cmor = False

        # Execute
        return_code = run_mip_convert(
            stream, dummy_run, timestamp, user_config_template_name,
            mip_convert_log, plugin_id, external_plugin, external_plugin_path,
            relaxed_cmor
        )

        # Verify return code is 0
        assert return_code == 0

        # Verify logging messages
        assert "Running mip_convert" in caplog.text
        assert "Performing dummy run" in caplog.text
        assert "environment:" in caplog.text

    def test_run_mip_convert_dummy_run_logs_environment(self, tmp_path, caplog):
        """Test run_mip_convert with dummy_run=True logs environment variables."""
        caplog.set_level(logging.INFO)

        # Set a test environment variable
        os.environ['TEST_VAR_FOR_MIP_CONVERT'] = 'test_value'

        try:
            stream = "stream1"
            dummy_run = True
            timestamp = "20240101T0000Z"
            user_config_template_name = "config_{}.cfg"
            mip_convert_log = "test.log"
            plugin_id = "plugin1"
            external_plugin = None
            external_plugin_path = None
            relaxed_cmor = False

            # Execute
            return_code = run_mip_convert(
                stream, dummy_run, timestamp, user_config_template_name,
                mip_convert_log, plugin_id, external_plugin, external_plugin_path,
                relaxed_cmor
            )

            # Verify our test variable appears in logs
            assert "TEST_VAR_FOR_MIP_CONVERT" in caplog.text
            assert "test_value" in caplog.text
            assert return_code == 0

        finally:
            del os.environ['TEST_VAR_FOR_MIP_CONVERT']

    def test_run_mip_convert_dummy_run_formats_config_filename(self, tmp_path, caplog):
        """Test run_mip_convert formats config filename with timestamp."""
        caplog.set_level(logging.INFO)

        stream = "stream1"
        dummy_run = True
        timestamp = "20240201T1200Z"
        user_config_template_name = "mip_convert_config_{}.cfg"
        mip_convert_log = "log.log"
        plugin_id = "plugin1"
        external_plugin = None
        external_plugin_path = None
        relaxed_cmor = False

        # Execute
        return_code = run_mip_convert(
            stream, dummy_run, timestamp, user_config_template_name,
            mip_convert_log, plugin_id, external_plugin, external_plugin_path,
            relaxed_cmor
        )

        # Verify formatted config filename appears in command
        assert "mip_convert_config_20240201T1200Z.cfg" in caplog.text
        assert return_code == 0

    def test_run_mip_convert_dummy_run_with_external_plugin(self, tmp_path, caplog):
        """Test run_mip_convert command includes external plugin when provided."""
        caplog.set_level(logging.INFO)

        stream = "stream1"
        dummy_run = True
        timestamp = "20240101T0000Z"
        user_config_template_name = "config_{}.cfg"
        mip_convert_log = "log.log"
        plugin_id = "plugin1"
        external_plugin = "my.external.plugin"
        external_plugin_path = "/path/to/plugin"
        relaxed_cmor = False

        # Execute
        return_code = run_mip_convert(
            stream, dummy_run, timestamp, user_config_template_name,
            mip_convert_log, plugin_id, external_plugin, external_plugin_path,
            relaxed_cmor
        )

        # Verify command includes plugin options
        assert "--external_plugin my.external.plugin" in caplog.text
        assert "--external_plugin_location /path/to/plugin" in caplog.text
        assert return_code == 0

    def test_run_mip_convert_dummy_run_without_external_plugin(self, tmp_path, caplog):
        """Test run_mip_convert command excludes external plugin when not provided."""
        caplog.set_level(logging.INFO)

        stream = "stream1"
        dummy_run = True
        timestamp = "20240101T0000Z"
        user_config_template_name = "config_{}.cfg"
        mip_convert_log = "log.log"
        plugin_id = "plugin1"
        external_plugin = None
        external_plugin_path = None
        relaxed_cmor = False

        # Execute
        return_code = run_mip_convert(
            stream, dummy_run, timestamp, user_config_template_name,
            mip_convert_log, plugin_id, external_plugin, external_plugin_path,
            relaxed_cmor
        )

        # Verify command doesn't include plugin options (just empty strings)
        command_line = [line for line in caplog.text.split('\n') if 'Command to execute:' in line][0]
        # The command should not have --external_plugin with actual values
        assert command_line.count('--external_plugin') == 0

    def test_run_mip_convert_dummy_run_with_relaxed_cmor(self, tmp_path, caplog):
        """Test run_mip_convert command includes --relaxed_cmor when enabled."""
        caplog.set_level(logging.INFO)

        stream = "stream1"
        dummy_run = True
        timestamp = "20240101T0000Z"
        user_config_template_name = "config_{}.cfg"
        mip_convert_log = "log.log"
        plugin_id = "plugin1"
        external_plugin = None
        external_plugin_path = None
        relaxed_cmor = True

        # Execute
        return_code = run_mip_convert(
            stream, dummy_run, timestamp, user_config_template_name,
            mip_convert_log, plugin_id, external_plugin, external_plugin_path,
            relaxed_cmor
        )

        # Verify command includes --relaxed_cmor
        assert "--relaxed_cmor" in caplog.text
        assert return_code == 0

    def test_run_mip_convert_dummy_run_without_relaxed_cmor(self, tmp_path, caplog):
        """Test run_mip_convert command excludes --relaxed_cmor when disabled."""
        caplog.set_level(logging.INFO)

        stream = "stream1"
        dummy_run = True
        timestamp = "20240101T0000Z"
        user_config_template_name = "config_{}.cfg"
        mip_convert_log = "log.log"
        plugin_id = "plugin1"
        external_plugin = None
        external_plugin_path = None
        relaxed_cmor = False

        # Execute
        return_code = run_mip_convert(
            stream, dummy_run, timestamp, user_config_template_name,
            mip_convert_log, plugin_id, external_plugin, external_plugin_path,
            relaxed_cmor
        )

        # Verify command doesn't include --relaxed_cmor
        command_line = [line for line in caplog.text.split('\n') if 'Command to execute:' in line][0]
        # Should not have --relaxed_cmor in the command
        assert '--relaxed_cmor' not in command_line.replace('--relaxed_cmor', '').strip()

    def test_run_mip_convert_dummy_run_command_structure(self, tmp_path, caplog):
        """Test run_mip_convert builds correct command structure."""
        caplog.set_level(logging.INFO)

        stream = "mystream"
        dummy_run = True
        timestamp = "20240115T0600Z"
        user_config_template_name = "user_config_{}.cfg"
        mip_convert_log = "mip_convert_output.log"
        plugin_id = "my_plugin_id"
        external_plugin = None
        external_plugin_path = None
        relaxed_cmor = False

        # Execute
        return_code = run_mip_convert(
            stream, dummy_run, timestamp, user_config_template_name,
            mip_convert_log, plugin_id, external_plugin, external_plugin_path,
            relaxed_cmor
        )

        # Verify command structure
        assert "/usr/bin/time -v mip_convert" in caplog.text
        assert "user_config_20240115T0600Z.cfg" in caplog.text
        assert "-a -s mystream" in caplog.text
        assert "-l mip_convert_output.log" in caplog.text
        assert "--datestamp 20240115T0600Z" in caplog.text
        assert "--plugin_id my_plugin_id" in caplog.text
        assert return_code == 0

    def test_run_mip_convert_with_simple_successful_command(self, tmp_path, caplog):
        """Test run_mip_convert executes a simple successful command and returns 0."""
        caplog.set_level(logging.INFO)

        # Create a fake mip_convert script that succeeds
        fake_bin_dir = tmp_path / "bin"
        fake_bin_dir.mkdir()
        fake_mip_convert = fake_bin_dir / "mip_convert"
        fake_mip_convert.write_text("#!/bin/bash\necho 'Fake mip_convert output'\nexit 0\n")
        fake_mip_convert.chmod(fake_mip_convert.stat().st_mode | stat.S_IEXEC)

        # Create fake time command
        fake_time = fake_bin_dir / "time"
        fake_time.write_text("#!/bin/bash\nshift 2\nexec \"$@\"\n")  # Skip -v flag and run the rest
        fake_time.chmod(fake_time.stat().st_mode | stat.S_IEXEC)

        # Modify PATH to use our fake scripts
        original_path = os.environ.get('PATH', '')
        os.environ['PATH'] = str(fake_bin_dir) + ':' + original_path

        try:
            stream = "stream1"
            dummy_run = False
            timestamp = "20240101T0000Z"
            user_config_template_name = "config_{}.cfg"
            mip_convert_log = "log.log"
            plugin_id = "plugin1"
            external_plugin = None
            external_plugin_path = None
            relaxed_cmor = False

            # Execute
            return_code = run_mip_convert(
                stream, dummy_run, timestamp, user_config_template_name,
                mip_convert_log, plugin_id, external_plugin, external_plugin_path,
                relaxed_cmor
            )

            # Verify return code is 0
            assert return_code == 0

            # Verify logging
            assert "Launching subprocess" in caplog.text
            assert "MIP_CONVERT OUTPUT" in caplog.text
            assert "Fake mip_convert output" in caplog.text

        finally:
            os.environ['PATH'] = original_path

    def test_run_mip_convert_with_failing_command(self, tmp_path, caplog):
        """Test run_mip_convert executes a failing command and returns non-zero."""
        caplog.set_level(logging.INFO)

        # Create a fake mip_convert script that fails
        fake_bin_dir = tmp_path / "bin"
        fake_bin_dir.mkdir()
        fake_mip_convert = fake_bin_dir / "mip_convert"
        fake_mip_convert.write_text("#!/bin/bash\necho 'Error occurred'\nexit 1\n")
        fake_mip_convert.chmod(fake_mip_convert.stat().st_mode | stat.S_IEXEC)

        # Create fake time command
        fake_time = fake_bin_dir / "time"
        fake_time.write_text("#!/bin/bash\nshift 2\nexec \"$@\"\n")
        fake_time.chmod(fake_time.stat().st_mode | stat.S_IEXEC)

        # Modify PATH
        original_path = os.environ.get('PATH', '')
        os.environ['PATH'] = str(fake_bin_dir) + ':' + original_path

        try:
            stream = "stream1"
            dummy_run = False
            timestamp = "20240101T0000Z"
            user_config_template_name = "config_{}.cfg"
            mip_convert_log = "log.log"
            plugin_id = "plugin1"
            external_plugin = None
            external_plugin_path = None
            relaxed_cmor = False

            # Execute
            return_code = run_mip_convert(
                stream, dummy_run, timestamp, user_config_template_name,
                mip_convert_log, plugin_id, external_plugin, external_plugin_path,
                relaxed_cmor
            )

            # Verify return code is 1
            assert return_code == 1

            # Verify critical log message for failure
            assert "Command failed with return code 1" in caplog.text

        finally:
            os.environ['PATH'] = original_path

    def test_run_mip_convert_captures_subprocess_output(self, tmp_path, caplog):
        """Test run_mip_convert captures and logs subprocess output."""
        caplog.set_level(logging.INFO)

        # Create a fake mip_convert script with multiple output lines
        fake_bin_dir = tmp_path / "bin"
        fake_bin_dir.mkdir()
        fake_mip_convert = fake_bin_dir / "mip_convert"
        fake_mip_convert.write_text(
            "#!/bin/bash\n"
            "echo 'Line 1 of output'\n"
            "echo 'Line 2 of output'\n"
            "echo 'Line 3 of output'\n"
            "exit 0\n"
        )
        fake_mip_convert.chmod(fake_mip_convert.stat().st_mode | stat.S_IEXEC)

        # Create fake time command
        fake_time = fake_bin_dir / "time"
        fake_time.write_text("#!/bin/bash\nshift 2\nexec \"$@\"\n")
        fake_time.chmod(fake_time.stat().st_mode | stat.S_IEXEC)

        # Modify PATH
        original_path = os.environ.get('PATH', '')
        os.environ['PATH'] = str(fake_bin_dir) + ':' + original_path

        try:
            stream = "stream1"
            dummy_run = False
            timestamp = "20240101T0000Z"
            user_config_template_name = "config_{}.cfg"
            mip_convert_log = "log.log"
            plugin_id = "plugin1"
            external_plugin = None
            external_plugin_path = None
            relaxed_cmor = False

            # Execute
            return_code = run_mip_convert(
                stream, dummy_run, timestamp, user_config_template_name,
                mip_convert_log, plugin_id, external_plugin, external_plugin_path,
                relaxed_cmor
            )

            # Verify all output lines were logged
            assert "Line 1 of output" in caplog.text
            assert "Line 2 of output" in caplog.text
            assert "Line 3 of output" in caplog.text
            assert return_code == 0

        finally:
            os.environ['PATH'] = original_path

    def test_run_mip_convert_with_different_return_codes(self, tmp_path, caplog):
        """Test run_mip_convert handles various return codes correctly."""
        caplog.set_level(logging.INFO)

        fake_bin_dir = tmp_path / "bin"
        fake_bin_dir.mkdir()

        # Create fake time command
        fake_time = fake_bin_dir / "time"
        fake_time.write_text("#!/bin/bash\nshift 2\nexec \"$@\"\n")
        fake_time.chmod(fake_time.stat().st_mode | stat.S_IEXEC)

        test_cases = [
            (0, False),   # Success - no critical log
            (1, True),    # Failure - critical log
            (2, True),    # Failure - critical log
            (127, True),  # Failure - critical log
        ]

        original_path = os.environ.get('PATH', '')

        for exit_code, should_have_critical in test_cases:
            caplog.clear()

            # Create fake mip_convert with specific exit code
            fake_mip_convert = fake_bin_dir / "mip_convert"
            fake_mip_convert.write_text(f"#!/bin/bash\nexit {exit_code}\n")
            fake_mip_convert.chmod(fake_mip_convert.stat().st_mode | stat.S_IEXEC)

            os.environ['PATH'] = str(fake_bin_dir) + ':' + original_path

            try:
                stream = "stream1"
                dummy_run = False
                timestamp = "20240101T0000Z"
                user_config_template_name = "config_{}.cfg"
                mip_convert_log = "log.log"
                plugin_id = "plugin1"
                external_plugin = None
                external_plugin_path = None
                relaxed_cmor = False

                # Execute
                return_code = run_mip_convert(
                    stream, dummy_run, timestamp, user_config_template_name,
                    mip_convert_log, plugin_id, external_plugin, external_plugin_path,
                    relaxed_cmor
                )

                # Verify return code matches
                assert return_code == exit_code

                # Verify critical log appears only for non-zero codes
                if should_have_critical:
                    assert "Command failed with return code" in caplog.text
                else:
                    assert "Command failed with return code" not in caplog.text

            finally:
                os.environ['PATH'] = original_path

    def test_run_mip_convert_logs_working_directory(self, tmp_path, caplog):
        """Test run_mip_convert logs the current working directory."""
        caplog.set_level(logging.INFO)

        original_cwd = os.getcwd()
        test_work_dir = tmp_path / "workdir"
        test_work_dir.mkdir()

        try:
            os.chdir(test_work_dir)

            stream = "stream1"
            dummy_run = True
            timestamp = "20240101T0000Z"
            user_config_template_name = "config_{}.cfg"
            mip_convert_log = "log.log"
            plugin_id = "plugin1"
            external_plugin = None
            external_plugin_path = None
            relaxed_cmor = False

            # Execute
            return_code = run_mip_convert(
                stream, dummy_run, timestamp, user_config_template_name,
                mip_convert_log, plugin_id, external_plugin, external_plugin_path,
                relaxed_cmor
            )

            # Verify working directory is logged
            assert "Working directory:" in caplog.text
            assert str(test_work_dir) in caplog.text

        finally:
            os.chdir(original_cwd)

    def test_run_mip_convert_logs_mip_convert_log_filename(self, tmp_path, caplog):
        """Test run_mip_convert logs the mip_convert log filename."""
        caplog.set_level(logging.INFO)

        stream = "stream1"
        dummy_run = True
        timestamp = "20240101T0000Z"
        user_config_template_name = "config_{}.cfg"
        mip_convert_log = "my_custom_log_file.log"
        plugin_id = "plugin1"
        external_plugin = None
        external_plugin_path = None
        relaxed_cmor = False

        # Execute
        return_code = run_mip_convert(
            stream, dummy_run, timestamp, user_config_template_name,
            mip_convert_log, plugin_id, external_plugin, external_plugin_path,
            relaxed_cmor
        )

        # Verify log filename is mentioned
        assert "Writing to mip_convert log file: my_custom_log_file.log" in caplog.text
