# Hybrid Warp-hosted and self-hosted Factory Components

Combine Warp-hosted Factory Components (`warp/core@^1` and
`warp/core/task-worker@^1`) with your organization's own self-hosted `settings`,
`runners`, `routers`, `scorers`, and `skills` imported via
`imports/platform.yaml`.

Use this pattern when you want automatic semantic-version updates to Warp's
maintained core workflow while centralizing your company's runners, model
routing, security defaults, and review skills in one internal repository
(hosting your own components requires the Warp Factories **Enterprise** plan;
Warp-hosted `warp/core@^1` is available on Start, Scale, and Enterprise).

## File structure

```text
hybrid-warp-and-self-hosted-components/
├── factory.yaml                       # Extends platform/org-defaults settings + Warp-hosted warp/core@^1 blueprint
├── imports/
│   └── platform.yaml                  # Tracks @heads/main to import org settings, runners, routers, scorers, and skills
├── workers/
│   └── task-worker/worker.md          # Extends warp/core/task-worker@^1 on self-hosted runner + model router
└── skills/
    └── core-skills.yaml               # References the four skills required by warp/core@^1
```

## How it works

- **Warp-hosted workflow (`blueprint.extends: warp/core@^1`)**: `factory.yaml`
  inherits Warp's maintained `research`, `triage`, `spec`, `implement`,
  `security-check`, and `review` stages and sets `implement.visual_verification:
  always`.
- **Self-hosted org standards (`imports/platform.yaml`)**: Imports `org-defaults`
  settings, `linux-build` runner, `by-task` model router, `tests-run` scorer,
  and `code-review` skill from your shared-source repository (see
  [`examples/shared-components-source`](../shared-components-source)). Using
  `@heads/main` explicitly tracks the `main` branch even if a tag named `main`
  exists.
- **Cross-model worker overlay (`workers/task-worker/worker.md`)**: Extends the
  Warp-hosted worker `warp/core/task-worker@^1` while assigning your
  self-hosted `runner: platform/linux-build` and `model: router:platform/by-task`,
  plus team `merge_policy` and `additional_instructions`.
- **Required core skills (`skills/core-skills.yaml`)**: Supplies
  `pre-work-checks`, `code-quality`, `code-review`, and `ui-verification`,
  which `warp/core@^1` stages expect because hosted workers do not install
  skill files.

## Customize the example

Copy the entire `hybrid-warp-and-self-hosted-components` directory into your
own repository before making these changes. See
[Use an example](../../README.md#use-an-example) for the shared setup procedure.

1. Replace `acme/web-app` and `acme/factory-components` in `factory.yaml` and
   `imports/platform.yaml` with your own repositories, keeping the shared-source
   repository listed under `repositories` in `factory.yaml`.
2. Adjust `params` in `factory.yaml` and `workers/task-worker/worker.md` to
   match your team's verification and merge policies.
3. Set `alias` in `factory.yaml` to your factory's display handle.
4. Keep `skills/core-skills.yaml` (optionally pinning a ref in `source`) or
   import those skills from your own shared-source repository.

See [Using Factory Components](https://docs.warp.dev/factories/shared-components/)
and
[Hosting your own Factory Components](https://docs.warp.dev/factories/shared-components/hosting-your-own/).
