# Docker Skills evaluation: independent meeting-ready evidence package

Prepared 10 November 2026 for discussion with Docker's Guillaume Tardif. **Unofficial**; not endorsed by Docker.

## Included

- `20261110T133021Z-740e6e7/`: original, real GPT-4o mini via OpenRouter eight-response evidence (unaltered from user-uploaded archive): manifest, source skill snapshot, rubric, full responses, and blank review CSV.
- `manual_review_pilot.json`: preliminary **human interpretive assessment** of all eight saved outputs; entries can be met/partial/not met. This is not a verified ground-truth grade or statistical result.
- `audit_results.py`: validates and summarizes paired success/error statuses without conflating heuristics with correctness.
- `test_audit.py`: self-contained evidence integrity and script checks.
- `Docker_Skills_Repeat_Study_Colab.ipynb`: browser/Colab runner for additional real requests via OpenRouter Secret; **not yet executed**. Run budget: 4 scenarios x 2 conditions x `REPETITIONS` (default 3 = 24 model calls), plus one optional preflight. May incur fees.
- `live_eval.py`: existing live model caller, which uses an OpenRouter API key and Git checkout. Captures actual direct model responses, **not coding-agent tool traces**.
- `MEETING_BRIEF.md`: 30-second opening, five-minute demo, management/publication questions, limitations and milestones.

## Local verification

```bash
python test_audit.py
python audit_results.py 20261110T133021Z-740e6e7/results.json manual_review_pilot.json
```

## Run additional repetitions in Colab

Upload `Docker_Skills_Repeat_Study_Colab.ipynb` to Colab. Add secret `OPENROUTER_API_KEY` using the Secrets key icon, enable notebook access, review the call budget, then execute cells in order. Do not put secrets in chat, stdout, or shared files. The notebook fetches a current repo checkout; compare revision hashes before combining results with the original pilot. 

A successful API call is not proof the suggested commands work. Rerun scores independently. For genuine skill discovery/tool-use evaluation, integrate an agent CLI that records *actual* skill invocation and tool traces; for effective policy checks use a supported, disposable SBX host with no real credentials. Colab cannot be assumed to support SBX microVMs.

## Traceability

Docker repo: https://github.com/docker/skills

Docker runbook: https://github.com/docker/skills/blob/main/evals/docker-sandboxes-network-credentials.md

Contributing: https://github.com/docker/skills/blob/main/CONTRIBUTING.md
