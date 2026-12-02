from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPTS = json.loads((ROOT / "discovery_evals" / "replication_prompts.json").read_text())
COMMIT = "19943770ff36bcc38582d7df221e9c3679072705"
OUTPUT = ROOT / "native_discovery" / "runs"


def available(harness: str) -> str | None:
    return shutil.which(harness)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--harness", choices=["claude-code", "codex"], required=True)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--positive-control", action="store_true")
    parser.add_argument("--model")
    args = parser.parse_args()

    prompt_row = next((p for p in PROMPTS["prompts"] if p["prompt_id"] == args.prompt), None)
    if not prompt_row:
        parser.error("unknown prompt ID")
    binary = available("claude" if args.harness == "claude-code" else "codex")
    trial_id = f"{args.prompt}-{args.harness.upper()}-{uuid.uuid4().hex[:8]}"
    report = {
        "trial_id": trial_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "harness": args.harness,
        "harness_version": None,
        "model": args.model,
        "authentication_mode": None,
        "plugin_installation_method": None,
        "upstream_commit": COMMIT,
        "prompt_id": args.prompt,
        "prompt": prompt_row["prompt"],
        "positive_control": args.positive_control,
        "skill_available_verified": None,
        "loading_observed": None,
        "loading_method": None,
        "trace_reference": None,
        "task_outcome": None,
        "error": "Native harness binary unavailable" if not binary else None,
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    out = OUTPUT / f"{trial_id}.json"
    out.write_text(json.dumps(report, indent=2) + "\n")
    if not binary:
        print(f"Blocked: {args.harness} binary unavailable; report written to {out}")
        return 2

    version = subprocess.run([binary, "--version"], text=True, capture_output=True, check=False)
    report["harness_version"] = version.stdout.strip() or version.stderr.strip() or None
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Harness found. Implemented live invocation remains harness-specific; metadata report: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
