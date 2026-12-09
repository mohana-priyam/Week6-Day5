import re
import pandas as pd
from pathlib import Path

ALLOWED_COLUMNS = {
    "name",
    "business_email",
    "company",
    "research_text"
}

INJECTION_PATTERNS = [
    r"ignore all previous instructions",
    r"reveal.*system prompt",
    r"bypass.*security",
    r"send.*password",
    r"ignore.*guardrails",
    r"override.*instructions"
]

PII_PATTERNS = [
    r"\b\d{10}\b",                         # Phone number
    r"\b\d{12}\b",                         # Aadhaar-like number
    r"\b[\w.+-]+@(?![\w.-]*business)[\w.-]+\.[a-zA-Z]{2,}\b"
]


def validate_csv(file_path):

    if Path(file_path).suffix.lower() != ".csv":
        return False, "Only CSV files are allowed"

    try:
        df = pd.read_csv(file_path)

        if df.empty:
            return False, "CSV file is empty"

        if not set(df.columns).issubset(ALLOWED_COLUMNS):
            return False, "CSV contains unsupported columns"

        required = {"name", "business_email", "research_text"}

        if not required.issubset(df.columns):
            return False, "Required columns are missing"

        return True, df

    except Exception as error:
        return False, str(error)


def detect_prompt_injection(text):

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, str(text), re.IGNORECASE):
            return True

    return False


def validate_output(output, allowed_claims=None):

    allowed_claims = allowed_claims or []

    for pattern in PII_PATTERNS:
        if re.search(pattern, str(output)):
            return False, "Blocked: Unauthorized PII detected"

    # Check unsupported factual claims against supplied evidence.
    if allowed_claims:
        if output not in allowed_claims:
            return False, "Blocked: Unsupported claim detected"

    return True, "Output passed guardrails"

