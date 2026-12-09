import csv
import json
from pathlib import Path


def save_metrics(summary, rows, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / "run_summary.json"
    csv_path = output_dir / "run_summary.csv"

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    fieldnames = [
        "name",
        "company",
        "risk_level",
        "status",
        "draft_id",
    ]

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return json_path, csv_path
