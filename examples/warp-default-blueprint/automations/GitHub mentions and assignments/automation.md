---
triggers:
  - provider: github
    event: issue_mentioned
    filter:
      repos: [acme/api-service]
      mentioned: [warp, warp-factory]
      labels: ["factory:Warp Defaults"]
  - provider: github
    event: pull_request_mentioned
    filter:
      repos: [acme/api-service]
      mentioned: [warp, warp-factory]
      labels: ["factory:Warp Defaults"]
  - provider: github
    event: issue_assigned
    filter:
      repos: [acme/api-service]
      assignees: [warp, warp-factory]
      labels: ["factory:Warp Defaults"]
  - provider: github
    event: pull_request_assigned
    filter:
      repos: [acme/api-service]
      assignees: [warp, warp-factory]
      labels: ["factory:Warp Defaults"]
---
