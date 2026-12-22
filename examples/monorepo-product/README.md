# Monorepo product

Scope a factory to one product directory (`apps/web`) inside a monorepo. The
factory tests changed packages and their workspace dependents, and opens a
draft pull request with a review request to the owning team whenever a change
touches shared packages (`packages/*`). A human on the owning team marks the
pull request ready and merges.

## File structure

```text
monorepo-product/
├── factory.yaml                                     # Monorepo config, alias, and 4-stage blueprint
├── workers/
│   ├── foreman/worker.md                            # Scopes issues to apps/web and handles handoff
│   ├── implementer/worker.md                        # Implements changes, tests dependents, declares shared edits
│   └── reviewer/worker.md                           # Checks diff, tests, and shared-package declarations
├── automations/
│   └── web-issue-labeled/automation.md              # Triggers on issues labeled factory-ready:web
├── skills/
│   └── monorepo-ownership/SKILL.md                  # Product scope, owners, commands, and escalation rules
└── runners/
    └── linux-web.yaml                               # Linux sandbox (4 vCPUs, 8 GB RAM, node:22-bookworm)
```

## How it works

The blueprint in `factory.yaml` runs four stages: `scope` → `implement` →
`review` → `handoff`.

- **Product-scoped intake**: `automations/web-issue-labeled/automation.md`
  triggers on `github` / `issue_labeled` for `factory-ready:web`. That single
  label acts as both maintainer approval and product selector (since a `labels`
  filter matches any listed value). Out-of-scope issues (such as work in
  another product or primarily in `packages/*`) are declined by the foreman
  with one comment naming the right directory and owners.
- **Scoped vs. full installs**: `runners/linux-web.yaml` initially installs
  only `apps/web` and its dependencies (`pnpm install --frozen-lockfile --filter "{apps/web}..."`),
  logging warnings instead of failing setup so the worker can recover. If a
  change touches `packages/*`, `implementer` runs a full
  `pnpm install --frozen-lockfile` first, then tests and typechecks all changed
  packages and their dependents (`pnpm --filter "...[origin/main]"`).
- **Shared-package escalation**: Any pull request touching `packages/*` opens
  as a draft, lists every shared path in a "Shared packages" section, and
  requests review from the team in `.github/CODEOWNERS` (falling back to
  `@acme/platform` in `skills/monorepo-ownership/SKILL.md`).
- **Multiple products**: To add another product in the same monorepo, copy this
  factory with a distinct `alias`, trigger label, and product directory. Labels
  and prompts define product scope; they do not enforce filesystem isolation.

## Repository prerequisites

This example assumes a pnpm workspace with `packageManager` pinned in
`package.json`, `pnpm-workspace.yaml` covering `apps/*` and `packages/*`,
`test` and `typecheck` scripts in each package, and `.github/CODEOWNERS`
naming owners for `/packages/`. `runners/linux-web.yaml` uses the full
`node:22-bookworm` image because pnpm's `[origin/main]` filter requires `git`.

## Customize the example

Copy the entire `monorepo-product` directory into your own repository before
making these changes. See [Use an example](../../README.md#use-an-example) for
the shared setup procedure.

1. Replace `acme/monorepo` in `factory.yaml`,
   `automations/web-issue-labeled/automation.md`, `runners/linux-web.yaml` (the
   `/workspace/monorepo` checkout path), and
   `skills/monorepo-ownership/SKILL.md`.
2. Replace `apps/web` and `packages/*` in `skills/monorepo-ownership/SKILL.md`,
   `factory.yaml`, `workers/*/worker.md`, `runners/linux-web.yaml`, and
   `automations/web-issue-labeled/automation.md`.
3. Create the `factory-ready:web` label in your repository (or rename it in
   `automations/web-issue-labeled/automation.md`).
4. Replace `acme/platform` in `skills/monorepo-ownership/SKILL.md` with a real
   GitHub `org/team` that has at least read access to the repository.
5. Update the pnpm commands and `[origin/main]` base branch in
   `skills/monorepo-ownership/SKILL.md` and `runners/linux-web.yaml` if your
   monorepo uses a different package manager, build tool, or default branch.
6. Replace `dockerImage` in `runners/linux-web.yaml` if you do not build on
   Node 22, and set `alias` in `factory.yaml` to your factory's handle.

This example keeps an inline blueprint to show a custom monorepo scoping and
shared-package escalation flow. If you want to wrap Warp's maintained
`warp/core@^1` workflow behind a custom intake stage instead, see
[`examples/embedded-core-blueprint`](../embedded-core-blueprint).
