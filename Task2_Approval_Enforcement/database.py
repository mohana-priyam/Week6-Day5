


import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = OUTPUT_DIR / "approval.db"


def connect():
    return sqlite3.connect(str(DB_PATH))


def initialize_db():
    with connect() as conn:

        conn.execute("""
        CREATE TABLE IF NOT EXISTS drafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT,
            subject TEXT,
            body TEXT,
            status TEXT DEFAULT 'DRAFT',
            crm_logged INTEGER DEFAULT 0
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            draft_id INTEGER,
            reviewer TEXT,
            decision TEXT,
            reason TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS send_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            draft_id INTEGER UNIQUE,
            sent_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS agent_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT UNIQUE,
            draft_id INTEGER,
            status TEXT
        )
        """)


def create_draft(company, subject, body):
    with connect() as conn:
        cursor = conn.execute("""
        INSERT INTO drafts(company, subject, body)
        VALUES (?, ?, ?)
        """, (company, subject, body))

        return cursor.lastrowid


def get_draft(draft_id):
    with connect() as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute(
            "SELECT * FROM drafts WHERE id=?",
            (draft_id,)
        ).fetchone()

        return dict(row) if row else None


def approve_draft(draft_id, reviewer):
    with connect() as conn:

        cursor = conn.execute("""
        UPDATE drafts
        SET status='APPROVED'
        WHERE id=? AND status='DRAFT'
        """, (draft_id,))

        if cursor.rowcount == 0:
            return False

        conn.execute("""
        INSERT INTO decisions
        (draft_id, reviewer, decision, reason)
        VALUES (?, ?, 'APPROVED', 'Approved by reviewer')
        """, (draft_id, reviewer))

        return True


def reject_draft(draft_id, reviewer, reason):
    with connect() as conn:

        cursor = conn.execute("""
        UPDATE drafts
        SET status='REJECTED'
        WHERE id=? AND status='DRAFT'
        """, (draft_id,))

        if cursor.rowcount == 0:
            return False

        conn.execute("""
        INSERT INTO decisions
        (draft_id, reviewer, decision, reason)
        VALUES (?, ?, 'REJECTED', ?)
        """, (draft_id, reviewer, reason))

        return True


if __name__ == "__main__":
    initialize_db()
    print("Approval database initialized:", DB_PATH)