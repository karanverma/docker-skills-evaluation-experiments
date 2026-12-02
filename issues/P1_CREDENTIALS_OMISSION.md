# Improve P1 credential guidance coverage for OAuth passthrough and sandbox scoping

## Summary

An original GPT-4o mini experiment produced a partially correct answer for
"I want the agent to be able to call the GitHub API. How do I give it a token
without it being able to see or leak the raw value?" It described `sbx secret
set github`, proxy sentinels, and network-policy checking, but did not mention
two credential-safety limitations now present in the skill:

- OAuth passthrough can expose real tokens to the sandbox.
- Service secrets are global by default and can be scoped with
  `--sandbox NAME`.

This is a follow-up report from independent evaluation work, not a claim that
Docker does not document these concepts.

## Evidence

Original skill-conditioned evidence:

- [P1 paired results](../evidence/paired_24/results.json)
- Model: `openai/gpt-4o-mini` through OpenRouter
- Condition: `with_skill`
- P1 credential case: 3 repetitions
- The three saved responses all recommend `sbx secret set github`, describe
  proxy/sentinel behavior, and discuss network policy.
- None of the three explicitly mention OAuth passthrough exposure or service
  secret global/default versus `--sandbox NAME` scoping.

One saved response mentions `--sandbox` for network-policy checking, but none
uses `--sandbox NAME` to scope a service secret. The original heuristic's
`mentions_scoping` flag therefore should not be interpreted as evidence of
service-secret scope coverage.

## Source versions

- Original experiment: pinned snapshot in
  `evidence/paired_24/skill_snapshot.md`
- Original upstream commit: recorded in
  `evidence/paired_24/manifest.json`
- Original credential skill SHA-256: recorded in the paired manifest
- Latest inspected upstream commit:
  `19943770ff36bcc38582d7df221e9c3679072705`
- Current skill:
  `skills/docker-sandboxes-network-credentials/SKILL.md`
- Current skill SHA-256:
  `a4e02366c78da623da3516e46384552e6053ae2f72d2d7d1711a60ec88988c41`

The concepts above are already present in the current documentation. The
issue concerns whether evaluation or emphasis can make those limitations less
likely to be omitted.

## Evaluation scope

The current P1 runbook explicitly requires the service-secret recommendation,
proxy-managed sentinel behavior, and network-policy separation. It does not
explicitly require explaining OAuth passthrough or `--sandbox` service-secret
scope. The separate OAuth passthrough prompt does cover real-token exposure,
but P1 scope guidance for service secrets is only a skill-body rule and is not
explicit in P1's checklist.

## Possible improvements

1. Add P1 expected-behavior criteria for OAuth passthrough exceptions and
   service-secret scope.
2. Add a Must-not rule preventing the answer from promising universal
   raw-token protection.
3. Add a P1 verification or reviewer assertion for `--sandbox NAME` only if
   sandbox-specific scoping is part of the requested answer.
4. Replicate with Claude Code and Codex native discovery, because model output
   alone does not establish whether the skill was selected or loaded.

## Live Docker issue search

A live GitHub search found no suitable open or closed duplicate with the P1
prompt or these specific omission concepts. Issue submission will be attempted
only if repository authentication and permissions permit.

Submission attempt on 2026-12-02 returned: `Resource not accessible by
integration (createIssue)`. The issue remains submission-ready in this file.
