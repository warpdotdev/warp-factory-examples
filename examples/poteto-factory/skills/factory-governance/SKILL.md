---
name: factory-governance
description: Execute Poteto intake, evidence-based governance, sync, icebox, and terminal delivery stages against actual factory work. Use for coordinator-owned stages other than generation, evaluation, and QR migration.
---

# Factory governance

Read `demo-artifacts`. Receive the exact request, baseline/proposal, prior decisions, manifest, and actual role outputs. Perform only the assigned stage, author its evidence, and record it; no program writes these judgments for you.

## Intake

- `customer_bug`: preserve the supplied report verbatim in an artifact. Explain that this workflow's bug branch goes to the icebox, not to product repair. Select `backlog_icebox`.
- `backlog_icebox`: write the real request, `out of scope` disposition, reason, and reference estimate to `backlog.json`. Q4 2029 is not a delivery commitment. Preserve any Actual Product blocker. Select `end`.
- `vp_reads_post`: record the reference https://x.com/poteto/status/2131281895103385616/photo/1 and the actual requested factory change. Distinguish supplied context from a successfully read page; never claim an executive visited it. Select `factory_yaml`.
- `factory_yaml`: inspect the actual baseline. Inventory schema, workers, skills, Blueprint scopes/routes, attached repositories/integrations, automations, and repository guidance with source references. Validate it with the server and preserve diagnostics as baseline evidence. Do not replace it with a minimal generated factory. Select `spec_linter`.

## Governance Gate

1. Read the actual RFC, full proposal diff, reviewer findings, parser/test reports, and `status` freshness. A present filename or consumed recursion budget is not evidence of quality.
2. Identify unresolved human decisions, blocking findings, or failed/unavailable required checks. Return `blocked` with the exact evidence; only the foreman relays decisions to the requester.
3. If an accepted, current proposal still identifies a useful missing capability requiring a separate factory contract, explain that gap, expected child interfaces, and why a simple parent change is worse. Select `sub_factory` with `capability_gap`, within the one-child budget.
4. Otherwise select `eval_harness` with a reasoned `approved` decision. This means ready for measured evaluation, not production approval.

This stage is automated and does not impersonate a human gate. It never approves merely because a child exists.

## Factory Sync

- Read the current dashboard and proposal. Write `factory-sync.md` with actual decisions, measured results, open risks, a source-linked agenda, and action items assigned to existing roles or the human adopter.
- Keep “48 attendees, MWF” as a reference label. Do not invent attendance, schedule a meeting, or imply the agenda was discussed.
- In explicit product mode, select `actual_product`.
- Otherwise select `qr_migration` before the QR return, or `poteto` after the verified return. Do not propose another migration when its budget is exhausted.

## Terminal stages

- `actual_product`: preserve the explicit request, record `blocked on Meta-Factory v2` and its effect, then select `backlog_icebox`. Do not pretend this is an implemented product change.
- `poteto`: confirm current review/evaluation/QR evidence and the task's terminal state. Exclusively create `poteto.txt` containing `poteto` plus a newline; on retry reuse the completed result instead of creating again. Return the complete proposal diff, actual check results, and recovery bundle alongside that file. Select `end`.

These outputs are durable task evidence, not an excuse to ignore the real requested factory proposal.
