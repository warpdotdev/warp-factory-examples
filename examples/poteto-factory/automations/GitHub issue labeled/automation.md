---
enabled: false
triggers:
    - provider: github
      event: issue_labeled
      filter:
        labels:
            - factory:poteto-factory
        repos:
            - acme/api-service
    - provider: github
      event: issue_created
      filter:
        labels:
            - factory:poteto-factory
        repos:
            - acme/api-service
---

