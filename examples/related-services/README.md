# Related services

Coordinate a Go API (`acme/api-service`) and its Node web consumer
(`acme/webapp`) in one factory. Each changed repository gets its own pull
request and checks. Paired contract changes are additive and merge provider
first, then consumer; single-repository changes open one pull request with
compatibility proof against the unchanged repository. A human merges every pull
request.

## File structure

```text
related-services/
├── factory.yaml                             # Two repositories, alias, and 5-stage blueprint
├── workers/
│   ├── foreman/worker.md                    # Decides scope and provider-first order, reports on the issue
│   ├── implementer/worker.md                # Opens one PR per changed repo and runs contract checks
│   └── reviewer/worker.md                   # Runs one advisory contract-consistency review
├── automations/
│   └── issue-labeled/automation.md          # Triggers on factory-ready issues in either repository
└── runners/
    └── linux-services.yaml                  # Linux sandbox (4 vCPUs, 8 GB RAM, warpdotdev/dev-go:1.23)
```

## How it works

The blueprint in `factory.yaml` runs `scope` → `implement` → `review` →
optional `correct` → `handoff`.

- **Shared checkout**: Both repositories are checked out under `/workspace` on
  every run, and `runners/linux-services.yaml` prefetches dependencies for both
  (logging warnings rather than failing setup).
- **Additive, provider-first scope**: Before any code changes, `foreman`
  decides whether the issue affects one repository or both. Breaking contract
  changes (removing, renaming, or retyping fields or endpoints) are declined
  with an explanation. Paired changes always modify the provider additively so
  the deployed consumer keeps working between merges.
- **Linked pull requests and contract probes**: Paired changes open two linked
  pull requests titled `[1/2]` (provider) and `[2/2]` (consumer). `implementer`
  probes the consumer against the provider's current `main` schema, then
  regenerates the client from the vendored schema and reruns normal checks.
- **Single advisory review**: `reviewer` checks contract consistency once.
  Actionable findings go through `correct` on the existing branches and pull
  requests, then straight to `handoff` without a second independent review. The
  foreman reports both reviewed SHAs and current heads and notes any revised
  head that was not re-reviewed.

### Merge order for paired changes

1. Merge `[1/2]` in `acme/api-service` and wait for it to land (and deploy, if
   merging deploys).
2. Merge `[2/2]` in `acme/webapp`.
3. To roll back, revert the consumer first, then the provider.

## Repository prerequisites

- **Provider (`acme/api-service`)**: `openapi.yaml` at the root,
  `go mod download`, `go build ./... && go test ./...`, and
  `make contract-check` to verify handlers against `openapi.yaml`.
- **Consumer (`acme/webapp`)**: vendored `api/openapi.yaml`, `npm ci`,
  `npm run lint && npm test`, and `npm run contract-check` supporting
  `API_SCHEMA=<path>` to test compatibility against the provider's `main`.

## Customize the example

Copy the entire `related-services` directory into your own repository before
making these changes. See [Use an example](../../README.md#use-an-example) for
the shared setup procedure.

1. Replace `acme/api-service` (provider) and `acme/webapp` (consumer) in
   `factory.yaml`, `automations/issue-labeled/automation.md`,
   `runners/linux-services.yaml`, and all three `workers/*/worker.md` files.
2. Update the prefetch commands in `runners/linux-services.yaml`, the test and
   contract-check commands in `workers/implementer/worker.md`, and the schema
   paths in `workers/implementer/worker.md` and `workers/reviewer/worker.md`.
3. Replace `dockerImage` (`warpdotdev/dev-go:1.23`) in
   `runners/linux-services.yaml` with an image carrying both toolchains.
4. Create the `factory-ready` label in both repositories (or change `labels` in
   `automations/issue-labeled/automation.md`).
5. Set `alias` in `factory.yaml`, and optionally set `workerDefaults.model`.

This example keeps an inline blueprint to show a custom provider-first
multi-repository contract workflow. If you want Warp's maintained workflow
instead, start from `warp/core@^1` in
[`examples/core-blueprint-minimal`](../core-blueprint-minimal) or
[`examples/core-blueprint-params`](../core-blueprint-params); to keep a custom
inline blueprint while reusing hosted `warp/core/*@^1` workers, see
[`examples/custom-blueprint-shared-workers`](../custom-blueprint-shared-workers).

For a full lifecycle with Slack and Linear intake, see
[`sdlc-issue-to-pr`](../sdlc-issue-to-pr).
