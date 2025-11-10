# (C) British Crown Copyright 2022-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.common.platforms module.
"""
import pytest
from unittest.mock import patch

from cdds.common.platforms import Facility, whereami


class TestFacilityEnum:
    """Tests for Facility enum."""

    def test_facility_jasmin_exists(self):
        """Test that JASMIN facility exists in enum."""
        assert hasattr(Facility, 'JASMIN')
        assert Facility.JASMIN is not None

    def test_facility_met_office_exists(self):
        """Test that MET_OFFICE facility exists in enum."""
        assert hasattr(Facility, 'MET_OFFICE')
        assert Facility.MET_OFFICE is not None

    def test_facility_jasmin_value(self):
        """Test JASMIN facility value."""
        # The value is a tuple with one element
        assert Facility.JASMIN.value == ('Jasmin',)

    def test_facility_met_office_value(self):
        """Test MET_OFFICE facility value."""
        assert Facility.MET_OFFICE.value == 'Met Office'

    def test_facility_enum_members_count(self):
        """Test that there are exactly two facility members."""
        assert len(list(Facility)) == 2

    def test_facility_equality(self):
        """Test that enum members are comparable."""
        assert Facility.JASMIN == Facility.JASMIN
        assert Facility.MET_OFFICE == Facility.MET_OFFICE
        assert Facility.JASMIN != Facility.MET_OFFICE


class TestWhereamiFunction:
    """Tests for whereami function."""

    @patch('cdds.common.platforms.socket.getfqdn')
    def test_whereami_jasmin_domain(self, mock_getfqdn):
        """Test whereami returns JASMIN for .ac.uk domain."""
        mock_getfqdn.return_value = 'host.jasmin.ac.uk'

        result = whereami()

        assert result == Facility.JASMIN
        mock_getfqdn.assert_called_once()

    @patch('cdds.common.platforms.socket.getfqdn')
    def test_whereami_jasmin_subdomain(self, mock_getfqdn):
        """Test whereami returns JASMIN for subdomain ending in .ac.uk."""
        mock_getfqdn.return_value = 'sci1.jasmin.ac.uk'

        result = whereami()

        assert result == Facility.JASMIN

    @patch('cdds.common.platforms.socket.getfqdn')
    def test_whereami_met_office_domain(self, mock_getfqdn):
        """Test whereami returns MET_OFFICE for non-JASMIN domain."""
        mock_getfqdn.return_value = 'host.metoffice.gov.uk'

        result = whereami()

        assert result == Facility.MET_OFFICE

    @patch('cdds.common.platforms.socket.getfqdn')
    def test_whereami_generic_domain(self, mock_getfqdn):
        """Test whereami returns MET_OFFICE for generic domain."""
        mock_getfqdn.return_value = 'localhost.localdomain'

        result = whereami()

        assert result == Facility.MET_OFFICE

    @patch('cdds.common.platforms.socket.getfqdn')
    def test_whereami_empty_domain(self, mock_getfqdn):
        """Test whereami returns MET_OFFICE for empty domain."""
        mock_getfqdn.return_value = ''

        result = whereami()

        assert result == Facility.MET_OFFICE

    @patch('cdds.common.platforms.socket.getfqdn')
    def test_whereami_simple_hostname(self, mock_getfqdn):
        """Test whereami returns MET_OFFICE for simple hostname without domain."""
        mock_getfqdn.return_value = 'localhost'

        result = whereami()

        assert result == Facility.MET_OFFICE

    @patch('cdds.common.platforms.socket.getfqdn')
    def test_whereami_ac_uk_in_middle(self, mock_getfqdn):
        """Test that .ac.uk must be at the end to be JASMIN."""
        # This should be MET_OFFICE because .ac.uk is not at the end
        mock_getfqdn.return_value = 'host.ac.uk.example.com'

        result = whereami()

        assert result == Facility.MET_OFFICE

    @patch('cdds.common.platforms.socket.getfqdn')
    def test_whereami_case_sensitive(self, mock_getfqdn):
        """Test that domain checking is case-sensitive."""
        # .ac.uk is lowercase in JASMIN_URL_IDS
        mock_getfqdn.return_value = 'host.AC.UK'

        result = whereami()

        # Should be MET_OFFICE because case doesn't match
        assert result == Facility.MET_OFFICE

    @patch('cdds.common.platforms.socket.getfqdn')
    def test_whereami_multiple_jasmin_patterns(self, mock_getfqdn):
        """Test various JASMIN-like domains."""
        jasmin_domains = [
            'sci1.jasmin.ac.uk',
            'sci2.jasmin.ac.uk',
            'login1.jasmin.ac.uk',
            'hostname.ac.uk',
        ]

        for domain in jasmin_domains:
            mock_getfqdn.return_value = domain
            result = whereami()
            assert result == Facility.JASMIN, f"Failed for domain: {domain}"

    @patch('cdds.common.platforms.socket.getfqdn')
    def test_whereami_multiple_non_jasmin_patterns(self, mock_getfqdn):
        """Test various non-JASMIN domains."""
        non_jasmin_domains = [
            'host.metoffice.gov.uk',
            'server.example.com',
            'localhost',
            '192.168.1.1',
            'host.ac.ukexample.com',  # .ac.uk not at end
        ]

        for domain in non_jasmin_domains:
            mock_getfqdn.return_value = domain
            result = whereami()
            assert result == Facility.MET_OFFICE, f"Failed for domain: {domain}"
