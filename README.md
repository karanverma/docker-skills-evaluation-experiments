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
