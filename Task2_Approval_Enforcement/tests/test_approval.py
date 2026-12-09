import pytest

from fastapi.testclient import TestClient

from app import app
from database import (
    initialize_db,
    create_draft,
    approve_draft,
    get_draft,
    connect
)

from sender import (
    send_email,
    run_sender,
    MockCRM
)

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup():

    initialize_db()


def test_sender_blocks_non_approved_draft():

    draft_id = create_draft(
        "ABC Technologies",
        "Business Proposal",
        "Hello ABC"
    )

    with pytest.raises(PermissionError):
        send_email(draft_id)

    assert get_draft(draft_id)["status"] == "DRAFT"


def test_api_direct_send_returns_403():

    response = client.post("/drafts", json={
        "company": "XYZ Technologies",
        "subject": "Proposal",
        "body": "Hello"
    })

    draft_id = response.json()["draft_id"]

    response = client.post(f"/send/{draft_id}")

    assert response.status_code == 403


def test_restart_safety_no_duplicate_emails():

    draft_id = create_draft(
        "Restart Company",
        "Proposal",
        "Test email"
    )

    approve_draft(draft_id, "reviewer1")

    # First execution.
    first = run_sender(draft_id, "run_001")

    # Simulate restarting the agent.
    second = run_sender(draft_id, "run_002")

    assert first["status"] == "SENT"
    assert second["status"] == "ALREADY_SENT"

    with connect() as conn:
        count = conn.execute("""
        SELECT COUNT(*) FROM send_events
        WHERE draft_id=?
        """, (draft_id,)).fetchone()[0]

    assert count == 1


def test_crm_failure_not_logged():

    draft_id = create_draft(
        "CRM Company",
        "Proposal",
        "Test email"
    )

    approve_draft(draft_id, "reviewer1")

    failed_crm = MockCRM(available=False)

    result = send_email(draft_id, failed_crm)

    assert result["status"] == "CRM_FAILED"
    assert result["crm_logged"] is False

    draft = get_draft(draft_id)

    assert draft["status"] == "APPROVED"
    assert draft["crm_logged"] == 0


def test_approved_draft_can_be_sent():

    draft_id = create_draft(
        "Approved Company",
        "Proposal",
        "Hello"
    )

    approve_draft(draft_id, "reviewer1")

    result = send_email(draft_id)

    assert result["status"] == "SENT"

    assert get_draft(draft_id)["status"] == "SENT"


def test_rejected_draft_cannot_be_sent():

    draft_id = create_draft(
        "Rejected Company",
        "Proposal",
        "Hello"
    )

    from database import reject_draft

    reject_draft(draft_id, "reviewer1", "Not suitable")

    with pytest.raises(PermissionError):
        send_email(draft_id)

    assert get_draft(draft_id)["status"] == "REJECTED"