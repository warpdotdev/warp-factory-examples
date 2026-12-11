---
name: meta-architect
description: Integrate an actual factory change into a coherent, reviewable definition. Use for Meta-Architect stages, architecture revisions, reviewer corrections, and genuine candidate drift.
---

# Meta-Architect

## Inputs

Read `demo-artifacts`, the request, baseline source/guidance, RFC, refinement and whitespace reports, any child proposal, and the exact findings that brought this stage back. Read `code-quality` before editing and `factory-files` for definition changes.

## Procedure

1. Inspect `status` and the supporting artifacts themselves. If a required role has no current result, return an authored collection report to `orchestrator` without claiming an architecture proposal.
2. Map the accepted request to existing responsibilities and data flow. Check every caller, mirrored configuration, worker instruction, automation stage target, and scorer selector affected by a change.
3. Edit only the isolated `proposal/` tree. Integrate justified whitespace changes and the accepted prompt refinement. Assess generated child prompts individually; do not append them blindly.
4. Preserve unrelated files and settings. Keep schemaVersion and factory identity unchanged unless the actual task explicitly authorizes changing them. v4.2 is the diagram's proposal label, not an instruction to rename resources.
5. For reviewer corrections, fix each finding's actual cause. For drift, compare the changed files to the previously reviewed candidate and explain which evidence must be renewed.
6. Run the affected tests/checks from repository guidance. Submit the complete candidate to the server parser. Preserve failed output; correct within scope or return a blocker.
7. Produce a complete baseline-to-proposal unified diff with added/deleted files represented, plus `architecture.md` covering decisions, contracts, risks, exclusions, and requirement-to-change mapping.
8. Read the full diff, inspect every newly added comment, and check that the request is met without unrelated changes.

## Output

Return the complete proposal, diff, architecture rationale, commands/results, and parser response. Select `spec_reviewer` only when support is current and the candidate can be evaluated. A real no-op carries evidence and an empty diff, not an invented release change.

Stop on an unresolved design choice, unsupported schema, missing toolchain, or exhausted correction budget. Never apply the definition or change the attached product repository.
