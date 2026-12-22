# Embedded core blueprint

Wrap Warp's published [`warp/core@^1`](https://docs.warp.dev/factories/shared-components/)
blueprint inside a custom outer stage (`blueprint.stages.engineering.extends`)
and customize it with `staffing`, `workers`, `params`, and `gateOverrides`.

## File structure

```text
embedded-core-blueprint/
├── factory.yaml                             # Outer intake stage wrapping embedded warp/core@^1 engineering stage
├── workers/
│   ├── foreman/worker.md                    # Extends warp/core/foreman@^1 for outer intake and core coordination
│   ├── task-worker/worker.md                # Extends warp/core/task-worker@^1 for core lifecycle stages
│   └── reviewer/worker.md                   # Dedicated independent reviewer staffed onto review (auto-genius)
├── skills/
│   └── core-skills.yaml                     # References required warp/core skills (pre-work-checks, code-quality, code-review, ui-verification)
├── automations/
│   └── issue-labeled/automation.md          # Triggers when a GitHub issue gets the factory-ready label
└── runners/
    └── linux-standard.yaml                  # Linux sandbox (4 vCPUs, 8 GB RAM, ubuntu:24.04)
```

## How it works

The outer blueprint in `factory.yaml` starts at a local `intake` stage before
delegating in-scope issues to `engineering`, which extends `warp/core@^1`:

- **Nested blueprint extension**: `stages.engineering.extends: warp/core@^1`
  imports the full core workflow as one stage inside a custom outer graph,
  transitioning to `end` when `engineering` finishes.
- **Stage staffing (`staffing`)**: Reassigns the imported root `foreman` scope
  to the local `foreman` and staffs `review` with a dedicated `reviewer` worker
  (`model: auto-genius`) for an independent second pass.
- **Worker mapping (`workers`)**: Maps `warp/core/task-worker` everywhere else
  in `engineering` to the local `task-worker` overlay.
- **Stage parameters (`params`)**: Sets `visual_verification: opt_in`
  consistently across `triage`, `spec`, `implement`, and `review` using flat
  stage names so implementation and review agree on when visual proof is
  required.
- **Required core skills**: `skills/core-skills.yaml` loads `pre-work-checks`,
  `code-quality`, `code-review`, and `ui-verification` from this repository
  because hosted `warp/core` workers do not install skill files on their own.
- **Gate overrides (`gateOverrides`)**:
  - `spec.approval: null` removes the default spec-approval gate.
  - `implement.migration-review` adds a conditional human gate that pauses
    before continuing whenever a change adds or modifies a database migration
    or schema file.

## Customize the example

Copy the entire `embedded-core-blueprint` directory into your own repository
before making these changes. See [Use an example](../../README.md#use-an-example)
for the shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` (including the `intake` stage
   prompt) and `automations/issue-labeled/automation.md` with a repository your
   Warp team's GitHub installation can access.
2. Create the `factory-ready` label in your repository (or change `labels` in
   `automations/issue-labeled/automation.md`).
3. Adjust `gateOverrides` in `factory.yaml` to match the checkpoints your team
   wants to add or remove.
4. Set `alias` in `factory.yaml` and replace `dockerImage` in
   `runners/linux-standard.yaml` with an image carrying your repository's
   toolchain.
5. Keep `skills/core-skills.yaml` (optionally pinning a tag or commit ref in
   `source`) or replace it with local copies of `pre-work-checks`,
   `code-quality`, `code-review`, and `ui-verification` under `skills/`.
