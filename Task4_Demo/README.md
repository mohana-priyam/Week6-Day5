Task 4 – Enterprise AI Workflow Demo
1. Project Overview
This project demonstrates an enterprise AI-assisted prospect research and email drafting workflow with human approval, risk-based guardrails, mock CRM integration, and audit logging.

The application provides a web-based dashboard where users can upload prospect data, review generated email drafts, approve or reject drafts, and send approved drafts through a mock sender.

Important: This is a local demonstration. It does not send real emails or connect to an external CRM.

2. Key Features
CSV upload and validation.

Automated prospect risk classification.

Prompt injection detection using Task 1 guardrails.

Automatic email draft creation for LOW and MEDIUM risk prospects.

Blocking of HIGH risk prospects.

Human approval before sending.

Edit and approve functionality.

Rejection with reviewer reason.

Approval enforcement using the Task 2 database and sender.

Mock CRM logging after successful sending.

Audit trail for important workflow events.

Web dashboard built with FastAPI.

3. Project Structure
Task4_Demo/
│
├── demo_app.py
├── demo_workflow.py
├── demo_services.py
├── requirements.txt
├── README.md
├── demo_script.md
├── demo_checklist.md
│
└── outputs/
    ├── uploads/
    ├── demo_results.json
    ├── demo_audit_log.jsonl
    └── crm_entries.jsonl
The application reuses the following modules:

Task1_Audit_Trail_Guardrails – CSV validation and prompt injection detection.

Task2_Approval_Enforcement – draft database, approval enforcement, and sender.

4. Architecture
User
 |
 v
FastAPI Web Dashboard
 |
 v
CSV Upload and Validation
 |
 v
Risk Classification
 |
 +----------------------+
 |                      |
 LOW / MEDIUM           HIGH
 |                      |
 v                      v
Create Draft           Block
 |
 v
Human Review
 |
 +----------------------+
 |          |           |
Approve    Edit        Reject
 |          |           |
 |       and Approve    |
 |          |           |
 +----------+           |
      |                 |
      v                 v
 Approved            Rejected
      |
      v
 Approval-Enforced Sender
      |
      v
 Mock CRM Logging
      |
      v
 Audit Trail
5. Risk Classification
| Risk Level | Action |