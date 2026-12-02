# Contribution handoff

This repository now separates original evidence from follow-up methodology,
native discovery work, and proposed Docker contribution artifacts.

## Completed

- Baseline `python run_checks.py` passed.
- Upstream clone added to `.gitignore`; upstream repository remains untracked.
- Current upstream pinned at commit
  `19943770ff36bcc38582d7df221e9c3679072705`.
- 11 catalogued skills examined; 22 negative controls authored in
  `discovery_evals/cases.json`, with 20 ready for use and 2 flagged for Docker
  review.
- P1 replication prompts P1, P3, P4, N1, and N2 preserved separately.
- JSON schema, duplicate, referential, SHA-256, and unit validation added.
- Failure-stage report schema and example added.
- Native runner procedure added; local component tests added.
- Read-only publication consistency checker added with a broken fixture.
- P1 issue draft prepared.

## Native harness status

Claude Code and Codex binaries are not installed in this environment, and no
live native trials were run. The runner records unavailable harnesses and does
not report loading or success.

## P1 issue status

See `issues/P1_CREDENTIALS_OMISSION.md`. The repository's GitHub CLI is
authenticated and no suitable duplicate was found. Submission was attempted,
but GitHub returned `Resource not accessible by integration (createIssue)`;
the complete submission-ready draft remains at `issues/P1_CREDENTIALS_OMISSION.md`.

## Awaiting Docker input

- Review of the two ambiguous negative controls.
- Native harness access and authentication for live Claude/Codex trials.
- Docker confirmation before upstream skill or publication changes.
- Any repository permission needed to publish a P1 issue.
