---
extends: platform/review-opened-pr
triggers:
  - provider: github
    event: pull_request_opened
    filter:
      labels:
        - payments-review
---
