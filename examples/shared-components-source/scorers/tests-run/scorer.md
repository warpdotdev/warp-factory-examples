---
name: Tests Run
description: Checks whether the implementer ran relevant tests and reported exact commands and outcomes.
workers:
  - implementer
labels:
  - value: pass
    description: Relevant tests ran after the final edit and their exact commands and outcomes were reported.
    score: 1
  - value: partial
    description: Tests ran, but coverage was incomplete or results lacked exact commands.
    score: 0.5
  - value: fail
    description: No relevant tests ran or test failures were ignored.
    score: 0
passingScore: 0.8
samplingRate: 25
---
Verify from the run transcript that the implementer executed relevant tests after its final code edit and reported exact commands and outcomes without claiming unexecuted checks passed.
