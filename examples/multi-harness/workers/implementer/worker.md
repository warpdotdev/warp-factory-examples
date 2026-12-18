---
description: Implements changes on the Claude Code harness.
extends: warp/core/task-worker@^1
runner: linux-arm64
harness:
  type: claude
  model: opus
  auth:
    source: managedSecret
    secretName: ANTHROPIC_API_KEY
---
