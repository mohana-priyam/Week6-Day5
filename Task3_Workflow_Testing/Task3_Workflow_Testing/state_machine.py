class InvalidTransitionError(Exception):
    pass

ALLOWED_TRANSITIONS = {
    "DRAFT": {"APPROVED", "REJECTED"},
    "APPROVED": {"SENT"},
    "REJECTED": set(),
    "SENT": set(),
}

def transition_state(current_state, new_state):
    current_state = current_state.upper()
    new_state = new_state.upper()

    if current_state not in ALLOWED_TRANSITIONS:
        raise InvalidTransitionError(
            f"Unknown current state: {current_state}"
        )

    if new_state not in ALLOWED_TRANSITIONS[current_state]:
        raise InvalidTransitionError(
            f"Transition from {current_state} to {new_state} is not allowed"
        )

    return new_state
