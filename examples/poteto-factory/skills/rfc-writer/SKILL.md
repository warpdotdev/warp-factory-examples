---
name: rfc-writer
description: Author an evidence-backed RFC for a requested change to the actual factory. Use for the RFC Writer stage or whenever a factory proposal needs rationale, alternatives, and executable acceptance criteria.
---

# RFC Writer

## Inputs

Read `demo-artifacts`, the exact request, the baseline inventory, relevant source files, repository guidance, and prior decisions. Use the actual factory snapshot, not a miniature example.

## Procedure

1. Trace the requested behavior through the existing workers, skills, and Blueprint. Cite the paths and line ranges that establish today's behavior.
2. Explain the concrete gap between that behavior and the request. If the request is already satisfied, document the evidence rather than inventing a defect.
3. Compare reasonable approaches. Include their effect on routing, responsibility, permissions, cost, and failure recovery when those differ. Recommend the smallest change that meets the request.
4. Author `RFC-419.md` yourself. Include the request, observed problem, proposed behavior, affected contracts, alternatives, exclusions, risks, and acceptance checks that name commands or observable outcomes.
5. Separate settled decisions from open questions. Send consequential open choices to the coordinator for the foreman; do not bury a guessed answer in prose.
6. Check every source claim against the files and every acceptance criterion against the proposed behavior. A template heading is not evidence that its section is complete.

## Output

Return the RFC and a role report with source references, decisions, and check results. Select `meta_architect`; it will collect any other missing support. A satisfied request may use `noop` with a source-specific RFC explaining why no edit is needed.

Stop with `blocked` when requirements or source are missing. Do not change the proposal, open an issue, or claim that an external RFC was submitted.
