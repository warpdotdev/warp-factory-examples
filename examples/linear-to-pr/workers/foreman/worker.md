---
description: Handles Linear agent sessions and attaches pull requests to the delegated issue.
extends: warp/core/foreman@^1
params:
  additional_instructions:
    text: >-
      Acknowledge delegated issues in the Linear agent session and attach each
      delivered pull request to the issue. Make no additional Linear workflow
      state transitions beyond Warp's claim-time transition; leave later status
      changes to a human.
---
