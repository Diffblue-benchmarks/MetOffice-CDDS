# (C) British Crown Copyright 2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.deprecated.transfer.state module.
"""
import pytest

from cdds.deprecated.transfer import state


class TestMakeState:
    """Tests for the make_state function."""

    def test_make_state_embargoed(self):
        """Test creating an embargoed state."""
        s = state.make_state("embargoed")
        assert isinstance(s, state.Embargoed)
        assert s.name() == "embargoed"

    def test_make_state_available(self):
        """Test creating an available state."""
        s = state.make_state("available")
        assert isinstance(s, state.Available)
        assert s.name() == "available"

    def test_make_state_withdrawn(self):
        """Test creating a withdrawn state."""
        s = state.make_state("withdrawn")
        assert isinstance(s, state.Withdrawn)
        assert s.name() == "withdrawn"

    def test_make_state_superseded(self):
        """Test creating a superseded state."""
        s = state.make_state("superseded")
        assert isinstance(s, state.Superseded)
        assert s.name() == "superseded"

    def test_make_state_invalid(self):
        """Test that invalid state name raises ValueError."""
        with pytest.raises(ValueError, match="Unknown state invalid_state"):
            state.make_state("invalid_state")

    def test_make_state_empty_string(self):
        """Test that empty string raises ValueError."""
        with pytest.raises(ValueError, match="Unknown state"):
            state.make_state("")

    def test_make_state_case_sensitive(self):
        """Test that state names are case-sensitive."""
        with pytest.raises(ValueError, match="Unknown state EMBARGOED"):
            state.make_state("EMBARGOED")

    def test_make_state_returns_new_instance(self):
        """Test that make_state returns a new instance each time."""
        s1 = state.make_state("available")
        s2 = state.make_state("available")
        # They should be equal but not the same object
        assert s1 == s2
        assert s1 is not s2


class TestKnownStates:
    """Tests for the known_states function."""

    def test_known_states_returns_list(self):
        """Test that known_states returns a list."""
        states = state.known_states()
        assert isinstance(states, list)

    def test_known_states_contains_all_states(self):
        """Test that known_states contains all expected states."""
        states = state.known_states()
        assert "embargoed" in states
        assert "available" in states
        assert "withdrawn" in states
        assert "superseded" in states

    def test_known_states_has_correct_length(self):
        """Test that known_states returns exactly 4 states."""
        states = state.known_states()
        assert len(states) == 4

    def test_known_states_matches_constants(self):
        """Test that known_states matches KNOWN constant."""
        states = state.known_states()
        assert states == state.KNOWN


class TestEmbargoedState:
    """Tests for the Embargoed state class."""

    def test_embargoed_name(self):
        """Test that embargoed state has correct name."""
        s = state.Embargoed()
        assert s.name() == "embargoed"

    def test_embargoed_can_be_put(self):
        """Test that datasets can be put in embargoed state."""
        s = state.Embargoed()
        assert s.can_be_put() is True

    def test_embargoed_inform(self):
        """Test that we don't inform BADC about embargoed transitions."""
        s = state.Embargoed()
        assert s.inform() is False

    def test_embargoed_mass_dir(self):
        """Test that mass_dir returns correct directory name."""
        s = state.Embargoed()
        assert s.mass_dir() == "embargoed"

    def test_embargoed_cannot_come_from_any_state(self):
        """Test that embargoed cannot be transitioned to from any state."""
        embargoed = state.Embargoed()
        available = state.Available()
        withdrawn = state.Withdrawn()
        superseded = state.Superseded()
        another_embargoed = state.Embargoed()

        assert embargoed.can_come_from(available) is False
        assert embargoed.can_come_from(withdrawn) is False
        assert embargoed.can_come_from(superseded) is False
        assert embargoed.can_come_from(another_embargoed) is False

    def test_embargoed_can_move_to_available(self):
        """Test that embargoed can transition to available."""
        embargoed = state.Embargoed()
        available = state.Available()
        assert embargoed.can_move_to(available) is True

    def test_embargoed_cannot_move_to_withdrawn_directly(self):
        """Test that embargoed cannot transition directly to withdrawn."""
        embargoed = state.Embargoed()
        withdrawn = state.Withdrawn()
        assert embargoed.can_move_to(withdrawn) is False

    def test_embargoed_cannot_move_to_superseded_directly(self):
        """Test that embargoed cannot transition directly to superseded."""
        embargoed = state.Embargoed()
        superseded = state.Superseded()
        assert embargoed.can_move_to(superseded) is False

    def test_embargoed_str(self):
        """Test string representation of embargoed state."""
        s = state.Embargoed()
        assert str(s) == "embargoed"

    def test_embargoed_equality(self):
        """Test equality comparison between embargoed states."""
        s1 = state.Embargoed()
        s2 = state.Embargoed()
        assert s1 == s2

    def test_embargoed_inequality_with_other_states(self):
        """Test inequality with other state types."""
        embargoed = state.Embargoed()
        available = state.Available()
        assert embargoed != available

    def test_embargoed_inequality_with_non_state(self):
        """Test inequality with non-state objects."""
        s = state.Embargoed()
        assert s != "embargoed"
        assert s != None
        assert s != 42


