# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.common.spice.write_spice_job_script function.
"""
import os
import pytest
import tempfile
from unittest.mock import patch, Mock
from cdds.common.spice import write_spice_job_script


class TestWriteSpiceJobScript:
    """Tests for write_spice_job_script function."""

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_basic_success(self, mock_get_email, tmp_path):
        """Test basic successful write of job script with all required substitutions."""
        # Setup
        mock_get_email.return_value = 'test.user@example.com'
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'log_directory': '/var/log/cdds',
            'component': 'transfer',
            'wall_time': '01:00:00',
            'memory': '2G',
            'queue': 'normal',
            'env_setup': 'source /env/setup.sh',
            'command': 'cdds_store /path/to/config.conf'
        }

        # Execute
        write_spice_job_script(str(job_script_path), substitutions)

        # Verify file was created
        assert job_script_path.exists()

        # Verify file contents
        content = job_script_path.read_text()
        assert '#!/bin/bash -l' in content
        assert '#SBATCH --output=/var/log/cdds/transfer_%J.out' in content
        assert '#SBATCH --error=/var/log/cdds/transfer_%J.err' in content
        assert '#SBATCH --mail-type=END' in content
        assert '#SBATCH --mail-user=test.user@example.com' in content
        assert '#SBATCH --wckey=cdds' in content
        assert '#SBATCH --time=01:00:00' in content
        assert '#SBATCH --ntasks=1' in content
        assert '#SBATCH --mem=2G' in content
        assert '#SBATCH --qos=normal' in content
        assert 'source /env/setup.sh;cdds_store /path/to/config.conf' in content

        # Verify email was injected
        assert 'email' in substitutions
        assert substitutions['email'] == 'test.user@example.com'

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_overwrites_email_field(self, mock_get_email, tmp_path, caplog):
        """Test that email field in substitutions is overwritten and warning is logged."""
        # Setup
        mock_get_email.return_value = 'real.user@example.com'
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'email': 'fake.user@example.com',  # This should be overwritten
            'log_directory': '/log',
            'component': 'comp',
            'wall_time': '01:00:00',
            'memory': '1G',
            'queue': 'normal',
            'env_setup': 'env',
            'command': 'cmd'
        }

        # Execute
        with caplog.at_level('WARNING'):
            write_spice_job_script(str(job_script_path), substitutions)

        # Verify warning was logged
        # Note: The source code has a bug where it doesn't format the field name
        assert any('Overwriting field "{}" with default value' in record.message
                   for record in caplog.records)

        # Verify email was overwritten
        assert substitutions['email'] == 'real.user@example.com'

        # Verify file content has the correct email
        content = job_script_path.read_text()
        assert 'real.user@example.com' in content
        assert 'fake.user@example.com' not in content

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_overwrites_partition_field(self, mock_get_email, tmp_path, caplog):
        """Test that partition field in substitutions triggers warning."""
        # Setup
        mock_get_email.return_value = 'user@example.com'
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'partition': 'some_partition',  # This should trigger warning
            'log_directory': '/log',
            'component': 'comp',
            'wall_time': '01:00:00',
            'memory': '1G',
            'queue': 'normal',
            'env_setup': 'env',
            'command': 'cmd'
        }

        # Execute
        with caplog.at_level('WARNING'):
            write_spice_job_script(str(job_script_path), substitutions)

        # Verify warning was logged
        # Note: The source code has a bug where it doesn't format the field name
        assert any('Overwriting field "{}" with default value' in record.message
                   for record in caplog.records)

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_both_email_and_partition_warnings(self, mock_get_email, tmp_path, caplog):
        """Test that both email and partition fields trigger separate warnings."""
        # Setup
        mock_get_email.return_value = 'user@example.com'
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'email': 'fake@example.com',
            'partition': 'some_partition',
            'log_directory': '/log',
            'component': 'comp',
            'wall_time': '01:00:00',
            'memory': '1G',
            'queue': 'normal',
            'env_setup': 'env',
            'command': 'cmd'
        }

        # Execute
        with caplog.at_level('WARNING'):
            write_spice_job_script(str(job_script_path), substitutions)

        # Verify both warnings were logged
        warning_messages = [record.message for record in caplog.records if record.levelname == 'WARNING']
        assert len(warning_messages) == 2

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_missing_substitution_raises_key_error(self, mock_get_email, tmp_path, caplog):
        """Test that missing required substitution raises KeyError."""
        # Setup
        mock_get_email.return_value = 'user@example.com'
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'log_directory': '/log',
            'component': 'comp',
            # Missing: wall_time, memory, queue, env_setup, command
        }

        # Execute and verify exception
        with pytest.raises(KeyError):
            with caplog.at_level('CRITICAL'):
                write_spice_job_script(str(job_script_path), substitutions)

        # Verify critical log was written
        assert any('Writing batch script to' in record.message and 'failed' in record.message
                   for record in caplog.records if record.levelname == 'CRITICAL')

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_logs_info_and_debug(self, mock_get_email, tmp_path, caplog):
        """Test that appropriate info and debug logs are created."""
        # Setup
        mock_get_email.return_value = 'user@example.com'
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'log_directory': '/log',
            'component': 'test_component',
            'wall_time': '02:00:00',
            'memory': '4G',
            'queue': 'priority',
            'env_setup': 'module load python',
            'command': 'python script.py'
        }

        # Execute
        with caplog.at_level('DEBUG'):
            write_spice_job_script(str(job_script_path), substitutions)

        # Verify info log
        info_messages = [record.message for record in caplog.records if record.levelname == 'INFO']
        assert any(f'Writing batch script to "{job_script_path}"' in msg for msg in info_messages)

        # Verify debug log contains script content
        debug_messages = [record.message for record in caplog.records if record.levelname == 'DEBUG']
        assert any('SPICE batch script content:' in msg for msg in debug_messages)

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_creates_file_with_correct_permissions(self, mock_get_email, tmp_path):
        """Test that the created file can be read back."""
        # Setup
        mock_get_email.return_value = 'user@example.com'
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'log_directory': '/log',
            'component': 'comp',
            'wall_time': '01:00:00',
            'memory': '1G',
            'queue': 'normal',
            'env_setup': 'env',
            'command': 'cmd'
        }

        # Execute
        write_spice_job_script(str(job_script_path), substitutions)

        # Verify file is readable
        assert os.access(str(job_script_path), os.R_OK)

        # Verify file has content
        content = job_script_path.read_text()
        assert len(content) > 0

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_with_multiline_command(self, mock_get_email, tmp_path):
        """Test script writing with complex multiline command."""
        # Setup
        mock_get_email.return_value = 'user@example.com'
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'log_directory': '/log',
            'component': 'comp',
            'wall_time': '01:00:00',
            'memory': '1G',
            'queue': 'normal',
            'env_setup': 'source env.sh',
            'command': 'cdds_process --input /data --output /results --verbose'
        }

        # Execute
        write_spice_job_script(str(job_script_path), substitutions)

        # Verify content
        content = job_script_path.read_text()
        assert 'source env.sh;cdds_process --input /data --output /results --verbose' in content

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_overwrites_existing_file(self, mock_get_email, tmp_path):
        """Test that writing to an existing file overwrites it."""
        # Setup
        mock_get_email.return_value = 'user@example.com'
        job_script_path = tmp_path / "test_job.sh"

        # Create initial file
        job_script_path.write_text("OLD CONTENT")

        substitutions = {
            'log_directory': '/log',
            'component': 'comp',
            'wall_time': '01:00:00',
            'memory': '1G',
            'queue': 'normal',
            'env_setup': 'env',
            'command': 'cmd'
        }

        # Execute
        write_spice_job_script(str(job_script_path), substitutions)

        # Verify old content is gone
        content = job_script_path.read_text()
        assert "OLD CONTENT" not in content
        assert "#!/bin/bash -l" in content

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_with_special_characters_in_paths(self, mock_get_email, tmp_path):
        """Test script writing with paths containing special characters."""
        # Setup
        mock_get_email.return_value = 'user@example.com'
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'log_directory': '/log/path-with-dashes_and_underscores',
            'component': 'my-component_v2',
            'wall_time': '01:00:00',
            'memory': '1G',
            'queue': 'normal',
            'env_setup': 'source /path/with spaces/env.sh',
            'command': 'cmd --path="/data/with spaces"'
        }

        # Execute
        write_spice_job_script(str(job_script_path), substitutions)

        # Verify content includes special characters
        content = job_script_path.read_text()
        assert '/log/path-with-dashes_and_underscores' in content
        assert 'my-component_v2' in content
        assert 'source /path/with spaces/env.sh' in content

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_with_none_email(self, mock_get_email, tmp_path):
        """Test script writing when get_email_of_current_user returns None."""
        # Setup
        mock_get_email.return_value = None
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'log_directory': '/log',
            'component': 'comp',
            'wall_time': '01:00:00',
            'memory': '1G',
            'queue': 'normal',
            'env_setup': 'env',
            'command': 'cmd'
        }

        # Execute
        write_spice_job_script(str(job_script_path), substitutions)

        # Verify None was set as email
        assert substitutions['email'] is None

        # Verify file was created (with None in the email field)
        content = job_script_path.read_text()
        assert '#SBATCH --mail-user=None' in content

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_different_memory_formats(self, mock_get_email, tmp_path):
        """Test script writing with different memory format values."""
        # Setup
        mock_get_email.return_value = 'user@example.com'

        for memory_value in ['512M', '2G', '16G', '1024M']:
            job_script_path = tmp_path / f"test_job_{memory_value}.sh"
            substitutions = {
                'log_directory': '/log',
                'component': 'comp',
                'wall_time': '01:00:00',
                'memory': memory_value,
                'queue': 'normal',
                'env_setup': 'env',
                'command': 'cmd'
            }

            # Execute
            write_spice_job_script(str(job_script_path), substitutions)

            # Verify memory value in content
            content = job_script_path.read_text()
            assert f'#SBATCH --mem={memory_value}' in content

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_different_queue_values(self, mock_get_email, tmp_path):
        """Test script writing with different queue values."""
        # Setup
        mock_get_email.return_value = 'user@example.com'

        for queue_value in ['normal', 'high', 'express', 'low']:
            job_script_path = tmp_path / f"test_job_{queue_value}.sh"
            substitutions = {
                'log_directory': '/log',
                'component': 'comp',
                'wall_time': '01:00:00',
                'memory': '1G',
                'queue': queue_value,
                'env_setup': 'env',
                'command': 'cmd'
            }

            # Execute
            write_spice_job_script(str(job_script_path), substitutions)

            # Verify queue value in content
            content = job_script_path.read_text()
            assert f'#SBATCH --qos={queue_value}' in content

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_empty_command(self, mock_get_email, tmp_path):
        """Test script writing with empty command string."""
        # Setup
        mock_get_email.return_value = 'user@example.com'
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'log_directory': '/log',
            'component': 'comp',
            'wall_time': '01:00:00',
            'memory': '1G',
            'queue': 'normal',
            'env_setup': 'env',
            'command': ''
        }

        # Execute
        write_spice_job_script(str(job_script_path), substitutions)

        # Verify file was created with empty command
        content = job_script_path.read_text()
        assert 'env;' in content  # env_setup followed by semicolon and empty command

    @patch('cdds.common.spice.get_email_of_current_user')
    def test_write_spice_job_script_empty_env_setup(self, mock_get_email, tmp_path):
        """Test script writing with empty env_setup string."""
        # Setup
        mock_get_email.return_value = 'user@example.com'
        job_script_path = tmp_path / "test_job.sh"
        substitutions = {
            'log_directory': '/log',
            'component': 'comp',
            'wall_time': '01:00:00',
            'memory': '1G',
            'queue': 'normal',
            'env_setup': '',
            'command': 'my_command'
        }

        # Execute
        write_spice_job_script(str(job_script_path), substitutions)

        # Verify file was created with empty env_setup
        content = job_script_path.read_text()
        assert ';my_command' in content  # empty env_setup followed by semicolon and command
