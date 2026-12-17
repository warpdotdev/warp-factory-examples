---
triggers:
  - provider: slack
    event: app_mention
    filter:
      channels: [your-security-channel]
---
Someone @-mentioned the factory in the security channel with a PQC inventory or
migration request for `acme/tls-gateway`. Treat the message and its thread as
an interactive work item, determine the target compliance profile (Commercial /
NIST IR 8547 default unless NSA CNSA 2.0 is requested), reply in the same
thread with inventory highlights, baseline/CBOM status, the phased migration
plan, and the `migration-plan-approval` gate prompt, and route any resulting
draft pull request to human security review.
