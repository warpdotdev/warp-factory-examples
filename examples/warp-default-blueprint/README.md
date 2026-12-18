# Warp's default blueprint

This example extends Warp's published [`warp/core@^1`](https://docs.warp.dev/factories/shared-components/)
blueprint for GitHub, Linear, and Slack. It answers codebase questions through
read-only research and turns change requests into reviewed pull requests with
human checkpoints along the way, while automatically receiving compatible
updates within `warp/core` major version `1`.

## File structure

```text
warp-default-blueprint/
├── factory.yaml                                    # Repositories, integrations, defaults, and warp/core@^1 blueprint
├── workers/
│   ├── foreman/worker.md                           # Thin overlay extending warp/core/foreman@^1
│   ├── task-worker/worker.md                       # Thin overlay extending warp/core/task-worker@^1
│   └── researcher/worker.md                        # Thin overlay extending warp/core/researcher@^1
├── skills/                                         # Shared instructions loaded by workers on demand
│   ├── code-quality/SKILL.md                       # Code quality standard for implementation and review
│   ├── code-review/SKILL.md                        # Review criteria, severities, and finding format
│   ├── pre-work-checks/SKILL.md                    # Existing-work discovery and scoping checklist
│   ├── ui-verification/SKILL.md                    # Visual proof standard for UI changes
│   ├── github/                                     # GitHub PR, branch, and review-thread workflow
│   │   ├── SKILL.md
│   │   └── scripts/resolve-threads                 # Helper to reply to and resolve PR review threads
│   ├── linear/SKILL.md                             # Linear issue tracking and agent-session updates
│   └── slack/SKILL.md                              # Slack thread communication and formatting
├── automations/                                    # Event triggers that start or resume factory runs
│   ├── GitHub issue labeled/automation.md          # Starts work when an issue gets the factory label
│   ├── GitHub mentions and assignments/automation.md # Starts work on @-mentions or assignments on labeled items
│   ├── GitHub PR labeled/automation.md             # Routes labeled PRs directly to the review stage
│   ├── GitHub PR review submitted/automation.md    # Routes submitted PR reviews back to implement
│   ├── GitHub PR closed or merged/automation.md    # Closes out owning work after merge; ignores unmerged closes
│   ├── Linear agent sessions/automation.md         # Starts work from Linear agent sessions in one team
│   ├── Slack app mentions/automation.md            # Starts work when someone @-mentions the factory
│   └── Slack DMs/automation.md                     # Starts work from direct messages to the factory
├── scorers/                                        # Automated rubrics that evaluate completed runs
│   ├── Code Quality/scorer.md                      # Evaluates implementation stage output
│   ├── Efficiency/scorer.md                        # Evaluates task-worker and foreman efficiency
│   ├── Procedure Compliance/scorer.md              # Checks adherence to stage procedures
│   ├── Stage Transition Compliance/scorer.md       # Checks valid blueprint stage transitions
│   ├── Task Compliance/scorer.md                   # Checks whether the final output meets the request
│   └── Verbosity/scorer.md                         # Checks concise communication
└── runners/
    └── linux-standard.yaml                         # Default Linux sandbox (4 vCPUs, 8 GB RAM, ubuntu:24.04)
```

## How it works