class TestAvailableState:
    """Tests for the Available state class."""

    def test_available_name(self):
        """Test that available state has correct name."""
        s = state.Available()
        assert s.name() == "available"

    def test_available_cannot_be_put(self):
        """Test that datasets cannot be put in available state."""
        s = state.Available()
        assert s.can_be_put() is False

    def test_available_inform(self):
        """Test that we inform BADC about available transitions."""
        s = state.Available()
        assert s.inform() is True

    def test_available_mass_dir(self):
        """Test that mass_dir returns correct directory name."""
        s = state.Available()
        assert s.mass_dir() == "available"

    def test_available_can_come_from_embargoed(self):
        """Test that available can be transitioned to from embargoed."""
        available = state.Available()
        embargoed = state.Embargoed()
        assert available.can_come_from(embargoed) is True

    def test_available_can_come_from_withdrawn(self):
        """Test that available can be transitioned to from withdrawn."""
        available = state.Available()
        withdrawn = state.Withdrawn()
        assert available.can_come_from(withdrawn) is True

    def test_available_cannot_come_from_superseded(self):
        """Test that available cannot be transitioned to from superseded."""
        available = state.Available()
        superseded = state.Superseded()
        assert available.can_come_from(superseded) is False

    def test_available_cannot_come_from_available(self):
        """Test that available cannot be transitioned to from available."""
        available1 = state.Available()
        available2 = state.Available()
        assert available1.can_come_from(available2) is False

    def test_available_can_move_to_withdrawn(self):
        """Test that available can transition to withdrawn."""
        available = state.Available()
        withdrawn = state.Withdrawn()
        assert available.can_move_to(withdrawn) is True

    def test_available_can_move_to_superseded(self):
        """Test that available can transition to superseded."""
        available = state.Available()
        superseded = state.Superseded()
        assert available.can_move_to(superseded) is True

    def test_available_cannot_move_to_embargoed(self):
        """Test that available cannot transition to embargoed."""
        available = state.Available()
        embargoed = state.Embargoed()
        assert available.can_move_to(embargoed) is False

    def test_available_str(self):
        """Test string representation of available state."""
        s = state.Available()
        assert str(s) == "available"

    def test_available_equality(self):
        """Test equality comparison between available states."""
        s1 = state.Available()
        s2 = state.Available()
        assert s1 == s2

    def test_available_inequality_with_other_states(self):
        """Test inequality with other state types."""
        available = state.Available()
        embargoed = state.Embargoed()
        assert available != embargoed


