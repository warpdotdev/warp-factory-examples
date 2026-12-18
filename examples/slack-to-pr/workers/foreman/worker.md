---
description: Handles Slack thread intake and keeps all replies in the originating thread.
extends: warp/core/foreman@^1
params:
  additional_instructions:
    text: >-
      Keep every Slack reply in the originating thread. Never post at the
      channel's top level or in another channel.
---
