# GitHub assigned issue

Assign a labeled GitHub issue to the factory to request a change. This example
extends [`warp/core@^1`](https://docs.warp.dev/factories/shared-components/)
with no local `workers/` directory, using Warp's hosted foreman, task worker,
and researcher directly.

## File structure

```text
github-assigned-issue/
├── factory.yaml                             # Repository, alias, defaults, and warp/core@^1 blueprint
├── skills/
│   └── core-skills.yaml                     # References required warp/core skills (pre-work-checks, code-quality, code-review, ui-verification)
├── automations/
│   └── issue-assigned/automation.md         # Triggers when warp is assigned to a factory:Acme issue
└── runners/
    └── linux-small.yaml                     # Linux sandbox (2 vCPUs, 4 GB RAM, node:22-bookworm-slim)
```

## How it works

- **Shared `warp/core@^1` workflow**: `factory.yaml` sets
  `blueprint.extends: warp/core@^1` and omits `workers/`. Every stage in
  `warp/core@^1` runs on Warp's hosted workers using `workerDefaults`
  (`model: auto`, `runner: linux-small`).
- **Conjunctive trigger filter**: `automations/issue-assigned/automation.md`
  listens for `github` / `issue_assigned` and requires all three filters to
  match:
  - `repos: [acme/api-service]` matches the repository in `factory.yaml`.
  - `assignees: [warp, warp-factory]` matches the login that was just assigned
    (keep both the current `warp` and earlier `warp-factory` logins).
  - `labels: ["factory:Acme"]` requires the factory's routing label
    (`factory:<alias>`) to be present before assignment. Assigning `warp` to an
    unlabeled issue is silently dropped. Apply the label first, then assign.
- **Bot filtering**: GitHub triggers skip bot senders by default
  (`skip_bots: all`). Set `skip_bots: self` or `none` if an auto-assign bot
  should trigger runs.
- **Scope check**: Because an assignment carries no extra message, the
  automation instructs the factory to treat the issue title, body, and comments
  as the full request and comment on the issue if details are missing.

### Assignment-based vs. label-based intake

Use assignment-based intake when your team dispatches work from an assignee
queue. Use label-based intake
([`examples/core-blueprint-minimal`](../core-blueprint-minimal) or
[`examples/single-repo-quickstart`](../single-repo-quickstart)) when a readiness
label is the signal and the assignee field stays reserved for a human owner. If
you enable both routes in one factory, keep their label matchers mutually
exclusive (using `in` and `not_in`) so one issue does not trigger both.

## Customize the example

Copy the entire `github-assigned-issue` directory into your own repository
before making these changes. See [Use an example](../../README.md#use-an-example)
for the shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` and
   `automations/issue-assigned/automation.md` with your repository.
2. Set `alias` in `factory.yaml` and update `"factory:Acme"` in
   `automations/issue-assigned/automation.md` to `"factory:<your-alias>"`.
3. Keep `assignees: [warp, warp-factory]` as-is, and confirm `warp` appears in
   your repository's assignee picker (see
   [GitHub's assignment requirements](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/assigning-issues-and-pull-requests-to-other-github-users);
   do not grant extra write access solely to enable assignment).
4. Have each maintainer who assigns issues connect their GitHub account to Warp
   and join the factory's Warp team.
5. Replace `dockerImage` in `runners/linux-small.yaml` with an image for your
   stack, and optionally set `workerDefaults.model`.
6. Keep `skills/core-skills.yaml` (optionally pinning a ref in `source`) or
   replace it with local copies of the required `warp/core` skills under
   `skills/`.

## Try the example

Label a small, scoped issue with your factory label, then assign it to
`warp`. The factory should comment restating the deliverable, open a pull
request referencing the issue with verification output, and post the link back
on the issue. Assigning `warp` to an unlabeled issue should start no run.

To tune `warp/core@^1` policy parameters (autonomy, issue tracking, merge
policy), see [`examples/core-blueprint-params`](../core-blueprint-params).
