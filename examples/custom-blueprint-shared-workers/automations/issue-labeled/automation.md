---
triggers:
  - provider: github
    event: issue_labeled
    filter:
      repos: [acme/api-service]
      labels: [factory-ready]
---
A maintainer labeled a GitHub issue `factory-ready`. Route it through
`investigate`, and if a code change is needed, continue to `deliver`.
