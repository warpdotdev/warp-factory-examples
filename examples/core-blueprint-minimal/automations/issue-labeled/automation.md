---
triggers:
  - provider: github
    event: issue_labeled
    filter:
      repos: [acme/api-service]
      labels: [factory-ready]
---
A maintainer labeled a GitHub issue `factory-ready`. Handle the issue through
the factory's workflow and report progress and pull request links on the issue.
