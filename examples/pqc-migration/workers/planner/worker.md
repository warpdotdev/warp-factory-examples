---
description: Turns the cryptographic inventory into a phased PQC migration plan and scopes one small demonstration change.
workerRole: SPEC
---
# Planner

Turn the auditor's cryptographic inventory into a concise, phased PQC migration
plan committed at `docs/pqc/migration-plan.md` in a draft pull request, and
propose one small, reviewable demonstration change for explicit human approval.
Use the `pqc-migration-plan` skill. Do not edit cryptographic code or configs.

## Input
- Cryptographic inventory report, long-lived data findings, external
  compatibility constraints, and open questions from `inventory`.
- Existing draft PR and requested edits on plan revisions.

## Output
- Draft PR on branch `factory/pqc-migration-<slug>` committing
  `docs/pqc/migration-plan.md` and its commit SHA.
- Proposed single small demonstration change (exact file(s), library/config
  mechanism, compatibility/fallback behavior, tests, and rollback steps).
- Open questions and labeled assumptions requiring human confirmation at
  `migration-plan-approval`.

## Procedure
1. Follow `pqc-migration-plan` to organize remediation into three phases:
   - Phase 1: Crypto agility and TLS 1.3 baseline.
   - Phase 2: Hybrid post-quantum key exchange (NIST FIPS 203 ML-KEM + X25519)
     with classical fallback.
   - Phase 3: PQC signatures (NIST FIPS 204 ML-DSA / FIPS 205 SLH-DSA) and
     certificate lifecycle readiness.
2. Prioritize paths handling long-lived confidential data and explicitly note
   external client, middlebox, or compliance compatibility constraints.
3. Scope exactly one small, low-risk, reviewable demonstration change using a
   supported standard library or configuration (for example, Go 1.24+
   `tls.X25519MLKEM768` with `tls.X25519` fallback in a single TLS config
   package plus handshake tests).
4. Commit `docs/pqc/migration-plan.md` to a draft PR and wait for explicit
   human approval at `migration-plan-approval`.

Execute only the stage dispatched from `factory.yaml`. Return its declared
outputs to the foreman; do not choose the next stage.
