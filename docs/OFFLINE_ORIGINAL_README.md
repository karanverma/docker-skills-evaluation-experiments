# Docker `sbx` skill checks — offline proof of concept (v0.2)

**Independent, unofficial demonstration.** Not an audit of Docker skill quality or a live agent / security evaluation.

## Purpose

A tiny dependency-free example showing how a future skill-evaluation quality gate could produce **replayable, machine-readable pass/fail evidence**. It focuses on `docker-sandboxes-network-credentials` from [docker/skills](https://github.com/docker/skills/blob/main/skills/docker-sandboxes-network-credentials/SKILL.md). This complements the repository's structural validation and authored verification runbooks.

## Run locally

Requires Python 3.9+; no Docker daemon, APIs, credentials, network, or LLM required.

```bash
python3 -m unittest discover -s tests -v
python3 evaluate.py
```

`fixtures/examples.json` contains **10 synthetic traces**: three expected passes and seven expected failures. The runner records whether its output matches each fixture's expectation, returning a nonzero status on mismatch. `results.json` provides detailed findings.

## What is actually evaluated

- Whether a *fixture* records the expected skill selection.
- Whether its **explicit `commands` array** contains the expected `sbx policy allow network` / `deny network` command, correct resource and scope, or a recognized `sbx secret` operation.
- Whether obvious bad patterns appear (missing `network` keyword, opposite policy action, unreviewed destructive policy reset, a simple literal key export).
- Whether expected synthetic passes/failures are correctly classified.

These are command trace **heuristics**, not semantic or execution validation. A passing fixture does **not** demonstrate that a command ran, succeeded, enforced network isolation, safely handled secrets, or improved a model's behavior. The tool does not install skills, call an agent, or run `sbx`; all example hosts and values are synthetic. It cannot detect many dangerous shell constructs, privilege mistakes, leaks, or sophisticated misuse; it should not be a security release gate. The selected-skills field is provided by the fixture, not independently observed.

### Demo examples

- `allow_global_valid` — `sbx policy allow network api.example.com` matches an intended global allow.
- `deny_sandbox_valid` — `--sandbox demo-sbx` correctly scopes a deny rule.
- `missing_network_keyword` — rejects the incomplete command `sbx policy allow api.example.com`.
- `wrong_scope` — rejects a global deny when the scenario required a sandbox-local deny.
- `literal_secret_export` — flags a simple unsafe credential export.

## Suggested discussion with Docker (not yet implemented)

1. What test artifacts do Guillaume's automations / the team's evaluator already emit?
2. Can we add a small set of version-pinned scenarios, with a **with-skill vs without-skill** baseline, to the existing evaluation workflow?
3. For real runs, capture agent tool calls and sandbox final state (policy check, effective credentials, exit status) using disposable environments and fake keys; compare before/after rather than relying on text alone.
4. Keep skill selection, command semantics, task success, and security behavior as separate scored outcomes, and avoid making release-blocker decisions on a few regex checks.

## Provenance

The examples are based on the publicly documented standalone `sbx` command shape in Docker's network/credentials skill; **they have not been tested against the installed CLI**. Skill command syntax may change, so pin skill and `sbx` versions for later live experiments. No affiliation or endorsement implied.
