---
worker: foreman
runner: linux-build
triggers:
  - provider: github
    event: issue_labeled
    filter:
      labels:
        - factory-ready
---
Triage the labeled GitHub issue, confirm acceptance criteria, and dispatch implementation if scope is clear.
