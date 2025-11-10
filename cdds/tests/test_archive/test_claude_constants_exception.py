# (C) British Crown Copyright 2024-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.archive.constants and cdds.archive.exception modules.
"""
import pytest
from cdds.archive.constants import (
    DATA_PUBLICATION_STATUS_DICT,
    OUTPUT_FILE_DT_STR,
    MASS_STATUS_DICT,
    SPICE_STORE_LOG_NAME,
    SPICE_STORE_MEMORY,
    SPICE_STORE_QUEUE,
    SPICE_STORE_SCRIPT_NAME,
    SPICE_STORE_WALLTIME,
    STORE_COMMAND,
    SUPERSEDED_INFO_FILE_STR,
    VARIABLE_OUTPUT_SUBPATH_FACET_STRING,
)
from cdds.archive.exception import NoDataToArchiveError


class TestDataPublicationStatusDict:
    """Tests for DATA_PUBLICATION_STATUS_DICT constant."""

    def test_data_publication_status_dict_exists(self):
        """Test that DATA_PUBLICATION_STATUS_DICT exists and is a dictionary."""
        assert isinstance(DATA_PUBLICATION_STATUS_DICT, dict)

    def test_data_publication_status_dict_has_all_expected_keys(self):
        """Test that DATA_PUBLICATION_STATUS_DICT has all expected status keys."""
        expected_keys = {'AVAILABLE', 'EMBARGOED', 'SUPERSEDED', 'WITHDRAWN'}
        assert set(DATA_PUBLICATION_STATUS_DICT.keys()) == expected_keys

    def test_data_publication_status_dict_available_value(self):
        """Test AVAILABLE status has correct lowercase value."""
        assert DATA_PUBLICATION_STATUS_DICT['AVAILABLE'] == 'available'

    def test_data_publication_status_dict_embargoed_value(self):
        """Test EMBARGOED status has correct lowercase value."""
        assert DATA_PUBLICATION_STATUS_DICT['EMBARGOED'] == 'embargoed'

    def test_data_publication_status_dict_superseded_value(self):
        """Test SUPERSEDED status has correct lowercase value."""
        assert DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'] == 'superseded'

    def test_data_publication_status_dict_withdrawn_value(self):
        """Test WITHDRAWN status has correct lowercase value."""
        assert DATA_PUBLICATION_STATUS_DICT['WITHDRAWN'] == 'withdrawn'

    def test_data_publication_status_dict_values_are_strings(self):
        """Test that all values in DATA_PUBLICATION_STATUS_DICT are strings."""
        for value in DATA_PUBLICATION_STATUS_DICT.values():
            assert isinstance(value, str)

    def test_data_publication_status_dict_keys_are_uppercase(self):
        """Test that all keys in DATA_PUBLICATION_STATUS_DICT are uppercase."""
        for key in DATA_PUBLICATION_STATUS_DICT.keys():
            assert key.isupper()

    def test_data_publication_status_dict_values_are_lowercase(self):
        """Test that all values in DATA_PUBLICATION_STATUS_DICT are lowercase."""
        for value in DATA_PUBLICATION_STATUS_DICT.values():
            assert value.islower()


class TestOutputFileDtStr:
    """Tests for OUTPUT_FILE_DT_STR constant."""

    def test_output_file_dt_str_exists(self):
        """Test that OUTPUT_FILE_DT_STR exists and is a dictionary."""
        assert isinstance(OUTPUT_FILE_DT_STR, dict)

    def test_output_file_dt_str_has_all_expected_keys(self):
        """Test that OUTPUT_FILE_DT_STR has all expected frequency keys."""
        expected_keys = {
            'yr', 'yrPt', 'dec', 'mon', 'monC', 'day',
            '6hr', '3hr', '1hr', '1hrCM', '6hrPt', '3hrPt', '1hrPt', 'subhrPt'
        }
        assert set(OUTPUT_FILE_DT_STR.keys()) == expected_keys

    def test_output_file_dt_str_yr_values(self):
        """Test yr frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['yr'] == {'str': '%Y', 'iso': 'P1Y'}

    def test_output_file_dt_str_yrpt_values(self):
        """Test yrPt frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['yrPt'] == {'str': '%Y', 'iso': 'P1Y'}

    def test_output_file_dt_str_dec_values(self):
        """Test dec frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['dec'] == {'str': '%Y', 'iso': 'P1Y'}

    def test_output_file_dt_str_mon_values(self):
        """Test mon frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['mon'] == {'str': '%Y%m', 'iso': 'P1M'}

    def test_output_file_dt_str_monc_values(self):
        """Test monC frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['monC'] == {'str': '%Y%m', 'iso': 'P1M'}

    def test_output_file_dt_str_day_values(self):
        """Test day frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['day'] == {'str': '%Y%m%d', 'iso': 'P1D'}

    def test_output_file_dt_str_6hr_values(self):
        """Test 6hr frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['6hr'] == {'str': '%Y%m%d%H%M', 'iso': 'PT6H'}

    def test_output_file_dt_str_3hr_values(self):
        """Test 3hr frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['3hr'] == {'str': '%Y%m%d%H%M', 'iso': 'PT3H'}

    def test_output_file_dt_str_1hr_values(self):
        """Test 1hr frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['1hr'] == {'str': '%Y%m%d%H%M', 'iso': 'PT1H'}

    def test_output_file_dt_str_1hrcm_values(self):
        """Test 1hrCM frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['1hrCM'] == {'str': '%Y%m%d%H%M', 'iso': 'PT1H'}

    def test_output_file_dt_str_6hrpt_values(self):
        """Test 6hrPt frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['6hrPt'] == {'str': '%Y%m%d%H%M', 'iso': 'PT6H'}

    def test_output_file_dt_str_3hrpt_values(self):
        """Test 3hrPt frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['3hrPt'] == {'str': '%Y%m%d%H%M', 'iso': 'PT3H'}

    def test_output_file_dt_str_1hrpt_values(self):
        """Test 1hrPt frequency has correct str and iso values."""
        assert OUTPUT_FILE_DT_STR['1hrPt'] == {'str': '%Y%m%d%H%M', 'iso': 'PT1H'}

    def test_output_file_dt_str_subhrpt_values(self):
        """Test subhrPt frequency has correct str value and no iso value."""
        assert OUTPUT_FILE_DT_STR['subhrPt'] == {'str': '%Y%m%d%H%M%S'}
        assert 'iso' not in OUTPUT_FILE_DT_STR['subhrPt']

    def test_output_file_dt_str_all_values_are_dicts(self):
        """Test that all values in OUTPUT_FILE_DT_STR are dictionaries."""
        for value in OUTPUT_FILE_DT_STR.values():
            assert isinstance(value, dict)

    def test_output_file_dt_str_all_have_str_key(self):
        """Test that all entries have a 'str' key."""
        for key, value in OUTPUT_FILE_DT_STR.items():
            assert 'str' in value, f"Key '{key}' missing 'str' field"

    def test_output_file_dt_str_str_values_are_strings(self):
        """Test that all 'str' values are strings."""
        for key, value in OUTPUT_FILE_DT_STR.items():
            assert isinstance(value['str'], str), f"Key '{key}' has non-string 'str' value"

    def test_output_file_dt_str_iso_values_are_strings_when_present(self):
        """Test that all 'iso' values are strings when present."""
        for key, value in OUTPUT_FILE_DT_STR.items():
            if 'iso' in value:
                assert isinstance(value['iso'], str), f"Key '{key}' has non-string 'iso' value"


class TestMassStatusDict:
    """Tests for MASS_STATUS_DICT constant."""

    def test_mass_status_dict_exists(self):
        """Test that MASS_STATUS_DICT exists and is a dictionary."""
        assert isinstance(MASS_STATUS_DICT, dict)

    def test_mass_status_dict_has_all_expected_keys(self):
        """Test that MASS_STATUS_DICT has all expected status keys."""
        expected_keys = {
            'FIRST_PUBLICATION', 'PROCESSING_CONTINUATION', 'APPENDING',
            'PREPENDING', 'PREVIOUSLY_WITHDRAWN', 'ALREADY_PUBLISHED',
            'PARTIALLY_PUBLISHED', 'DATESTAMP_REUSE', 'MULTIPLE_EMBARGOED',
            'UNKNOWN'
        }
        assert set(MASS_STATUS_DICT.keys()) == expected_keys

    def test_mass_status_dict_first_publication(self):
        """Test FIRST_PUBLICATION has correct description and valid status."""
        status = MASS_STATUS_DICT['FIRST_PUBLICATION']
        assert status['description'] == 'First publication'
        assert status['valid'] is True

    def test_mass_status_dict_processing_continuation(self):
        """Test PROCESSING_CONTINUATION has correct description and valid status."""
        status = MASS_STATUS_DICT['PROCESSING_CONTINUATION']
        assert status['description'] == 'Continue aborted data storage process'
        assert status['valid'] is True

    def test_mass_status_dict_appending(self):
        """Test APPENDING has correct description and valid status."""
        status = MASS_STATUS_DICT['APPENDING']
        assert status['description'] == 'Append (in time) to already published data.'
        assert status['valid'] is True

    def test_mass_status_dict_prepending(self):
        """Test PREPENDING has correct description and valid status."""
        status = MASS_STATUS_DICT['PREPENDING']
        assert status['description'] == 'Prepend (in time) to already published data.'
        assert status['valid'] is True

    def test_mass_status_dict_previously_withdrawn(self):
        """Test PREVIOUSLY_WITHDRAWN has correct description and valid status."""
        status = MASS_STATUS_DICT['PREVIOUSLY_WITHDRAWN']
        assert status['description'] == 'Publishing data for variable where previously withdrawn.'
        assert status['valid'] is True

    def test_mass_status_dict_already_published(self):
        """Test ALREADY_PUBLISHED has correct description and valid status."""
        status = MASS_STATUS_DICT['ALREADY_PUBLISHED']
        assert status['description'] == 'Attempting to publish data for variable and time period already in available state.'
        assert status['valid'] is False

    def test_mass_status_dict_partially_published(self):
        """Test PARTIALLY_PUBLISHED has correct description and valid status."""
        status = MASS_STATUS_DICT['PARTIALLY_PUBLISHED']
        expected_desc = ('Attempting to publish data for variable and time period where '
                        'part of the time period is already in available state.')
        assert status['description'] == expected_desc
        assert status['valid'] is False

    def test_mass_status_dict_datestamp_reuse(self):
        """Test DATESTAMP_REUSE has correct description and valid status."""
        status = MASS_STATUS_DICT['DATESTAMP_REUSE']
        assert status['description'] == 'Attempting to publish data with a previously used datestamp.'
        assert status['valid'] is False

    def test_mass_status_dict_multiple_embargoed(self):
        """Test MULTIPLE_EMBARGOED has correct description and valid status."""
        status = MASS_STATUS_DICT['MULTIPLE_EMBARGOED']
        expected_desc = ('Attempting to publish data when there is already data in the '
                        'embargoed state with a different datestamp.')
        assert status['description'] == expected_desc
        assert status['valid'] is False

    def test_mass_status_dict_unknown(self):
        """Test UNKNOWN has correct description and valid status."""
        status = MASS_STATUS_DICT['UNKNOWN']
        assert status['description'] == 'Unknown invalid state.'
        assert status['valid'] is False

    def test_mass_status_dict_all_values_are_dicts(self):
        """Test that all values in MASS_STATUS_DICT are dictionaries."""
        for value in MASS_STATUS_DICT.values():
            assert isinstance(value, dict)

    def test_mass_status_dict_all_have_description_and_valid(self):
        """Test that all entries have 'description' and 'valid' keys."""
        for key, value in MASS_STATUS_DICT.items():
            assert 'description' in value, f"Key '{key}' missing 'description' field"
            assert 'valid' in value, f"Key '{key}' missing 'valid' field"

    def test_mass_status_dict_descriptions_are_strings(self):
        """Test that all descriptions are strings."""
        for key, value in MASS_STATUS_DICT.items():
            assert isinstance(value['description'], str), f"Key '{key}' has non-string description"

    def test_mass_status_dict_valid_are_booleans(self):
        """Test that all valid fields are booleans."""
        for key, value in MASS_STATUS_DICT.items():
            assert isinstance(value['valid'], bool), f"Key '{key}' has non-boolean valid field"

    def test_mass_status_dict_valid_statuses_count(self):
        """Test that there are exactly 5 valid statuses."""
        valid_count = sum(1 for value in MASS_STATUS_DICT.values() if value['valid'])
        assert valid_count == 5

    def test_mass_status_dict_invalid_statuses_count(self):
        """Test that there are exactly 5 invalid statuses."""
        invalid_count = sum(1 for value in MASS_STATUS_DICT.values() if not value['valid'])
        assert invalid_count == 5


class TestOtherConstants:
    """Tests for other constants in the constants module."""

    def test_spice_store_log_name_exists(self):
        """Test that SPICE_STORE_LOG_NAME constant exists and has correct value."""
        assert SPICE_STORE_LOG_NAME == 'cdds_store_spice.log'

    def test_spice_store_memory_exists(self):
        """Test that SPICE_STORE_MEMORY constant exists and has correct value."""
        assert SPICE_STORE_MEMORY == '1G'

    def test_spice_store_queue_exists(self):
        """Test that SPICE_STORE_QUEUE constant exists and has correct value."""
        assert SPICE_STORE_QUEUE == 'normal'

    def test_spice_store_script_name_exists(self):
        """Test that SPICE_STORE_SCRIPT_NAME constant exists and has correct value."""
        assert SPICE_STORE_SCRIPT_NAME == 'cdds_store_spice.sh'

    def test_spice_store_walltime_exists(self):
        """Test that SPICE_STORE_WALLTIME constant exists and has correct value."""
        assert SPICE_STORE_WALLTIME == '06:00:00'

    def test_store_command_exists(self):
        """Test that STORE_COMMAND constant exists and has correct value."""
        assert STORE_COMMAND == 'cdds_store {args}'

    def test_superseded_info_file_str_exists(self):
        """Test that SUPERSEDED_INFO_FILE_STR constant exists and has correct value."""
        assert SUPERSEDED_INFO_FILE_STR == '{mip_table_id}_{variable_id}_superseded.log'

    def test_variable_output_subpath_facet_string_exists(self):
        """Test that VARIABLE_OUTPUT_SUBPATH_FACET_STRING constant exists and has correct value."""
        assert VARIABLE_OUTPUT_SUBPATH_FACET_STRING == 'stream_id|mip_table_id|variable_id'

    def test_all_string_constants_are_strings(self):
        """Test that all string constants are indeed strings."""
        assert isinstance(SPICE_STORE_LOG_NAME, str)
        assert isinstance(SPICE_STORE_MEMORY, str)
        assert isinstance(SPICE_STORE_QUEUE, str)
        assert isinstance(SPICE_STORE_SCRIPT_NAME, str)
        assert isinstance(SPICE_STORE_WALLTIME, str)
        assert isinstance(STORE_COMMAND, str)
        assert isinstance(SUPERSEDED_INFO_FILE_STR, str)
        assert isinstance(VARIABLE_OUTPUT_SUBPATH_FACET_STRING, str)


class TestNoDataToArchiveError:
    """Tests for NoDataToArchiveError exception."""

    def test_no_data_to_archive_error_exists(self):
        """Test that NoDataToArchiveError class exists."""
        assert NoDataToArchiveError is not None

    def test_no_data_to_archive_error_is_exception(self):
        """Test that NoDataToArchiveError is an Exception subclass."""
        assert issubclass(NoDataToArchiveError, Exception)

    def test_no_data_to_archive_error_can_be_raised(self):
        """Test that NoDataToArchiveError can be raised."""
        with pytest.raises(NoDataToArchiveError):
            raise NoDataToArchiveError()

    def test_no_data_to_archive_error_can_be_raised_with_message(self):
        """Test that NoDataToArchiveError can be raised with a custom message."""
        error_message = "No data available to archive"
        with pytest.raises(NoDataToArchiveError, match=error_message):
            raise NoDataToArchiveError(error_message)

    def test_no_data_to_archive_error_can_be_caught(self):
        """Test that NoDataToArchiveError can be caught and handled."""
        try:
            raise NoDataToArchiveError("Test error")
        except NoDataToArchiveError as e:
            assert str(e) == "Test error"
        else:
            pytest.fail("NoDataToArchiveError was not caught")

    def test_no_data_to_archive_error_message_preservation(self):
        """Test that error message is preserved when raising NoDataToArchiveError."""
        error_message = "Custom error message for testing"
        error = NoDataToArchiveError(error_message)
        assert str(error) == error_message

    def test_no_data_to_archive_error_can_be_caught_as_exception(self):
        """Test that NoDataToArchiveError can be caught as a generic Exception."""
        caught = False
        try:
            raise NoDataToArchiveError("Test")
        except Exception as e:
            caught = True
            assert isinstance(e, NoDataToArchiveError)
        assert caught, "Exception was not caught"
