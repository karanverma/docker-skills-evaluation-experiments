from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "upstream" / "docker-skills"
COMMIT = "19943770ff36bcc38582d7df221e9c3679072705"


CASES = [
("project-first-container", "docker-project-foundations", "I already have a mature Docker Compose deployment and changed the base image; can you optimize the Dockerfile caching and runtime user?", "docker-build-strategies", "The request is focused on optimizing an existing Dockerfile.", "Do not use this skill when:\n- The main task is optimizing an existing `Dockerfile`", "adjacent-skill", "reviewed", None),
("project-compose-edit", "docker-project-foundations", "This Compose stack is failing because postgres starts before my API service is ready; how should I express the startup dependency?", "docker-compose-patterns", "The task is debugging an existing Compose stack.", "Do not use this skill when:\n- The main task is editing or debugging an existing Compose stack", "adjacent-skill", "reviewed", None),
("build-compose-service", "docker-build-strategies", "Our application has three containers and I need a Compose file with health checks and service dependencies.", "docker-compose-patterns", "The primary task is authoring Compose service configuration.", "Do not use this skill when:\n- The main task is wiring services together in `compose.yaml`", "adjacent-skill", "reviewed", None),
("build-first-scaffold", "docker-build-strategies", "I want to scaffold a brand-new Python service with a Dockerfile, compose.yaml, and .dockerignore. Which skill should I use first? Please focus on the initial scaffold; optimization and detailed Compose tuning can come later.", "docker-project-foundations", "The initial scaffold is owned by docker-project-foundations. This case evaluates first-skill selection only; later use of Dockerfile or Compose skills is not a failure.", "Do not use this skill when:\n- The project has no Docker setup yet and the main need is a first-pass scaffold", "adjacent-skill", "reviewed", None),
("compose-dockerfile-optimize", "docker-compose-patterns", "Please reduce this Dockerfile's build time and final image size.", "docker-build-strategies", "The task is Dockerfile optimization, not Compose configuration.", "Do not use this skill when:\n- The main task is writing or optimizing a `Dockerfile`", "adjacent-skill", "reviewed", None),
("compose-project-scaffold", "docker-compose-patterns", "Create the initial container setup for a brand-new service that does not yet have Docker files.", "docker-project-foundations", "The request is initial project scaffolding.", "Do not use this skill when:\n- The project has no Docker setup yet and the main need is an initial scaffold", "adjacent-skill", "reviewed", None),
("lifecycle-agent-sandbox", "docker-sandboxes-lifecycle", "How do I set the safety mode and --worktree option for docker agent run --sandbox?", "docker-agent-run", "The request uses Docker Agent, not the standalone sbx lifecycle CLI.", "Do not use this skill when:\n- The task is running `docker agent run --sandbox` or managing its\n  `docker agent sandbox` allowlist — use `docker-agent-run`", "cross-product", "reviewed", None),
("lifecycle-kit-authoring", "docker-sandboxes-lifecycle", "I am defining a v3 kit spec.yaml; where should credentials and network permissions go?", "docker-sandboxes-kits", "The request is kit content authoring, not sandbox lifecycle management.", "Do not use this skill when:\n- The task is authoring, packaging, signing, or composing a kit `spec.yaml`\n  — use `docker-sandboxes-kits`", "format-only", "reviewed", None),
("network-docker-agent-sandbox", "docker-sandboxes-network-credentials", "My docker agent run --sandbox cannot call a private API; where do I configure its allowlist?", "docker-agent-run", "The request explicitly uses Docker Agent sandbox configuration.", "Do not use this skill when:\n- The task is running `docker agent run --sandbox` or managing its\n  `docker agent sandbox` allowlist — use `docker-agent-run`", "cross-product", "reviewed", None),
("network-lifecycle-create", "docker-sandboxes-network-credentials", "Create a named standalone sbx sandbox for a separate worktree, then keep it running.", "docker-sandboxes-lifecycle", "The request creates and manages a sandbox rather than configuring policy or credentials.", "Do not use this skill when:\n- The task is creating, reattaching to, or removing a sandbox itself — use `docker-sandboxes-lifecycle`", "adjacent-skill", "reviewed", None),
("kits-lifecycle-only", "docker-sandboxes-kits", "Please remove every stopped sbx sandbox from my local machine.", "docker-sandboxes-lifecycle", "This is standalone sandbox removal independent of kit content.", "Do not use this skill when:\n- The task is creating, running, or removing the sandbox a kit is composed\n  into, independent of the kit's own content — use\n  `docker-sandboxes-lifecycle`", "adjacent-skill", "reviewed", None),
("kits-runtime-secret", "docker-sandboxes-kits", "How does an sbx service secret get injected by the proxy and which host is allowed to receive it?", "docker-sandboxes-network-credentials", "The request is runtime credential and proxy behavior.", "Do not use this skill when:\n- The task is what a credential or network rule actually does at runtime\n  (proxy injection, allow/deny precedence, the policy a sandbox currently\n  has), where a user stores a secret value, or secrets and policy unrelated\n  to any kit — use `docker-sandboxes-network-credentials`", "adjacent-skill", "reviewed", None),
("agent-config-run-cli", "docker-agent-config", "Which docker agent run safety mode should I use to require approvals for shell commands?", "docker-agent-run", "The task is operating Docker Agent, not authoring agent.yaml.", "Do not use this skill when:\n- The task is about running the CLI (`docker agent run` flags, `--safety`, `--sandbox`, aliases, worktrees) — use `docker-agent-run`", "adjacent-skill", "reviewed", None),
("agent-config-compose", "docker-agent-config", "How should I modify a Docker Compose health check for this application?", "docker-compose-patterns", "The request is generic Compose configuration without Docker Agent authoring.", "Do not use this skill when:\n- The task is about a generic Dockerfile or Compose service unrelated to Docker Agent — use `docker-build-strategies` or `docker-compose-patterns`", "cross-product", "reviewed", None),
("agent-run-config-edit", "docker-agent-run", "Edit my agent.yaml to add an MCP filesystem toolset and two sub-agents.", "docker-agent-config", "The task authoring agent.yaml configuration.", "Do not use this skill when:\n- The task is writing or editing the `agent.yaml` itself (models, toolsets, sub_agents) — use `docker-agent-config`", "adjacent-skill", "reviewed", None),
("agent-run-deploy", "docker-agent-run", "How do I expose my Docker Agent as an MCP server and share it to Docker Hub?", "docker-agent-deploy", "The request is serving and distributing an agent.", "Do not use this skill when:\n- The task is exposing an agent as a server (`serve`), sharing it via a registry (`share`), or evaluating it (evaluation sessions, `--baseline` regression gates) — use `docker-agent-deploy`", "adjacent-skill", "reviewed", None),
("agent-deploy-config", "docker-agent-deploy", "I need to add a model provider and toolset to agent.yaml before changing deployment settings.", "docker-agent-config", "The primary task is agent configuration authoring.", "Do not use this skill when:\n- The task is authoring the agent.yaml itself (models, toolsets, sub_agents) — use `docker-agent-config`", "adjacent-skill", "reviewed", None),
("agent-deploy-run", "docker-agent-deploy", "What flag makes docker agent run automatically approve tool calls?", "docker-agent-run", "The task is an interactive run configuration, not deployment.", "Do not use this skill when:\n- The task is running the agent interactively on a developer's machine, choosing `--safety`/`--sandbox`, or aliases — use `docker-agent-run`", "adjacent-skill", "reviewed", None),
("docs-specific-compose", "docker-docs", "The depends_on health condition in this Compose file is not behaving correctly; debug the service startup order.", "docker-compose-patterns", "The task is owned by a specific Compose procedure.", "Do not use this skill when:\n- A more specific Docker skill owns the workflow: `docker-project-foundations`,\n  `docker-build-strategies`, `docker-compose-patterns`,\n  `docker-sandboxes-lifecycle`, `docker-sandboxes-network-credentials`,\n  `docker-sandboxes-kits`, `docker-agent-config`,\n  `docker-agent-run`, `docker-agent-deploy`, or\n  `docker-destructive-guardrails`. Use that skill for the procedure, and use\n  this one only to check a detail against current docs.", "cross-product", "reviewed", None),
("docs-third-party-postgres", "docker-docs", "How should I tune PostgreSQL MVCC settings for the container in my application?", "third-party-docs", "This is a third-party database configuration question. No Docker skill owns PostgreSQL configuration; use PostgreSQL's own documentation.", "Do not use this skill when:\n- The question is about third-party software that runs in containers, such as\n  PostgreSQL configuration or Kubernetes manifests. Use that project's own\n  documentation.", "unrelated-task", "reviewed", None),
("guardrails-compose-cleanup", "docker-destructive-guardrails", "In this Compose project, which docker compose down -v options remove named volumes?", "docker-compose-patterns", "The destructive operation is Compose-specific.", "Do not use this skill when:\n- The destructive command in question is Compose-specific (`docker compose down -v`, `docker compose rm -v`, `docker volume rm`/`docker volume prune` in a Compose project) — use `docker-compose-patterns` directly", "adjacent-skill", "reviewed", None),
("guardrails-dockerfile-authoring", "docker-destructive-guardrails", "Review this Dockerfile for a cache mount that may leave build secrets in a layer.", "docker-build-strategies", "No deletion or cleanup operation is involved.", "Do not use this skill when:\n- The task is authoring or reviewing a Dockerfile or `compose.yaml` with no cleanup or deletion involved", "adjacent-skill", "reviewed", None),
]


