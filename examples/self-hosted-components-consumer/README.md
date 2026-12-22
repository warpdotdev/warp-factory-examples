# Self-hosted components consumer

Consumes reusable Factory Components from your own Git repositories via
`imports/<alias>.yaml`, demonstrating every import, ref-pinning, and override
pattern for
[hosting your own Factory Components](https://docs.warp.dev/factories/shared-components/hosting-your-own/).

## What this example demonstrates

- **Multiple shared-source imports (`imports/<alias>.yaml`)**
  - `imports/platform.yaml` uses shorthand `source: github.com:acme/factory-components@main`
    with a subdirectory `path: platform`, named `bundles` (`org-baseline`,
    `standard-review`), and per-kind `include`/`exclude` selectors. Tracking
    `main` enables automatic push-triggered rollouts.
  - `imports/security.yaml` uses mapping syntax (`codeForge`, `owner`, `repo`,
    `ref`) with a 40-character lowercase commit SHA for an immutable revision pin.
  - `imports/release.yaml` uses `tags/v2.1.0` to disambiguate a tag name (use
    `heads/<name>` or `tags/<name>` when a branch and tag share a name; tags do
    not trigger branch-push rollouts).
- **Inherited settings and blueprint (`factory.yaml`)**
  - Top-level `extends: [platform/org-defaults, security/strict-security]`
    inherits shared `settings` blocks, while `workerDefaults` overrides that key
    locally (remove `workerDefaults` to restore the shared default).
  - `blueprint.extends: platform/standard-sdlc` fills stage `<slot>` and
    `<choice>` parameters via `params`, staffs the `implement` stage with a local
    named worker extension (`payments-implementer`), and patches the human gate via
    `gateOverrides`.
- **In-place `@<alias>/<name>` overrides**
  - `workers/@platform/reviewer/worker.md` overrides the imported reviewer's
    model to `router:platform/by-task` and fills `additional_instructions`.
  - `runners/@platform/linux-build.yaml` scales compute to 8 vCPU / 16 GB.
  - `automations/@platform/review-opened-pr/automation.md` narrows the PR
    trigger to the `payments-review` label.
  - `scorers/@security/tests-run/scorer.md` raises `passingScore` to `0.9`.
  - `routers/@platform/by-task.yaml` overrides the router's default model.
- **Named local worker extension**
  - `workers/payments-implementer/worker.md` extends `platform/implementer`
    under a local name and assigns `runner: release/linux-large`.

## Inspect applied components with Factory MCP

After applying this definition on an Enterprise plan, inspect the resolved
components and provenance with
[Factory MCP](https://docs.warp.dev/factories/factory-mcp/):

1. Call `list_applied_shared_factory_components` with your `factory_uid`.
2. Pass a returned `definition_id` to `get_shared_factory_component_definition`
   to view the shared base definition without local overrides.

## Customize the example

1. Publish a shared-source repository matching
   [`examples/shared-components-source`](../shared-components-source) (or point
   `imports/*.yaml` at your existing shared-source repositories).
2. Replace `acme/payments-service`, `acme/factory-components`,
   `acme/security-components`, and `acme/release-components` in `factory.yaml`
   and `imports/*.yaml` with your own repositories and commit SHA or tag refs.
3. Ensure every shared-source repository is listed under `repositories` in
   `factory.yaml` and readable by your connected GitHub, GitLab, or Azure DevOps
   integration.

See [Using Factory Components](https://docs.warp.dev/factories/shared-components/)
and
[Hosting your own Factory Components](https://docs.warp.dev/factories/shared-components/hosting-your-own/).
