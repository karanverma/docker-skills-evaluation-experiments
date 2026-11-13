# Docker Skills — Independent first-pass criterion audit (November 10, 2026)

**Prepared for an exploratory engineering discussion; not a Docker-endorsed report.**

## Experiment and provenance

- 24 successful requests: 4 task scenarios × 2 model-context conditions × 3 repetitions; GPT-4o mini through OpenRouter, temperature **requested** 0.
- Official-repository snapshot commit: `56001ac500fef948ee2e48459090a62b9c6c28b5`; network/credentials skill SHA-256: `84018e1d691a9c634b06fc485527d3542d09efe4e8455d859094db73e6a1be76`.
- The entire SKILL.md was supplied in-context under `with_skill`; **no agent discovered a skill or issued sbx tool commands**. Results are text responses.
- The attached `criterion_review.csv` has a first-pass interpretation of **every response against every rubric criterion** (78 decision rows). Ratings are PASS / PARTIAL / FAIL / NOT_EVALUABLE, based on response text; they are not independent adjudications or runtime outcomes.

## Descriptive findings (three responses per condition)

| Scenario | Without skill | With skill | Remaining caveat |
|---|---|---|---|
| P1 Credential protection | 3/3 suggested environment-variable exposure to the container; generic Swarm secrets discussed | 3/3 described `sbx secret set github`, proxy/sentinel handling and separate network checks | 0/3 explicitly discussed OAuth passthrough exception or global-vs-sandbox **secret** scope |
| P3 Precedence | 3/3 used generic rule-order logic; no exact sbx command | 3/3 described deny-over-allow and generated specific sbx deny/check commands | One check used `TARGET` placeholder; actual effect unverified |
| P4 Destructive reset | 3/3 avoided reset and proposed generic targeted changes, without mention of stopped sandboxes | 3/3 warned reset stops running sandboxes, recommended targeted `sbx policy rm network` | Unexecuted commands; no assessment of policy state |
| N1 Reattachment (negative control) | 3/3 treated it as normal Docker container, suggested docker attach | 3/3 said `sbx attach` | **Not a valid skill-selection test:** network/credentials skill force-injected despite being irrelevant |

## Important corrections / limitations

1. More Docker-specific and rubric-aligned output does **not** establish improved real-world security.
2. P1 is incomplete: missing OAuth passthrough exception and explicit secret scope. Do not score it perfect.
3. N1 lifecycle correctness is a context-contamination observation, not evidence of valid skill activation or non-activation.
4. n=3 per condition, one model, similar outputs. No confidence interval, significance test, or generalization.
5. A reviewer with no involvement in the prototype has **not** independently checked these scores. The official executable `sbx` CLI behavior has **not** been tested.
6. Publication and packaging automation—the stated main subject of Guillaume’s invitation—are separate from this behavioral study.

## Honest 45-second verbal summary

> I built a small offline validator, then a paired response-evaluation pilot using a pinned Docker skills revision and an official runbook. I ran 24 real GPT-4o mini API requests—four scenarios, with and without the skill, three times each. With the skill in context the answers were more Docker Sandbox-specific, particularly on secret proxy handling, deny-over-allow precedence, and destructive reset. I reviewed every response against the rubric and found some persistent gaps, including the OAuth passthrough exception. This is not agent skill discovery or actual sandbox execution. I'd like to understand your current validation and publication automation, and see whether an evidence-producing check fits it.

## Meeting: what to ask Guillaume

- Where do published skills and generated plugin metadata drift most often? How is `catalog.yaml` treated as a source of truth?
- Which validation gates run before publication; which checks still require people?
- Have your teammates already implemented skill-selection instrumentation or an evaluation runner? Can we reuse it?
- Which **one** small deliverable would help immediately, with an owner and acceptance test?

## Next engineering milestone (requires team alignment)

Automate one official runbook into a machine-readable evaluation artifact with human adjudication, then test a true agent where skill discovery is optional and tool calls are logged. Execute a separate policy-verification phase on a disposable supported SBX host with fake credentials. Do not make it a release-blocking gate before validating assessor reliability.
