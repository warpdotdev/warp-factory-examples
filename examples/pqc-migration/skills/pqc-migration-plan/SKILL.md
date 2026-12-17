---
name: pqc-migration-plan
description: >-
  Turn a cryptographic inventory into a phased Post-Quantum Cryptography (PQC)
  migration plan aligned with NIST IR 8547 (Final, Oct 2026) or NSA CNSA 2.0,
  with persisted baseline/CBOM artifacts, rollback steps, and one small scoped
  remediation change per PR for human approval.
---
# PQC migration plan

Use this skill during `plan` to commit or update `docs/pqc/inventory.md`,
`docs/pqc/cbom.json`, and `docs/pqc/migration-plan.md` on a draft pull request
branch before any cryptographic code or configuration is modified.

## 1. Select the compliance profile

Tailor algorithm targets and timelines to the profile selected for the
repository:

| Dimension | Commercial / NIST IR 8547 (Final, Oct 2026) — default | NSA CNSA 2.0 / NSS (PP-26-4956 Dec 2026, FAQ v2.2) |
| --- | --- | --- |
| TLS 1.3 key exchange (IETF RFC 10024) | `X25519MLKEM768`, `SecP256r1MLKEM768`, `SecP384r1MLKEM1024` with classical fallback | `ML-KEM-1024`; for hybrid TLS 1.3 interop use `SecP384r1MLKEM1024` + `CurveP384` (`X25519` is outside CNSA 1.0/2.0; NSA does not require hybrids for NSS security) |
| Signatures | NIST FIPS 204 (`ML-DSA`), FIPS 205 (`SLH-DSA`) | `ML-DSA-87` (general); `LMS`/`XMSS` per NIST SP 800-208 (firmware, software, hardware roots of trust) |
| Interim CA roots | Migrate affected public-trust P-256 CA chains ahead of Chrome's Mar 15, 2027 distrust; plan RSA-2048 and private-PKI CA retirement separately | `P-384` or `RSA-3072+` interim roots where PQC CAs are not yet available |
| Symmetric and hash | `AES-256` preferred (`AES-128` review), `SHA-256`+; `3DES` and `SHA-1` disallowed | `AES-256` required; `SHA-384`/`SHA-512` required for general-purpose hashing (preserve approved algorithm-internal uses such as SP 800-208 SHA-256 LMS/XMSS parameter sets and CNSA FAQ v2.2 scoped uses); `AES-128`, `3DES`, and `SHA-1` non-compliant |
| Deprecation / transition timelines | NIST IR 8547: classical public-key deprecated 2030, disallowed 2035; federal HVA (EO 14412 / OMB M-26-15): key establishment Dec 31, 2030; signatures Dec 31, 2031 | Immediate action per NSA PP-26-4956 (Dec 2026); firmware/root-of-trust signing (`LMS`/`XMSS`) urgent now (Trust Now, Forge Later) |

## 2. Risk prioritization rules

Rank cryptographic paths by real-world urgency:

1. **Priority 1: Asymmetric key exchange protecting long-lived data (HNDL) and
   immutable trust roots (TNFL).**
   TLS, VPN/IPsec/WireGuard, and envelope key exchange carrying data with
   5–10+ year confidentiality needs are exposed today to harvest-now,
   decrypt-later collection. Firmware and hardware root-of-trust signing are
   exposed to trust-now, forge-later risks and require immediate planning for
   NIST SP 800-208 (`LMS`/`XMSS`) or interim `P-384`/`RSA-3072+` roots.
2. **Priority 2: Crypto agility, disallowed primitives, and affected public CA chains.**
   Centralize scattered TLS configs, remove disallowed primitives (`3DES`,
   `SHA-1`, TLS < 1.2, static RSA key exchange), upgrade runtimes to TLS 1.3
   with native PQC support, and audit CA chains by trust scope: prioritize
   affected public-trust P-256 CA chains chaining to Chrome Root Store roots
   ahead of Chrome's March 15, 2027 distrust, while tracking RSA-2048 and
   private-PKI CA migrations separately.
