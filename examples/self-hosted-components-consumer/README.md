# Self-hosted components consumer

Import and customize your organization's own Factory Components across multiple
Git repositories using `imports/<alias>.yaml`, ref pinning, and in-place
`@<alias>/<name>` overrides (requires the Warp Factories **Enterprise** plan;
see
[Hosting your own Factory Components](https://docs.warp.dev/factories/shared-components/hosting-your-own/)).

Use this pattern when your organization maintains internal blueprints, workers,
settings, runners, routers, automations, scorers, or skills in shared Git
repositories (such as
[`examples/shared-components-source`](../shared-components-source)) and wants
consistent rollouts with per-factory overrides.

## File structure

```text
self-hosted-components-consumer/
├── factory.yaml                                         # Inherits settings + blueprint, staffs local worker, sets params & gateOverrides
├── imports/
│   ├── platform.yaml                                    # Tracks @main (auto-rollout) with subdirectory path, bundles, and include/exclude
│   ├── security.yaml                                    # Mapping source pinned to an immutable 40-character commit SHA
│   └── release.yaml                                     # Disambiguated tag ref (@tags/v2.1.0) for manual upgrade control
├── workers/
│   ├── payments-implementer/worker.md                   # Named local worker extending platform/implementer on release/linux-large
│   └── @platform/reviewer/worker.md                     # In-place override setting model: router:platform/by-task and review instructions
├── runners/
│   └── @platform/linux-build.yaml                       # In-place override scaling compute to 8 vCPUs / 16 GB RAM
├── automations/
│   └── @platform/review-opened-pr/automation.md         # In-place override scoping PR reviews to the payments-review label
├── scorers/
│   └── @security/tests-run/scorer.md                    # In-place override raising passingScore to 0.9 and samplingRate to 50
└── routers/
    └── @platform/by-task.yaml                           # In-place override changing the router's default model
```

## How it works

- **Three ref-pinning strategies in `imports/<alias>.yaml`**:
  - **Branch tracking (`@main`)**: `imports/platform.yaml` tracks `main`, so
    pushes to `main` on GitHub, GitLab, or Azure DevOps trigger automatic
    rollouts. It selects `path: platform`, imports `org-baseline` and
    `standard-review` bundles, and refines workers with `include`/`exclude`.
  - **Immutable commit SHA**: `imports/security.yaml` uses mapping syntax
    (`codeForge`, `owner`, `repo`, `ref`) with a 40-character lowercase
    hexadecimal SHA so security policies never change unexpectedly.
  - **Explicit tag disambiguation (`@tags/v2.1.0`)**: `imports/release.yaml`
    uses `tags/<name>` (use `heads/<name>` or `tags/<name>` when a branch and
    tag share a name; tags do not trigger branch-push rollouts).
- **Inherited settings and blueprint (`factory.yaml`)**:
  - Top-level `extends: [platform/org-defaults, security/strict-security]`
    inherits shared `settings` blocks; declaring `workerDefaults` in
    `factory.yaml` replaces that key locally (delete it to restore the shared
    default).
  - `blueprint.extends: platform/standard-sdlc` fills stage `<slot>` and
    `<choice>` parameters via `params`, staffs `implement` with the local
    `payments-implementer` worker, and customizes the human gate via
    `gateOverrides`.
- **In-place `@<alias>/<name>` overrides vs. named extensions**:
  - Place an override at `<kind>/@<alias>/<name>/...` with `extends: <alias>/<name>`
    to customize an imported component in place without renaming it (supported
    up to three inheritance steps when a local `@<alias>/<name>` override
    extends `<alias>/<name>`).
  - Create a plain local directory (such as `workers/payments-implementer/`)
    with `extends: platform/implementer` when you want a distinct local name to
    reference from `blueprint.staffing`.
- **Inspecting applied components**: After applying on Enterprise, use
  [Factory MCP](https://docs.warp.dev/factories/factory-mcp/) tools
  `list_applied_shared_factory_components` and
  `get_shared_factory_component_definition` to inspect provenance and base
  definitions without local overrides.

## Customize the example

Copy the entire `self-hosted-components-consumer` directory into your own
repository before making these changes. See
[Use an example](../../README.md#use-an-example) for the shared setup procedure.

1. Provision the three shared-source locations referenced by `imports/*.yaml`
   (or repoint all three import files to one shared-source repository you
   control based on
   [`examples/shared-components-source`](../shared-components-source)):
   - **`platform` (`imports/platform.yaml`)**: a shared-source directory at
     subdirectory `platform/` on the `main` branch exporting the `org-baseline`
     and `standard-review` bundles plus the `foreman`, `implementer`,
     `reviewer`, and `code-review` components.
   - **`security` (`imports/security.yaml`)**: a shared-source repository root
     pinned to a real 40-character lowercase commit SHA exporting
     `settings/strict-security.yaml` and `scorers/tests-run/scorer.md`.
   - **`release` (`imports/release.yaml`)**: a shared-source repository root
     tagged `v2.1.0` (`@tags/v2.1.0`) exporting `runners/linux-large.yaml`,
     `automations/triage-labeled-issue/automation.md`, and
     `skills/release-checklist/SKILL.md`.
2. Replace `acme/payments-service`, `acme/factory-components`,
   `acme/security-components`, and `acme/release-components` in `factory.yaml`
   and `imports/*.yaml` with your own repositories, subdirectory paths, commit
   SHA, and tag refs.
3. Grant your factory's connected GitHub, GitLab, or Azure DevOps integration
   read access to every imported shared-source repository, and list each
   shared-source repository under `repositories` in `factory.yaml` (listing a
   repository in `factory.yaml` is required alongside integration access and
   does not grant repository permissions on its own).
4. Set `alias` in `factory.yaml` to your factory's display handle.

See [Using Factory Components](https://docs.warp.dev/factories/shared-components/)
and
[Hosting your own Factory Components](https://docs.warp.dev/factories/shared-components/hosting-your-own/).
