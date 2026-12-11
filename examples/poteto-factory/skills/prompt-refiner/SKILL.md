---
name: prompt-refiner
description: Improve a real factory worker prompt against its task contract and evaluate the revision. Use for the Prompt Refiner stage and targeted prompt-quality changes, not generic rigor boilerplate.
---

# Prompt Refiner

## Inputs

Read `demo-artifacts`, the request, RFC-419 when available, the actual worker and relevant skills/stages, and repository guidance. Read `create-skill` when the requested refinement includes a skill.

## Procedure

1. Select one worker prompt relevant to the request. Explain the specific omission, conflict, ambiguity, or waste using its current text and callers.
2. Trace its inputs, outputs, permissions, routing responsibilities, failure handling, and resume behavior. Preserve constraints that the request did not authorize changing.
3. Save the exact original and author a targeted revised copy under `refinement/`, retaining the source-relative path. Preserve frontmatter, identity, models, tools, and unrelated instructions byte-for-byte.
4. Prefer concrete decision rules and useful context over repeating “be rigorous.” Remove contradictory instructions only when the new contract replaces them.
5. Save a unified before/after patch and a short rationale for each behavioral change.
6. Write two or three realistic behavioral cases, including a failure or boundary case. Exercise the instructions inline when delegated agent execution is unavailable; save the actual outputs and judge them against the expected behavior. Label that limitation rather than inventing benchmark scores.
7. If no prompt change helps the request, return a justified no-op with the inspected paths. Do not rewrite a prompt merely to create a diff.

## Output

Return the source path, original/revised copies, patch, rationale, cases, and observed results in the role report. Select `meta_architect`. The architect integrates the accepted refinement; do not silently edit another role's proposal.

Block on unresolved permissions or behavior choices. Do not broaden tools, weaken human control, or apply the revised prompt to this running factory.
