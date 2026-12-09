from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from database import (
    initialize_db,
    create_draft,
    approve_draft,
    reject_draft,
    get_draft
)

from sender import send_email

app = FastAPI(title="Approval Enforcement API")

initialize_db()


class DraftRequest(BaseModel):
    company: str
    subject: str
    body: str


class DecisionRequest(BaseModel):
    reviewer: str
    reason: str = ""


@app.post("/drafts")
def add_draft(request: DraftRequest):

    draft_id = create_draft(
        request.company,
        request.subject,
        request.body
    )

    return {
        "draft_id": draft_id,
        "status": "DRAFT"
    }


@app.post("/drafts/{draft_id}/approve")
def approve(draft_id: int, request: DecisionRequest):

    success = approve_draft(
        draft_id,
        request.reviewer
    )

    if not success:
        raise HTTPException(400, "Draft cannot be approved")

    return {"status": "APPROVED"}


@app.post("/drafts/{draft_id}/reject")
def reject(draft_id: int, request: DecisionRequest):

    success = reject_draft(
        draft_id,
        request.reviewer,
        request.reason
    )

    if not success:
        raise HTTPException(400, "Draft cannot be rejected")

    return {"status": "REJECTED"}


@app.post("/send/{draft_id}")
def send(draft_id: int):

    try:
        return send_email(draft_id)

    except PermissionError:
        raise HTTPException(
            status_code=403,
            detail="Sending blocked. Approval required."
        )

    except ValueError:
        raise HTTPException(404, "Draft not found")