---
extends: platform/implementer
runner: release/linux-large
params:
  merge_policy: human_only
  additional_instructions:
    text: Never modify historical migration files. Add an idempotency test for every new payment mutation.
---
