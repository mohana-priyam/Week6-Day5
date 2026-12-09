
Task 2 – Approval Enforcement
Project Overview
This project implements an approval-based email sending workflow. It ensures that an email can only be sent after an authorized reviewer approves the draft.

Features
1. Draft Management
Create email drafts.

Store company, subject, and email body.

Maintain draft status.

2. Approval Enforcement
Reviewers can approve or reject drafts.

Store reviewer, decision, timestamp, and reason.

Only APPROVED drafts can be sent.

Rejected and pending drafts cannot be sent.

3. API Security
Provides API endpoints for draft approval and email sending.

Direct send attempts without approval return HTTP 403.

Prevents bypassing the approval workflow through the API.

4. Duplicate Email Protection
Checks existing send events.

Prevents duplicate sends during repeated agent execution.

Uses SQLite to maintain send records.

5. CRM Failure Handling
Simulates CRM availability.

If CRM logging fails, the email is not marked as successfully logged.

The draft remains available for retry.

Project Structure
Task2_Approval_Enforcement/
│
├── app.py
├── database.py
├── sender.py
├── run_tests.py
├── requirements.txt
├── tests/
│   └── test_approval.py
└── outputs/
    ├── approval.db
    └── test_report.txt
Installation
pip install -r requirements.txt
Run the API
python -m uvicorn app:app --reload --port 8001
Open Swagger documentation:

http://127.0.0.1:8001/docs

Run Automated Tests
python run_tests.py
Test Results
All 6 automated tests passed:

Sender blocks non-approved drafts.

Direct API send without approval returns HTTP 403.

Restart safety prevents duplicate emails in the tested retry scenario.

CRM failure does not mark the email as logged.

Approved drafts can be sent.

Rejected drafts cannot be sent.

Database
SQLite database: outputs/approval.db

Tables:

drafts

decisions

send_events

agent_runs

Safety Rules
Never send an email without approval.

Never allow rejected drafts to be sent.

Record reviewer decisions and timestamps.

Prevent duplicate email sends.

Do not mark CRM logging successful when CRM is unavailable.

Maintain an audit trail of agent runs.

Conclusion
Task 2 demonstrates approval enforcement, API-level access protection, duplicate-send prevention, CRM failure handling, and automated security testing.

