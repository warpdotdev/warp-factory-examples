# Jira to pull request

Assign or mention Warp on a Jira Cloud work item to request a code change.
Progress appears in the Jira agent session, and the pull request is linked in a
work-item comment for human review and merge.

## File structure

```text
jira-to-pr/
├── factory.yaml                                     # Repository, Jira integration, alias, and worker defaults
├── workers/
│   ├── foreman/worker.md                            # Accepts Jira sessions, delegates work, comments the PR link
│   └── implementer/worker.md                        # Implements the work item and opens a pull request
├── automations/
│   └── jira-agent-sessions/automation.md            # Triggers on Jira agent sessions in project YOURKEY
└── runners/
    └── linux-small.yaml                             # Linux sandbox (2 vCPUs, 4 GB RAM, node:22-bookworm-slim)
```

## How it works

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
- **Session and comment updates**: The foreman reports progress in the Jira
  agent session, delegates implementation to `implementer` (which puts the work
  item key in the branch name and pull request title), and posts a work-item
  comment with the pull request link so it stays visible after the session ends.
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

## Try the example

Create a small work item with clear acceptance criteria in your configured Jira
project and assign it to Warp with an instruction to implement and open a pull
request. The foreman should open a pull request named with the work item key,
link it in both the agent session and a work-item comment, and leave merging to
a human. Work items in other projects should not trigger this automation.

For triage, spec approval, and independent review, see
[`sdlc-issue-to-pr`](../sdlc-issue-to-pr).
