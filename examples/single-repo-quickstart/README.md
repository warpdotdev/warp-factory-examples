# Single-repo quickstart

Turn labeled GitHub issues into pull requests in a single repository. When a
maintainer adds the `factory-ready` label to an issue, the foreman hands it off
to an implementation worker, which opens a pull request for human review and
merge.

## File structure

```text
single-repo-quickstart/
├── factory.yaml                             # Repository, alias, and shared worker defaults
├── workers/
│   ├── foreman/worker.md                    # Receives issues, delegates implementation, posts updates
│   └── implementer/worker.md                # Implements the requested change and opens a pull request
├── automations/
│   └── issue-labeled/automation.md          # Triggers when a GitHub issue gets the factory-ready label
└── runners/
    └── linux-small.yaml                     # Linux sandbox (2 vCPUs, 4 GB RAM, node:22-bookworm-slim)
```

## How it works

- **Intake**: `automations/issue-labeled/automation.md` listens for GitHub
  issues in `acme/api-service` labeled `factory-ready` and sends the issue to
  the foreman.
- **Delegation**: The foreman restates the deliverable, coordinates
  implementation with `implementer`, and posts progress comments on the issue.
- **Shared defaults**: Both workers inherit `model: auto` and `runner:
  linux-small` from `workerDefaults` in `factory.yaml` (see the
  [Open Factory Spec `factory.yaml` guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/factory.md)).
- **Runner**: `runners/linux-small.yaml` provides a 2-vCPU, 4 GB Linux sandbox
  using `node:22-bookworm-slim`. Linux runners take their toolchain from
  `platform.linux.dockerImage` (and use power-of-two instance shapes), so pick
  an image that already includes your project's language and tools (see the
  [Open Factory Spec runners guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/runners.md)).

## Customize the example

Copy the entire `single-repo-quickstart` directory into your own repository
before making these changes. See [Use an example](../../README.md#use-an-example)
for the shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` and
   `automations/issue-labeled/automation.md` with a repository your Warp team's
   GitHub installation can access.
2. Set `alias` in `factory.yaml` to the handle people use to @-mention the
   foreman.
3. Replace `dockerImage` in `runners/linux-small.yaml` with an image for your
   stack.
4. Optionally, set `workerDefaults.model` to a specific Warp Agent model ID.

This example stays inline without a blueprint to show the smallest possible
factory layout with hand-written workers. To start from Warp's maintained
multi-stage workflow with zero local worker files, extend `warp/core@^1` as
shown in [`examples/core-blueprint-minimal`](../core-blueprint-minimal).

For triage, committed-spec approval, and independent review of revisions, see
[`sdlc-issue-to-pr`](../sdlc-issue-to-pr).
