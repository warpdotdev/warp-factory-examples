# Core blueprint minimal

The smallest way to adopt Warp's maintained
[`warp/core@^1`](https://docs.warp.dev/factories/shared-components/) workflow:
one `factory.yaml`, one skill reference file for the core blueprint's required
skills, one runner, one trigger automation, and no `workers/` directory.

## File structure

```text
core-blueprint-minimal/
├── factory.yaml                             # Repository, defaults, and blueprint.extends: warp/core@^1
├── skills/
│   └── core-skills.yaml                     # References required warp/core skills (pre-work-checks, code-quality, code-review, ui-verification)
├── automations/
│   └── issue-labeled/automation.md          # Triggers when a GitHub issue gets the factory-ready label
└── runners/
    └── linux-standard.yaml                  # Linux sandbox (4 vCPUs, 8 GB RAM, ubuntu:24.04)
```

## How it works

- **Zero local workers**: `factory.yaml` sets `blueprint.extends: warp/core@^1`
  and omits `workers/`. Warp supplies the hosted foreman (`warp/core/foreman`),
  task worker (`warp/core/task-worker`), and researcher (`warp/core/researcher`)
  automatically, applying `workerDefaults` (`model: auto`, `runner:
  linux-standard`) to every stage.
- **Maintained workflow**: Incoming requests route to read-only `research` for
  bounded questions or through `triage`, `spec`, `implement`, `security-check`,
  and `review` for code changes, with human checkpoints for scoping, spec
  approval, and pull request handoff.
- **Automatic `^1` updates**: Using `^1` tracks compatible updates within
  `warp/core` major version `1` automatically. Pin an exact version (such as
  `warp/core@1.0.0`) if you want manual upgrade control.
- **Required core skills**: Hosted `warp/core` workers do not install skill
  files on their own, while `warp/core@^1` stages expect `pre-work-checks`,
  `code-quality`, `code-review`, and `ui-verification`. `skills/core-skills.yaml`
  references those four skills from this public repository so the definition is
  complete without copying four skill directories.
- **When to add local overlays**: Add a local `workers/` directory only when
  you need to tune worker parameters (`merge_policy`, `autonomy`,
  `additional_instructions`), pick a different model or harness per worker, or
  target local workers from scorers. See
  [`examples/core-blueprint-params`](../core-blueprint-params) and
  [`examples/multi-harness`](../multi-harness).

## Customize the example

Copy the entire `core-blueprint-minimal` directory into your own repository
before making these changes. See [Use an example](../../README.md#use-an-example)
for the shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` and
   `automations/issue-labeled/automation.md` with a repository your Warp team's
   GitHub installation can access.
2. Create the `factory-ready` label in your repository (or change `labels` in
   `automations/issue-labeled/automation.md`).
3. Set `alias` in `factory.yaml` to your factory's display handle.
4. Replace `dockerImage` in `runners/linux-standard.yaml` with an image
   carrying your repository's toolchain, and optionally set
   `workerDefaults.model`.
5. Keep `skills/core-skills.yaml` (optionally pinning a tag or commit ref in
   `source`) or replace it with local copies under `skills/` if your team
   customizes those playbooks.
