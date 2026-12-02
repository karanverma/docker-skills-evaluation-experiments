# Negative-control dataset summary

- Pinned upstream commit: `19943770ff36bcc38582d7df221e9c3679072705`
- Catalogued skills: 11
- Authored cases: 22
- Reviewed cases: 20
- Cases needing Docker review: 2

## Coverage

- `docker-agent-config`: 2 cases
- `docker-agent-deploy`: 2 cases
- `docker-agent-run`: 2 cases
- `docker-build-strategies`: 2 cases
- `docker-compose-patterns`: 2 cases
- `docker-destructive-guardrails`: 2 cases
- `docker-docs`: 2 cases
- `docker-project-foundations`: 2 cases
- `docker-sandboxes-kits`: 2 cases
- `docker-sandboxes-lifecycle`: 2 cases
- `docker-sandboxes-network-credentials`: 2 cases

## Unresolved ambiguities

- `NC-004-build-first-scaffold`: The prompt spans both Dockerfile and Compose setup; the catalog's order rule may make sequential skill use appropriate.
- `NC-020-docs-third-party-postgres`: No catalog skill owns the PostgreSQL procedure; docker-docs should not supersede PostgreSQL documentation.
