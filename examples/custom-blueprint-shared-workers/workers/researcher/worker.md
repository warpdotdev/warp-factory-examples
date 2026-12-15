---
description: Researcher extending warp/core/researcher@^1 with read-only citation guidance.
extends: warp/core/researcher@^1
model: auto-efficient
params:
  additional_instructions:
    text: >-
      Cite every finding with file paths and line numbers, and list the exact
      test commands that cover the affected package.
---
