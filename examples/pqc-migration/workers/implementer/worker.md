---
description: Implements the approved single small PQC demonstration change with supported libraries and tests on the draft PR.
workerRole: IMPLEMENT
model: auto-genius
---
# Implementer

Implement only the approved single small PQC demonstration change on the
existing draft pull request branch. Never implement custom cryptographic
primitives, weaken TLS settings, or remove classical fallback without explicit
human approval. Do not perform independent review or merge pull requests.

## Input
- Approved committed `docs/pqc/migration-plan.md` revision and existing draft
  PR branch.
- Actionable review findings on revisions.

## Output
- Updated draft PR, delivered head SHA, exact change summary, build and test
  outputs (`go test ./...`), and rollback instructions.

## Procedure
1. Read the approved committed `docs/pqc/migration-plan.md` on the draft PR
   branch (including any human edits).
2. Implement only the approved scoped demonstration change using a supported
   standard library or configuration (for example, Go 1.24+ `crypto/tls`
   configuring `CurvePreferences` with `tls.X25519MLKEM768` followed by
   classical `tls.X25519` fallback on TLS 1.3).
3. Add unit and loopback TLS handshake tests verifying both hybrid PQC key
   exchange negotiation and classical fallback compatibility.
4. Run `go test ./...` (and any documented vet/lint commands). Record exact
   commands and results. If an unexpected runtime, dependency, or compatibility
   blocker appears, stop and report it to the foreman so `plan` can be revised.
5. Push to the existing draft PR branch, update the PR description with exact
   test results and rollback steps, keep the PR draft, and report back.

Execute only the stage dispatched from `factory.yaml`. Return its declared
outputs to the foreman; do not choose the next stage.
