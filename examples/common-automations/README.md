# Common automations

Run routine repository maintenance with one worker triggered by CI failures,
weekly schedules, code pushes, and Slack reactions. Each automation defines a
scoped job that ends in a report, an issue, or a pull request.

## File structure

```text
common-automations/
├── factory.yaml                                     # Repository, Slack integration, and worker defaults
├── workers/
│   └── maintainer/worker.md                         # Single foreman worker that executes each triggered job
├── automations/
│   ├── ci-failure-triage/automation.md              # Triages failed GitHub workflow runs on main
│   ├── docs-drift-on-push/automation.md             # Checks docs when pushes touch api/** on main
│   ├── slack-reaction-intake/automation.md          # Creates issues from :ticket: reactions in one Slack channel
│   └── weekly-dependency-audit/automation.md        # Runs a scheduled dependency audit Mondays at 09:00 UTC
└── runners/
    └── linux-standard.yaml                          # Linux sandbox (4 vCPUs, 8 GB RAM, ubuntu:24.04)
```

## How it works

- **One maintenance worker**: `maintainer` handles every automation in this
  factory. Each automation prompt carries the job's specific instructions, so
  the worker prompt stays short.
- **Four trigger types**: Covers GitHub workflow failures
  (`workflow_run_completed`), GitHub pushes (`push` filtered to `api/**`),
  scheduled cron runs (`cron_fired`), and Slack reactions (`reaction_added`).
  See the [Open Factory Spec automations guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/automations.md)
  for the portable automation format.
- **Slack integration**: `factory.yaml` declares `slack` under `integrations`
  so the reaction trigger can receive events and reply in Slack.

## Customize the example

Copy the entire `common-automations` directory into your own repository before
making these changes. See [Use an example](../../README.md#use-an-example) for
the shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml`, `automations/ci-failure-triage/automation.md`,
   and `automations/docs-drift-on-push/automation.md` with your repository.
2. Connect Slack to your Warp team.
3. Replace `your-intake-channel` and `emojis` in
   `automations/slack-reaction-intake/automation.md` with the channel and
   reaction your team uses.
4. Adjust the cron schedule in `automations/weekly-dependency-audit/automation.md`
   (cron times are in UTC).
5. Adjust the watched `paths` in `automations/docs-drift-on-push/automation.md`
   and optionally add a `workflows` filter in
   `automations/ci-failure-triage/automation.md`.
6. Optionally, split automations across dedicated workers by setting `worker:`
   (and optional `model` or `runner` overrides) on individual automations.
