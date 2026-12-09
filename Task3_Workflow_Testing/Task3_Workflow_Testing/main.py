import json
from pathlib import Path

from workflow import run_workflow

BASE_DIR = Path(__file__).resolve().parent


if __name__ == "__main__":
    summary = run_workflow(
        csv_path=BASE_DIR / "prospects.csv",
        output_dir=BASE_DIR / "outputs",
    )

    print("\nWORKFLOW TEST SUMMARY")
    print("=====================")
    print(json.dumps(summary, indent=4))

    print("\nGenerated files:")
    print(BASE_DIR / "outputs" / "run_summary.json")
    print(BASE_DIR / "outputs" / "run_summary.csv")
    print(BASE_DIR / "outputs" / "workflow_testing.db")