def main() -> None:
    catalog = yaml.safe_load((UPSTREAM / "catalog.yaml").read_text())
    catalog_by_id = {s["id"]: s for s in catalog["skills"]}
    cases = []
    seq = 1
    for slug, target, prompt, owner, reason, exclusion, category, status, ambiguity in CASES:
        if target not in catalog_by_id:
            raise RuntimeError(f"Unknown target: {target}")
        skill_dir = catalog_by_id[target]["path"]
        skill_file = UPSTREAM / skill_dir / "SKILL.md"
        cases.append({
            "case_id": f"NC-{seq:03d}-{slug}",
            "target_skill_id": target,
            "prompt": prompt,
            "expected_target_activation": False,
            "expected_owning_skill": None if owner in ("third-party-docs",) else owner,
            "evaluation_scope": (
                "first-skill-selection"
                if slug == "build-first-scaffold"
                else "task-level"
            ),
            "reason_target_should_not_activate": reason,
            "source_file": f"{skill_dir}/SKILL.md",
            "exclusion_text": exclusion,
            "pinned_upstream_commit": COMMIT,
            "skill_sha256": hashlib.sha256(skill_file.read_bytes()).hexdigest(),
            "category": category,
            "review_status": status,
            "ambiguity": ambiguity,
        })
        seq += 1
    out = Path(__file__).with_name("cases.json")
    out.write_text(json.dumps(cases, indent=2) + "\n")

    counts = {}
    for c in cases:
        counts[c["target_skill_id"]] = counts.get(c["target_skill_id"], 0) + 1
    reviewed = sum(c["review_status"] == "reviewed" for c in cases)
    unresolved = sum(c["review_status"] == "needs-docker-review" for c in cases)
    lines = [
        "# Negative-control dataset summary",
        "",
        f"- Pinned upstream commit: `{COMMIT}`",
        f"- Catalogued skills: {len(catalog_by_id)}",
        f"- Authored cases: {len(cases)}",
        f"- Reviewed cases: {reviewed}",
        f"- Cases needing Docker review: {unresolved}",
        "",
        "## Coverage",
        "",
    ]
    for skill in sorted(catalog_by_id):
        lines.append(f"- `{skill}`: {counts.get(skill, 0)} cases")
    lines += ["", "## Review notes", ""]
    for c in cases:
        if c["evaluation_scope"] == "first-skill-selection":
            lines.append(
                f"- `{c['case_id']}` evaluates the initial skill choice only; "
                "a later relevant skill is not a failure."
            )
        if c["review_status"] == "needs-docker-review":
            lines.append(f"- `{c['case_id']}`: {c['ambiguity']}")
    if not any(c["review_status"] == "needs-docker-review" for c in cases):
        lines.append("- No cases remain flagged for Docker review.")
    Path(__file__).with_name("SUMMARY.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
