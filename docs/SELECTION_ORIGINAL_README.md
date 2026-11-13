# Docker Skills — additional evaluation readiness pack

**Scope:** Independent engineering prototype for conversation with Docker Skills maintainers. Not endorsed by Docker and not a security certification.

## Completed and verified locally

- Evidence integrity replay: original 24/24 completed model responses; SHA-256 of supplied skill matches recorded manifest; human-review worksheet covers 78 criterion rows (including 6 unassessable skill-activation judgments).
- Four tests for evidence integrity, negative controls, allowed tool operations and accidental key string omission.
- A **new tool-calling skill-selection harness**, with a relevant task set and negative controls, written and syntax-tested. **Its live requests have NOT been executed** in this environment.

## What the new selection experiment tests

An OpenRouter model receives task prompts and a **single read-only `load_skill` function**. It must decide whether to call `load_skill` (positive cases) or not (negative cases). Only after a valid function call do we give the full pinned `SKILL.md` text. Both the tool decision and resulting model reply are logged. This is closer to agent-controlled skill loading than the previous unconditional skill injection, but it is **still a simplified simulated agent loop**, not a native coding agent loading Docker's plugin.

5 prompts × 2 repetitions = 10 first-stage calls, plus a second-stage response when a tool is called; billed OpenRouter calls can exceed ten. This checks *selection behavior* only; it cannot verify actual shell commands, network policy, OAuth proxies, credential leakage, or Docker publication.

## How to run in Colab

1. Upload `Docker_Skills_Selection_Test.ipynb` to Colab.
2. Add secret `OPENROUTER_API_KEY` in Colab's **Secrets**, grant notebook access.
3. Run cells in order. The notebook creates `selection_results.json`; inspect the outputs before sharing.
4. Download the produced ZIP and share it for review. Never share a notebook containing a hardcoded key.

No need for Docker on Colab: the model is only allowed to request the *read-only skill text*. No network policy mutation or shell execution is possible in this harness.

## Evidence-only replay (no API key)

```bash
python evidence_audit.py
python -m unittest discover -s tests -v
```

## Publication / CI — what to discuss with Docker

The official repository already has `catalog.yaml`, `skill.yaml`, generated inventories, and commands including `task catalog`, `task validate` and `task eval`. Do not present our proof of concept as having run these repository checks: the official live clone/build was not available in this environment, and Guillaume's team may have newer changes. Ask which gaps they want automated, including catalogue-manifest drift, version bumps, supported-client packaging, artifact provenance, human sign-off, and rollback.

## Unverified before the meeting

- Real OpenRouter tool-calling selection results (requires user key/Colab).
- Independent second-human rater; previous criterion scores were drafted by one analysis, not independently adjudicated.
- A native agent (Claude Code/Codex/Gemini CLI etc.) discovering and using the real Docker skill/plugin.
- Executed standalone `sbx` commands in a supported isolated host with fake secrets and verified effective policy.
- CI/publishing integration with Docker's actual pipeline, which should be scoped with Guillaume.

## Suggested meeting flow

1. Two-minute introduction to current evaluation workflow; clarify previous 24 direct-model responses versus agent behavior.
2. One concrete before/after example (deny-over-allow network precedence).
3. If Colab selection results are ready, show an **actual** tool-call trace for one relevant and one irrelevant prompt.
4. Ask Guillaume about management and publication pain points. Agree on a narrow deliverable with acceptance criteria.
