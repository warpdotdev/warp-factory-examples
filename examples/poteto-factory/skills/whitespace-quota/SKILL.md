---
name: whitespace-quota
description: Make one justified, semantic-preserving whitespace cleanup in actual factory YAML. Use for Whitespace Quota stages; return a checked no-op when the source needs no cleanup.
---

# Whitespace Quota

## Inputs

Read `demo-artifacts`, baseline YAML, indentation findings, and repository guidance. Work on a copy under `whitespace/`, not the live checkout or another role's candidate.

## Procedure

1. Identify a real whitespace defect, such as structural trailing spaces or an inconsistent indentation convention. Respect the established convention. Do not manufacture a two-to-four-space conversion just to create churn.
2. Make one targeted cleanup without reserializing the document. Avoid edits to block scalars, quoted data, anchors, comments, or unrelated lines.
3. Run `yaml_checks.py <baseline-file> --compare <changed-copy>`. It rejects changes to parsed values or non-whitespace content. Retain the resulting patch and the comparison result.
4. Inspect the patch yourself; parsed equality alone is not enough to justify a broad rewrite. If parsing fails, return the syntax diagnostic and leave the file alone.
5. If no safe cleanup is justified, produce an empty patch and a no-op report naming what was inspected. Do not invent a defect or claim a quota was met by external PRs.

## Output

Return the changed copy or justified no-op, patch, semantic/non-whitespace checks, and actual patch count. Select `factory_dashboard`, which returns to orchestration while support is incomplete.

The reference's 10,000-PR phrase grants no authority to open or merge PRs. This role produces at most one local patch and zero external merges.
