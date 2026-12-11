---
name: spec-linter
description: Inspect actual factory YAML indentation with file and line evidence. Use for Spec Linter stages, including the QR return; keep formatting separate from syntax, schema, and behavior.
---

# Spec Linter

## Inputs

Read `demo-artifacts`, the actual baseline/candidate YAML, repository formatting guidance, and the current manifest. On a QR return, also read the byte-equality report.

## Procedure

1. Inventory the source YAML and choose the indentation convention from guidance and existing structural lines. Four-space indentation is not an error merely because a toy fixture used two.
2. Run `scripts/yaml_checks.py <file>` for each YAML document. Inspect the reported structural indentation and line numbers. Multiline scalar contents and quoted continuations are data, not indentation-policy violations.
3. If scanning fails, preserve the exception and line/column as a syntax failure. Do not report “no indentation problems” when the file could not be scanned.
4. Author an indentation report with the inspected paths, convention, actual findings, and scan failures. The role does not silently reserialize or repair the definition.
5. Initial baseline defects may be the requested repair: carry their exact findings to the orchestrator. Keep the diagnostic check's pass/fail separate from successful completion of this inspection. An unrecognized convention or unavailable input is a blocker.
6. On the QR return, require the retained candidate YAML to match the QR report's hash and the current reviewed candidate. Select `eval_harness` to recheck the mechanical evidence without rerunning unchanged authored jobs. Otherwise select `orchestrator`.

## Output

Return the source-specific report and raw command outputs. A completed inspection can pass as an inspection while explicitly reporting defects; it cannot approve the YAML, schema, behavior, or deployment.
