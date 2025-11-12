# (C) British Crown Copyright 2022-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
import datetime
from unittest.mock import patch, MagicMock
from io import StringIO
from cdds.misc.summarise_suite_usage import (
    parse_args,
    print_data,
    main
)


class TestParseArgs:
    """Tests for parse_args function"""

    def test_parse_args_minimal(self):
        """Test parsing with minimal arguments (just suite names)"""
        args = ['suite1', 'suite2']
        suite_names, summary, queue = parse_args(args)

        assert suite_names == ['suite1', 'suite2']
        assert summary is False
        assert queue is False

    def test_parse_args_single_suite(self):
        """Test parsing with a single suite name"""
        args = ['my_suite']
        suite_names, summary, queue = parse_args(args)

        assert suite_names == ['my_suite']
        assert summary is False
        assert queue is False

    def test_parse_args_with_summary_short(self):
        """Test parsing with -s/--summary flag (short form)"""
        args = ['-s', 'suite1', 'suite2']
        suite_names, summary, queue = parse_args(args)

        assert suite_names == ['suite1', 'suite2']
        assert summary is True
        assert queue is False

    def test_parse_args_with_summary_long(self):
        """Test parsing with --summary flag (long form)"""
        args = ['--summary', 'suite1']
        suite_names, summary, queue = parse_args(args)

        assert suite_names == ['suite1']
        assert summary is True
        assert queue is False

    def test_parse_args_with_queue_short(self):
        """Test parsing with -q/--queue flag (short form)"""
        args = ['-q', 'suite1', 'suite2']
        suite_names, summary, queue = parse_args(args)

        assert suite_names == ['suite1', 'suite2']
        assert summary is False
        assert queue is True

    def test_parse_args_with_queue_long(self):
        """Test parsing with --queue flag (long form)"""
        args = ['--queue', 'suite1']
        suite_names, summary, queue = parse_args(args)

        assert suite_names == ['suite1']
        assert summary is False
        assert queue is True

    def test_parse_args_with_both_flags(self):
        """Test parsing with both summary and queue flags"""
        args = ['-s', '-q', 'suite1', 'suite2', 'suite3']
        suite_names, summary, queue = parse_args(args)

        assert suite_names == ['suite1', 'suite2', 'suite3']
        assert summary is True
        assert queue is True

    def test_parse_args_flags_after_suites(self):
        """Test parsing with flags after suite names"""
        args = ['suite1', 'suite2', '-s', '-q']
        suite_names, summary, queue = parse_args(args)

        assert suite_names == ['suite1', 'suite2']
        assert summary is True
        assert queue is True

    def test_parse_args_multiple_suites(self):
        """Test parsing with multiple suite names"""
        args = ['suite1', 'suite2', 'suite3', 'suite4', 'suite5']
        suite_names, summary, queue = parse_args(args)

        assert len(suite_names) == 5
        assert suite_names == ['suite1', 'suite2', 'suite3', 'suite4', 'suite5']

    def test_parse_args_no_suite_names(self):
        """Test that parsing fails when no suite names are provided"""
        args = []
        with pytest.raises(SystemExit):
            parse_args(args)

    def test_parse_args_only_flags(self):
        """Test that parsing fails when only flags are provided without suite names"""
        args = ['-s', '-q']
        with pytest.raises(SystemExit):
            parse_args(args)


