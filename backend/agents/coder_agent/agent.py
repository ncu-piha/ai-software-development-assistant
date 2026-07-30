import json
from pathlib import Path
import sys

from .coder import CoderAgent


def main():
    planner_json = json.loads(
        Path(__file__).with_name("sample_input.json").read_text()
    )

    coder = CoderAgent()
    project = coder.run(planner_json)

    print(f"Generated {len(project['files'])} files.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Generation failed: {e}")
        sys.exit(1)