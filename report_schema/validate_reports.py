from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).parent
SCHEMA = json.loads((ROOT / "failure_stage_report.schema.json").read_text())


def validate(path: Path) -> list[str]:
    report = json.loads(path.read_text())
    return [e.message for e in Draft202012Validator(SCHEMA).iter_errors(report)]


def main() -> int:
    failures = []
    for path in sorted(ROOT.glob("*.json")):
        if path.name == "failure_stage_report.schema.json":
            continue
        for error in validate(path):
            failures.append(f"{path.name}: {error}")
    if failures:
        print("\n".join(failures))
        return 1
    print("Validated failure-stage report examples.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