class TestPrintData:
    """Tests for print_data function"""

    def test_print_data_basic(self, capsys):
        """Test printing basic data without summary flag"""
        data = {
            'task1': [100, 200, 300],
            'task2': [150, 250]
        }
        suite_total = {
            'suite1': 600,
            'suite2': 400
        }

        print_data(data, suite_total, summary=False)

        captured = capsys.readouterr()
        # Check that task details are printed
        assert 'task1' in captured.out
        assert 'task2' in captured.out
        assert 'min = 100' in captured.out
        assert 'max = 300' in captured.out
        # Check suite totals
        assert 'Suite: suite1 total: 0.17 hours' in captured.out
        assert 'Suite: suite2 total: 0.11 hours' in captured.out
        # Check overall total
        assert 'Total: 0.28 hours' in captured.out

    def test_print_data_with_summary_flag(self, capsys):
        """Test printing data with summary flag (no task details)"""
        data = {
            'task1': [100, 200, 300],
            'task2': [150, 250]
        }
        suite_total = {
            'suite1': 600,
            'suite2': 400
        }

        print_data(data, suite_total, summary=True)

        captured = capsys.readouterr()
        # Check that task details are NOT printed
        assert 'min =' not in captured.out
        assert 'mean =' not in captured.out
        assert 'max =' not in captured.out
        # Check suite totals are printed
        assert 'Suite: suite1 total:' in captured.out
        assert 'Suite: suite2 total:' in captured.out
        # Check overall total
        assert 'Total:' in captured.out

    def test_print_data_empty_data(self, capsys):
        """Test printing with empty data"""
        data = {}
        suite_total = {}

        print_data(data, suite_total, summary=False)

        captured = capsys.readouterr()
        # Should only print total of 0
        assert 'Total: 0.00 hours' in captured.out

    def test_print_data_single_task_single_value(self, capsys):
        """Test printing with single task and single value"""
        data = {
            'task1': [100]
        }
        suite_total = {
            'suite1': 100
        }

        print_data(data, suite_total, summary=False)

        captured = capsys.readouterr()
        assert 'task1' in captured.out
        assert 'min = 100' in captured.out
        assert 'mean = 100.00' in captured.out
        assert 'max = 100' in captured.out
        assert 'sum = 100' in captured.out

    def test_print_data_sorted_output(self, capsys):
        """Test that output is sorted alphabetically by task name"""
        data = {
            'zebra': [100],
            'alpha': [200],
            'middle': [300]
        }
        suite_total = {
            'suite1': 600
        }

        print_data(data, suite_total, summary=False)

        captured = capsys.readouterr()
        # Check that tasks appear in sorted order
        alpha_pos = captured.out.find('alpha')
        middle_pos = captured.out.find('middle')
        zebra_pos = captured.out.find('zebra')

        assert alpha_pos < middle_pos < zebra_pos

    def test_print_data_large_values(self, capsys):
        """Test printing with large time values (hours)"""
        data = {
            'long_task': [36000, 72000]  # 10 hours, 20 hours
        }
        suite_total = {
            'suite1': 108000  # 30 hours
        }

        print_data(data, suite_total, summary=False)

        captured = capsys.readouterr()
        assert 'Suite: suite1 total: 30.00 hours' in captured.out
        assert 'Total: 30.00 hours' in captured.out

    def test_print_data_mean_calculation(self, capsys):
        """Test that mean is calculated correctly"""
        data = {
            'task1': [100, 200, 300, 400, 500]
        }
        suite_total = {
            'suite1': 1500
        }

        print_data(data, suite_total, summary=False)

        captured = capsys.readouterr()
        # Mean should be 300.00
        assert 'mean = 300.00' in captured.out

    def test_print_data_multiple_suites(self, capsys):
        """Test printing with multiple suite totals"""
        data = {
            'task1': [100],
            'task2': [200]
        }
        suite_total = {
            'suite_a': 100,
            'suite_b': 200,
            'suite_c': 300
        }

        print_data(data, suite_total, summary=False)

        captured = capsys.readouterr()
        # Check all suites are printed
        assert 'Suite: suite_a' in captured.out
        assert 'Suite: suite_b' in captured.out
        assert 'Suite: suite_c' in captured.out
        # Check overall total is sum of all tasks
        assert 'Total: 0.08 hours' in captured.out

    def test_print_data_suite_totals_sorted(self, capsys):
        """Test that suite totals are sorted alphabetically"""
        data = {}
        suite_total = {
            'z_suite': 100,
            'a_suite': 200,
            'm_suite': 300
        }

        print_data(data, suite_total, summary=False)

        captured = capsys.readouterr()
        # Check that suites appear in sorted order
        a_pos = captured.out.find('Suite: a_suite')
        m_pos = captured.out.find('Suite: m_suite')
        z_pos = captured.out.find('Suite: z_suite')

        assert a_pos < m_pos < z_pos

    def test_print_data_formatting_alignment(self, capsys):
        """Test that output formatting uses proper alignment"""
        data = {
            'short': [100],
            'very_long_task_name_for_testing': [200]
        }
        suite_total = {
            'suite1': 300
        }

        print_data(data, suite_total, summary=False)

        captured = capsys.readouterr()
        # Both should have consistent formatting with alignment
        assert 'short' in captured.out
        assert 'very_long_task_name_for_testing' in captured.out


