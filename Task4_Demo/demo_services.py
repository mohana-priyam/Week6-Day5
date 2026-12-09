
import json
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_FILE = OUTPUT_DIR / "demo_audit_log.jsonl"
CRM_FILE = OUTPUT_DIR / "crm_entries.jsonl"


def write_audit(step, action, details=None):
    """Write one audit event to JSONL."""

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "step": step,
        "action": action,
        "details": details or {}
    }

    with AUDIT_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(event) + "\n")

    return event


class DemoCRM:
    """Mock CRM integration. No external CRM is contacted."""

    def log_email(self, draft_id):
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "draft_id": draft_id,
            "event": "EMAIL_LOGGED",
            "system": "MOCK_CRM"
        }

        with CRM_FILE.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")

        write_audit(
            step="CRM",
            action="EMAIL_LOGGED",
            details={"draft_id": draft_id}
        )

        return True


def read_jsonl(file_path):
    """Read JSONL records safely."""

    path = Path(file_path)

    if not path.exists():
        return []

    records = []

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    return records


def get_audit_records():
    return read_jsonl(AUDIT_FILE)


def get_crm_records():
    return read_jsonl(CRM_FILE)