---
description: Handles Jira Cloud agent sessions and comments pull request links on the work item.
extends: warp/core/foreman@^1
params:
  additional_instructions:
    text: >-
      Post the delivered pull request link and a one-line verification summary
      in both the Jira agent session and a work-item comment so the link stays
      visible after the session ends. Leave the work item's status and assignee
      unchanged unless the requester asks you to update them.
---
