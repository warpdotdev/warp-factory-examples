# Linear to pull request

Delegate a Linear issue to Warp, or mention Warp in an issue comment, to request
a pull request. This factory extends
[`warp/core@^1`](https://docs.warp.dev/factories/shared-components/), accepts
agent sessions from one Linear team, reports progress in the session, and
attaches the pull request to the issue for human review and merge.

## File structure

```text
linear-to-pr/
├── factory.yaml                                     # Repository, Linear integration, defaults, and warp/core@^1 blueprint
├── workers/
│   └── foreman/worker.md                            # Extends warp/core/foreman@^1 with Linear session and status rules
├── skills/
│   └── core-skills.yaml                             # References required warp/core and Linear skills
├── automations/
│   └── linear-delegation/automation.md              # Triggers on Linear agent sessions in your-linear-team
└── runners/
    └── linux-standard.yaml                          # Linux sandbox (4 vCPUs, 8 GB RAM, node:22-bookworm-slim)
```

## How it works

- **Shared `warp/core@^1` workflow**: `factory.yaml` extends `warp/core@^1` and
  maps `warp/core/foreman` to the local `foreman` overlay. The hosted
  `warp/core/task-worker` and `warp/core/researcher` workers run directly with
  `workerDefaults` without local prompt files.
- **Team-scoped intake**: `automations/linear-delegation/automation.md` listens
  for `linear` / `agent_session_created` filtered to `teams: [your-linear-team]`.
  Warp resolves team names against your connected Linear workspace when you
  apply the definition. You can narrow further with `projects`, `labels`, or
  `keywords` (combined with AND); to trigger on workflow state changes instead,
  use `issue_state_changed` with `states`.
- **Single-session lifecycle**: `workers/foreman/worker.md` adds Linear-specific
  guidance via `params.additional_instructions`. Replies in the session continue
  the same run rather than starting a new one.
- **Claim-time state transition**: When Warp claims an agent session, an issue
  that is not already started, completed, or canceled may move automatically to
  the team's started state (for example, In Progress). The foreman overlay
  instructs the factory to make no additional status transitions.
- **Account linking**: The session creator's Linear user must be linked to a
  Warp account; otherwise Linear shows an authentication prompt instead of
  starting work.

## Customize the example

Copy the entire `linear-to-pr` directory into your own repository before making
these changes. See [Use an example](../../README.md#use-an-example) for the
shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` with a repository your Warp
   team's GitHub installation can access (connecting Linear does not grant
   repository access).
2. Connect Linear to your Warp team following the
   [Linear integration guide](https://docs.warp.dev/factories/integrations/linear/).
   After applying, confirm on the factory's **Automations** page that only one
   automation handles Linear agent sessions so delegations do not start
   duplicate runs.
3. Replace `your-linear-team` in `automations/linear-delegation/automation.md`
   with the exact Linear team name.
4. Have each requester link their Linear user to their Warp account.
5. Set `alias` in `factory.yaml` to your factory's display handle.
6. Replace `dockerImage` in `runners/linux-standard.yaml` with an image for
   your stack, and optionally set `workerDefaults.model`.
7. Keep `skills/core-skills.yaml` (optionally pinning a ref in `source`) or
   replace it with local copies of the required `warp/core` and Linear skills
   under `skills/`.

## Try the example

Create a small issue with clear acceptance criteria in your configured Linear
team and delegate it to Warp. The foreman should acknowledge the deliverable in
the agent session, open a pull request on your repository with verification
output, and attach the pull request to the issue. Delegating an issue from
another team should not start a run in this factory.

To tune `warp/core@^1` policy parameters (autonomy, issue tracking, merge
policy), see [`examples/core-blueprint-params`](../core-blueprint-params).
