# Jira to pull request

Assign or mention Warp on a Jira Cloud work item to request a code change. This
factory extends [`warp/core@^1`](https://docs.warp.dev/factories/shared-components/),
reports progress in the Jira agent session, and comments the pull request link
on the work item for human review and merge.

## File structure

```text
jira-to-pr/
├── factory.yaml                                     # Repository, Jira integration, defaults, and warp/core@^1 blueprint
├── workers/
│   └── foreman/worker.md                            # Extends warp/core/foreman@^1 with Jira comment and status rules
├── skills/
│   └── core-skills.yaml                             # References required warp/core skills (pre-work-checks, code-quality, code-review, ui-verification)
├── automations/
│   └── jira-agent-sessions/automation.md            # Triggers on Jira agent sessions in project YOURKEY
└── runners/
    └── linux-small.yaml                             # Linux sandbox (2 vCPUs, 4 GB RAM, node:22-bookworm-slim)
```

## How it works

- **Shared `warp/core@^1` workflow**: `factory.yaml` extends `warp/core@^1` and
  maps `warp/core/foreman` to the local `foreman` overlay. The hosted
  `warp/core/task-worker` and `warp/core/researcher` workers run directly with
  `workerDefaults` without local prompt files.
- **Project-scoped intake**: `automations/jira-agent-sessions/automation.md`
  listens for `jira` / `agent_session_created` filtered to
  `project_keys: [YOURKEY]`. Because Jira agent sessions are offered to every
  matching automation in your workspace, keep `project_keys` disjoint across
  factories. To require an opt-in label as well, add a case-sensitive `labels`
  filter (for example, `labels: [factory-ready]`).
- **Agent sessions vs. standalone runs**: Adding the `warp-agent` label in
  Jira starts a standalone cloud agent run rather than a factory run; assign or
  mention Warp on the work item to start a factory session. This example
  attaches Jira alone, though a factory can attach both Jira and Linear when
  needed.
- **Session and comment updates**: `workers/foreman/worker.md` adds
  Jira-specific guidance via `params.additional_instructions` so the pull
  request link is posted in both the agent session and a work-item comment.
  Replies in the session continue the same run.
- **Permissions and account linking**: Writes to Jira run on behalf of the
  person who started the session using their Jira permissions, so each
  requester must link their Atlassian account to Warp.

## Customize the example

Copy the entire `jira-to-pr` directory into your own repository before making
these changes. See [Use an example](../../README.md#use-an-example) for the
shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` with a repository your Warp
   team's GitHub installation can access.
2. Replace `YOURKEY` in `automations/jira-agent-sessions/automation.md` with
   your Jira Cloud project key (the prefix in issue keys such as `ENG` in
   `ENG-123`).
3. Have a Jira site admin install Warp for Jira (Jira Cloud only) and connect
   the site to your Warp workspace following the
   [Jira integration guide](https://docs.warp.dev/factories/integrations/jira/).
   Confirm no duplicate Jira session automation matches the same project.
4. Have each requester link their Atlassian account to Warp in Jira under
   **profile** > **Personal settings** > **Warp**.
5. Replace `dockerImage` in `runners/linux-small.yaml` with an image for your
   stack, and optionally set `workerDefaults.model` or add a `labels` filter.
6. Keep `skills/core-skills.yaml` (optionally pinning a ref in `source`) or
   replace it with local copies of the required `warp/core` skills under
   `skills/`.

## Try the example

Create a small work item with clear acceptance criteria in your configured Jira
project and assign it to Warp with an instruction to implement and open a pull
request. The foreman should open a pull request referencing the work item,
link it in both the agent session and a work-item comment, and leave merging to
a human. Work items in other projects should not trigger this automation.

To tune `warp/core@^1` policy parameters (autonomy, issue tracking, merge
policy), see [`examples/core-blueprint-params`](../core-blueprint-params).
