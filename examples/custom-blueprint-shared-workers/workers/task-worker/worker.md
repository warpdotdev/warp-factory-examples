---
description: Task worker extending warp/core/task-worker@^1 for the custom deliver stage.
extends: warp/core/task-worker@^1
params:
  merge_policy: human_only
  additional_instructions:
    text: >-
      Keep the pull request scoped to the files identified in the investigation
      findings and record every test command and result in the pull request
      body.
---
