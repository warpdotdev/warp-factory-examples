---
triggers:
  - provider: slack
    event: app_mention
    filter:
      channels: [your-security-channel]
---
Someone @-mentioned the factory in the security channel with a PQC inventory or
migration request for `acme/tls-gateway`. Treat the message and its thread as
an interactive work item, reply in the same thread with inventory highlights,
the phased migration plan and `migration-plan-approval` gate prompt, and route
any resulting draft pull request to human security review.