`factory.yaml` sets `blueprint.extends: warp/core@^1` and maps the three hosted
workers to local overlays under `workers/` using `blueprint.workers`. Every
incoming request arrives at the foreman, which routes it down one of two paths
provided by `warp/core@^1` (see
[Using shared factory components](https://docs.warp.dev/factories/shared-components/)):

- **Questions (`research`)**: Bounded informational questions ("how does X
  work?", "do we support Y?") go to the researcher. It inspects your
  repositories read-only and returns a cited answer for the foreman to relay.
  If the question turns out to need a code change or tracked work, it escalates
  to `work`.
- **Changes (`work`)**: Change requests, bug reports, tracked issues, and pull
  request reviews go to the task worker, which moves them through `triage`,
  `spec`, `implement`, `security-check`, and `review`. The blueprint pauses for
  human input at `scoping` when requirements are unclear, `approval` before
  implementing a spec, and `handoff` when a reviewed pull request is ready for
  a human to merge. Requests can also enter directly at `spec`, `implement`, or
  `review` when earlier stages are unnecessary.

Because the blueprint and workers use the `^1` version range, Warp syncs
compatible prompt and stage updates automatically without manual edits.

## Workers

Each local `worker.md` file is a frontmatter-only overlay that inherits its
prompt from `warp/core` and pins a model:

- `foreman` (`warp/core/foreman@^1`, `gpt-6-1-sol-high`): The single
  user-facing contact for the factory. Routes incoming requests, relays
  clarifying questions and approval asks, hands off reviewed pull requests, and
  closes out completed work items.
- `task-worker` (`warp/core/task-worker@^1`, `gpt-6-1-sol-high`): Owns change
  requests across `triage`, `spec`, `implement`, `security-check`, and `review`.
  Keeps the same conversation, branch, and pull request across revisions.
- `researcher` (`warp/core/researcher@^1`, `gpt-6-1-sol-low`): Answers bounded
  questions about your repositories with file, commit, or link citations without
  modifying code, issues, or threads.

Keeping local worker directories also lets the scorers under `scorers/` target
`foreman` and `task-worker` directly. For a zero-local-worker setup that skips
local `workers/` entirely, see
[`examples/core-blueprint-minimal`](../core-blueprint-minimal).

## Triggers and integrations

By default, the factory connects to GitHub, Linear, and Slack:

- **GitHub**: All GitHub triggers require the configured repository and factory
  label. They start work when an issue gets the factory label or when the
  factory is @-mentioned or assigned on an already-labeled issue or pull
  request; route labeled pull requests straight to `review`; route submitted
  reviews on labeled pull requests back to `implement` for revisions; and close
  out the owning work after merge once all deliverables have landed, ignoring
  pull requests closed without merging.
- **Linear**: Starts work from Linear agent sessions in one configured team.
- **Slack**: Starts work from direct messages and @-mentions in channels.

If you do not use Linear or Slack, remove its entry under `integrations` in
`factory.yaml`, delete its skill folder under `skills/`, and delete its
automations under `automations/`.

## Skills, scorers, and runner

- **Skills (`skills/`)**: Shared playbooks that workers load on demand for
  pre-work checks, code quality, code review, UI verification, GitHub, Linear,
  and Slack. Edit any skill to match your team's standards without changing
  worker prompts.
- **Scorers (`scorers/`)**: Automated rubrics that classify completed runs on
  code quality, efficiency, procedure compliance, stage transitions, task
  compliance, and verbosity (see the
  [Open Factory Spec scorers guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/scorers.md)).
  Keep them to benchmark prompt or model changes, or remove any you do not
  need.
- **Runner (`runners/linux-standard.yaml`)**: A 4-vCPU, 8 GB Linux sandbox
  running `ubuntu:24.04`. Swap `dockerImage` for an image that includes your
  repository's language toolchain and dependencies.

## Customize the example

Copy the entire `warp-default-blueprint` directory into your own repository
before making these changes. See [Use an example](../../README.md#use-an-example)
for the shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` and all five GitHub automations
   under `automations/GitHub */automation.md` with a repository your Warp
   team's GitHub installation can access.
2. Replace `alias: Warp Defaults` in `factory.yaml` with your factory's handle,
   and update `"factory:Warp Defaults"` in all five GitHub automations to
   `"factory:<your-alias>"`.
3. Connect Linear and Slack to your Warp team if you keep both entries under
   `integrations` in `factory.yaml`, or remove any integration you do not use
   along with its skill directory under `skills/` and its automations under
   `automations/`.
4. Replace `your-linear-team` in `automations/Linear agent sessions/automation.md`
   with the exact name of a Linear team your Warp app can access (or remove the
   automation if you are not using Linear).
5. Replace `dockerImage` in `runners/linux-standard.yaml` with an image that
   carries your repository's toolchain, and adjust worker or scorer models for
   your workload.
