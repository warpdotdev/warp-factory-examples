---
name: pqc-migration-plan
description: >-
  Turn a cryptographic inventory into a phased Post-Quantum Cryptography (PQC)
  migration plan with risk prioritization, compatibility constraints, rollback
  steps, and one small, reviewable demonstration change for human approval.
---
# PQC migration plan

Use this skill during `plan` to author `docs/pqc/migration-plan.md` on a draft
pull request branch before any cryptographic code or configuration is modified.

## 1. Risk prioritization rules

Rank cryptographic paths by real-world urgency:

1. **Priority 1: Asymmetric key exchange protecting long-lived data.**
   TLS and envelope key exchange carrying data that must remain confidential
   for 5-10+ years is exposed today to harvest-now, decrypt-later collection.
2. **Priority 2: Crypto agility and deprecated classical primitives.**
   Scattered TLS configs, TLS < 1.2, static RSA key exchange, or SHA-1 must be
   centralized and upgraded to TLS 1.3 before PQC rollout.
3. **Priority 3: Asymmetric signatures and certificate chains.**
   TLS certificates, code signing, and JWT signing are vulnerable only once a
   cryptographically relevant quantum computer exists (no harvest-now impact
   for short-lived signatures), and require peer and CA ecosystem readiness.
4. **Priority 4: Symmetric encryption and hashes.**
   AES-256 and SHA-256/SHA-384 are already resilient against Grover's
   algorithm; document them as low urgency unless AES-128 or SHA-1 is found.

## 2. Three-phase roadmap structure

Organize the plan into three concrete phases tied to the inventory:

- **Phase 1 (Immediate) - Crypto agility and TLS 1.3 baseline:**
  Centralize TLS and cryptographic configuration, enforce TLS 1.3 where
  compatible, remove deprecated algorithms (RSA key exchange, TLS < 1.2,
  SHA-1), and add automated tests for TLS settings.
- **Phase 2 (Near-term) - Hybrid post-quantum key exchange:**
  Enable standardized hybrid key exchange combining NIST FIPS 203 (ML-KEM)
  with classical X25519 (for example, Go 1.24+ stdlib `tls.X25519MLKEM768` or
  OpenSSL 3.5+ `X25519MLKEM768`) while preserving classical `X25519` and
  `CurveP256` fallback for external compatibility. Monitor handshake latency
  and middlebox compatibility.
- **Phase 3 (Medium-term) - PQC signatures and certificate lifecycle:**
  Track NIST FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA) support in the runtime,
  CA, and external verifiers. Prepare automated certificate rotation and
  algorithm-agile JWT and signing key management before switching signing paths.

## 3. Scope one small, reviewable demonstration change

Every migration plan must propose exactly one small, low-risk, reversible
demonstration change for the first code PR:
- Touch at most one cryptographic configuration package or file plus its tests.
- Use only a supported standard library or vetted production library. Never
  implement custom cryptographic primitives.
- Preserve classical fallback so existing clients continue to connect.
- Include deterministic tests verifying both hybrid PQC negotiation and
  classical fallback.
- Include a one-step rollback procedure (reverting the curve preference or
  config toggle).

## 4. Plan template (`docs/pqc/migration-plan.md`)

```markdown
# Post-Quantum Cryptography (PQC) migration plan

## Summary
<2–3 sentences summarizing current cryptographic posture, top harvest-now
decrypt-later exposure, and the proposed first demonstration step.>

## Inventory highlights
<Concise summary table from `inventory` with file paths and line numbers.>

## Long-lived data and compatibility constraints
- **Long-lived data:** <paths and retention assumptions>
- **External compatibility:** <partner clients, load balancers, middleboxes, FIPS>
- **Assumptions and open questions:** <items requiring human confirmation>

## Phased migration roadmap

### Phase 1: crypto agility and TLS 1.3 baseline (immediate)
- <Concrete action items tied to inventory paths>

### Phase 2: hybrid post-quantum key exchange (near-term)
- <Enable NIST FIPS 203 ML-KEM + X25519 hybrid key exchange with classical
  fallback; telemetry and middlebox rollout checks>

### Phase 3: PQC signatures and certificate lifecycle (medium-term)
- <Track NIST FIPS 204 ML-DSA / FIPS 205 SLH-DSA ecosystem readiness; automate
  certificate and signing-key rotation>

## Proposed demonstration change (for human approval)
- **Target file(s):** <exact file path(s)>
- **Change:** <exact supported library/config change>
- **Compatibility:** <classical fallback preserved; minimum TLS unchanged>
- **Verification:** <exact unit and loopback handshake tests + command>
- **Rollback:** <one-step revert or config switch>

## Safety rules
- No custom cryptographic primitives.
- Classical fallback remains enabled until external client compatibility is
  verified.
- Every cryptographic change routes through human security review in a draft PR.
```
