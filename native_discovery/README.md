# Native Claude Code and Codex discovery evaluation

This runner is a local procedure for Docker-supported native harnesses. It does
not claim native discovery until the harness binary, authentication, plugin
installation, session transcript, and observed skill load are all available.

## Install a pinned Docker Skills snapshot

Use an immutable release tag or commit, not a rolling `main` checkout:

```bash
npx skills add https://github.com/docker/skills/tree/<tag-or-commit> \
  --skill docker-sandboxes-network-credentials --agent claude-code --yes
npx skills add https://github.com/docker/skills/tree/<tag-or-commit> \
  --skill docker-sandboxes-network-credentials --agent codex --yes
```

Alternative native plugin installation is documented in the upstream README.
Record the exact plugin method and pinned commit.

## Run

```bash
python native_discovery/run_native.py --harness claude-code --prompt P1 --positive-control
python native_discovery/run_native.py --harness claude-code --prompt P1
python native_discovery/run_native.py --harness codex --prompt P1 --positive-control
python native_discovery/run_native.py --harness codex --prompt P1
```

The runner first records availability and rejects execution when the harness
binary is missing. It can run explicit positive controls, but only direct
prompts that name loading behavior establish an observed load.

For cold trials, use P1, P3, P4, N1, and N2 from
`discovery_evals/replication_prompts.json`. Run one positive-control trial first,
then five fresh sessions per prompt per available harness.

Do not run `sbx policy reset`, perform real secret injection, or use production
credentials. Record transcripts without credentials or environment variables.
