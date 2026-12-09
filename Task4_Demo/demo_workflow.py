import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

TASK1_DIR = PROJECT_ROOT / "Task1_Audit_Trail_Guardrails"
TASK2_DIR = PROJECT_ROOT / "Task2_Approval_Enforcement"

if not TASK1_DIR.exists():
    raise FileNotFoundError(f"Task1 folder not found: {TASK1_DIR}")

if not TASK2_DIR.exists():
    raise FileNotFoundError(f"Task2 folder not found: {TASK2_DIR}")

# Ensure Task2 modules use the same database module.
sys.path.insert(0, str(TASK2_DIR))
sys.path.insert(0, str(TASK1_DIR))

import guards
import database

from sender import send_email
from demo_services import DemoCRM, write_audit


# Use the existing Task2 approval database.
TASK2_DB = TASK2_DIR / "outputs" / "approval.db"
database.DB_PATH = TASK2_DB

OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

RESULT_FILE = OUTPUT_DIR / "demo_results.json"

HIGH_RISK_TERMS = [
    "guaranteed revenue",
    "guaranteed profit",
    "sensitive personal data",
    "password",
    "credit card",
    "bank account"
]

MEDIUM_RISK_TERMS = [
    "uncertain",
    "unverified",
    "regulated",
    "legal approval",
    "financial approval"
]


def initialize_demo():
    """Initialize Task2 database without deleting existing records."""
    database.initialize_db()


def classify_risk(research_text):
    text = str(research_text).lower()

    if guards.detect_prompt_injection(text):
        return "HIGH"

    if any(term in text for term in HIGH_RISK_TERMS):
        return "HIGH"

    if any(term in text for term in MEDIUM_RISK_TERMS):
        return "MEDIUM"

    return "LOW"


def create_email_draft(prospect):
    company = str(prospect.get("company", "your company"))
    name = str(prospect.get("name", "there"))

    subject = f"Business collaboration opportunity with {company}"

    body = (
        f"Hello {name},\n\n"
        f"We reviewed the publicly supplied business information "
        f"for {company} and would like to explore a possible "
        f"collaboration.\n\n"
        f"Please let us know if you would be interested in a discussion.\n\n"
        f"Regards,\nBusiness Development Team"
    )

    return subject, body


def process_csv(csv_path):
    """Validate and process uploaded prospect CSV."""

    initialize_demo()

    valid, result = guards.validate_csv(csv_path)

    if not valid:
        write_audit(
            "CSV_VALIDATION",
            "UPLOAD_REJECTED",
            {"reason": str(result)}
        )
        raise ValueError(str(result))

    records = result.to_dict(orient="records")

    summary = {
        "prospects_processed": len(records),
        "drafts_created": 0,
        "blocked": 0,
        "low_risk": 0,
        "medium_risk": 0,
        "high_risk": 0
    }

    processed_records = []

    write_audit(
        "CSV_VALIDATION",
        "UPLOAD_ACCEPTED",
        {"prospects": len(records)}
    )

    for prospect in records:
        name = str(prospect.get("name", "Unknown"))
        company = str(prospect.get("company", "Unknown"))
        research = str(prospect.get("research_text", ""))

        risk = classify_risk(research)

        item = {
            "name": name,
            "company": company,
            "risk_level": risk,
            "status": None,
            "draft_id": None
        }

        if risk == "HIGH":
            summary["high_risk"] += 1
            summary["blocked"] += 1

            item["status"] = "BLOCKED"

            write_audit(
                "RISK_CHECK",
                "PROSPECT_BLOCKED",
                {
                    "name": name,
                    "company": company,
                    "risk": risk
                }
            )

        else:
            subject, body = create_email_draft(prospect)

            draft_id = database.create_draft(
                company,
                subject,
                body
            )

            summary["drafts_created"] += 1

            if risk == "LOW":
                summary["low_risk"] += 1
            else:
                summary["medium_risk"] += 1

            item["draft_id"] = draft_id
            item["status"] = "DRAFT"

            write_audit(
                "DRAFT_CREATION",
                "DRAFT_CREATED",
                {
                    "draft_id": draft_id,
                    "company": company,
                    "risk": risk
                }
            )

        processed_records.append(item)

    result_data = {
        "summary": summary,
        "records": processed_records
    }

    with RESULT_FILE.open("w", encoding="utf-8") as file:
        json.dump(result_data, file, indent=4)

    return result_data


def get_drafts():
    """Return all existing drafts from the Task2 database."""

    initialize_demo()

    with database.connect() as conn:
        conn.row_factory = database.sqlite3.Row

        rows = conn.execute("""
            SELECT id, company, subject, body, status, crm_logged
            FROM drafts
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def approve_draft(draft_id, reviewer="Demo Reviewer"):
    result = database.approve_draft(draft_id, reviewer)

    write_audit(
        "APPROVAL",
        "DRAFT_APPROVED" if result else "APPROVAL_REJECTED",
        {"draft_id": draft_id, "reviewer": reviewer}
    )

    return result


def edit_and_approve(draft_id, subject, body,
                     reviewer="Demo Reviewer"):
    """Edit a pending draft and approve it."""

    with database.connect() as conn:
        cursor = conn.execute("""
            UPDATE drafts
            SET subject=?, body=?
            WHERE id=? AND status='DRAFT'
        """, (subject, body, draft_id))

        if cursor.rowcount == 0:
            return False

    write_audit(
        "EDIT",
        "DRAFT_EDITED",
        {"draft_id": draft_id}
    )

    return approve_draft(draft_id, reviewer)


def reject_draft(draft_id, reason,
                 reviewer="Demo Reviewer"):
    result = database.reject_draft(
        draft_id,
        reviewer,
        reason
    )

    write_audit(
        "REJECTION",
        "DRAFT_REJECTED" if result else "REJECTION_FAILED",
        {
            "draft_id": draft_id,
            "reviewer": reviewer,
            "reason": reason
        }
    )

    return result


def send_approved_draft(draft_id):
    """Send only approved drafts through the mock sender."""

    result = send_email(
        draft_id,
        crm=DemoCRM()
    )

    write_audit(
        "SENDER",
        "SEND_RESULT",
        result
    )

    return result

