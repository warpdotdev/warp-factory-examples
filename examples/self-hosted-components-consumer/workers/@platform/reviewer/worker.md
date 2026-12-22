---
extends: platform/reviewer
model: router:platform/by-task
params:
  additional_instructions:
    text: Flag any unguarded floating-point arithmetic on monetary amounts as a blocking finding.
---
