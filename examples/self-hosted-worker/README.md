# Self-hosted worker

Run [`warp/core@^1`](https://docs.warp.dev/factories/shared-components/) on a
managed self-hosted worker with zero local `workers/` files. Warp coordinates
the factory while your self-hosted worker checks out repositories, runs
commands, and provides the sandbox filesystem on your own infrastructure.

## File structure

```text
self-hosted-worker/
├── factory.yaml                             # Repository, warp/core@^1 blueprint, and workerHost: factory-worker
├── skills/
│   └── core-skills.yaml                     # References required warp/core skills (pre-work-checks, code-quality, code-review, ui-verification)
├── automations/
│   └── issue-labeled/automation.md          # Triggers when a GitHub issue gets the factory-ready label
└── runners/
    └── linux-worker.yaml                    # Linux sandbox (4 vCPUs, 8 GB RAM, linux/x86_64, ubuntu:24.04)
```

## How it works

- **Shared `warp/core@^1` workflow**: `factory.yaml` sets
  `blueprint.extends: warp/core@^1` and omits `workers/`. `workerDefaults`
  (`model: auto`, `runner: linux-worker`, `workerHost: factory-worker`) applies
  automatically to the hosted foreman, task worker, and researcher.
- **Self-hosted execution**: Setting `workerHost: factory-worker` under
  `workerDefaults` in `factory.yaml` routes every run in this factory to that
  self-hosted worker. Local worker overlays or automations can override
  `workerHost` (for example, `workerHost: warp` to run a specific worker on
  Warp-hosted compute).
- **Platform matching**: The runner's platform must match your worker backend
  (see the [Open Factory Spec runners guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/runners.md)).
  This example targets the Docker backend (`linux/x86_64`), which runs Linux
  containers on `linux/amd64` or `linux/arm64` daemons. The worker binary
  itself runs on Linux, macOS, or Windows hosts; Kubernetes and Direct backends
  have their own platform requirements.

## Deploy the self-hosted worker

Before applying this definition, deploy a self-hosted worker with
`--worker-id factory-worker` (or your chosen ID). See the
[self-hosting quickstart](https://docs.warp.dev/factories/self-hosting/quickstart/)
and [self-hosting overview](https://docs.warp.dev/factories/self-hosting/).
Self-hosting requires an Enterprise plan and must be enabled for your team.

## Customize the example

Copy the entire `self-hosted-worker` directory into your own repository before
making these changes. See [Use an example](../../README.md#use-an-example) for
the shared setup procedure.

1. [Deploy a self-hosted worker](#deploy-the-self-hosted-worker).
2. Replace `acme/api-service` in `factory.yaml` and
   `automations/issue-labeled/automation.md` with your repository.
3. Set `workerHost` in `factory.yaml` to your worker's `--worker-id`.
4. Set `platform.arch` in `runners/linux-worker.yaml` to match your Docker
   daemon (`x86_64` for `linux/amd64` or `aarch64` for `linux/arm64`).
5. Keep `skills/core-skills.yaml` (optionally pinning a ref in `source`) or
   replace it with local copies of the required `warp/core` skills under
   `skills/`.
6. Optionally, to route a specific worker back to Warp-hosted compute, add a
   local overlay under `workers/` that extends its hosted counterpart (for
   example, `extends: warp/core/task-worker@^1` with `workerHost: warp`) and
   map it in `factory.yaml` under `blueprint.workers` (for example,
   `warp/core/task-worker: task-worker`) or assign it to specific stages with
   `blueprint.staffing`.
