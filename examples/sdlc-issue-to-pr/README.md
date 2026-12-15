# Issue to pull request

Route requests from Slack, Linear, and GitHub across multiple repositories
through triage, optional specification, implementation, independent review, and
merge verification. This example extends the standard software-development
roles with a dedicated macOS worker for an iOS repository, custom skills,
multiple runners, and automated scorers.

For Warp's shipped default blueprint, see
[`warp-default-blueprint`](../warp-default-blueprint).

## File structure

```text
sdlc-issue-to-pr/
├── factory.yaml                                         # Repositories, integrations, defaults, and blueprint
├── workers/
│   ├── foreman/worker.md                                # Handles intake, handoff, gates, and merge verification
│   ├── triage/worker.md                                 # Investigates bugs and scope (model: auto-efficient)
│   ├── spec/worker.md                                   # Commits specs in draft PRs for human approval
│   ├── implementer/                                     # Implements non-mobile changes on linux-build
│   │   ├── worker.md
│   │   └── skills/testing-standards/SKILL.md            # Testing skill available only to implementer
│   ├── mobile-build/worker.md                           # Implements and tests acme/ios-app on macos-build
│   └── reviewer/worker.md                               # Independently reviews PRs (model: auto-genius)
├── automations/
│   ├── slack-app-mentions/automation.md                 # Triggers on Slack @-mentions
│   ├── slack-dms/automation.md                          # Triggers on Slack direct messages
│   ├── linear-agent-sessions/automation.md              # Triggers on Linear agent sessions
│   ├── github-mention-assign/automation.md              # Triggers on labeled GitHub mentions or assignments (non-iOS repos)
│   └── github-pr-closed-or-merged/automation.md         # Verifies merge state across all 3 repos on PR close or merge
├── skills/
│   └── repository-conventions/SKILL.md                  # Shared repository conventions loaded by all workers
├── scorers/
│   ├── task-compliance/scorer.md                        # Classifies implementer runs (selfImprovement enabled)
│   └── review-quality/scorer.md                         # Classifies reviewer runs
└── runners/
    ├── linux-standard.yaml                              # 4 vCPUs, 8 GB RAM, ubuntu:24.04 (default)
    ├── linux-build.yaml                                 # 8 vCPUs, 16 GB RAM, golang:1.24-bookworm
    └── macos-build.yaml                                 # 6 vCPUs, 14 GB RAM, macos/aarch64
```

## How it works

The blueprint in `factory.yaml` coordinates eight stages: `intake`, `triage`,
`spec`, `implement`, `mobile-build`, `review`, `handoff`, and `completion`
(see the [Open Factory Spec blueprints guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/blueprints.md)
for the portable blueprint format).

- **Routing and human gates**: Work skips straight to `spec`, `implement`, or
  `mobile-build` when cause and scope are already known. Planning runs when
  requested or when work is large or ambiguous, pausing at `spec-review` for
  approval of the committed spec. Review findings that require a product choice
  pause at `human-decision`. Delivered pull requests wait at `handoff-decision`
  until a human requests revisions, cancels, or merges; `completion` verifies
  every required pull request is merged (closing without merging does not count
  as completion).
- **Per-worker models and runners**: `triage` uses `auto-efficient` and
  `reviewer` uses `auto-genius` so review uses a different model than
  `implementer`. `linux-standard` handles prose and triage stages; `linux-build`
  compiles Go services; `macos-build` builds and tests `acme/ios-app` on a
  macOS VM (macOS runners take an optional `mac.version` instead of
  `dockerImage` and run on `aarch64` only).
- **Scoped skills**: Skills under `skills/` load for every worker; skills under
  `workers/<name>/skills/` load only for that worker.
- **GitHub intake filters**: `github-mention-assign` watches `acme/api-service`
  and `acme/webapp` (not `acme/ios-app`) and combines `mentioned` and
  `assignees` (`[warp, warp-factory]`) with `labels: ["factory:Acme"]` using
  AND: items must carry the factory label before a mention or assignment
  triggers a run.
  `github-pr-closed-or-merged` watches all three repositories for labeled pull
  requests so iOS pull requests are verified on merge too.

## Customize the example

Copy the entire `sdlc-issue-to-pr` directory into your own repository before
making these changes. See [Use an example](../../README.md#use-an-example) for
the shared setup procedure.

1. Replace `acme/api-service` and `acme/webapp` in `factory.yaml`, both GitHub
   automations, and the `linux-build` setup command with your repositories.
2. Replace `acme/ios-app` in `factory.yaml`, `workers/mobile-build/worker.md`,
   and `automations/github-pr-closed-or-merged/automation.md` (or remove
   `workers/mobile-build/`, `runners/macos-build.yaml`, the `ios-app` entries,
   and all `mobile-build` blueprint branches together if you have no macOS
   work).
3. Set `alias` in `factory.yaml` and update `"factory:Acme"` in both GitHub
   automations to `"factory:<your-alias>"`.
4. Connect Slack and Linear to your Warp team, or remove either integration
   along with its automations.
5. Replace `skills/repository-conventions/SKILL.md` and
   `workers/implementer/skills/testing-standards/SKILL.md` with your real
   conventions.
6. Optionally narrow `automations/linear-agent-sessions/automation.md` with
   `teams`, `projects`, `labels`, or `keywords` (connect Linear before applying
   name-based filters like `teams` or `projects`).

### Use Jira instead of Linear

This example uses Linear, though a factory can attach Jira, Linear, or both.
To switch this example to Jira:

1. Replace `- type: linear` with `- type: jira` in `factory.yaml` (or keep
   both entries if you use both trackers).
2. Add a `jira` / `agent_session_created` automation filtered by
   `project_keys`. Remove `automations/linear-agent-sessions/` if you are
   switching entirely to Jira, or keep it if you use both trackers.
3. Update tracker references in the `triage` stage and `workers/triage/worker.md`.

This example keeps its inline blueprint to show a custom eight-stage graph with
a dedicated macOS mobile-build branch. If you want Warp's maintained workflow
without maintaining stage prompts yourself, start from `warp/core@^1` in
[`examples/warp-default-blueprint`](../warp-default-blueprint) or
[`examples/core-blueprint-params`](../core-blueprint-params).

For advisory review of human-authored pull requests, see
[`code-review-only`](../code-review-only). For scheduled maintenance, see
[`common-automations`](../common-automations).
