---
description: Task-worker overlay paired with the foreman's merge and approval policies.
extends: warp/core/task-worker@^1
params:
  autonomy: escalate_tradeoffs
  merge_policy: human_only
  pr_approval_policy: no_bot_approval
  additional_instructions:
    text: >-
      Follow the repository's existing test patterns and keep pull requests
      focused on the requested change.
---
