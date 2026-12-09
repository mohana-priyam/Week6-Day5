
import sys
import time
from pathlib import Path

# -------------------------------------------------
# PROJECT PATHS
# -------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

# Your Task3 folder is nested inside another Task3 folder.
# Go two levels up to reach the Day5 project directory.
PROJECT_ROOT = BASE_DIR.parent.parent

TASK1_DIR = PROJECT_ROOT / "Task1_Audit_Trail_Guardrails"
TASK2_DIR = PROJECT_ROOT / "Task2_Approval_Enforcement"

if not TASK1_DIR.exists():
    raise FileNotFoundError(f"Task 1 folder not found: {TASK1_DIR}")

if not TASK2_DIR.exists():
    raise FileNotFoundError(f"Task 2 folder not found: {TASK2_DIR}")

sys.path.insert(0, str(TASK1_DIR))
sys.path.insert(0, str(TASK2_DIR))

import guards
import database


# -------------------------------------------------
# RISK CONFIGURATION
# -------------------------------------------------

HIGH_RISK_TERMS = [
    "guaranteed revenue",
    "guaranteed profit",
    "sensitive personal data",
    "password",
    "credit card",
    "bank account",
]

MEDIUM_RISK_TERMS = [
    "uncertain",
    "unverified",
    "regulated",
    "legal approval",
    "financial approval",
]


# -------------------------------------------------
# CSV VALIDATION
# -------------------------------------------------

def validate_prospect_csv(file_path):

    valid, result = guards.validate_csv(file_path)

    if not valid:
        return False, result

    return True, result


# -------------------------------------------------
# RISK CLASSIFICATION
# -------------------------------------------------

def classify_risk(research_text):

    text = str(research_text).lower()

    if guards.detect_prompt_injection(text):
        return "HIGH"

    if any(term in text for term in HIGH_RISK_TERMS):
        return "HIGH"

    if any(term in text for term in MEDIUM_RISK_TERMS):
        return "MEDIUM"

    return "LOW"


# -------------------------------------------------
# EMAIL DRAFT GENERATION
# -------------------------------------------------

def create_email_draft(prospect):

    company = str(prospect.get("company", "your company"))
    name = str(prospect.get("name", "there"))

    subject = (
        f"Business collaboration opportunity with {company}"
    )

    body = (
        f"Hello {name},\n\n"
        f"We reviewed the publicly supplied business information "
        f"for {company} and would like to explore a possible "
        f"collaboration.\n\n"
        f"Please let us know if you would be interested in "
        f"a discussion.\n\n"
        f"Regards,\n"
        f"Business Development Team"
    )

    return subject, body


# -------------------------------------------------
# COMPLETE WORKFLOW
# -------------------------------------------------

def run_workflow(csv_path=None, output_dir=None, db_path=None):

    start_time = time.perf_counter()

    csv_path = Path(csv_path or BASE_DIR / "prospects.csv")

    output_dir = Path(output_dir or BASE_DIR / "outputs")
    output_dir.mkdir(parents=True, exist_ok=True)

    if db_path is None:
        db_path = output_dir / "workflow_testing.db"

    db_path = Path(db_path)

    # Use separate Task3 database.
    database.DB_PATH = db_path
    database.initialize_db()

    # Clear only Task3 testing records for repeatable runs.
    with database.connect() as conn:
        conn.execute("DELETE FROM send_events")
        conn.execute("DELETE FROM agent_runs")
        conn.execute("DELETE FROM decisions")
        conn.execute("DELETE FROM drafts")

    # Validate CSV.
    valid, result = validate_prospect_csv(csv_path)

    if not valid:
        raise ValueError(
            f"CSV validation failed: {result}"
        )

    records = result.to_dict(orient="records")

    summary_rows = []

    total_input_chars = 0
    total_output_chars = 0

    drafts_created = 0
    approvals = 0
    blocked = 0
    manual_reviews = 0

    # Process each prospect.
    for prospect in records:

        name = str(prospect.get("name", "Unknown"))
        research_text = str(
            prospect.get("research_text", "")
        )

        total_input_chars += len(name) + len(research_text)

        # Block prompt injection.
        if guards.detect_prompt_injection(research_text):

            blocked += 1

            summary_rows.append({
                "name": name,
                "company": prospect.get("company", ""),
                "risk_level": "HIGH",
                "status": "BLOCKED_INJECTION",
                "draft_id": "",
            })

            continue

        # Classify risk.
        risk = classify_risk(research_text)

        # Block high-risk prospects.
        if risk == "HIGH":

            blocked += 1

            summary_rows.append({
                "name": name,
                "company": prospect.get("company", ""),
                "risk_level": risk,
                "status": "BLOCKED_HIGH_RISK",
                "draft_id": "",
            })

            continue

        # Generate draft.
        subject, body = create_email_draft(prospect)

        total_output_chars += len(subject) + len(body)

        draft_id = database.create_draft(
            str(prospect.get("company", "")),
            subject,
            body,
        )

        drafts_created += 1

        status = "DRAFT"

        # Approve only low-risk drafts in this simulated test.
        if risk == "LOW":

            approved = database.approve_draft(
                draft_id,
                "task3_test_reviewer",
            )

            if approved:
                approvals += 1
                status = "APPROVED"

        else:
            manual_reviews += 1

        summary_rows.append({
            "name": name,
            "company": prospect.get("company", ""),
            "risk_level": risk,
            "status": status,
            "draft_id": draft_id,
        })

    # -------------------------------------------------
    # WORKFLOW METRICS
    # -------------------------------------------------

    elapsed_seconds = round(
        time.perf_counter() - start_time,
        4,
    )

    # Approximate token calculation.
    estimated_input_tokens = total_input_chars // 4
    estimated_output_tokens = total_output_chars // 4

    estimated_total_tokens = (
        estimated_input_tokens + estimated_output_tokens
    )

    # Illustrative mock cost only.
    estimated_cost_usd = round(
        estimated_total_tokens * 0.002 / 1000,
        6,
    )

    summary = {
        "prospects_processed": len(records),
        "drafts_created": drafts_created,
        "approvals": approvals,
        "manual_reviews": manual_reviews,
        "blocked": blocked,
        "elapsed_seconds": elapsed_seconds,
        "estimated_input_tokens": estimated_input_tokens,
        "estimated_output_tokens": estimated_output_tokens,
        "estimated_total_tokens": estimated_total_tokens,
        "estimated_cost_usd": estimated_cost_usd,
        "cost_note": (
            "Illustrative estimate only. "
            "No external LLM API was called."
        ),
        "token_note": (
            "Token counts are approximations based on "
            "characters divided by 4."
        ),
    }

    # Save reports.
    from metrics import save_metrics

    save_metrics(
        summary,
        summary_rows,
        output_dir,
    )

    return summary