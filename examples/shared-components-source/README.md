# Shared components source repository

A complete shared-source repository for
[hosting your own Factory Components](https://docs.warp.dev/factories/shared-components/hosting-your-own/)
on the Warp Factories Enterprise plan. Unlike a consuming factory definition, a
shared-source directory contains `warp-factory-component-exports.yaml` and must
not contain `factory.yaml`.

This source directory exports all eight `v1alpha1` component kinds:

| Directory | Exported components | Highlights |
| --- | --- | --- |
| `warp-factory-component-exports.yaml` | Export manifest | Declares `schemaVersion: v1alpha1`, `displayName`, and three named `bundles` (`org-baseline`, `standard-review`, `security-and-ops`). |
| `blueprints/` | `standard-sdlc` | Three-stage blueprint (`triage` → `implement` → `review`) with external stage prompts, `<slot>` and `<choice>` parameters, and a `human-merge-decision` gate. |
| `workers/` | `foreman`, `implementer`, `reviewer` | Role-typed workers referencing shared runners and routers, with `<slot>` and `<choice>` customization points. |
| `settings/` | `org-defaults`, `strict-security` | Sparse `factory.yaml` settings blocks (`workerDefaults`, `scorerDefaults`, `credentialStrategy`, `networkPolicy`), with `strict-security` extending `org-defaults`. |
| `runners/` | `linux-build`, `linux-large` | Standard and high-memory Linux runner specs. |
| `automations/` | `triage-labeled-issue`, `review-opened-pr` | Reusable GitHub trigger automations referencing shared workers and runners. |
| `scorers/` | `tests-run` | Reusable rubric scorer targeting the shared `implementer` worker. |
| `routers/` | `by-task`, `by-complexity` | Prompt-based and complexity-based model routers referenced as `router:<alias>/<name>` in consumers. |
| `skills/` | `code-review`, `release-checklist` | Organization-wide skills imported directly into consuming factories. |

## Cross-source references inside a shared-source repo

Inside a shared-source directory, a component can also reference another
shared-source repository using a source mapping (up to two hops deep from the
consuming factory's import):

```yaml
extends:
  source: github.com:acme/base-components@v1
  path: shared
  name: linux-build
```

Source mapping references are valid only inside shared-source directories, not
in consuming factory definitions (which use `imports/<alias>.yaml` and
`<alias>/<name>` references instead).

## Consume these components

See the two consumer examples that import this layout:

- [`examples/self-hosted-components-consumer`](../self-hosted-components-consumer):
  Imports multiple self-hosted sources using branch tracking, `tags/<name>`
  disambiguation, and 40-character commit SHA pinning, and overrides imported
  components in place with `@<alias>/<name>` files.
- [`examples/hybrid-warp-and-self-hosted-components`](../hybrid-warp-and-self-hosted-components):
  Combines Warp-hosted `warp/core@^1` with self-hosted `settings`, `runners`,
  `routers`, `scorers`, and `skills` from this source layout.

## Customize the example

1. Copy this directory into your own GitHub, GitLab, or Azure DevOps repository
   (at the repository root or under a subdirectory such as `platform/`).
2. Replace `acme` and the example runner image or allowed domains in
   `settings/strict-security.yaml` with your organization's values.
3. In each consuming factory, add this repository under `repositories` in
   `factory.yaml` and create an `imports/<alias>.yaml` file pointing to it.

See [Using Factory Components](https://docs.warp.dev/factories/shared-components/)
and
[Hosting your own Factory Components](https://docs.warp.dev/factories/shared-components/hosting-your-own/)
for full details on layouts, bundles, rollouts, and Factory MCP inspection.
