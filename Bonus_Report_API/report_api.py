
from fastapi import FastAPI
import sqlite3
import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
TASK2_DB = (
    BASE_DIR.parent
    / "Task2_Approval_Enforcement"
    / "outputs"
    / "approval.db"
)

OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_FILE = OUTPUT_DIR / "report.json"

app = FastAPI(title="Bonus Report API")


def get_count(conn, query):
    return conn.execute(query).fetchone()[0]


@app.get("/")
def home():
    return {"message": "Bonus Report API is running"}


@app.get("/report")
def get_report():

    if not TASK2_DB.exists():
        return {
            "error": "Task 2 database not found",
            "database_path": str(TASK2_DB)
        }

    conn = sqlite3.connect(str(TASK2_DB))

    try:
        runs = get_count(
            conn, "SELECT COUNT(*) FROM agent_runs"
        )

        drafts = get_count(
            conn, "SELECT COUNT(*) FROM drafts"
        )

        approvals = get_count(
            conn,
            "SELECT COUNT(*) FROM decisions WHERE decision='APPROVED'"
        )

        rejections = get_count(
            conn,
            "SELECT COUNT(*) FROM decisions WHERE decision='REJECTED'"
        )

        report = {
            "generated_at": datetime.now().isoformat(),
            "total_runs": runs,
            "total_drafts": drafts,
            "total_approvals": approvals,
            "total_rejections": rejections
        }

    finally:
        conn.close()

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return report