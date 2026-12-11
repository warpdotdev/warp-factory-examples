# Multi-harness

Coordinate work on the Warp Agent harness, implement changes with Claude Code,
and review pull requests with Codex. Each worker selects its own harness,
model, and runner under `workers/`.

## File structure

```text
multi-harness/
├── factory.yaml                             # Repository, Warp Agent defaults, and 4-stage blueprint
├── workers/
│   ├── foreman/worker.md                    # Coordinates intake and handoff on the Warp Agent harness
│   ├── implementer/worker.md                # Implements changes on Claude Code (opus) using linux-arm64
│   └── reviewer/worker.md                   # Reviews diffs on Codex (gpt-5.3-codex, high reasoning)
├── automations/
│   └── issue-labeled/automation.md          # Triggers when a GitHub issue gets the factory-ready label
└── runners/
    ├── linux-standard.yaml                  # Linux x86_64 sandbox (4 vCPUs, 8 GB RAM, ubuntu:24.04)
    └── linux-arm64.yaml                     # Linux aarch64 sandbox (4 vCPUs, 8 GB RAM, ubuntu:24.04)
```

## How it works

The blueprint in `factory.yaml` runs four stages: `intake` → `implement` →
`review` → `handoff`. Revisions reuse the same branch and pull request and
return to independent review; questions pause the active stage until a human
answers, and a human merges the pull request.

- **Per-worker harnesses**: `model` (shorthand for the Warp Agent harness) and
  `harness` are mutually exclusive. `workerDefaults` sets `model: auto` for the
  foreman, while `implementer` and `reviewer` each declare a `harness` block
  (`claude` and `codex`) with harness-native model names (see the
  [Open Factory Spec workers guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/workers.md)).
  Supported harness types are `oz`, `claude` (or `claude-code`), `codex`, and
  `pi`.
- **Cross-family review**: Using a different harness and model family for
  review keeps implementation and review independent.
- **Per-worker runners**: Supported runner platforms are `linux/x86_64`,
  `linux/aarch64`, `macos/aarch64`, and `windows/x86_64` (see the
  [Open Factory Spec runners guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/runners.md)).
  When using `linux/aarch64`, choose a `dockerImage` that publishes an arm64
  variant (such as `ubuntu:24.04`).

## Create the required secrets

The Claude Code and Codex workers authenticate with team-scoped harness
API-key secrets (`auth.source: managedSecret`). Create both secrets before
applying this definition. Raw-value secrets and `--personal` secrets are
rejected for factory harness authentication:

```bash
oz secret create claude api-key --team ANTHROPIC_API_KEY
oz secret create codex api-key --team OPENAI_API_KEY
```

To create secrets in the web app or use other credential types, see
[third-party harness authentication](https://docs.warp.dev/factories/harnesses/authentication/).
Self-hosted workers can use `auth.source: workerEnvironment` instead, which
reads credentials from the worker's environment without `secretName`.

## Customize the example

Copy the entire `multi-harness` directory into your own repository before
making these changes. See [Use an example](../../README.md#use-an-example) for
the shared setup procedure.

1. Confirm your team has access to each harness you enable. See
   [Harnesses](https://docs.warp.dev/factories/harnesses/).
2. Create the `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` team secrets above.
3. Replace `acme/api-service` in `factory.yaml` and
   `automations/issue-labeled/automation.md` with your repository.
4. Adjust worker harnesses and models for your team (`reasoningLevel` is
   optional on `claude`, `codex`, and `pi`, and not supported on `oz`).
