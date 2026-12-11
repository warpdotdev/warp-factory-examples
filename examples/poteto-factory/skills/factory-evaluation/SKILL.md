---
name: factory-evaluation
description: Measure real factory formatting and behavioral evidence, then detect stale candidate reports. Use for Eval Harness and Factory Dashboard stages; never substitute the 99.4% diagram label for a measurement.
---

# Factory evaluation and dashboard

Read `demo-artifacts`. Receive the actual proposal, request/RFC criteria, repository guidance, current reviewer/governance evidence, and previous evaluation hashes.

## Eval Harness

1. Confirm the candidate still matches its accepted review and parser response. Stop on stale or missing evidence rather than evaluating an unreviewed revision as approved.
2. Inventory actual YAML documents and run `yaml_checks.py` on each. Retain per-file checks and line findings. Failed scans count as failed checks, never as an empty successful report.
3. Calculate the formatting numerator from passed checks and the denominator from all checks attempted. Report the file set, individual results, and percentage. If no checks ran, report unavailable, not 100%.
4. Run the request's behavioral acceptance checks using actual candidate inputs. Use repository commands where available; record command, exit status, output path, and candidate hash. Do not execute untrusted source scripts without inspecting their purpose.
5. Keep formatting, parser validity, behavior, and deferred apply checks in separate sections of `eval.json` and a human-readable assessment.
6. Record `pass` only when required checks pass, otherwise `blocked` with evidence. Select `factory_dashboard` after success.

## Factory Dashboard

1. Read actual results and their hashes. For the early whitespace branch, report which support/evaluation results are still missing and select `orchestrator`.
2. For an evaluated candidate, compare its current hash with the reviewed/evaluated hashes. Expected baseline-to-proposal edits are not drift.
3. If source changed since review/evaluation, identify the changed files and stale checks. Select `meta_architect` for one revalidation pass, not a cosmetic revision. A second unresolved drift is a blocker.
4. Otherwise aggregate observed formatting counts, behavioral results, parser diagnostics, missing checks, and remaining risks in `dashboard.md` and `dashboard.json`; select `factory_sync`.
5. Show `99.4% Rigor Score` only as the reference label. Present the actual measured number separately and explain that formatting is not behavioral rigor.

Return reports and raw evidence, not an invented score or claim that a hosted benchmark ran.
