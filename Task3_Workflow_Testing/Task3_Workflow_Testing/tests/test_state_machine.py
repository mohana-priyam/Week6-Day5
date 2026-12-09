import pytest

from state_machine import (
    transition_state,
    InvalidTransitionError
)


def test_draft_can_be_approved():
    assert transition_state("DRAFT", "APPROVED") == "APPROVED"


def test_draft_can_be_rejected():
    assert transition_state("DRAFT", "REJECTED") == "REJECTED"


def test_approved_can_be_sent():
    assert transition_state("APPROVED", "SENT") == "SENT"


def test_draft_cannot_be_sent_directly():
    with pytest.raises(InvalidTransitionError):
        transition_state("DRAFT", "SENT")


def test_rejected_draft_cannot_be_approved():
    with pytest.raises(InvalidTransitionError):
        transition_state("REJECTED", "APPROVED")


def test_sent_draft_cannot_be_changed():
    with pytest.raises(InvalidTransitionError):
        transition_state("SENT", "DRAFT")


def test_unknown_state_is_rejected():
    with pytest.raises(InvalidTransitionError):
        transition_state("UNKNOWN", "APPROVED")

