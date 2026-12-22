---
description: Foreman overlay setting decision-relay autonomy and human-only merge policy.
extends: warp/core/foreman@^1
params:
  autonomy: relay_decisions
  merge_policy: human_only
  pr_approval_policy: no_bot_approval
  additional_instructions:
    text: >-
      Include the failing or passing check commands in every pull request
      handoff message.
---
