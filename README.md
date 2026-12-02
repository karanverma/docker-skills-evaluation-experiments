# Docker Skills Evaluation Experiments

Independent Docker Captain experiments exploring skill validation, discoverability, and agent behavior using Docker Sandboxes examples.

**Status:** Exploratory research; not an official Docker project or validation framework.

## Experiments

### 1. Offline command checker

Tests synthetic command traces for selected syntax, sandbox-scope mistakes, and potentially unsafe patterns.

- 5 unit tests passed
- 10/10 fixture expectations matched
- No live Docker Sandbox execution

### 2. Paired model evaluation

GPT-4o mini through OpenRouter, comparing answers with and without the Docker Sandboxes network and credentials skill.

- Four scenarios, two conditions, three repetitions
- 24/24 successful model responses
- Preliminary differences in network policy, credential guidance, and destructive-reset warnings
- Some credential guidance remained incomplete

### 3. Skill-selection experiment

A simplified tool-calling experiment testing whether the model requests the skill when relevant.

- Five scenarios, two trials each
- 10/10 successful API responses
- 0/6 relevant trials loaded the skill
- 4/4 negative-control trials correctly avoided loading it

This is not native Claude Code or Codex skill discovery.

## Methodological correction (2026-12-02)

Mohammed's review identified an important interpretation boundary:

- The original GPT-4o mini selection result of **0/6 relevant-load trials** did not establish a Docker Skills discoverability failure. The model made no tool calls of any kind, and the harness's custom optional tool was not proven to support a working call path.
- The **4/4 negative-control non-activations** did not establish correct selection without a forced-call positive control.
- This experiment used a custom optional tool, not native Claude Code or Codex skill discovery.
- Future evaluations must verify skill availability, establish an explicit positive control, observe file loading, capture traces, and distinguish harness, authentication, selection, loading, following, execution, and verification failures.

The original responses, ZIP archives, rubrics, manifests, and audit remain unchanged in `evidence/` and `review/`.

## Run local checks

Requires Python 3.10 or newer.

    python run_checks.py

These checks validate local tests and saved evidence integrity. They do not make live model requests.

## Repository contents

- `offline_checker/`: Synthetic command evaluator
- `paired_model/`: Model evaluation runner
- `skill_selection/`: Skill-loading experiment
- `notebooks/`: Google Colab notebooks
- `evidence/`: Original responses, snapshots, manifests
- `review/`: First-pass scoring and audit
- `tests/`: Unit and integrity tests
- `TECHNICAL_SUMMARY.md`: Detailed experiment report
- `SHARE_CHECKLIST.md`: Sharing precautions
- `discovery_evals/`: Negative-control dataset, schema, summary, and validation
- `native_discovery/`: Native Claude/Codex runner procedure and blocked live run records
- `report_schema/`: Independent versioned failure-stage report prototype
- `publication_check/`: Read-only catalog consistency checks
- `CONTRIBUTION_HANDOFF.md`: Deliverables and handoff status

## Limitations

- Skill text was supplied directly in the paired evaluation.
- Skill selection was tested with a simplified tool interface.
- No real Docker Sandbox execution or enforcement verification.
- No native Claude Code/Codex integration.
- No Docker publication-pipeline integration.
- No independent second-reviewer scoring.

## Proposed next step

Reproduce discovery and behavior tests using Docker-supported coding-agent harnesses, capture evidence of skill loading, and explore checks before publication.

## Reference

https://github.com/docker/skills
