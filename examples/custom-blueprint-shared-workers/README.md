# Custom blueprint with shared workers

Write your own inline blueprint (`investigate` → `deliver` → `end`) without
extending `warp/core@^1`, while still reusing Warp's maintained
[`warp/core` workers](https://docs.warp.dev/factories/shared-components/#extending-a-shared-worker)
through local overlays under `workers/`.

## File structure

```text
custom-blueprint-shared-workers/
├── factory.yaml                             # Custom inline 2-stage blueprint (investigate -> deliver -> end)
├── workers/
│   ├── foreman/worker.md                    # Extends warp/core/foreman@^1 with merge_policy and update rules
│   ├── researcher/worker.md                 # Extends warp/core/researcher@^1 (auto-efficient) with citation rules
│   └── task-worker/worker.md                # Extends warp/core/task-worker@^1 with merge_policy and scope rules
├── automations/
│   └── issue-labeled/automation.md          # Triggers when a GitHub issue gets the factory-ready label
└── runners/
    └── linux-standard.yaml                  # Linux sandbox (4 vCPUs, 8 GB RAM, ubuntu:24.04)
```

## How it works

- **Custom inline blueprint**: `factory.yaml` defines two stages directly
  without `blueprint.extends`. `investigate` inspects the repository read-only
  and either ends with a cited answer or hands scoped findings to `deliver`,
  which implements, verifies, and opens a pull request.
- **Worker-only `extends`**: Each local worker under `workers/` extends its
  Warp-hosted counterpart (`warp/core/foreman@^1`, `warp/core/researcher@^1`,
  and `warp/core/task-worker@^1`) instead of duplicating base coordination,
  read-only, and lifecycle prompt boilerplate.
- **Scoped customization**: Each overlay sets domain-specific
  `params.additional_instructions` (and paired `merge_policy: human_only` on
  `foreman` and `task-worker`), while `researcher` overrides `model:
  auto-efficient`.
- **When to use this pattern**: Use worker-only `extends` when your team needs
  a custom stage graph that does not match `warp/core@^1`, but still wants
  Warp-maintained worker behavior and automatic `^1` worker updates.

## Customize the example

Copy the entire `custom-blueprint-shared-workers` directory into your own
repository before making these changes. See
[Use an example](../../README.md#use-an-example) for the shared setup
procedure.

1. Replace `acme/api-service` in `factory.yaml` (including the `investigate`
   stage prompt) and `automations/issue-labeled/automation.md` with a
   repository your Warp team's GitHub installation can access.
2. Create the `factory-ready` label in your repository (or change `labels` in
   `automations/issue-labeled/automation.md`).
3. Adjust the `investigate` and `deliver` stage prompts and
   `params.additional_instructions` in `workers/*/worker.md` for your workflow.
4. Set `alias` in `factory.yaml` and replace `dockerImage` in
   `runners/linux-standard.yaml` with an image carrying your repository's
   toolchain.
