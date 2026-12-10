# UI verification

Verify UI behavior in a real browser with a single worker. Label a pull request
`needs-ui-check` to have the worker run your app, exercise the change, and post
visual proof. Label an issue `needs-repro` to have it reproduce a reported bug
the same way.

## File structure

```text
ui-verification/
├── factory.yaml                             # Repository, alias, and Warp Agent defaults
├── workers/
│   └── verifier/worker.md                   # Single foreman worker that runs the app and captures proof
├── automations/
│   ├── pr-needs-ui-check/automation.md      # Triggers on PRs labeled needs-ui-check
│   └── issue-needs-repro/automation.md      # Triggers on issues labeled needs-repro
└── runners/
    └── linux-app.yaml                       # Linux sandbox (4 vCPUs, 8 GB RAM, node:22-bookworm-slim)
```

## How it works

- **Built-in browser and computer use**: `model: auto` selects the Warp Agent
  harness, whose cloud sandboxes include Chromium and Playwright out of the
  box—no extra factory-file field is required. Third-party harnesses do not
  integrate with Warp's computer-use tools, though a foreman on another harness
  can delegate visual checks to a Warp Agent verifier.
- **Two verification modes**: `pr-needs-ui-check` checks a pull request's UI
  changes; `issue-needs-repro` reproduces a reported issue.
- **Visual evidence**: The worker captures screenshots and recordings during
  the run and links them in its comment on the pull request or issue.

## Customize the example

Copy the entire `ui-verification` directory into your own repository before
making these changes. See [Use an example](../../README.md#use-an-example) for
the shared setup procedure.

1. Replace `acme/webapp` in `factory.yaml` and both automations under
   `automations/` with your repository.
2. Replace `dockerImage` in `runners/linux-app.yaml` with an image that can run
   your app (the sandbox supplies the browser regardless of the image).
3. Replace `needs-ui-check` and `needs-repro` in the automation triggers if
   your team uses different labels.
4. Document how to start your app in the repository so the worker can launch it
   reliably.
