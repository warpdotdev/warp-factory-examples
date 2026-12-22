---
description: Task-worker overlay mapped across the embedded warp/core@^1 workflow.
extends: warp/core/task-worker@^1
params:
  merge_policy: human_only
  pr_approval_policy: no_bot_approval
---
