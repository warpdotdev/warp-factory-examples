# Version a GitHub skill

Version a shared GitHub skill directly inside your factory repository so you
can review skill updates in pull requests. One foreman handles explicit
requests in one repository with no background automations.

This example includes a pre-MCP baseline of the GitHub skill (`gh` CLI based)
so you can inspect or diff a skill migration in Git history. It is not the
current default skill and does not support MCP-only runtimes.

## File structure

```text
github-skill/
├── factory.yaml                             # Repository, alias, and default worker settings
├── workers/
│   └── foreman/worker.md                    # Single foreman worker that handles explicit requests
├── skills/
│   └── github/                              # Shared GitHub skill loaded by all workers
│       ├── SKILL.md                         # CLI-based GitHub PR, branch, and review workflow
│       └── scripts/resolve-threads          # Helper script to reply to and resolve PR review threads
└── runners/
    └── linux-small.yaml                     # Linux sandbox (2 vCPUs, 4 GB RAM, node:22-bookworm-slim)
```

## How it works

Placing a skill under `skills/` makes it available to every worker in the
factory (see the [Open Factory Spec skills guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/skills.md)).
Here, `skills/github/SKILL.md` and `skills/github/scripts/resolve-threads`
use the `gh` CLI for pull request operations and review-thread resolution.

To review a skill migration cleanly, commit this baseline first, then update
`skills/github/` in a separate pull request while leaving `factory.yaml`,
`workers/`, and `runners/` unchanged. When migrating to managed GitHub MCP,
confirm that API calls use the managed tools, Git still pushes branches, and
restricted runs do not fall back to the CLI.

## Customize the example

Copy the entire `github-skill` directory into your own repository before making
these changes. See [Use an example](../../README.md#use-an-example) for the
shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` with a repository your Warp
   team's GitHub installation can access.
2. Set `alias` in `factory.yaml` to the handle you want for the foreman.
3. Replace `dockerImage` in `runners/linux-small.yaml` with an image that
   includes Git, `gh`, `jq`, Python 3, and your repository's build and test
   tools.
4. Confirm your runtime permits GitHub CLI access and supplies its credentials
   (do not add tokens to these files). If your runtime requires managed MCP,
   update `skills/github/` before running GitHub operations.
5. Optionally, set `workerDefaults.model` to a specific Warp Agent model ID.

## Try the example

After setup, send the foreman an explicit request (replacing `#42` with a real
pull request in your repository):

> Read pull request #42 in the configured repository. Summarize the requested
> changes, all three feedback surfaces, and the current CI state. Do not change
> the pull request.
