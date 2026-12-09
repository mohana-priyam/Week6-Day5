import json
import os
from datetime import datetime, timezone
from uuid import uuid4

OUTPUT_DIR = "outputs"
AUDIT_FILE = os.path.join(OUTPUT_DIR, "audit_log.jsonl")

os.makedirs(OUTPUT_DIR, exist_ok=True)


def create_run_id():
    return str(uuid4())


def log_step(
    run_id,
    step,
    thought,
    action,
    action_input,
    observation,
    tokens=0
):
    record = {
        "run_id": run_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "step": step,
        "thought": thought,
        "action": action,
        "action_input": action_input,
        "observation": observation,
        "tokens": tokens
    }

    with open(AUDIT_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")

    return record


def get_run(run_id):
    records = []

    if not os.path.exists(AUDIT_FILE):
        return records

    with open(AUDIT_FILE, "r", encoding="utf-8") as file:
        for line in file:
            record = json.loads(line)

            if record["run_id"] == run_id:
                records.append(record)

    return records

