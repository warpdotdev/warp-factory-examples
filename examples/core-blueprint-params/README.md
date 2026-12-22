# Core blueprint with parameters

Extend [`warp/core@^1`](https://docs.warp.dev/factories/shared-components/) and
tune team policies through named stage parameters in `factory.yaml` and paired
worker parameters in thin local overlays under `workers/`.

## File structure

```text
core-blueprint-params/
├── factory.yaml                             # warp/core@^1 extension, worker mappings, and stage params
├── workers/
│   ├── foreman/worker.md                    # Extends warp/core/foreman@^1 with paired policy params
│   └── task-worker/worker.md                # Extends warp/core/task-worker@^1 with paired policy params
├── skills/
│   └── core-skills.yaml                     # References required warp/core skills (pre-work-checks, code-quality, code-review, ui-verification)
├── automations/
│   └── issue-labeled/automation.md          # Triggers when a GitHub issue gets the factory-ready label
└── runners/
    └── linux-standard.yaml                  # Linux sandbox (4 vCPUs, 8 GB RAM, node:22-bookworm-slim)
```

## How it works

- **Stage parameters (`blueprint.params`)**: `factory.yaml` configures
  `warp/core@^1` stages using flat stage names (`triage`, `spec`, `implement`,
  `review`):
  - `issue_tracking: always` and `bug_reproduction: always` require triage to
    track every change and reproduce bugs before moving forward.
  - `visual_verification: opt_in` is set consistently across `triage`, `spec`,
    `implement`, and `review` so browser checks run only when requested.
  - `implement.verification_instructions` adds concrete test and lint commands
    using the `{ text: "..." }` text-slot form.
- **Paired worker parameters**: `workers/foreman/worker.md` and
  `workers/task-worker/worker.md` extend `warp/core/foreman@^1` and
  `warp/core/task-worker@^1` and are mapped via `blueprint.workers`. Both set
  matching `merge_policy: human_only` and `pr_approval_policy: no_bot_approval`
  values so the foreman and task worker stay aligned, alongside paired autonomy
  settings (`relay_decisions` and `escalate_tradeoffs`) and
  `additional_instructions`.
- **Hosted researcher**: Because `warp/core/researcher` needs no overrides, it
  has no local file under `workers/` and runs directly from `warp/core@^1`.
- **Required core skills**: `skills/core-skills.yaml` supplies `pre-work-checks`,
  `code-quality`, `code-review`, and `ui-verification`, which `warp/core@^1`
  stages expect because hosted workers do not install skill files.
- **Parameter boundaries**: Parameters customize worker instructions only. They
  do not grant credentials, tool access, or permission to bypass repository
  branch protections or human checkpoints.

## Customize the example

Copy the entire `core-blueprint-params` directory into your own repository
before making these changes. See [Use an example](../../README.md#use-an-example)
for the shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` and
   `automations/issue-labeled/automation.md` with a repository your Warp team's
   GitHub installation can access.
2. Create the `factory-ready` label in your repository (or change `labels` in
   `automations/issue-labeled/automation.md`).
3. Update `implement.verification_instructions.text` in `factory.yaml` to match
   your repository's test and lint commands.
4. Review the parameter values in `factory.yaml` and `workers/*/worker.md`
   against the full parameter definitions in
   [`warpdotdev/factory-components`](https://github.com/warpdotdev/factory-components).
5. Replace `dockerImage` in `runners/linux-standard.yaml` with an image
   carrying your repository's toolchain, and set `alias` in `factory.yaml`.
6. Keep `skills/core-skills.yaml` (optionally pinning a ref in `source`) or
   replace it with local copies under `skills/`.
