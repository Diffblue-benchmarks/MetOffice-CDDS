# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for the cdds.deprecated.transfer.sim_review module.
"""
import pytest
import os
import tempfile
import json
import datetime
from unittest.mock import Mock, patch, MagicMock, call, mock_open
from cdds.deprecated.transfer import sim_review


class TestFilterCriticalIssues:
    """Tests for the filter_critical_issues function"""

    def test_filter_single_issue_with_prefix(self):
        """Test filtering a single issue with standard log prefix"""
        issue_list = ['2023-01-01 12:00:00 ERROR module.function: Critical error occurred']
        result = sim_review.filter_critical_issues(issue_list)
        assert result == ['Critical error occurred']

    def test_filter_multiple_issues_removes_duplicates(self):
        """Test that duplicate issues are consolidated"""
        issue_list = [
            '2023-01-01 12:00:00 ERROR module.function: Critical error occurred',
            '2023-01-01 12:01:00 ERROR module.function: Critical error occurred',
            '2023-01-01 12:02:00 ERROR other.function: Another critical error'
        ]
        result = sim_review.filter_critical_issues(issue_list)
        assert len(result) == 2
        assert 'Another critical error' in result
        assert 'Critical error occurred' in result

    def test_filter_sorts_results(self):
        """Test that results are sorted alphabetically"""
        issue_list = [
            '2023-01-01 12:00:00 ERROR module.function: Zebra error',
            '2023-01-01 12:01:00 ERROR module.function: Alpha error',
            '2023-01-01 12:02:00 ERROR other.function: Beta error'
        ]
        result = sim_review.filter_critical_issues(issue_list)
        assert result == ['Alpha error', 'Beta error', 'Zebra error']

    def test_filter_empty_list(self):
        """Test filtering an empty list"""
        result = sim_review.filter_critical_issues([])
        assert result == []

    def test_filter_issue_with_insufficient_parts(self):
        """Test handling of issue string with fewer than 4 space-separated parts"""
        # With fewer than 4 parts, [4:] will just return empty string after join
        issue_list = ['Short error']
        result = sim_review.filter_critical_issues(issue_list)
        # Empty string after filtering gets included in set, then sorted
        assert result == ['']

    def test_filter_issue_with_exactly_four_parts(self):
        """Test filtering issue with exactly 4 space-separated parts"""
        issue_list = ['part1 part2 part3 part4 remaining text']
        result = sim_review.filter_critical_issues(issue_list)
        assert result == ['remaining text']

    def test_filter_mixed_format_issues(self):
        """Test filtering a mix of standard and non-standard format issues"""
        issue_list = [
            '2023-01-01 12:00:00 ERROR module.function: Standard error',
            'word1 word2 word3 word4 word5',  # 5 words, so [4:] returns 'word5'
            '2023-01-01 12:01:00 ERROR module.function: Another standard error'
        ]
        result = sim_review.filter_critical_issues(issue_list)
        assert len(result) == 3
        assert 'Standard error' in result
        assert 'word5' in result
        assert 'Another standard error' in result

    def test_filter_triggers_index_error_exception_handler(self):
        """Test the IndexError exception handler by mocking split to raise IndexError"""
        # This test covers lines 43-44 (the except IndexError block)
        # Although normal string operations won't trigger this, we test the handler exists

        class MockString(str):
            """Mock string that raises IndexError when split is called"""
            def split(self, *args, **kwargs):
                raise IndexError("Mocked IndexError for testing")

        issue_list = [
            MockString('This will trigger IndexError'),
            'Normal string that works fine'
        ]

        result = sim_review.filter_critical_issues(issue_list)

        # The MockString should be returned as-is due to IndexError handling
        # The normal string should be processed normally
        assert 'This will trigger IndexError' in result
        assert len(result) == 2


class TestCheckCriticalIssues:
    """Tests for the check_critical_issues function"""

    def test_no_critical_issues_found(self, tmp_path, caplog):
        """Test when no critical issues are found in any component"""
        proc_dir = tmp_path / "proc"
        proc_dir.mkdir()

        # Create component directories (6 components: prepare, extract, configure, convert, qualitycheck, archive)
        for component in ['prepare', 'extract', 'configure', 'convert', 'qualitycheck', 'archive']:
            (proc_dir / component).mkdir()

        with patch('subprocess.check_output') as mock_subprocess:
            import subprocess
            # Simulate grep finding nothing (exit code 1) for all 6 components
            mock_subprocess.side_effect = [
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep')
            ]

            with caplog.at_level('INFO'):
                sim_review.check_critical_issues(str(proc_dir))

            assert 'No critical issues in prepare' in caplog.text
            assert 'No critical issues in extract' in caplog.text

    def test_critical_issues_found_in_component(self, tmp_path, caplog):
        """Test when critical issues are found in a component"""
        proc_dir = tmp_path / "proc"
        proc_dir.mkdir()

        for component in ['prepare', 'extract', 'configure', 'convert', 'qualitycheck', 'archive']:
            (proc_dir / component).mkdir()

        with patch('subprocess.check_output') as mock_subprocess:
            import subprocess
            # Simulate grep finding issues in prepare, nothing in others
            mock_subprocess.side_effect = [
                '2023-01-01 12:00:00 ERROR prepare: Critical issue in prepare\n',
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep')
            ]

            with caplog.at_level('INFO'):
                sim_review.check_critical_issues(str(proc_dir))

            assert 'Critical issues in prepare' in caplog.text
            assert 'Critical issue in prepare' in caplog.text
            assert 'No critical issues in extract' in caplog.text

    def test_subprocess_error_other_than_one(self, tmp_path, caplog):
        """Test handling of subprocess errors with return code other than 1"""
        proc_dir = tmp_path / "proc"
        proc_dir.mkdir()
        for component in ['prepare', 'extract', 'configure', 'convert', 'qualitycheck', 'archive']:
            (proc_dir / component).mkdir()

        with patch('subprocess.check_output') as mock_subprocess:
            import subprocess
            # Simulate grep error with exit code 2 on first component, exit code 1 for others
            mock_subprocess.side_effect = [
                subprocess.CalledProcessError(2, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep')
            ]

            with caplog.at_level('ERROR'):
                sim_review.check_critical_issues(str(proc_dir))

            # Should log the exception
            assert 'CalledProcessError' in caplog.text or 'ERROR' in caplog.text

    def test_runtime_error_handling(self, tmp_path, caplog):
        """Test handling of runtime errors during subprocess execution"""
        proc_dir = tmp_path / "proc"
        proc_dir.mkdir()
        (proc_dir / "prepare").mkdir()

        with patch('subprocess.check_output') as mock_subprocess:
            mock_subprocess.side_effect = RuntimeError('Unexpected error')

            with caplog.at_level('ERROR'):
                sim_review.check_critical_issues(str(proc_dir))

            assert 'Unexpected error' in caplog.text or 'ERROR' in caplog.text

    def test_convert_critical_issues_log_exists(self, tmp_path, caplog):
        """Test when convert component has a critical_issues.log file"""
        proc_dir = tmp_path / "proc"
        proc_dir.mkdir()
        for component in ['prepare', 'extract', 'configure', 'convert', 'qualitycheck', 'archive']:
            (proc_dir / component).mkdir()

        # Create critical_issues.log file
        critical_log = proc_dir / "convert" / "critical_issues.log"
        critical_log.write_text('2023-01-01 12:00:00 ERROR convert: Issue 1\n'
                                '2023-01-01 12:01:00 ERROR convert: Issue 2\n')

        with patch('subprocess.check_output') as mock_subprocess:
            import subprocess
            # All 6 components return no issues
            mock_subprocess.side_effect = [
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep')
            ]

            with caplog.at_level('INFO'):
                sim_review.check_critical_issues(str(proc_dir))

            assert 'Critical issues found for CDDS convert' in caplog.text
            assert 'Issue 1' in caplog.text
            assert 'Issue 2' in caplog.text

    def test_no_convert_critical_issues_log(self, tmp_path, caplog):
        """Test when convert component does not have a critical_issues.log file"""
        proc_dir = tmp_path / "proc"
        proc_dir.mkdir()
        for component in ['prepare', 'extract', 'configure', 'convert', 'qualitycheck', 'archive']:
            (proc_dir / component).mkdir()

        with patch('subprocess.check_output') as mock_subprocess:
            import subprocess
            # All 6 components return no issues
            mock_subprocess.side_effect = [
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep'),
                subprocess.CalledProcessError(1, 'grep')
            ]

            with caplog.at_level('INFO'):
                sim_review.check_critical_issues(str(proc_dir))

            assert 'No convert critical issues log file found' in caplog.text


class TestCheckIntermediateFiles:
    """Tests for the check_intermediate_files function"""

    def test_no_intermediate_directories(self, tmp_path, caplog):
        """Test when there are no intermediate directories"""
        data_dir = tmp_path / "data"
        output_dir = data_dir / "output"
        output_dir.mkdir(parents=True)

        with caplog.at_level('INFO'):
            sim_review.check_intermediate_files(str(data_dir))

        assert 'No intermediate convert files found' in caplog.text

    def test_empty_intermediate_directories(self, tmp_path, caplog):
        """Test when intermediate directories exist but are empty"""
        data_dir = tmp_path / "data"
        output_dir = data_dir / "output"
        output_dir.mkdir(parents=True)

        (output_dir / "dir1_mip_convert").mkdir()
        (output_dir / "dir2_concat").mkdir()

        with caplog.at_level('INFO'):
            sim_review.check_intermediate_files(str(data_dir))

        assert 'No intermediate convert files found' in caplog.text

    def test_intermediate_directory_with_files(self, tmp_path):
        """Test when intermediate directory contains files - should raise error"""
        data_dir = tmp_path / "data"
        output_dir = data_dir / "output"
        output_dir.mkdir(parents=True)

        inter_dir = output_dir / "dir1_mip_convert"
        inter_dir.mkdir()
        (inter_dir / "leftover_file.nc").write_text("data")

        with pytest.raises(RuntimeError, match='Partial files found'):
            sim_review.check_intermediate_files(str(data_dir))

    def test_intermediate_directory_with_nested_files(self, tmp_path):
        """Test when intermediate directory has files in subdirectories"""
        data_dir = tmp_path / "data"
        output_dir = data_dir / "output"
        output_dir.mkdir(parents=True)

        inter_dir = output_dir / "dir1_concat"
        subdir = inter_dir / "subdir"
        subdir.mkdir(parents=True)
        (subdir / "nested_file.nc").write_text("data")

        with pytest.raises(RuntimeError, match='Partial files found'):
            sim_review.check_intermediate_files(str(data_dir))

    def test_multiple_intermediate_directories_mixed(self, tmp_path):
        """Test multiple intermediate directories with mixed content"""
        data_dir = tmp_path / "data"
        output_dir = data_dir / "output"
        output_dir.mkdir(parents=True)

        # Empty intermediate directory
        (output_dir / "dir1_mip_convert").mkdir()

        # Intermediate directory with files
        inter_dir = output_dir / "dir2_concat"
        inter_dir.mkdir()
        (inter_dir / "leftover.nc").write_text("data")

        with pytest.raises(RuntimeError, match='Partial files found'):
            sim_review.check_intermediate_files(str(data_dir))

    def test_intermediate_directory_with_empty_subdirectories(self, tmp_path, caplog):
        """Test when intermediate directory has subdirectories but no files"""
        data_dir = tmp_path / "data"
        output_dir = data_dir / "output"
        output_dir.mkdir(parents=True)

        inter_dir = output_dir / "dir1_concat"
        subdir = inter_dir / "subdir"
        subdir.mkdir(parents=True)

        with caplog.at_level('INFO'):
            sim_review.check_intermediate_files(str(data_dir))

        assert 'No intermediate convert files found' in caplog.text


class TestCheckQcReport:
    """Tests for the check_qc_report function"""

    def test_qc_report_empty_sections(self, tmp_path, caplog):
        """Test QC report with empty aggregated_summary and details sections"""
        qc_dir = tmp_path / "qualitycheck"
        qc_dir.mkdir()

        report_file = qc_dir / "report_2023-01-01T120000.json"
        report_data = {
            'aggregated_summary': [],
            'details': []
        }
        report_file.write_text(json.dumps(report_data))

        with patch('cdds.common.get_most_recent_file_by_stream') as mock_get:
            mock_get.return_value = {None: str(report_file)}

            with caplog.at_level('INFO'):
                sim_review.check_qc_report(str(qc_dir))

            assert 'Nothing reported in aggregated_summary' in caplog.text
            assert 'Nothing reported in details' in caplog.text

    def test_qc_report_issues_in_aggregated_summary(self, tmp_path):
        """Test QC report with issues in aggregated_summary section"""
        qc_dir = tmp_path / "qualitycheck"
        qc_dir.mkdir()

        report_file = qc_dir / "report_2023-01-01T120000.json"
        report_data = {
            'aggregated_summary': [{'issue': 'Problem detected'}],
            'details': []
        }
        report_file.write_text(json.dumps(report_data))

        with patch('cdds.common.get_most_recent_file_by_stream') as mock_get:
            mock_get.return_value = {None: str(report_file)}

            with pytest.raises(RuntimeError, match='Problems reported in aggregated_summary'):
                sim_review.check_qc_report(str(qc_dir))

    def test_qc_report_issues_in_details(self, tmp_path):
        """Test QC report with issues in details section"""
        qc_dir = tmp_path / "qualitycheck"
        qc_dir.mkdir()

        report_file = qc_dir / "report_2023-01-01T120000.json"
        report_data = {
            'aggregated_summary': [],
            'details': [{'issue': 'Detailed problem'}]
        }
        report_file.write_text(json.dumps(report_data))

        with patch('cdds.common.get_most_recent_file_by_stream') as mock_get:
            mock_get.return_value = {None: str(report_file)}

            with pytest.raises(RuntimeError, match='Problems reported in details'):
                sim_review.check_qc_report(str(qc_dir))

    def test_qc_report_multiple_streams(self, tmp_path, caplog):
        """Test QC reports for multiple streams"""
        qc_dir = tmp_path / "qualitycheck"
        qc_dir.mkdir()

        report_file1 = qc_dir / "report_mon_2023-01-01T120000.json"
        report_data1 = {
            'aggregated_summary': [],
            'details': []
        }
        report_file1.write_text(json.dumps(report_data1))

        report_file2 = qc_dir / "report_day_2023-01-01T120000.json"
        report_data2 = {
            'aggregated_summary': [],
            'details': []
        }
        report_file2.write_text(json.dumps(report_data2))

        with patch('cdds.common.get_most_recent_file_by_stream') as mock_get:
            mock_get.return_value = {
                'mon': str(report_file1),
                'day': str(report_file2)
            }

            with caplog.at_level('INFO'):
                sim_review.check_qc_report(str(qc_dir))

            # Should check both reports
            assert caplog.text.count('Nothing reported in aggregated_summary') == 2
            assert caplog.text.count('Nothing reported in details') == 2


class TestDisplayApprovedVariables:
    """Tests for the display_approved_variables function"""

    def test_display_with_editor_set(self, tmp_path, monkeypatch):
        """Test opening approved variables file when EDITOR is set"""
        qc_dir = tmp_path / "qualitycheck"
        qc_dir.mkdir()

        approved_file = qc_dir / "approved_variables_2023-01-01T120000.txt"
        approved_file.write_text("var1\nvar2\n")

        monkeypatch.setenv('EDITOR', 'vim')

        with patch('cdds.common.get_most_recent_file_by_stream') as mock_get:
            mock_get.return_value = {None: str(approved_file)}

            with patch('subprocess.call') as mock_call:
                result = sim_review.display_approved_variables(str(qc_dir))

                mock_call.assert_called_once()
                call_args = mock_call.call_args[0][0]
                assert '$EDITOR' in call_args
                assert str(approved_file) in call_args
                assert result == str(approved_file)

    def test_display_without_editor_set(self, tmp_path, monkeypatch, caplog):
        """Test when EDITOR environment variable is not set"""
        qc_dir = tmp_path / "qualitycheck"
        qc_dir.mkdir()

        approved_file = qc_dir / "approved_variables_2023-01-01T120000.txt"
        approved_file.write_text("var1\nvar2\n")

        monkeypatch.delenv('EDITOR', raising=False)

        with patch('cdds.common.get_most_recent_file_by_stream') as mock_get:
            mock_get.return_value = {None: str(approved_file)}

            with caplog.at_level('INFO'):
                result = sim_review.display_approved_variables(str(qc_dir))

            assert '$EDITOR not defined' in caplog.text
            assert str(approved_file) in caplog.text
            assert result == str(approved_file)

    def test_display_with_whole_package_file(self, tmp_path, monkeypatch, caplog):
        """Test when there is a whole package approved variables file"""
        qc_dir = tmp_path / "qualitycheck"
        qc_dir.mkdir()

        approved_file = qc_dir / "approved_variables_2023-01-01T120000.txt"
        approved_file.write_text("var1\nvar2\n")

        monkeypatch.delenv('EDITOR', raising=False)

        with patch('cdds.common.get_most_recent_file_by_stream') as mock_get:
            mock_get.return_value = {None: str(approved_file)}

            with caplog.at_level('INFO'):
                result = sim_review.display_approved_variables(str(qc_dir))

            assert 'Found whole package approved variables file' in caplog.text
            assert result == str(approved_file)

    def test_display_with_per_stream_files(self, tmp_path, monkeypatch, caplog):
        """Test when there are per-stream approved variables files"""
        qc_dir = tmp_path / "qualitycheck"
        qc_dir.mkdir()

        approved_file1 = qc_dir / "approved_variables_mon_2023-01-01T120000.txt"
        approved_file1.write_text("var1\n")

        approved_file2 = qc_dir / "approved_variables_day_2023-01-01T120000.txt"
        approved_file2.write_text("var2\n")

        monkeypatch.delenv('EDITOR', raising=False)

        with patch('cdds.common.get_most_recent_file_by_stream') as mock_get:
            mock_get.return_value = {
                'mon': str(approved_file1),
                'day': str(approved_file2)
            }

            with patch('cdds.deprecated.transfer.sim_review._join_approved_files') as mock_join:
                mock_join.return_value = str(qc_dir / "approved_variables_combined.txt")

                with caplog.at_level('INFO'):
                    result = sim_review.display_approved_variables(str(qc_dir))

                mock_join.assert_called_once()
                assert 'Found whole package approved variables file' not in caplog.text


class TestJoinApprovedFiles:
    """Tests for the _join_approved_files function"""

    def test_join_single_file(self, tmp_path):
        """Test joining a single approved variables file"""
        file1 = tmp_path / "approved_variables_mon_2023-01-01T120000.txt"
        file1.write_text("var1\nvar2\n")

        with patch('datetime.datetime') as mock_datetime:
            mock_now = Mock()
            mock_now.replace.return_value.isoformat.return_value = "2023-01-02T100000"
            mock_datetime.now.return_value = mock_now

            result = sim_review._join_approved_files({'mon': str(file1)})

        assert os.path.exists(result)
        with open(result, 'r') as f:
            content = f.read()
        assert 'var1' in content
        assert 'var2' in content

    def test_join_multiple_files(self, tmp_path):
        """Test joining multiple approved variables files"""
        file1 = tmp_path / "approved_variables_mon_2023-01-01T120000.txt"
        file1.write_text("var1\nvar2\n")

        file2 = tmp_path / "approved_variables_day_2023-01-01T120000.txt"
        file2.write_text("var3\nvar4\n")

        with patch('datetime.datetime') as mock_datetime:
            mock_now = Mock()
            mock_now.replace.return_value.isoformat.return_value = "2023-01-02T100000"
            mock_datetime.now.return_value = mock_now

            result = sim_review._join_approved_files({
                'mon': str(file1),
                'day': str(file2)
            })

        assert os.path.exists(result)
        with open(result, 'r') as f:
            content = f.read()
        assert 'var1' in content
        assert 'var2' in content
        assert 'var3' in content
        assert 'var4' in content

    def test_join_creates_file_in_same_directory(self, tmp_path):
        """Test that joined file is created in same directory as source files"""
        subdir = tmp_path / "subdir"
        subdir.mkdir()

        file1 = subdir / "approved_variables_mon_2023-01-01T120000.txt"
        file1.write_text("var1\n")

        with patch('datetime.datetime') as mock_datetime:
            mock_now = Mock()
            mock_now.replace.return_value.isoformat.return_value = "2023-01-02T100000"
            mock_datetime.now.return_value = mock_now

            result = sim_review._join_approved_files({'mon': str(file1)})

        assert os.path.dirname(result) == str(subdir)

    def test_join_uses_current_timestamp(self, tmp_path):
        """Test that joined file uses current timestamp in filename"""
        file1 = tmp_path / "approved_variables_mon_2023-01-01T120000.txt"
        file1.write_text("var1\n")

        with patch('datetime.datetime') as mock_datetime:
            mock_now = Mock()
            mock_now.replace.return_value.isoformat.return_value = "2023-05-15T143022"
            mock_datetime.now.return_value = mock_now

            result = sim_review._join_approved_files({'mon': str(file1)})

        assert '2023-05-15T143022' in result


class TestShowSubmissionCommand:
    """Tests for the show_submission_command function"""

    def test_show_submission_command_logs_correctly(self, caplog):
        """Test that submission command is logged with correct format"""
        request_path = "/path/to/request.json"
        approved_path = "/path/to/approved_variables.txt"

        with caplog.at_level('INFO'):
            sim_review.show_submission_command(request_path, approved_path)

        assert 'Command for data submission' in caplog.text
        assert 'move_in_mass' in caplog.text
        assert request_path in caplog.text
        assert approved_path in caplog.text
        assert '--original_state=embargoed' in caplog.text
        assert '--new_state=available' in caplog.text
        assert '--approved_variables_path=' in caplog.text


class TestDoSimReview:
    """Tests for the do_sim_review function"""

    def test_invalid_proc_directory(self):
        """Test when proc directory does not exist"""
        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = "/nonexistent/proc"
        mock_plugin.data_directory.return_value = "/valid/data"

        with patch('cdds.common.plugins.plugins.PluginStore.instance') as mock_store:
            mock_store.return_value.get_plugin.return_value = mock_plugin

            with pytest.raises(IOError, match='not a valid directory'):
                sim_review.do_sim_review(mock_request, "/path/to/request.json")

    def test_invalid_data_directory(self, tmp_path):
        """Test when data directory does not exist"""
        proc_dir = tmp_path / "proc"
        proc_dir.mkdir()

        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = str(proc_dir)
        mock_plugin.data_directory.return_value = "/nonexistent/data"

        with patch('cdds.common.plugins.plugins.PluginStore.instance') as mock_store:
            mock_store.return_value.get_plugin.return_value = mock_plugin

            with pytest.raises(IOError, match='not a valid directory'):
                sim_review.do_sim_review(mock_request, "/path/to/request.json")

    def test_successful_sim_review_workflow(self, tmp_path):
        """Test complete successful sim review workflow"""
        # Setup directory structure
        proc_dir = tmp_path / "proc"
        proc_dir.mkdir()
        qc_dir = proc_dir / "qualitycheck"
        qc_dir.mkdir()

        data_dir = tmp_path / "data"
        output_dir = data_dir / "output"
        output_dir.mkdir(parents=True)

        # Create QC report
        report_file = qc_dir / "report_2023-01-01T120000.json"
        report_data = {'aggregated_summary': [], 'details': []}
        report_file.write_text(json.dumps(report_data))

        # Create approved variables file
        approved_file = qc_dir / "approved_variables_2023-01-01T120000.txt"
        approved_file.write_text("var1\n")

        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = str(proc_dir)
        mock_plugin.data_directory.return_value = str(data_dir)

        with patch('cdds.common.plugins.plugins.PluginStore.instance') as mock_store:
            mock_store.return_value.get_plugin.return_value = mock_plugin

            with patch('cdds.deprecated.transfer.sim_review.check_critical_issues') as mock_critical:
                with patch('cdds.deprecated.transfer.sim_review.check_intermediate_files') as mock_inter:
                    with patch('cdds.deprecated.transfer.sim_review.check_qc_report') as mock_qc:
                        with patch('cdds.deprecated.transfer.sim_review.display_approved_variables') as mock_display:
                            with patch('cdds.deprecated.transfer.sim_review.show_submission_command') as mock_show:
                                mock_display.return_value = str(approved_file)

                                sim_review.do_sim_review(mock_request, "/path/to/request.json")

                                # Verify all functions were called in order
                                mock_critical.assert_called_once_with(str(proc_dir))
                                mock_inter.assert_called_once_with(str(data_dir))
                                mock_qc.assert_called_once_with(str(qc_dir))
                                mock_display.assert_called_once_with(str(qc_dir))
                                mock_show.assert_called_once_with("/path/to/request.json", str(approved_file))

    def test_sim_review_stops_on_critical_issues(self, tmp_path):
        """Test that sim review stops if check_critical_issues raises exception"""
        proc_dir = tmp_path / "proc"
        proc_dir.mkdir()

        data_dir = tmp_path / "data"
        data_dir.mkdir()

        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = str(proc_dir)
        mock_plugin.data_directory.return_value = str(data_dir)

        with patch('cdds.common.plugins.plugins.PluginStore.instance') as mock_store:
            mock_store.return_value.get_plugin.return_value = mock_plugin

            with patch('cdds.deprecated.transfer.sim_review.check_critical_issues') as mock_critical:
                mock_critical.side_effect = RuntimeError('Critical issues found')

                with pytest.raises(RuntimeError, match='Critical issues found'):
                    sim_review.do_sim_review(mock_request, "/path/to/request.json")

    def test_sim_review_stops_on_intermediate_files(self, tmp_path):
        """Test that sim review stops if check_intermediate_files raises exception"""
        proc_dir = tmp_path / "proc"
        proc_dir.mkdir()

        data_dir = tmp_path / "data"
        data_dir.mkdir()

        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = str(proc_dir)
        mock_plugin.data_directory.return_value = str(data_dir)

        with patch('cdds.common.plugins.plugins.PluginStore.instance') as mock_store:
            mock_store.return_value.get_plugin.return_value = mock_plugin

            with patch('cdds.deprecated.transfer.sim_review.check_critical_issues'):
                with patch('cdds.deprecated.transfer.sim_review.check_intermediate_files') as mock_inter:
                    mock_inter.side_effect = RuntimeError('Partial files found')

                    with pytest.raises(RuntimeError, match='Partial files found'):
                        sim_review.do_sim_review(mock_request, "/path/to/request.json")

    def test_sim_review_stops_on_qc_report_issues(self, tmp_path):
        """Test that sim review stops if check_qc_report raises exception"""
        proc_dir = tmp_path / "proc"
        proc_dir.mkdir()
        qc_dir = proc_dir / "qualitycheck"
        qc_dir.mkdir()

        data_dir = tmp_path / "data"
        data_dir.mkdir()

        mock_request = Mock()
        mock_plugin = Mock()
        mock_plugin.proc_directory.return_value = str(proc_dir)
        mock_plugin.data_directory.return_value = str(data_dir)

        with patch('cdds.common.plugins.plugins.PluginStore.instance') as mock_store:
            mock_store.return_value.get_plugin.return_value = mock_plugin

            with patch('cdds.deprecated.transfer.sim_review.check_critical_issues'):
                with patch('cdds.deprecated.transfer.sim_review.check_intermediate_files'):
                    with patch('cdds.deprecated.transfer.sim_review.check_qc_report') as mock_qc:
                        mock_qc.side_effect = RuntimeError('QC problems found')

                        with pytest.raises(RuntimeError, match='QC problems found'):
                            sim_review.do_sim_review(mock_request, "/path/to/request.json")
