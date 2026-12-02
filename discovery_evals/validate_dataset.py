from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "upstream" / "docker-skills"
DATA = Path(__file__).with_name("cases.json")
SCHEMA = Path(__file__).with_name("schema.json")


def main() -> int:
    cases = json.loads(DATA.read_text())
    schema = json.loads(SCHEMA.read_text())
    catalog = yaml.safe_load((UPSTREAM / "catalog.yaml").read_text())
    catalog_ids = {s["id"]: s for s in catalog["skills"]}
    validator = Draft202012Validator(schema)
    ids = set()
    failures = []

    for case in cases:
        for error in sorted(validator.iter_errors(case), key=lambda e: list(e.path)):
            failures.append(f"{case.get('case_id', '<missing>')}: {error.message}")
        cid = case["case_id"]
        if cid in ids:
            failures.append(f"{cid}: duplicate case_id")
        ids.add(cid)
        target = case["target_skill_id"]
        if target not in catalog_ids:
            failures.append(f"{cid}: unknown target skill {target}")
            continue
        skill_file = UPSTREAM / catalog_ids[target]["path"] / "SKILL.md"
        if not skill_file.exists():
            failures.append(f"{cid}: missing skill source")
            continue
        digest = hashlib.sha256(skill_file.read_bytes()).hexdigest()
        if case["skill_sha256"] != digest:
            failures.append(f"{cid}: SHA-256 mismatch")
        if case["source_file"] != f"{catalog_ids[target]['path']}/SKILL.md":
            failures.append(f"{cid}: source file is not the target catalog path")
        if case["pinned_upstream_commit"] != "19943770ff36bcc38582d7df221e9c3679072705":
            failures.append(f"{cid}: pinned commit mismatch")

    if failures:
        print("\n".join(failures))
        return 1
    print(f"Validated {len(cases)} negative-control cases.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
