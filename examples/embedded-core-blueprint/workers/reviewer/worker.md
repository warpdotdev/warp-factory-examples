---
description: Dedicated independent reviewer staffed onto the embedded review stage.
extends: warp/core/task-worker@^1
model: auto-genius
params:
  merge_policy: human_only
  pr_approval_policy: no_bot_approval
  additional_instructions:
    text: >-
      Review the pull request independently of the implementation conversation.
      Focus on correctness, migration safety, and test coverage. Never approve
      or merge.
---