3. **Priority 3: Urgent signature and certificate lifecycle transition.**
   NIST IR 8547 elevates signature transition urgency (deprecated 2030,
   disallowed 2035; federal HVA Dec 31, 2031). Automate certificate and signing
   key rotation and prepare for NIST FIPS 204 (`ML-DSA`) and FIPS 205
   (`SLH-DSA`) in TLS, mTLS, JWT, and artifact signing (Cosign/Sigstore).
4. **Priority 4: Symmetric encryption and hashes.**
   Under Commercial / NIST IR 8547, `AES-256` and `SHA-256`+ are resilient to
   Grover's algorithm (review `AES-128` for long-term use). Under NSA CNSA 2.0,
   prioritize upgrading `AES-128` to `AES-256` and upgrading `SHA-256` to
   `SHA-384`/`SHA-512` only for uses governed by the general-purpose hash
   requirement; do not alter approved algorithm-internal SHA-256 parameter sets
   (such as SP 800-208 `LMS`/`XMSS` parameter sets) or scoped uses permitted
   under CNSA 2.0 FAQ v2.2.

## 3. Safe Go 1.26+ `crypto/tls` guidance

When planning Go TLS remediations, avoid the `CurvePreferences` antipattern:

- **Do not** hardcode `[]tls.CurveID{tls.X25519MLKEM768, tls.X25519}` on Go
  1.26+. That narrow slice disables Go 1.26's built-in `tls.SecP256r1MLKEM768`,
  `tls.SecP384r1MLKEM1024`, and `tls.CurveP384`/`tls.CurveP521` fallbacks.
- **Prefer:** bump `go.mod` to Go 1.26+, remove legacy restrictive
  `CurvePreferences`, and verify `GODEBUG` does not set `tlsmlkem=0` or
  `tlssecpmlkem=0`.
- **When explicit `CurvePreferences` is required by policy:**
  - Commercial / NIST IR 8547: include the full RFC 10024 + classical fallback
    set (`tls.X25519MLKEM768`, `tls.SecP256r1MLKEM768`,
    `tls.SecP384r1MLKEM1024`, `tls.X25519`, `tls.CurveP256`, `tls.CurveP384`).
  - CNSA 2.0-aligned TLS 1.3 or `GODEBUG=fips140=only`: omit `X25519` (outside
    CNSA 1.0/2.0 and disallowed in `fips140=only` mode); use
    `tls.SecP384r1MLKEM1024` with `tls.CurveP384` fallback (or
    `tls.SecP256r1MLKEM768` + `tls.CurveP256` when FIPS-only commercial
    interoperability is required).
- **Test verification:** use `tls.ConnectionState.CurveID` (Go 1.25+) in
  loopback TLS handshake tests to assert both hybrid negotiation and classical
  fallback.

## 4. Three-phase roadmap and iterative remediation

Organize `docs/pqc/migration-plan.md` into three phases with numbered,
trackable items (`status: pending | in-progress | done`) so follow-up runs can
execute the next approved item without re-planning from scratch:

- **Phase 1 (Immediate) — Crypto agility, TLS 1.3 baseline, and disallowed
  primitives:** Centralize TLS/crypto configs, enforce TLS 1.3 where
  compatible, remove `3DES`/`SHA-1`/TLS < 1.2/static RSA key exchange, audit
  P-256/RSA-2048 CA chains, and add automated TLS tests.
- **Phase 2 (Near-term) — Hybrid post-quantum key exchange:** Enable
  standardized NIST FIPS 203 (`ML-KEM`) hybrid key exchange per IETF RFC 10024
  (Go 1.26+ stdlib defaults or OpenSSL 3.5+) with safe classical fallback for
  the selected profile. Plan IPsec/IKEv2/WireGuard and SSH hybrid upgrades.
  Monitor handshake size/latency and middlebox compatibility.
