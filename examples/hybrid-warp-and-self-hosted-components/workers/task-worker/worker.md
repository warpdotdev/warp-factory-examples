---
extends: warp/core/task-worker@^1
model: router:platform/by-task
runner: platform/linux-build
params:
  merge_policy: human_only
  additional_instructions:
    text: Follow Acme's imported code-review skill before marking implementation ready for review.
---
