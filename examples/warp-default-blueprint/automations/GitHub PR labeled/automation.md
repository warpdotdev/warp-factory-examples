---
stage: review
triggers:
  - provider: github
    event: pull_request_labeled
    filter:
      repos: [acme/api-service]
      labels: ["factory:Warp Defaults"]
---
Review the triggering pull request. Do not triage or start a new implementation. If the pull request already has an in-flight factory task, adopt it instead of opening parallel work.
