# Code review only

Review newly opened pull requests with a single worker. When someone opens a
non-draft pull request against `main`, the worker reviews the diff and posts
advisory findings for a human to decide on. It does not triage, spec, or
implement changes.

## File structure

```text
code-review-only/
├── factory.yaml                             # Repository, alias, and default worker settings
├── workers/
│   └── reviewer/worker.md                   # Single foreman worker that reviews PRs and posts findings
├── automations/
│   └── pr-opened/automation.md              # Triggers on non-wip PRs opened against main
└── runners/
    └── linux-small.yaml                     # Linux sandbox (2 vCPUs, 4 GB RAM, ubuntu:24.04)
```

## How it works

- **Single-worker layout**: Every factory has one foreman. Here, `reviewer` is
  the only worker, so automations route directly to it and it handles the
  review itself.
- **Trigger filtering**: `automations/pr-opened/automation.md` triggers on
  `pull_request_opened` in `acme/api-service` targeting `main`, excluding pull
  requests labeled `wip`. Because GitHub fires `pull_request_opened` for drafts
  too, the automation prompt instructs the worker to stop silently on drafts.

## Customize the example

Copy the entire `code-review-only` directory into your own repository before
making these changes. See [Use an example](../../README.md#use-an-example) for
the shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` and
   `automations/pr-opened/automation.md` with your repository.
2. Set `base_branches` in `automations/pr-opened/automation.md` to your default
   branch.
3. Replace `wip` in `labels.not_in` with the opt-out label your team uses for
   work in progress.
4. Optionally, review only when explicitly requested by switching the trigger to
   `pull_request_review_requested` (filtered by `reviewers` or
   `reviewer_teams`), or add a second `pull_request_ready` trigger to review
   drafts when they are marked ready.