class TestWithdrawnState:
    """Tests for the Withdrawn state class."""

    def test_withdrawn_name(self):
        """Test that withdrawn state has correct name."""
        s = state.Withdrawn()
        assert s.name() == "withdrawn"

    def test_withdrawn_cannot_be_put(self):
        """Test that datasets cannot be put in withdrawn state."""
        s = state.Withdrawn()
        assert s.can_be_put() is False

    def test_withdrawn_inform(self):
        """Test that we inform BADC about withdrawn transitions."""
        s = state.Withdrawn()
        assert s.inform() is True

    def test_withdrawn_mass_dir(self):
        """Test that mass_dir returns correct directory name."""
        s = state.Withdrawn()
        assert s.mass_dir() == "withdrawn"

    def test_withdrawn_can_come_from_available(self):
        """Test that withdrawn can be transitioned to from available."""
        withdrawn = state.Withdrawn()
        available = state.Available()
        assert withdrawn.can_come_from(available) is True

    def test_withdrawn_can_come_from_superseded(self):
        """Test that withdrawn can be transitioned to from superseded."""
        withdrawn = state.Withdrawn()
        superseded = state.Superseded()
        assert withdrawn.can_come_from(superseded) is True

    def test_withdrawn_cannot_come_from_embargoed(self):
        """Test that withdrawn cannot be transitioned to from embargoed."""
        withdrawn = state.Withdrawn()
        embargoed = state.Embargoed()
        assert withdrawn.can_come_from(embargoed) is False

    def test_withdrawn_cannot_come_from_withdrawn(self):
        """Test that withdrawn cannot be transitioned to from withdrawn."""
        withdrawn1 = state.Withdrawn()
        withdrawn2 = state.Withdrawn()
        assert withdrawn1.can_come_from(withdrawn2) is False

    def test_withdrawn_can_move_to_available(self):
        """Test that withdrawn can transition back to available."""
        withdrawn = state.Withdrawn()
        available = state.Available()
        assert withdrawn.can_move_to(available) is True

    def test_withdrawn_cannot_move_to_embargoed(self):
        """Test that withdrawn cannot transition to embargoed."""
        withdrawn = state.Withdrawn()
        embargoed = state.Embargoed()
        assert withdrawn.can_move_to(embargoed) is False

    def test_withdrawn_cannot_move_to_superseded(self):
        """Test that withdrawn cannot transition to superseded."""
        withdrawn = state.Withdrawn()
        superseded = state.Superseded()
        assert withdrawn.can_move_to(superseded) is False

    def test_withdrawn_str(self):
        """Test string representation of withdrawn state."""
        s = state.Withdrawn()
        assert str(s) == "withdrawn"

    def test_withdrawn_equality(self):
        """Test equality comparison between withdrawn states."""
        s1 = state.Withdrawn()
        s2 = state.Withdrawn()
        assert s1 == s2

    def test_withdrawn_inequality_with_other_states(self):
        """Test inequality with other state types."""
        withdrawn = state.Withdrawn()
        available = state.Available()
        assert withdrawn != available


