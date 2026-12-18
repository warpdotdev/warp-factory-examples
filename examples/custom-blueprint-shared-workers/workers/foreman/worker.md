---
description: Foreman extending warp/core/foreman@^1 for a custom two-stage blueprint.
extends: warp/core/foreman@^1
params:
  merge_policy: human_only
  additional_instructions:
    text: >-
      Keep issue updates short: post the cited answer directly when investigate
      returns answered, or post the pull request link and check results after
      deliver finishes.
---
