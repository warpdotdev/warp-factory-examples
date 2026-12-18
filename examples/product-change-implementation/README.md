# Product-change implementation

Turn a labeled GitHub issue into a human-editable specification in a draft pull
request, wait for explicit approval of the committed spec revision, and then
implement and independently review the change on that same draft pull request.
A human decides readiness and merge.

## File structure

```text
product-change-implementation/
├── factory.yaml                                     # Repository, alias, defaults, and 5-stage blueprint
├── workers/
│   ├── foreman/worker.md                            # Scopes issues, manages gates, hands off draft PRs
│   ├── spec/                                        # Writes human-editable specs in draft PRs
│   │   ├── worker.md
│   │   └── skills/spec-format/SKILL.md              # Short spec template loaded only by spec worker
│   ├── implementer/worker.md                        # Implements approved specs on the same PR (auto-genius)
│   └── reviewer/worker.md                           # Independently reviews each revised head
├── automations/
│   ├── factory-ready/automation.md                  # Triggers on issues labeled factory-ready
│   └── issue-mentioned/automation.md                # Triggers on @warp mentions on factory:Webapp issues
└── runners/
    └── linux-node.yaml                              # Linux sandbox (4 vCPUs, 8 GB RAM, node:22-bookworm-slim)
```

## How it works

The blueprint in `factory.yaml` runs five stages: `intake` → `spec` →
`implement` → `review` → `handoff`.

- **Intake and scope**: Labeling an issue `factory-ready` starts a spec for a
  small, user-visible change in `acme/webapp`. Questions, unreproduced bugs,
  and multi-repository requests are declined before any branch is created.
  In-scope issues receive the `factory:Webapp` routing label so follow-up
  `@warp` mentions match `automations/issue-mentioned/automation.md` (which
  requires both `mentioned: [warp, warp-factory]` and
  `labels: ["factory:Webapp"]`).
- **Committed spec and `spec-review` gate**: `spec` commits
  `docs/specs/<issue>-<slug>.md` to a draft pull request and pauses at
  `spec-review`. You can edit the spec file directly on the PR branch, request
  spec changes, cancel, or approve by posting a `@warp` comment on the original
  issue naming the PR and committed revision. A `spec-approved` label, bot
  comment, or unrelated reply does not approve the spec.
- **Same-PR implementation and independent review**: `implementer` reads the
  approved committed spec (including your edits), implements the change on the
  same draft pull request, and runs documented checks. `reviewer` checks each
  head independently. Unambiguous findings loop back to `implement`, while
  judgment calls pause at `human-decision` (routing back to `spec` if the
  contract changes). Pull requests remain in draft state for a human to ready
  and merge.

### Tuning options

- Edit `workers/spec/skills/spec-format/SKILL.md` to tighten or lighten spec
  detail.
- Change `model:` in `workers/implementer/worker.md` (currently `auto-genius`)
  to compare cost and quality without changing `workerDefaults.model`.
- Adjust the "Strictness" section of `workers/reviewer/worker.md` to calibrate
  blocking vs. non-blocking findings.

## Customize the example

Copy the entire `product-change-implementation` directory into your own
repository before making these changes. See
[Use an example](../../README.md#use-an-example) for the shared setup
procedure.

1. Replace `acme/webapp` in `factory.yaml` and both automations under
   `automations/` with your repository.
2. Create the `factory-ready` label in your repository.
3. Set `alias` in `factory.yaml` and update `"factory:Webapp"` in
   `automations/issue-mentioned/automation.md` to `"factory:<your-alias>"`.
4. Replace `dockerImage` in `runners/linux-node.yaml` with an image carrying
   Git and your repository's toolchain.
5. Document your lint, typecheck, and test commands in your repository (or name
   them in the `implement` and `review` stage prompts).
6. If you store specs outside `docs/specs/`, update the `spec` stage in
   `factory.yaml` and `workers/spec/worker.md` together.

This example keeps an inline blueprint to show a custom committed-spec
approval flow. If you want Warp's maintained workflow instead of authoring
stage prompts by hand, start from `warp/core@^1` in
[`examples/core-blueprint-minimal`](../core-blueprint-minimal) or
[`examples/core-blueprint-params`](../core-blueprint-params).

For triage, mobile builds, and Slack and Linear intake, see
[`sdlc-issue-to-pr`](../sdlc-issue-to-pr).
