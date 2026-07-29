import json
from pathlib import Path

from .coder import CoderAgent

file_path = Path(__file__).parent / "sample_input.json"

with open(file_path, "r", encoding="utf-8") as f:
    planner_json = json.load(f)

coder = CoderAgent()

results = coder.run(planner_json)

for result in results:

    report = result["report"]

    print("=" * 80)

    print(f"Task ID   : {report.task_id}")
    print(f"File      : {report.file_path}")
    print(f"Status    : {report.status}")
    print(f"Attempts  : {report.attempts}")

    if report.errors:
        print(f"Errors    : {report.errors}")

    print()
    