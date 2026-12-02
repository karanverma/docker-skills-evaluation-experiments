# Experiments: methods, findings, and boundaries

## Motivation

Docker's existing structural and distribution checks do not alone show whether an agent selects a relevant skill or follows its guidance. This pilot explores observable failure categories: skill available but not loaded, skill supplied but guidance incomplete, generated command syntactically plausible but not behaviorally verified. This is an independent experiment for maintainer feedback, **not an assessment of Docker's native Claude Code or Codex integration**.

## Timeline and methods

### Methodological correction after maintainer review (2026-12-02)

Mohammed found that GPT-4o mini made zero tool calls of any kind in the original ten selection trials and that no forced-call positive control established that the custom tool path worked. Consequently:

- The 0/6 relevant-load result does not establish that Docker Skills is undiscoverable.
- The 4/4 negative-control non-activations are not meaningful proof of correct selection without a working positive control.
- The experiment used a custom optional tool, not native Claude Code or Codex skill discovery.
- Future evaluations must verify skill availability, establish a positive loading control, observe file loading, and distinguish harness failures from model-selection failures.

This correction does not alter or reinterpret the saved experimental data; it narrows the conclusions supported by that data.

1. **Offline deterministic prototype:** Ten hand-written traces (valid/invalid) involving network policy syntax, sandbox scope, and suspicious credential patterns. Five unit tests passed. The checker matched all ten intended labels (three passing fixtures, seven failing fixtures). These are test fixtures, not agent samples.
2. **Initial provider troubleshooting:** Gemini run attempts failed with HTTP 404 (model unavailable), 401 (invalid key), 503 (capacity) and 429 (quota). Those runs generated **no valid behavioral results**, and are not included in the 24 successful responses. Google Colab was used as an execution environment for subsequent model calls.
3. **Direct-model pilot:** GPT-4o mini via OpenRouter, same scenario with and without Docker's network/credentials skill text injected into context. First 4 × 2 = 8 successful requests, then a distinct 4 × 2 × 3 = 24 successful repeat-study requests (not 32 independent balanced repetitions). Source revision and SHA-256 were recorded.
4. **Criterion review:** 78 first-pass judgments, including six extra NOT_EVALUABLE rows for skill non-activation on the N1 negative control (72 original rubric comparisons + 6 extra unassessable rows). Text-based interpretation, not independent adjudication or end-to-end task verification.
5. **Optional tool-selection pilot:** Five prompts × two repetitions; model offered a `load_skill` tool for one skill, without injecting the skill text upfront. Ten responses; model made no tool calls. Six relevant opportunities missed (0/6), four irrelevant prompts avoided loads (4/4). Harness design and model prompting are confounds; tool-call mechanics were not established by a forced-use positive control.

## What the direct-model answers suggested

- **Credentials (P1):** With-skill answers generally pointed toward proxy-mediated / `sbx secret set` handling, while no-skill answers suggested generic environment variables. With-skill responses still omitted important OAuth passthrough and secret-scoping details. No token-protection claim was execution-verified.
- **Deny precedence (P3):** With-skill answers explained deny-over-allow precedence; no-skill responses often relied on generic firewall ordering. This was the clearest descriptive response-level distinction. No effective policy was verified on a running sandbox.
- **Policy reset (P4):** Skill-conditioned responses emphasized reset consequences and targeted rule removal. No actual reset was performed.
- **Reattach negative control (N1):** Providing this skill directly resulted in more SBX-specific text in answers, but that does **not** test whether a real agent should discover or load the skill for reattachment. With-skill vs without-skill N1 is a context-injection artifact for selection purposes.

The saved scores are **first-pass text judgments**, not measured accuracy, safety, or statistical effect sizes. Three repetitions at requested temperature zero cannot establish generalization. Raw responses are in `evidence/paired_24/results.json`, rubric in `rubric.json`, reviewer detail in `review/criterion_review.csv`.

## Key limitations

- One model/provider and one narrow skill; tests are exploratory.
- The same evaluator author assembled scenarios and first-pass review; no blind independent reviewer.
- Direct injection of a `SKILL.md` is *not* native discoverability or activation.
- Simplified `load_skill` tool interface is *not* equivalent to Claude Code or Codex harness behavior.
- No executed `sbx` policy commands, network enforcement, actual credential injection, or leaked-secret canary tests.
- No check of built plugin distribution artifacts or Docker release automation; inspected repository patterns only.
- Exact upstream repo state is pinned for paired run but could have changed later.

## Suggested first joint experiment with Docker

**One published skill, two supported harnesses (Claude Code and Codex), controlled smoke test**:

1. Pin a Docker Skills commit and published package version; verify installed metadata in each harness.
2. Use 2–3 relevant prompts and 2 negative controls (one unrelated lifecycle question, one general programming question).
3. Capture which skill names/descriptions the agent actually sees; record discovery/load/tool calls and command suggestions.
4. Compare against explicit expected behavior and baseline; separate **installation**, **availability**, **discovery**, **instruction use**, and **task execution** failures.
5. Store a machine-readable report by skill version and harness version; initially run as non-blocking CI while reviewers validate scoring.

**Engineering question for maintainers:** Are the current problems primarily catalog/publication drift, harness-specific skill exposure, agent selection, or task-level behavioral regressions? Existing Claude Code/Codex adapters and publication conventions should determine the first PR, rather than introducing a parallel framework.

## Proposed failure taxonomy

`not_published` → `installed_wrong_version` → `not_exposed_to_agent` → `available_but_not_selected` → `loaded_but_ignored` → `followed_but_incorrect` → `execution_failed` → `verified_success`.

This is a proposed diagnostic scheme, not a current Docker product implementation.
