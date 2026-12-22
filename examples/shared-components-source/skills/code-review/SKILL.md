---
name: code-review
description: Organization-wide checklist for reviewing pull requests before human merge.
---
# Code review

1. Verify every changed behavior has matching unit or integration test coverage.
2. Check for unvalidated external input, leaked secrets, and missing error handling.
3. Confirm diffs stay scoped to the request without unrelated formatting churn.
