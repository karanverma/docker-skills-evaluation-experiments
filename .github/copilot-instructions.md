# Project instructions

- Keep claims proportional to evidence. Distinguish local checks from live model results, real Docker execution, and official Docker approval.
- Preserve original evidence and provenance. Do not edit archived results or original source materials when updating derived reports or datasets.
- For `discovery_evals/`, verify each case against the pinned `upstream/docker-skills/catalog.yaml` and the target skill's `SKILL.md`. Preserve the source commit and documented exclusion wording.
- Treat first-skill selection separately from later skill use; loading a subsequent relevant skill is not itself a failure.
- After changing the negative-control dataset, run `python discovery_evals/validate_dataset.py` and `python run_checks.py`.
