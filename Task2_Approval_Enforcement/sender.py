import sqlite3
from database import connect, get_draft


class CRMUnavailable(Exception):
    pass


class MockCRM:

    def __init__(self, available=True):
        self.available = available

    def log_email(self, draft_id):

        if not self.available:
            raise CRMUnavailable("Mock CRM is down")

        return True


def send_email(draft_id, crm=None):

    crm = crm or MockCRM()

    draft = get_draft(draft_id)

    if not draft:
        raise ValueError("Draft not found")

    with connect() as conn:

        existing = conn.execute("""
        SELECT id FROM send_events WHERE draft_id=?
        """, (draft_id,)).fetchone()

        if existing:
            return {
                "status": "ALREADY_SENT",
                "draft_id": draft_id
            }

    if draft["status"] != "APPROVED":
        raise PermissionError("403: Draft is not approved")

    with connect() as conn:

        try:
            crm.log_email(draft_id)

        except CRMUnavailable:
            return {
                "status": "CRM_FAILED",
                "draft_id": draft_id,
                "crm_logged": False
            }

        conn.execute("""
        UPDATE drafts
        SET status='SENT', crm_logged=1
        WHERE id=? AND status='APPROVED'
        """, (draft_id,))

        conn.execute("""
        INSERT INTO send_events(draft_id)
        VALUES (?)
        """, (draft_id,))

        conn.commit()

    return {
        "status": "SENT",
        "draft_id": draft_id,
        "crm_logged": True
    }


def run_sender(draft_id, run_id, crm=None):

    with connect() as conn:

        conn.execute("""
        INSERT OR IGNORE INTO agent_runs(run_id, draft_id, status)
        VALUES (?, ?, 'STARTED')
        """, (run_id, draft_id))

        conn.commit()

    result = send_email(draft_id, crm)

    with connect() as conn:

        conn.execute("""
        UPDATE agent_runs
        SET status=?
        WHERE run_id=?
        """, (result["status"], run_id))

        conn.commit()

    return result