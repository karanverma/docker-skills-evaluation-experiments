from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "upstream" / "docker-skills"


def catalog_problems() -> list[str]:
    problems = []
    catalog = yaml.safe_load((UPSTREAM / "catalog.yaml").read_text())
    catalog_ids = set()
    for skill in catalog["skills"]:
        sid = skill["id"]
        if sid in catalog_ids:
            problems.append(f"duplicate catalog id: {sid}")
        catalog_ids.add(sid)
        folder = UPSTREAM / skill["path"]
        skill_md = folder / "SKILL.md"
        skill_yaml = folder / "skill.yaml"
        if not skill_md.is_file():
            problems.append(f"{sid}: missing SKILL.md")
        if not skill_yaml.is_file():
            problems.append(f"{sid}: missing skill.yaml")
            continue
        metadata = yaml.safe_load(skill_yaml.read_text())
        name = metadata.get("name")
        if name and name != sid:
            problems.append(f"{sid}: skill.yaml name mismatch ({name})")
        eval_md = folder / "evals" / f"{sid}.md"
        if not eval_md.is_file():
            problems.append(f"{sid}: missing catalog runbook")
    for manifest_name in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".agents/plugins/marketplace.json"):
        manifest = UPSTREAM / manifest_name
        if manifest.exists():
            json.loads(manifest.read_text())
    return problems


def main() -> int:
    problems = catalog_problems()
    if problems:
        print("\n".join(problems))
        return 1
    print("Publication consistency checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