- **Phase 3 (Urgent transition, 2030/2031/2035 deadlines) — PQC signatures,
  firmware roots, and certificate lifecycle:** For firmware and hardware roots
  of trust, propose NIST SP 800-208 (`LMS`/`XMSS`) deployment **only** when an
  SP 800-208-conforming managed signing implementation (for example, an HSM or
  dedicated signing service) provides protected, persistent, non-rollbackable
  state with a reviewed concurrency and disaster-recovery design so one-time
  signing state can never be reused across concurrent jobs, backup restoration,
  or rollback (SP 800-208 §§1.2, 8.1, 9.1); otherwise keep `LMS`/`XMSS` work at
  assessment and vendor planning. Migrate affected public-trust P-256 CA chains
  ahead of March 15, 2027, track RSA-2048 and private-PKI CA retirement
  separately, automate certificate and signing-key rotation, and adopt NIST
  FIPS 204 (`ML-DSA`) / FIPS 205 (`SLH-DSA`) as runtime, CA, and verifier
  ecosystems mature.

## 5. Scope one small, reviewable change per PR

Every `plan` run proposes exactly one small, low-risk, reversible remediation
change for the active draft PR (either the first demonstration step on an
initial run or the next uncompleted item from `docs/pqc/migration-plan.md` on a
follow-up run after `inventory` refreshes current-source findings):
- Touch at most one cryptographic configuration package or file plus its tests
  (and baseline/plan doc updates).
- Use only a supported standard library or vetted production library. Never
  implement custom cryptographic primitives.
- Preserve classical fallback so existing clients continue to connect.
- Include deterministic tests verifying both hybrid PQC negotiation
  (`tls.ConnectionState.CurveID` on Go 1.25+) and classical fallback.
- Include a one-step rollback procedure (reverting the config change or
  `GODEBUG` toggle). For stateful hash-based signing (`LMS`/`XMSS`), explicitly
  prohibit restoring old signing state or backups during rollback; roll back
  only by rotating to a fresh key or disabling the new signing path without
  reusing prior one-time state.

## 6. Plan template (`docs/pqc/migration-plan.md`)

```markdown
# Post-Quantum Cryptography (PQC) migration plan

- **Compliance profile:** <Commercial / NIST IR 8547 (Final, Oct 2026) | NSA CNSA 2.0 (PP-26-4956)>
- **Baseline artifacts:** `docs/pqc/inventory.md`, `docs/pqc/cbom.json`

## Summary
<2–3 sentences summarizing current cryptographic posture, top HNDL/TNFL
exposure, and the single scoped remediation change proposed for this PR.>

## Inventory highlights
<Concise summary table from `inventory` with file paths and line numbers.>

## Exposure and compatibility constraints
- **Long-lived data (HNDL) and trust roots (TNFL):** <paths and assumptions>
- **External compatibility:** <partner clients, load balancers, middleboxes, FIPS 140-3>
- **Assumptions and open questions:** <items requiring human confirmation>

## Phased migration roadmap

### Phase 1: crypto agility, TLS 1.3 baseline, and disallowed primitives (immediate)
- [ ] `P1-1` <Concrete action item tied to inventory paths>

### Phase 2: hybrid post-quantum key exchange (near-term)
- [ ] `P2-1` <Enable RFC 10024 / ML-KEM hybrid key exchange with safe classical fallback>

### Phase 3: PQC signatures, firmware roots, and certificate lifecycle (2030/2031/2035 deadlines)
- [ ] `P3-1` <Migrate P-256/RSA-2048 CA chains; track SP 800-208, ML-DSA, SLH-DSA>

## Proposed scoped change for this PR (for human approval)
- **Plan item:** `<P1-1 | P2-1 | ...>`
- **Target file(s):** <exact file path(s)>
- **Change:** <exact supported library/config change>
- **Compatibility:** <classical fallback preserved; Go 1.26 defaults not regressed; minimum TLS unchanged>
- **Verification:** <exact unit and loopback handshake tests asserting `ConnectionState.CurveID` + command>
- **Rollback:** <one-step revert or config switch>

## Safety rules
- No custom cryptographic primitives.
- Classical fallback remains enabled until external client compatibility is
  verified.
- Every cryptographic change routes through human security review in a draft PR.
```
