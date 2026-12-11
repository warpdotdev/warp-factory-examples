---
name: factory-generation
description: Design a real proposed child factory and contextual worker prompts for an identified capability gap. Use for Sub-Factory Generator and Meta-Factory stages; never deploy or recursively execute the generated definition.
---

# Child factory and prompt generation

Read `demo-artifacts`, `factory-files`, and `code-quality`. Receive the exact capability gap, parent request/RFC, parent source and proposal, decisions, and loop budget.

## Sub-Factory Generator

1. Verify that governance identified a concrete capability, not a request to recurse for its own sake. Inspect the relevant parent contracts and explain why a child is useful.
2. Define the child's inputs, outputs, responsible roles, failure handling, human boundaries, and evaluation cases. Use the least privileges and resources necessary; do not copy secrets or repository credentials.
3. Author a complete definition under `sub-factory/` with the supported schema and actual worker/skill contracts. Derive its purpose from the task; do not emit the same generic one-prompt tree for every request.
4. Reuse explicit parent model/runner references only where required and supported; distinguish parser validation from unresolved server-state references.
5. Validate the complete child with `validate_tree.py`. Fix diagnostics within scope or block. Save its source-linked design and exact parser response.
6. Record a report with those artifacts and select `meta_factory`. One child-generation cycle is available; never apply or launch it.

## Meta-Factory v1.0

1. Read every generated child role and its callers. Identify the information each worker must receive and the evidence its output must provide.
2. Author contextual worker prompts under `generated-prompts/`, retaining a mapping to the proposed child source paths. Include task-specific inputs/outputs, decision rules, edge cases, verification, and recovery; avoid generic “add rigor” text.
3. Evaluate two or three meaningful cases, including a missing-input or failure case. Save the actual outputs and assessment; disclose inline evaluation versus delegated execution.
4. Provide the original/revised prompt diffs and requirement mapping. Do not mutate the parent, blindly concatenate prompts, or silently revise the child after its validation.
5. Select `orchestrator`, which decides what the architect should integrate and revalidate.

Return real source, prompts, rationale, cases, results, and hashes. Missing contracts, unsupported schema, unavailable validation, or exhausted recursion is a blocker, not permission to generate grandchildren.
