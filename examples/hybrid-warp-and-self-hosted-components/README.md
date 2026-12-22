# Hybrid Warp-hosted and self-hosted Factory Components

Combines Warp-hosted Factory Components (`warp/core@^1` and
`warp/core/task-worker@^1`) with self-hosted organization defaults, runners,
model routers, scorers, and skills imported from your own Git repository.

## Why combine both hosting models

- **Warp-hosted workflow (`warp/core@^1`)** — Receive automatic semantic-version
  updates to Warp's maintained triage, spec, implement, security-check, and
  review stages without maintaining a custom blueprint.
- **Self-hosted org standards (`imports/platform.yaml`)** — Centralize your
  company's `settings`, `runners`, `routers`, `scorers`, and `skills` in one
  internal repository (see
  [`examples/shared-components-source`](../shared-components-source)) and roll
  them out across every factory tracking `heads/main`.

## Key wiring in this example

- `factory.yaml` inherits org-wide `settings` with `extends: platform/org-defaults`
  and Warp's core workflow with `blueprint.extends: warp/core@^1`.
- `imports/platform.yaml` uses `heads/main` to explicitly track the `main`
  branch even if a tag named `main` exists, and selectively imports `settings`,
  `runners`, `routers`, `scorers`, and `skills`.
- `workers/task-worker/worker.md` extends the Warp-hosted worker
  `warp/core/task-worker@^1` while assigning your self-hosted
  `runner: platform/linux-build` and `model: router:platform/by-task`.
- `skills/core-skills.yaml` supplies the four skills required by `warp/core@^1`.

## Customize the example

1. Replace `acme/web-app` and `acme/factory-components` in `factory.yaml` and
   `imports/platform.yaml` with your own repositories.
2. Adjust `params` in `factory.yaml` and `workers/task-worker/worker.md` to
   match your team's verification and merge policies.
3. Confirm your Warp Factories team is on the Enterprise plan for hosting your
   own Factory Components (Warp-hosted `warp/core@^1` is available on Start,
   Scale, and Enterprise).

See [Using Factory Components](https://docs.warp.dev/factories/shared-components/)
and
[Hosting your own Factory Components](https://docs.warp.dev/factories/shared-components/hosting-your-own/).