class TestSupersededState:
    """Tests for the Superseded state class."""

    def test_superseded_name(self):
        """Test that superseded state has correct name."""
        s = state.Superseded()
        assert s.name() == "superseded"

    def test_superseded_cannot_be_put(self):
        """Test that datasets cannot be put in superseded state."""
        s = state.Superseded()
        assert s.can_be_put() is False

    def test_superseded_inform(self):
        """Test that we don't inform BADC about superseded transitions."""
        s = state.Superseded()
        assert s.inform() is False

    def test_superseded_mass_dir(self):
        """Test that mass_dir returns correct directory name."""
        s = state.Superseded()
        assert s.mass_dir() == "superseded"

    def test_superseded_can_come_from_available(self):
        """Test that superseded can be transitioned to from available."""
        superseded = state.Superseded()
        available = state.Available()
        assert superseded.can_come_from(available) is True

    def test_superseded_cannot_come_from_embargoed(self):
        """Test that superseded cannot be transitioned to from embargoed."""
        superseded = state.Superseded()
        embargoed = state.Embargoed()
        assert superseded.can_come_from(embargoed) is False

    def test_superseded_cannot_come_from_withdrawn(self):
        """Test that superseded cannot be transitioned to from withdrawn."""
        superseded = state.Superseded()
        withdrawn = state.Withdrawn()
        assert superseded.can_come_from(withdrawn) is False

    def test_superseded_cannot_come_from_superseded(self):
        """Test that superseded cannot be transitioned to from superseded."""
        superseded1 = state.Superseded()
        superseded2 = state.Superseded()
        assert superseded1.can_come_from(superseded2) is False

    def test_superseded_can_move_to_withdrawn(self):
        """Test that superseded can transition to withdrawn."""
        superseded = state.Superseded()
        withdrawn = state.Withdrawn()
        assert superseded.can_move_to(withdrawn) is True

    def test_superseded_cannot_move_to_embargoed(self):
        """Test that superseded cannot transition to embargoed."""
        superseded = state.Superseded()
        embargoed = state.Embargoed()
        assert superseded.can_move_to(embargoed) is False

    def test_superseded_cannot_move_to_available(self):
        """Test that superseded cannot transition to available."""
        superseded = state.Superseded()
        available = state.Available()
        assert superseded.can_move_to(available) is False

    def test_superseded_str(self):
        """Test string representation of superseded state."""
        s = state.Superseded()
        assert str(s) == "superseded"

    def test_superseded_equality(self):
        """Test equality comparison between superseded states."""
        s1 = state.Superseded()
        s2 = state.Superseded()
        assert s1 == s2

    def test_superseded_inequality_with_other_states(self):
        """Test inequality with other state types."""
        superseded = state.Superseded()
        available = state.Available()
        assert superseded != available


class TestStateTransitions:
    """Tests for valid state transitions across all states."""

    def test_embargoed_to_available(self):
        """Test transition from embargoed to available is valid."""
        embargoed = state.Embargoed()
        available = state.Available()
        assert embargoed.can_move_to(available) is True
        assert available.can_come_from(embargoed) is True

    def test_available_to_withdrawn(self):
        """Test transition from available to withdrawn is valid."""
        available = state.Available()
        withdrawn = state.Withdrawn()
        assert available.can_move_to(withdrawn) is True
        assert withdrawn.can_come_from(available) is True

    def test_available_to_superseded(self):
        """Test transition from available to superseded is valid."""
        available = state.Available()
        superseded = state.Superseded()
        assert available.can_move_to(superseded) is True
        assert superseded.can_come_from(available) is True

    def test_withdrawn_to_available(self):
        """Test transition from withdrawn to available is valid."""
        withdrawn = state.Withdrawn()
        available = state.Available()
        assert withdrawn.can_move_to(available) is True
        assert available.can_come_from(withdrawn) is True

    def test_superseded_to_withdrawn(self):
        """Test transition from superseded to withdrawn is valid."""
        superseded = state.Superseded()
        withdrawn = state.Withdrawn()
        assert superseded.can_move_to(withdrawn) is True
        assert withdrawn.can_come_from(superseded) is True

    def test_embargoed_to_withdrawn_invalid(self):
        """Test that embargoed cannot transition directly to withdrawn."""
        embargoed = state.Embargoed()
        withdrawn = state.Withdrawn()
        assert embargoed.can_move_to(withdrawn) is False
        assert withdrawn.can_come_from(embargoed) is False

    def test_embargoed_to_superseded_invalid(self):
        """Test that embargoed cannot transition directly to superseded."""
        embargoed = state.Embargoed()
        superseded = state.Superseded()
        assert embargoed.can_move_to(superseded) is False
        assert superseded.can_come_from(embargoed) is False

    def test_all_states_cannot_transition_to_embargoed(self):
        """Test that no state can transition to embargoed."""
        embargoed = state.Embargoed()
        available = state.Available()
        withdrawn = state.Withdrawn()
        superseded = state.Superseded()
        another_embargoed = state.Embargoed()

        assert available.can_move_to(embargoed) is False
        assert withdrawn.can_move_to(embargoed) is False
        assert superseded.can_move_to(embargoed) is False
        assert another_embargoed.can_move_to(embargoed) is False


