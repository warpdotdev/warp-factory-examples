# Shared components source repository

Publish your organization's reusable blueprints, workers, settings, runners,
automations, scorers, routers, and skills from one Git repository using
[Hosting your own Factory Components](https://docs.warp.dev/factories/shared-components/hosting-your-own/)
(requires the Warp Factories **Enterprise** plan).

Unlike a consuming factory root, a shared-source package declares
`warp-factory-component-exports.yaml` at its root and must **not** contain
`factory.yaml`.

## File structure

```text
shared-components-source/
├── warp-factory-component-exports.yaml       # Export manifest (schemaVersion: v1alpha1, displayName, named bundles)
├── blueprints/
│   └── standard-sdlc/
│       ├── blueprint.yaml                    # 3-stage blueprint (triage -> implement -> review) with human gate
│       └── stages/
│           ├── triage.md                     # External stage prompt with <slot> and <choice> parameters
│           ├── implement.md                  # External stage prompt with verification <slot> and visual <choice>
│           └── review.md                     # External stage prompt with review_focus <slot>
├── workers/
│   ├── foreman/worker.md                     # FOREMAN role using router:by-task and additional_instructions <slot>
│   ├── implementer/worker.md                 # IMPLEMENT role with merge_policy <choice> and <slot>
│   └── reviewer/worker.md                    # REVIEW role using router:by-task and additional_instructions <slot>
├── settings/
│   ├── org-defaults.yaml                     # Shared workerDefaults, scorerDefaults, and credentialStrategy
│   └── strict-security.yaml                  # Extends org-defaults with CREATOR strategy and allowedHosts policy
├── runners/
│   ├── linux-build.yaml                      # Standard Linux sandbox (4 vCPUs, 8 GB RAM, ubuntu:24.04)
│   └── linux-large.yaml                      # High-memory Linux sandbox (8 vCPUs, 16 GB RAM, ubuntu:24.04)
├── automations/
│   ├── triage-labeled-issue/automation.md    # GitHub issue_labeled trigger routed to foreman
│   └── review-opened-pr/automation.md        # GitHub pull_request_opened trigger routed to reviewer
├── scorers/
│   └── tests-run/scorer.md                   # Rubric scorer targeting implementer
├── routers/
│   ├── by-task.yaml                          # Prompt-based model router (router:<alias>/by-task in consumers)
│   └── by-complexity.yaml                    # Complexity-based model router
└── skills/
    ├── code-review/SKILL.md                  # Organization-wide pull request review checklist
    └── release-checklist/SKILL.md            # Pre-release verification checklist
```

## How it works

- **Export manifest (`warp-factory-component-exports.yaml`)**: Declares
  `schemaVersion: v1alpha1`, `displayName`, and three curated `bundles`
  (`org-baseline`, `standard-review`, `security-and-ops`) so consuming
  factories can import coherent groups by name instead of listing every file.
- **All eight `v1alpha1` component kinds**: Consuming factories import
  `workers`, `runners`, `automations`, `scorers`, `routers`, and `skills`
  directly, while `blueprints` and `settings` take effect when referenced via
  `extends` in `factory.yaml`.
- **Structured prompt parameters (`<slot>` and `<choice>`)**: Stage prompts and
  worker bodies expose typed customization points that consumers fill through
  `params` without copying prompt files.
- **Sparse `settings/*.yaml` blocks**: Shared settings can set org-wide
  defaults (`workerDefaults`, `scorerDefaults`, `credentialStrategy`,
  `networkPolicy`, `hooks`, `mcpServers`, `selfImprovement`) and extend other
  settings blocks, but cannot set factory-identity keys (`schemaVersion`,
  `name`, `alias`, `repositories`, `codeForges`, `blueprint`,
  `coordinatorAgent`).
- **Cross-source references**: Inside a shared-source directory, a component
  can also extend a component from another shared-source repository (up to two
  hops deep from the consuming factory's import) using a source mapping:

  ```yaml
  extends:
    source: github.com:acme/base-components@v1
    path: shared
    name: linux-build
  ```

## Consume these components

- [`examples/self-hosted-components-consumer`](../self-hosted-components-consumer):
  Imports multiple self-hosted repositories using branch tracking,
  `tags/<name>` disambiguation, and 40-character commit SHA pinning, with
  `@<alias>/<name>` in-place overrides.
- [`examples/hybrid-warp-and-self-hosted-components`](../hybrid-warp-and-self-hosted-components):
  Combines Warp-hosted `warp/core@^1` with self-hosted `settings`, `runners`,
  `routers`, `scorers`, and `skills` from this source layout.

## Customize the example

1. Copy this directory into a GitHub, GitLab, or Azure DevOps repository (at
   the repository root or inside a subdirectory such as `platform/`).
2. Replace `acme`, the example container image in `runners/*.yaml`, and the
   allowed domains in `settings/strict-security.yaml` with your organization's
   values.
3. In each consuming factory, add this repository under `repositories` in
   `factory.yaml` and create an `imports/<alias>.yaml` file pointing to it.

See [Using Factory Components](https://docs.warp.dev/factories/shared-components/)
and
[Hosting your own Factory Components](https://docs.warp.dev/factories/shared-components/hosting-your-own/).
