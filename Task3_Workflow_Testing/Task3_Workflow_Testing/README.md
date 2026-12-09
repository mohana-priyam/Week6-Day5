
# Task 3 - Workflow Testing

## Objective
Test the prospect research and email drafting workflow using 10 sample
prospects.

## Architecture
1. Read prospect CSV.
2. Validate CSV columns.
3. Detect prompt injection.
4. Classify risk as LOW, MEDIUM or HIGH.
5. Block high-risk prospects.
6. Create drafts for low- and medium-risk prospects.
7. Approve only low-risk drafts in the simulated test workflow.
8. Generate workflow metrics and reports.

## Safety
- Prompt injection is blocked before drafting.
- High-risk prospects are blocked.
- Medium-risk drafts require manual review.
- Low-risk drafts are approved by a simulated test reviewer.
- No emails are sent by Task 3.
- Task 3 uses its own database: outputs/workflow_testing.db.
- Task 2 database is not cleared or modified.

## Installation

```powershell
python -m pip install -r requirements.txt
```

## Run workflow

```powershell
python main.py
```

## Run tests with coverage

```powershell
python -m pytest -v --cov=workflow --cov=state_machine --cov=metrics --cov-report=term-missing --cov-report=html:outputs/coverage/html --cov-report=xml:outputs/coverage/coverage.xml tests
```

## Outputs
- outputs/run_summary.json
- outputs/run_summary.csv
- outputs/workflow_testing.db
- outputs/coverage/html/index.html
- outputs/coverage/coverage.xml

## Metrics note
Token counts are estimated using text length divided by four.
Cost is an illustrative mock estimate. No external LLM API is called.