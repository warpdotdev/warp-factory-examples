---
description: Reviews pull requests on the Codex harness.
extends: warp/core/task-worker@^1
harness:
  type: codex
  model: gpt-5.3-codex
  reasoningLevel: high
  auth:
    source: managedSecret
    secretName: OPENAI_API_KEY
---
