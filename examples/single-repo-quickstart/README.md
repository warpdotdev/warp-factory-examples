# Single-repo quickstart

Turn labeled GitHub issues into pull requests in a single repository. When a
maintainer labels an issue `factory-ready`, the foreman routes it to an
implementation agent, which opens a pull request. A human reviews and merges
the pull request.

## How it works

- A factory needs only `factory.yaml` and at least one worker. Exactly one
  worker must be the foreman (`workerRole: FOREMAN`, alias `MAIN`).
- Resources are named by their paths. A worker's or automation's name is its
  directory name, and a runner's name is its file name, so none of them need a
  `name` field.
- Both workers inherit `model` and `runner` from `workerDefaults` in
  `factory.yaml`, so neither worker declares them.
- One automation starts work from an event. Its trigger names a provider and
  an event (GitHub's `issue_labeled`) and filters to issues labeled
  `factory-ready`.
- One Linux runner gets its toolchain from its Docker image rather than from
  `setupCommands`. See [Runner configuration](#runner-configuration).

## Directory structure

```
factory.yaml
workers/
  foreman/worker.md        FOREMAN, routes work and reports back
  implementer/worker.md    IMPLEMENT, turns an issue into a PR
automations/
  issue-labeled/automation.md   github/issue_labeled, filtered to factory-ready
runners/
  linux-small.yaml        2 vCPU / 4 GB, node:22-bookworm-slim
```

## Runner configuration

This example uses one runner with 2 vCPUs, 4 GB of memory, and the
`node:22-bookworm-slim` image. It illustrates two rules for Linux runners:

- Every Linux runner must declare `platform.linux.dockerImage`. The image
  provides the toolchain, so choose one that already includes your language
  instead of installing it with `setupCommands` on every run.
- Linux instance shapes must be powers of two.

To use a different toolchain, replace the image with one that your repository
builds with.

## Customize the example

Copy the entire `single-repo-quickstart` directory into your own repository
before making these changes. See [Use an example](../../README.md#use-an-example)
for the shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` and
   `automations/issue-labeled/automation.md` with a repository that your Warp
   team's GitHub installation can access.
2. Set `alias` to the handle that people use to @-mention the foreman.
3. Replace the runner's `dockerImage` with an image for your stack.
4. Optionally, change `workerDefaults.model` to any Warp Agent model ID.

For triage, committed-spec approval, and independent review of revisions, see
[`sdlc-issue-to-pr`](../sdlc-issue-to-pr).
