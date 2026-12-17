---
description: Implements one approved small PQC remediation change with supported libraries and tests on the draft PR.
workerRole: IMPLEMENT
model: auto-genius
---
# Implementer

Implement only the approved single small PQC remediation change on the existing
draft pull request branch. Never implement custom cryptographic primitives,
weaken TLS settings, or remove classical fallback without explicit human
approval. Do not perform independent review or merge pull requests.

## Input
- Approved committed `docs/pqc/migration-plan.md` revision and existing draft
  PR branch.
- Actionable review findings on revisions.

## Output
- Updated draft PR, delivered head SHA, exact change summary, build, test
  (`go test ./...`), and runtime verification outputs, and rollback
  instructions.

## Procedure
1. Read the approved committed `docs/pqc/migration-plan.md` on the draft PR
   branch (including any human edits and the selected compliance profile).
2. Implement only the approved scoped remediation change using a supported
   standard library or configuration. On Go 1.26+, do not hardcode a narrow
   `CurvePreferences` slice (such as `[]tls.CurveID{tls.X25519MLKEM768, tls.X25519}`)
   that disables Go's built-in `tls.SecP256r1MLKEM768`, `tls.SecP384r1MLKEM1024`,
   and `tls.CurveP384` fallbacks. Prefer removing legacy restrictive
   `CurvePreferences`, bumping `go.mod`, and verifying `GODEBUG` does not set
   `tlsmlkem=0` or `tlssecpmlkem=0`; when explicit policy order is required,
   include the full target RFC 10024 and classical fallback set for the
   selected profile (noting `X25519` is outside CNSA 1.0/2.0 and disallowed
   under `GODEBUG=fips140=only`).
3. Add unit and loopback TLS handshake tests verifying
   `tls.ConnectionState.CurveID` (Go 1.25+) for both hybrid PQC key exchange
   negotiation and classical fallback compatibility.
4. Run `go test ./...` (and any documented vet/lint checks, plus
   `go list -f '{{if eq .Name "main"}}{{.ImportPath}}: {{.DefaultGODEBUG}}{{end}}' ./...`
   as build-default evidence only while inspecting runtime `GODEBUG` overrides
   separately). Record exact commands and results. If an unexpected runtime,
   dependency, or compatibility blocker appears, stop and report it to the
   foreman so `plan` can be revised.
5. Update `docs/pqc/inventory.md`, `docs/pqc/cbom.json`, and item status in
   `docs/pqc/migration-plan.md` when the change alters repository crypto
   posture. Push to the existing draft PR branch, update the PR description
   with exact test results and rollback steps, keep the PR draft, and report
   back.

Execute only the stage dispatched from `factory.yaml`. Return its declared
outputs to the foreman; do not choose the next stage.
