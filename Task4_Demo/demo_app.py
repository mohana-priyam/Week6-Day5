import html
import json
import shutil
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, RedirectResponse

from demo_workflow import (
    process_csv,
    get_drafts,
    approve_draft,
    edit_and_approve,
    reject_draft,
    send_approved_draft,
)
from demo_services import get_audit_records, get_crm_records

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "outputs" / "uploads"
RESULT_FILE = BASE_DIR / "outputs" / "demo_results.json"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Enterprise AI Workflow Demo")


def esc(value):
    return html.escape(str(value if value is not None else ""))


def page(title, content):
    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{esc(title)}</title>
        <style>
            body {{ font-family: Arial; margin: 30px; background: #f4f6f9; }}
            h1, h2 {{ color: #243447; }}
            .card {{ background: white; padding: 18px; margin: 15px 0;
                     border-radius: 8px; box-shadow: 0 1px 4px #ccc; }}
            button {{ padding: 8px 13px; margin: 5px; cursor: pointer; }}
            input, textarea {{ padding: 8px; margin: 5px 0; width: 95%; }}
            textarea {{ min-height: 90px; }}
            .nav a {{ margin-right: 18px; }}
            .status {{ font-weight: bold; }}
            pre {{ white-space: pre-wrap; overflow-wrap: anywhere; }}
            .small {{ color: #555; }}
        </style>
    </head>
    <body>
        <h1>Enterprise AI Operations Demo</h1>
        <div class="nav">
            <a href="/">Dashboard</a>
            <a href="/crm">Mock CRM</a>
            <a href="/audit">Audit Trail</a>
        </div>
        <hr>
        {content}
    </body>
    </html>
    """)


def load_latest_results():
    if not RESULT_FILE.exists():
        return {"summary": {}, "records": []}
    try:
        return json.loads(RESULT_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"summary": {}, "records": []}


@app.get("/", response_class=HTMLResponse)
def dashboard():
    results = load_latest_results()
    summary = results.get("summary", {})

    summary_html = "<p>No CSV uploaded yet.</p>"
    if summary:
        summary_html = f"""
        <p>Prospects processed: <b>{esc(summary.get('prospects_processed', 0))}</b></p>
        <p>Drafts created: <b>{esc(summary.get('drafts_created', 0))}</b></p>
        <p>Blocked: <b>{esc(summary.get('blocked', 0))}</b></p>
        <p>Low risk: {esc(summary.get('low_risk', 0))} |
           Medium risk: {esc(summary.get('medium_risk', 0))} |
           High risk: {esc(summary.get('high_risk', 0))}</p>
        """

    upload_html = """
    <div class="card">
        <h2>1. Upload Prospect CSV</h2>
        <form action="/upload" method="post" enctype="multipart/form-data">
            <input type="file" name="file" accept=".csv" required>
            <button type="submit">Upload and Process</button>
        </form>
        <p class="small">Required columns: name, business_email, research_text.
        Optional: company.</p>
    </div>
    """

    drafts = get_drafts()
    draft_html = ""

    for draft in drafts:
        draft_id = draft["id"]
        status = draft["status"]
        draft_html += f"""
        <div class="card">
            <h3>{esc(draft['company'])} — Draft #{draft_id}</h3>
            <p class="status">Status: {esc(status)}</p>
            <p><b>Subject:</b> {esc(draft['subject'])}</p>
            <p><b>Body:</b></p>
            <pre>{esc(draft['body'])}</pre>
        """

        if status == "DRAFT":
            draft_html += f"""
            <form action="/draft/{draft_id}/approve" method="post">
                <button type="submit">Approve</button>
            </form>

            <details>
                <summary>Edit and Approve</summary>
                <form action="/draft/{draft_id}/edit-approve" method="post">
                    <label>Subject</label>
                    <input name="subject" value="{esc(draft['subject'])}" required>
                    <label>Body</label>
                    <textarea name="body" required>{esc(draft['body'])}</textarea>
                    <button type="submit">Save Edit and Approve</button>
                </form>
            </details>

            <details>
                <summary>Reject Draft</summary>
                <form action="/draft/{draft_id}/reject" method="post">
                    <input name="reason" placeholder="Reason for rejection" required>
                    <button type="submit">Reject</button>
                </form>
            </details>
            """

        elif status == "APPROVED":
            draft_html += f"""
            <form action="/draft/{draft_id}/send" method="post">
                <button type="submit">Send Approved Draft</button>
            </form>
            <p class="small">Only approved drafts can be sent.</p>
            """

        elif status == "SENT":
            draft_html += "<p>CRM logging completed for this draft.</p>"

        draft_html += "</div>"

    if not draft_html:
        draft_html = "<p>No drafts available. Upload a CSV to begin.</p>"

    content = f"""
        {upload_html}
        <div class="card">
            <h2>2. Processing Summary</h2>
            {summary_html}
        </div>
        <h2>3. Draft Review</h2>
        {draft_html}
    """
    return page("Dashboard", content)


@app.post("/upload")
async def upload_csv(file: UploadFile = File(...)):
    filename = Path(file.filename or "").name

    if not filename.lower().endswith(".csv"):
        return page("Upload Error", "<p>Only CSV files are accepted.</p><a href='/'>Back</a>")

    saved_path = UPLOAD_DIR / f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{filename}"

    try:
        with saved_path.open("wb") as destination:
            shutil.copyfileobj(file.file, destination)

        process_csv(saved_path)
        return RedirectResponse("/", status_code=303)

    except Exception as error:
        return page(
            "Upload Error",
            f"<p>Processing failed: {esc(error)}</p><a href='/'>Back</a>"
        )


@app.post("/draft/{draft_id}/approve")
def approve(draft_id: int):
    approve_draft(draft_id)
    return RedirectResponse("/", status_code=303)


@app.post("/draft/{draft_id}/edit-approve")
def edit_approve(
    draft_id: int,
    subject: str = Form(...),
    body: str = Form(...)
):
    edit_and_approve(draft_id, subject, body)
    return RedirectResponse("/", status_code=303)


@app.post("/draft/{draft_id}/reject")
def reject(draft_id: int, reason: str = Form(...)):
    reject_draft(draft_id, reason)
    return RedirectResponse("/", status_code=303)


@app.post("/draft/{draft_id}/send")
def send(draft_id: int):
    try:
        send_approved_draft(draft_id)
        return RedirectResponse("/", status_code=303)
    except PermissionError as error:
        return page(
            "Send Blocked",
            f"<h2>Send blocked</h2><p>{esc(error)}</p><a href='/'>Back</a>"
        )


@app.get("/crm", response_class=HTMLResponse)
def crm_page():
    records = get_crm_records()
    content = "<h2>Mock CRM Entries</h2>"

    if not records:
        content += "<p>No CRM entries yet. Approve and send a draft first.</p>"

    for record in reversed(records):
        content += f"""
        <div class="card">
            <p><b>Event:</b> {esc(record.get('event'))}</p>
            <p><b>Draft ID:</b> {esc(record.get('draft_id'))}</p>
            <p><b>System:</b> {esc(record.get('system'))}</p>
            <p><b>Timestamp:</b> {esc(record.get('timestamp'))}</p>
        </div>
        """

    return page("Mock CRM", content)


@app.get("/audit", response_class=HTMLResponse)
def audit_page():
    records = get_audit_records()
    content = "<h2>Audit Trail</h2>"

    if not records:
        content += "<p>No audit events yet.</p>"

    for record in reversed(records):
        content += f"""
        <div class="card">
            <p><b>Step:</b> {esc(record.get('step'))}</p>
            <p><b>Action:</b> {esc(record.get('action'))}</p>
            <p><b>Timestamp:</b> {esc(record.get('timestamp'))}</p>
            <pre>{esc(json.dumps(record.get('details', {}), indent=2))}</pre>
        </div>
        """

    return page("Audit Trail", content)

