---
triggers:
  - provider: github
    event: issue_labeled
    filter:
      repos: [acme/api-service]
      labels: [factory-ready]
---
A maintainer labeled a GitHub issue `factory-ready`. Run the outer intake check
first, then hand off in-scope work to the embedded engineering stage.
