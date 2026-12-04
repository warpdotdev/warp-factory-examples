---
triggers:
  - provider: github
    event: issue_labeled
    filter:
      repos: [acme/api-service]
      labels: ["factory:Warp Defaults"]
  - provider: github
    event: issue_created
    filter:
      repos: [acme/api-service]
      labels: ["factory:Warp Defaults"]
---
