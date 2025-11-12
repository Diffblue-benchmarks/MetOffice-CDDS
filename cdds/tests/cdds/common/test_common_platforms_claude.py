# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
from unittest.mock import patch
from cdds.common.platforms import whereami, Facility


class TestWhereami:
    """Tests for whereami function"""

    def test_jasmin_domain_exact_match(self):
        """Test that a domain ending with .ac.uk returns JASMIN facility"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='server.jasmin.ac.uk'):
            result = whereami()
            assert result == Facility.JASMIN

    def test_jasmin_domain_subdomain(self):
        """Test that a subdomain of .ac.uk returns JASMIN facility"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='host.sub.domain.ac.uk'):
            result = whereami()
            assert result == Facility.JASMIN

    def test_jasmin_domain_simple_ac_uk(self):
        """Test that a simple .ac.uk domain returns JASMIN facility"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='example.ac.uk'):
            result = whereami()
            assert result == Facility.JASMIN

    def test_met_office_domain_com(self):
        """Test that a .com domain returns MET_OFFICE facility"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='server.metoffice.com'):
            result = whereami()
            assert result == Facility.MET_OFFICE

    def test_met_office_domain_gov_uk(self):
        """Test that a .gov.uk domain returns MET_OFFICE facility"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='server.metoffice.gov.uk'):
            result = whereami()
            assert result == Facility.MET_OFFICE

    def test_met_office_localhost(self):
        """Test that localhost returns MET_OFFICE facility"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='localhost'):
            result = whereami()
            assert result == Facility.MET_OFFICE

    def test_met_office_plain_hostname(self):
        """Test that a plain hostname without domain returns MET_OFFICE facility"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='mycomputer'):
            result = whereami()
            assert result == Facility.MET_OFFICE

    def test_met_office_empty_string(self):
        """Test that an empty hostname returns MET_OFFICE facility"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value=''):
            result = whereami()
            assert result == Facility.MET_OFFICE

    def test_met_office_partial_ac_uk_match(self):
        """Test that a domain containing but not ending with .ac.uk returns MET_OFFICE"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='server.ac.uk.example.com'):
            result = whereami()
            assert result == Facility.MET_OFFICE

    def test_jasmin_domain_case_sensitive(self):
        """Test that domain matching is case-sensitive (lowercase .ac.uk works)"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='server.AC.UK'):
            result = whereami()
            # Python's endswith is case-sensitive, so 'AC.UK' != '.ac.uk'
            assert result == Facility.MET_OFFICE

    def test_jasmin_domain_with_port(self):
        """Test domain with port number (though getfqdn shouldn't return ports)"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='server.jasmin.ac.uk:8080'):
            result = whereami()
            # The domain ends with ':8080' not '.ac.uk', so should return MET_OFFICE
            assert result == Facility.MET_OFFICE

    def test_met_office_similar_domain(self):
        """Test that a domain similar to .ac.uk but different returns MET_OFFICE"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='server.ac.ukr'):
            result = whereami()
            assert result == Facility.MET_OFFICE

    def test_met_office_org_uk(self):
        """Test that .org.uk domain returns MET_OFFICE facility"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='server.example.org.uk'):
            result = whereami()
            assert result == Facility.MET_OFFICE

    def test_met_office_co_uk(self):
        """Test that .co.uk domain returns MET_OFFICE facility"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='server.example.co.uk'):
            result = whereami()
            assert result == Facility.MET_OFFICE

    def test_jasmin_domain_long_subdomain(self):
        """Test that a long subdomain chain ending with .ac.uk returns JASMIN"""
        with patch('cdds.common.platforms.socket.getfqdn', return_value='a.b.c.d.e.f.g.ac.uk'):
            result = whereami()
            assert result == Facility.JASMIN


class TestFacilityEnum:
    """Tests for the Facility enum"""

    def test_facility_jasmin_value(self):
        """Test that JASMIN facility has the expected value"""
        assert Facility.JASMIN.value == ('Jasmin',)

    def test_facility_met_office_value(self):
        """Test that MET_OFFICE facility has the expected value"""
        assert Facility.MET_OFFICE.value == 'Met Office'

    def test_facility_enum_members(self):
        """Test that Facility enum has exactly two members"""
        assert len(Facility) == 2
        assert Facility.JASMIN in Facility
        assert Facility.MET_OFFICE in Facility

    def test_facility_enum_names(self):
        """Test that Facility enum member names are correct"""
        assert 'JASMIN' in [f.name for f in Facility]
        assert 'MET_OFFICE' in [f.name for f in Facility]