class TestStateEquality:
    """Tests for state equality and inequality operations."""

    def test_same_state_type_equal(self):
        """Test that two instances of same state type are equal."""
        assert state.Embargoed() == state.Embargoed()
        assert state.Available() == state.Available()
        assert state.Withdrawn() == state.Withdrawn()
        assert state.Superseded() == state.Superseded()

    def test_different_state_types_not_equal(self):
        """Test that different state types are not equal."""
        embargoed = state.Embargoed()
        available = state.Available()
        withdrawn = state.Withdrawn()
        superseded = state.Superseded()

        assert embargoed != available
        assert embargoed != withdrawn
        assert embargoed != superseded
        assert available != withdrawn
        assert available != superseded
        assert withdrawn != superseded

    def test_state_not_equal_to_string(self):
        """Test that states are not equal to their string names."""
        assert state.Embargoed() != "embargoed"
        assert state.Available() != "available"
        assert state.Withdrawn() != "withdrawn"
        assert state.Superseded() != "superseded"

    def test_state_not_equal_to_none(self):
        """Test that states are not equal to None."""
        assert state.Embargoed() != None
        assert state.Available() != None
        assert state.Withdrawn() != None
        assert state.Superseded() != None

    def test_state_not_equal_to_other_types(self):
        """Test that states are not equal to other object types."""
        s = state.Available()
        assert s != 42
        assert s != []
        assert s != {}
        assert s != object()

    def test_ne_operator_inverse_of_eq(self):
        """Test that != operator is the inverse of ==."""
        s1 = state.Available()
        s2 = state.Available()
        s3 = state.Withdrawn()

        # Same type: not (equal) should be false
        assert not (s1 != s2)

        # Different type: not (not equal) should be false
        assert not (not (s1 != s3))


class TestStateConstants:
    """Tests for state module constants."""

    def test_embargoed_constant(self):
        """Test EMBARGOED constant value."""
        assert state.EMBARGOED == "embargoed"

    def test_available_constant(self):
        """Test AVAILABLE constant value."""
        assert state.AVAILABLE == "available"

    def test_withdrawn_constant(self):
        """Test WITHDRAWN constant value."""
        assert state.WITHDRAWN == "withdrawn"

    def test_superseded_constant(self):
        """Test SUPERSEDED constant value."""
        assert state.SUPERSEDED == "superseded"

    def test_known_constant(self):
        """Test KNOWN constant contains all states."""
        assert state.KNOWN == ["embargoed", "available", "withdrawn", "superseded"]


class TestStateProperties:
    """Tests for specific combinations of state properties."""

    def test_can_be_put_states(self):
        """Test which states allow datasets to be put to MASS."""
        # Only embargoed can be put
        assert state.Embargoed().can_be_put() is True
        assert state.Available().can_be_put() is False
        assert state.Withdrawn().can_be_put() is False
        assert state.Superseded().can_be_put() is False

    def test_inform_states(self):
        """Test which states require BADC notification."""
        # Available and withdrawn require notification
        assert state.Embargoed().inform() is False
        assert state.Available().inform() is True
        assert state.Withdrawn().inform() is True
        assert state.Superseded().inform() is False

    def test_all_states_have_mass_dir(self):
        """Test that all states have a mass_dir equal to their name."""
        assert state.Embargoed().mass_dir() == state.Embargoed().name()
        assert state.Available().mass_dir() == state.Available().name()
        assert state.Withdrawn().mass_dir() == state.Withdrawn().name()
        assert state.Superseded().mass_dir() == state.Superseded().name()

    def test_state_transitions_are_symmetric(self):
        """Test that can_move_to and can_come_from are symmetric."""
        embargoed = state.Embargoed()
        available = state.Available()
        withdrawn = state.Withdrawn()
        superseded = state.Superseded()

        # Test symmetry for all state pairs
        states = [embargoed, available, withdrawn, superseded]
        for s1 in states:
            for s2 in states:
                assert s1.can_move_to(s2) == s2.can_come_from(s1), \
                    f"Symmetry broken: {s1.name()} -> {s2.name()}"
