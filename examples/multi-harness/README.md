# Multi-harness

Route work with the Warp Agent harness, implement with Claude Code, and review
with Codex. Set each worker's harness and runner in its file under `workers/`.

The blueprint in `factory.yaml` routes `intake` → `implement` → `review` →
`handoff`. Corrections use the same PR and return to independent review.
Questions pause the affected stage until you answer. The workflow ends after
handoff; a person merges the PR.

## What this example shows

- `model: <id>` is shorthand for the Warp Agent harness. The `model` and
  `harness` fields are mutually exclusive everywhere. `workerDefaults` must
  declare one of them, and workers can declare neither and inherit the default.
- Each worker can declare a `harness` block with a `type` and a harness-native
  `model`. Use `oz` for the Warp Agent harness, `claude` or its alias
  `claude-code` for Claude Code, and `codex` for Codex. The schema also accepts
  `gemini` and `pi`. Set
  `reasoningLevel` only where the harness's catalog defines levels. Codex
  models take one, but current Claude models don't.
- Harness authentication uses `auth.source: managedSecret` and a named team
  secret.
- The reviewer uses a different model family than the implementer.

## Directory structure

```
factory.yaml                 workerDefaults.model: auto (Warp Agent harness)
workers/
  foreman/worker.md           inherits the Warp Agent default
  implementer/worker.md       harness: claude / opus, runner: linux-arm64
  reviewer/worker.md          harness: codex / gpt-5.3-codex / reasoningLevel: high
automations/
  issue-labeled/automation.md
runners/
  linux-standard.yaml        linux/x86_64
  linux-arm64.yaml           linux/aarch64
```

## Runner configuration

Select each worker's harness with `harness` and its compute with `runner`.

The supported platforms are `linux/x86_64`, `linux/aarch64`,
`macos/aarch64`, and `windows/x86_64`. macOS supports only `aarch64`, and
Windows supports only `x86_64`. When you switch a runner to
`aarch64`, make sure its `dockerImage` publishes an arm64 variant. The
`ubuntu:24.04` image does.

## Create the required secrets

The two harness `auth` blocks reference managed secrets by name. Before you
apply this definition, create both secrets as team-scoped harness API-key
secrets. Don't create them as raw values, because applying the definition rejects a
`raw_value` secret for harness authentication.

Factory workers can select only team secrets. A `--personal` secret works
only for your own ad hoc runs.

```bash
oz secret create claude api-key --team ANTHROPIC_API_KEY   # Anthropic API key
oz secret create codex api-key --team OPENAI_API_KEY       # OpenAI API key
```

The CLI prompts for each key without displaying it. For the web-app flow
and other credential types, see
[third-party harness authentication](https://docs.warp.dev/factories/harnesses/authentication/).

Self-hosted workers can use `auth.source: workerEnvironment` instead. It reads
credentials from the worker's environment and takes no `secretName`.

## Customize the example

1. Confirm that your team has access to each harness you enable. Access
   depends on your plan and workspace settings, and a team admin can disable
   a harness. See the [harness docs](https://docs.warp.dev/factories/harnesses/).
2. Create the Anthropic and OpenAI API-key secrets described in
   [Create the required secrets](#create-the-required-secrets).
3. Replace `acme/api-service` in `factory.yaml` and
   `automations/issue-labeled/automation.md`.
4. Choose your harness models. The `model` field inside a `harness` block uses
   the harness's own model names, not Warp Agent model IDs.
