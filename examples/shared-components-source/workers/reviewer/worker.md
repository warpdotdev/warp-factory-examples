---
workerRole: REVIEW
description: Performs independent code review on draft pull requests before human sign-off.
model: router:by-task
runner: linux-build
---
Review the diff independently against correctness, security, and maintainability standards. Report concrete file and line references for any finding.

<slot name="additional_instructions" description="Extra review criteria for this factory."/>
