# Warp Factories examples

[Warp Factories](https://docs.warp.dev/factories/) is open, flexible
infrastructure for building your own software factory. This repository
contains factory definitions as code that you can adapt for your projects,
from a single review automation to a multi-stage issue-to-PR workflow.

Warp's factory definition format is based on the MIT-licensed
[Open Factory Spec](https://github.com/warpdotdev/open-factory-spec)
([`SPEC.md`](https://github.com/warpdotdev/open-factory-spec/blob/main/SPEC.md),
[JSON Schemas](https://github.com/warpdotdev/open-factory-spec/tree/main/schemas)).
These examples use Warp Factories schema version `v1alpha1` and are not directly
interchangeable with Open Factory Spec `0.1` documents (for example, `v1alpha1`
uses `FOREMAN` and `managedSecret`/`workerEnvironment` where Open Factory Spec
`0.1` uses `foreman` and `secret`/`environment`). For exact `v1alpha1` fields
and valid values, see the
[Warp Factories definition reference](https://docs.warp.dev/factories/factory-as-code/).

Each directory under `examples/` is a complete factory definition. Copy an
example into your repository, follow [Use an example](#use-an-example), and
test it on work from your codebase. For evaluating runs and comparing
configurations, see
[Measure and improve](https://docs.warp.dev/factories/measure-and-improve/).

## The examples

### Getting started and full workflows

- [`examples/single-repo-quickstart`](examples/single-repo-quickstart):
  Minimal factory for a single repository. A foreman routes labeled GitHub
  issues to an implementation worker, which opens a pull request for human
  review.
- [`examples/warp-default-blueprint`](examples/warp-default-blueprint):
  Warp's default multi-stage blueprint for GitHub, Linear, and Slack, with a
  foreman, task worker, researcher, shared skills, automations, scorers, and a
  Linux runner.
- [`examples/sdlc-issue-to-pr`](examples/sdlc-issue-to-pr):
  Multi-stage blueprint taking requests from Slack, Linear, and GitHub through
  triage, optional specification, implementation, and independent review,
  extended with a custom macOS worker for iOS builds, skills, and scorers.
- [`examples/product-change-implementation`](examples/product-change-implementation):
  Turns a labeled issue into a human-editable specification in a draft pull
  request, waits for explicit approval of the committed revision, and
  implements and reviews the change on the same pull request.

### Intake and integrations

- [`examples/slack-to-pr`](examples/slack-to-pr):
  Request code changes by mentioning the factory in a designated Slack
  channel. Progress, clarifying questions, and the pull request link stay in
  the same thread.
- [`examples/linear-to-pr`](examples/linear-to-pr):
  Delegate Linear issues from one team to a factory. Progress stays in the
  agent session and the pull request attaches to the issue for human review.
- [`examples/jira-to-pr`](examples/jira-to-pr):
  Assign or mention Warp on a Jira Cloud work item in one project to request a
  code change and return the pull request link in the session and a comment.
- [`examples/github-assigned-issue`](examples/github-assigned-issue):
  Start work by assigning a labeled GitHub issue to the factory. Covers
  assignment-based intake and when to choose it over readiness labels.

### Blueprint patterns

- [`examples/blueprint-linear`](examples/blueprint-linear):
  Minimal two-stage blueprint that extracts incident notes into a structured
  handoff unconditionally (`extract` → `handoff`).
- [`examples/blueprint-revision-loop`](examples/blueprint-revision-loop):
  Minimal blueprint with conditional entry and a same-worker self-check loop
  that drafts and checks a release note until it meets the request.
- [`examples/blueprint-human-gate`](examples/blueprint-human-gate):
  Minimal blueprint that pauses at a human `audience-choice` gate before
  writing an incident update.
- [`examples/poteto-factory`](examples/poteto-factory):
  Enterprise software factory with full governance coverage. Nine workers take
  a strategic request through intake, RFC, architecture, review, evaluation,
  and sync across three scopes and 20 stages, then deliver a reviewed proposal
  and a net output of one poteto.

### Focused workflows and security

- [`examples/code-review-only`](examples/code-review-only):
  Single-worker factory that reviews newly opened pull requests and posts
  advisory findings for a human to decide on.
- [`examples/ui-verification`](examples/ui-verification):
  Single-worker factory that runs your app in a browser on labeled pull
  requests and issues and posts links to screenshots and recordings.
- [`examples/common-automations`](examples/common-automations):
  Routine maintenance with one worker that triages CI failures, audits
  dependencies weekly, checks documentation on push, and responds to Slack
  reactions.
- [`examples/cve-remediation`](examples/cve-remediation):
  Triages dependency vulnerabilities from GitHub, Slack, weekly sweeps, or a
  scanner webhook, opens a draft pull request with the smallest supported
  upgrade plus test and rescan proof, and pauses at a human gate for breaking
  or unpatched fixes.
- [`examples/pqc-migration`](examples/pqc-migration):
  Inventories cryptographic dependencies and usage, proposes a phased
  post-quantum cryptography migration plan for human approval, and applies one
  small standard-library change routed through human security review.

### Multi-repo, harnesses, and infrastructure

- [`examples/monorepo-product`](examples/monorepo-product):
  Scopes a factory to one product directory in a monorepo, tests affected
  workspace dependents, and opens a draft pull request requesting owner review
  when shared packages change.
- [`examples/related-services`](examples/related-services):
  Coordinates additive contract changes across an API provider and its
  consumer, opening one pull request per changed repository with a
  provider-first merge order.
- [`examples/multi-harness`](examples/multi-harness):
  Multi-stage blueprint that coordinates work with the Warp Agent harness,
  implements changes with Claude Code, and reviews them with Codex using
  managed secrets.
- [`examples/self-hosted-worker`](examples/self-hosted-worker):
  Runs the quickstart factory on your own infrastructure by selecting a
  self-hosted worker with `workerHost` and matching the runner platform.
- [`examples/github-skill`](examples/github-skill):
  Version a shared GitHub skill in your factory repository and review updates
  in pull requests, starting from a pre-MCP CLI baseline.

## Use an example

1. Copy the entire example directory into your own GitHub repository. You can
   place it at the repository root or in a subdirectory.
2. Complete the "Customize the example" checklist in the example's README.
3. Commit and push the example files to GitHub.
4. Create a factory in Warp using a
   [GitHub-backed definition](https://docs.warp.dev/factories/factory-as-code/#where-the-definition-lives),
   pointing at your repository, branch, and the directory containing
   `factory.yaml`.

After setup, the `warp/factory-config` check validates pull requests targeting
the configured branch. When changes are pushed or merged to that branch, Warp
validates and syncs the definition as one unit, keeping the last valid
definition if validation fails.

## Validate an example

Check that an example is a valid factory definition:

```bash
python3 scripts/validate_factory_files.py examples/single-repo-quickstart
```

## Layout rules

For exact `v1alpha1` fields and validation rules, see the
[Warp Factories definition reference](https://docs.warp.dev/factories/factory-as-code/).
For the portable format and concepts, see the
[Open Factory Spec](https://github.com/warpdotdev/open-factory-spec/blob/main/SPEC.md)
and its component guides:

- **Names come from paths**:
  [`factory.yaml`](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/factory.md),
  [`workers/<name>/worker.md`](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/workers.md),
  [`automations/<name>/automation.md`](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/automations.md),
  [`runners/<name>.yaml`](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/runners.md),
  [`scorers/<name>/scorer.md`](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/scorers.md),
  and [`webhooks/<name>.yaml`](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/webhooks.md).
  Renaming a resource means moving its file or directory.
- **Blueprints**: Multi-stage workflows, transitions, and human gates are
  declared under `blueprint` in `factory.yaml` (see the
  [blueprints guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/blueprints.md)).
- **One foreman per factory**: Exactly one worker declares
  `workerRole: FOREMAN`.
- **Harness or model**: `model` (shorthand for the Warp Agent harness) and
  `harness` are mutually exclusive; `workerDefaults` must declare one of them.
- **Overrides replace**: Declaring `secrets` or `mcpServers` on a worker or
  automation replaces the inherited list rather than merging it.
- **Skill visibility**: [Skills](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/skills.md)
  under `skills/` load for every worker in the factory; skills under
  `workers/<name>/skills/` load only for that worker.

## License

[MIT](LICENSE)