class TestMain:
    """Tests for main function"""

    @patch('cdds.misc.summarise_suite_usage.subprocess.check_output')
    @patch('cdds.misc.summarise_suite_usage.parse_args')
    def test_main_basic_single_suite(self, mock_parse_args, mock_subprocess, capsys):
        """Test main function with single suite"""
        mock_parse_args.return_value = (['suite1'], False, False)

        # Mock cylc report-timings output
        # Format: task_name cycle_point ? ? submit_time start_time succeed_time
        mock_output = """task1 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:10Z 2023-01-15T10:01:00Z
task2 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:05Z 2023-01-15T10:00:55Z"""
        mock_subprocess.return_value = mock_output

        main()

        # Verify subprocess was called correctly
        mock_subprocess.assert_called_once_with(
            ['cylc', 'report-timings', '--raw', 'suite1'],
            universal_newlines=True
        )

        # Verify output
        captured = capsys.readouterr()
        assert 'task1' in captured.out
        assert 'task2' in captured.out
        assert 'Total:' in captured.out

    @patch('cdds.misc.summarise_suite_usage.subprocess.check_output')
    @patch('cdds.misc.summarise_suite_usage.parse_args')
    def test_main_multiple_suites(self, mock_parse_args, mock_subprocess, capsys):
        """Test main function with multiple suites"""
        mock_parse_args.return_value = (['suite1', 'suite2'], False, False)

        mock_output1 = """task1 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:10Z 2023-01-15T10:01:00Z"""
        mock_output2 = """task2 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:05Z 2023-01-15T10:00:55Z"""

        mock_subprocess.side_effect = [mock_output1, mock_output2]

        main()

        # Verify subprocess was called twice
        assert mock_subprocess.call_count == 2

        captured = capsys.readouterr()
        assert 'Suite: suite1' in captured.out
        assert 'Suite: suite2' in captured.out

    @patch('cdds.misc.summarise_suite_usage.subprocess.check_output')
    @patch('cdds.misc.summarise_suite_usage.parse_args')
    def test_main_with_summary_flag(self, mock_parse_args, mock_subprocess, capsys):
        """Test main function with summary flag enabled"""
        mock_parse_args.return_value = (['suite1'], True, False)

        mock_output = """task1 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:10Z 2023-01-15T10:01:00Z"""
        mock_subprocess.return_value = mock_output

        main()

        captured = capsys.readouterr()
        # Should not show detailed task info
        assert 'min =' not in captured.out
        # Should show totals
        assert 'Total:' in captured.out

    @patch('cdds.misc.summarise_suite_usage.subprocess.check_output')
    @patch('cdds.misc.summarise_suite_usage.parse_args')
    def test_main_with_queue_flag(self, mock_parse_args, mock_subprocess, capsys):
        """Test main function with queue flag (shows queueing time instead of CPU time)"""
        mock_parse_args.return_value = (['suite1'], False, True)

        # Task queued for 10 seconds, ran for 50 seconds
        mock_output = """task1 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:10Z 2023-01-15T10:01:00Z"""
        mock_subprocess.return_value = mock_output

        main()

        captured = capsys.readouterr()
        # With queue flag, should show queueing data
        assert 'task1' in captured.out
        assert 'Total:' in captured.out

    @patch('cdds.misc.summarise_suite_usage.subprocess.check_output')
    @patch('cdds.misc.summarise_suite_usage.parse_args')
    def test_main_skips_header_line(self, mock_parse_args, mock_subprocess, capsys):
        """Test that main skips the header line starting with 'name'"""
        mock_parse_args.return_value = (['suite1'], False, False)

        # Include header line
        mock_output = """name task cycle submit_time start_time succeed_time
task1 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:10Z 2023-01-15T10:01:00Z"""
        mock_subprocess.return_value = mock_output

        main()

        captured = capsys.readouterr()
        # Should process task1 but not the header
        assert 'task1' in captured.out

    @patch('cdds.misc.summarise_suite_usage.subprocess.check_output')
    @patch('cdds.misc.summarise_suite_usage.parse_args')
    def test_main_skips_empty_lines(self, mock_parse_args, mock_subprocess, capsys):
        """Test that main skips empty lines in output"""
        mock_parse_args.return_value = (['suite1'], False, False)

        mock_output = """task1 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:10Z 2023-01-15T10:01:00Z

task2 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:05Z 2023-01-15T10:00:55Z"""
        mock_subprocess.return_value = mock_output

        main()

        captured = capsys.readouterr()
        assert 'task1' in captured.out
        assert 'task2' in captured.out

    @patch('cdds.misc.summarise_suite_usage.subprocess.check_output')
    @patch('cdds.misc.summarise_suite_usage.parse_args')
    def test_main_accumulates_task_times(self, mock_parse_args, mock_subprocess, capsys):
        """Test that main accumulates multiple runs of the same task"""
        mock_parse_args.return_value = (['suite1'], False, False)

        # Same task appears twice
        mock_output = """task1 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:10Z 2023-01-15T10:01:00Z
task1 2 extra1 extra2 2023-01-15T11:00:00Z 2023-01-15T11:00:10Z 2023-01-15T11:01:00Z"""
        mock_subprocess.return_value = mock_output

        main()

        captured = capsys.readouterr()
        # Should show task1 with min, mean, max from both runs
        assert 'task1' in captured.out

    @patch('cdds.misc.summarise_suite_usage.subprocess.check_output')
    @patch('cdds.misc.summarise_suite_usage.parse_args')
    def test_main_calculates_runtime_correctly(self, mock_parse_args, mock_subprocess, capsys):
        """Test that runtime is calculated as succeed_time - start_time"""
        mock_parse_args.return_value = (['suite1'], False, False)

        # Task started at 10:00:10 and succeeded at 10:01:00 (50 seconds runtime)
        mock_output = """task1 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:10Z 2023-01-15T10:01:00Z"""
        mock_subprocess.return_value = mock_output

        main()

        captured = capsys.readouterr()
        # Runtime should be 50 seconds
        assert 'sum = 50' in captured.out

    @patch('cdds.misc.summarise_suite_usage.subprocess.check_output')
    @patch('cdds.misc.summarise_suite_usage.parse_args')
    def test_main_calculates_queue_time_correctly(self, mock_parse_args, mock_subprocess, capsys):
        """Test that queue time is calculated as start_time - submit_time"""
        mock_parse_args.return_value = (['suite1'], False, True)

        # Task submitted at 10:00:00 and started at 10:00:10 (10 seconds queue time)
        mock_output = """task1 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:10Z 2023-01-15T10:01:00Z"""
        mock_subprocess.return_value = mock_output

        main()

        captured = capsys.readouterr()
        # Queue time should be 10 seconds
        assert 'sum = 10' in captured.out

    @patch('cdds.misc.summarise_suite_usage.subprocess.check_output')
    @patch('cdds.misc.summarise_suite_usage.parse_args')
    def test_main_handles_multiple_tasks_multiple_suites(self, mock_parse_args, mock_subprocess, capsys):
        """Test main with multiple tasks across multiple suites"""
        mock_parse_args.return_value = (['suite1', 'suite2'], False, False)

        mock_output1 = """task1 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:10Z 2023-01-15T10:01:00Z
task2 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:05Z 2023-01-15T10:00:55Z"""

        mock_output2 = """task3 1 extra1 extra2 2023-01-15T10:00:00Z 2023-01-15T10:00:15Z 2023-01-15T10:02:00Z"""

        mock_subprocess.side_effect = [mock_output1, mock_output2]

        main()

        captured = capsys.readouterr()
        # All tasks should appear
        assert 'task1' in captured.out
        assert 'task2' in captured.out
        assert 'task3' in captured.out
        # Both suites should appear
        assert 'Suite: suite1' in captured.out
        assert 'Suite: suite2' in captured.out
