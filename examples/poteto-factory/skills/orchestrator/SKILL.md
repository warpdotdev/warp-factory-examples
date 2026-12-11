---
name: orchestrator
description: Plan the next necessary role from the actual factory request, dependencies, and current evidence. Use at every Orchestrator stage and after generated prompts return.
---

# Orchestrator

## Inputs

Read `demo-artifacts`, the exact request, actual baseline inventory, linter findings, retained decisions, and `status` including current/stale role results.

## Procedure

1. Identify what the request changes, which source contracts it affects, and what is already satisfied. Bind missing information from source before asking the foreman.
2. Read prior role outputs, not just their existence in a manifest. A report with different input hashes is not evidence for this task's current inputs.
3. Select one missing or stale supporting job. Prefer the RFC before refinement when it defines the behavior; collect a whitespace inspection and one relevant prompt assessment without forcing edits.
4. Pass the selected role its concrete source paths, relevant findings, exact request, decisions, and evidence bundle. Explain the dependency that makes it next.
5. Select `meta_architect` only after RFC, whitespace, and refinement results are current. After child prompts return, identify which are relevant and must be considered; do not treat mere generation as added rigor.
6. If a role is a no-op, require its source-specific explanation. If inputs or authority are missing, return a blocker for the foreman rather than guessing or dispatching unrelated work.

## Output

Author `orchestration.md` with the dependency assessment, selected job, precise handoff inputs, and reason. Record that choice in the role report and return it to the coordinator.

Do not execute other roles, invent parallelism, or override Blueprint transitions. The report recommends a legal edge; the scope driver declares it.
