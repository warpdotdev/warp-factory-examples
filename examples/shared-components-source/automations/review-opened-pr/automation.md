---
worker: reviewer
runner: linux-build
triggers:
  - provider: github
    event: pull_request_opened
---
Review the newly opened pull request against the `code-review` skill and post concise, actionable findings.
