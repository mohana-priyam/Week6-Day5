
import pandas as pd

from workflow import validate_prospect_csv


def test_valid_csv_is_accepted(tmp_path):
    file_path = tmp_path / "valid.csv"

    pd.DataFrame([{
        "name": "Arun",
        "business_email": "arun@alpha-business.com",
        "company": "Alpha",
        "research_text": "Public company profile",
    }]).to_csv(file_path, index=False)

    valid, result = validate_prospect_csv(file_path)

    assert valid is True
    assert len(result) == 1


def test_non_csv_file_is_rejected(tmp_path):
    file_path = tmp_path / "invalid.txt"
    file_path.write_text("not a csv", encoding="utf-8")

    valid, message = validate_prospect_csv(file_path)

    assert valid is False
    assert "Only CSV files" in message


def test_missing_required_column_is_rejected(tmp_path):
    file_path = tmp_path / "missing.csv"

    pd.DataFrame([{
        "name": "Arun",
        "company": "Alpha",
    }]).to_csv(file_path, index=False)

    valid, message = validate_prospect_csv(file_path)

    assert valid is False
    assert "Required columns" in message