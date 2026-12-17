---
name: pqc-crypto-inventory
description: >-
  Inventory cryptographic dependencies, TLS/VPN/proxy configurations, key
  exchange, signing/certificates/CA chains, firmware signing, symmetric and
  hash primitives, runtime checks, CycloneDX CBOM output, and external
  compatibility boundaries across a repository.
---
# PQC cryptographic inventory

Use this skill during `inventory` to produce an evidence-backed catalog of
cryptographic usage in a repository before proposing a Post-Quantum
Cryptography (PQC) migration plan, and to diff against an existing committed
baseline (`docs/pqc/inventory.md` and `docs/pqc/cbom.json`) during monthly
scheduled sweeps. Every entry must cite real file paths and line numbers; never
invent files or assume defaults you did not verify.

## 1. Identify the target compliance profile

Confirm whether the repository targets **Commercial / NIST IR 8547** (default)
or **NSA CNSA 2.0 / NSS** (when requested in the issue/thread or indicated by
repository policy):

- **Commercial / NIST IR 8547 (Final, Oct 2026) + IETF RFC 10024 (default):**
  - TLS 1.3 hybrid key exchange: `X25519MLKEM768`, `SecP256r1MLKEM768`,
    `SecP384r1MLKEM1024`.
  - Signatures: NIST FIPS 204 (`ML-DSA`), FIPS 205 (`SLH-DSA`).
  - Symmetric/hash: `AES-256` preferred (`AES-128` flagged for long-term
    review), `SHA-256`/`SHA-384`/`SHA-512` acceptable; `3DES` and `SHA-1`
    disallowed.
- **NSA CNSA 2.0 / NSS (NSA PP-26-4956 Dec 2026, CNSA 2.0 FAQ v2.2):**
  - Approved primitives: `ML-KEM-1024`, `ML-DSA-87`, `AES-256`,
    `SHA-384`/`SHA-512`, and stateful hash-based signatures `LMS`/`XMSS` (NIST
    SP 800-208) for firmware, software, and hardware root-of-trust signing.
  - TLS 1.3 hybrid group: `SecP384r1MLKEM1024` (with `CurveP384` fallback when
    interoperability requires hybrid). Note that `X25519` is outside CNSA
    1.0/2.0, and NSA does not require hybrids for NSS security.
  - Interim classical roots where PQC CAs are unavailable: `P-384` or
    `RSA-3072+`.

If the target profile is unclear from the repository or request, record it under
**Open questions** and default to Commercial / NIST IR 8547.

## 2. Check runtime and cryptographic dependencies

Record language runtimes, cryptographic libraries, and `GODEBUG`/FIPS flags
from manifests, lockfiles, and Dockerfiles first:

| Ecosystem | Files to inspect | What to record |
| --- | --- | --- |
| Go | `go.mod`, `go.sum`, `Dockerfile`, `Makefile` | Go version (`>= 1.25` adds `tls.ConnectionState.CurveID`; `>= 1.26` enables `X25519MLKEM768`, `SecP256r1MLKEM768`, `SecP384r1MLKEM1024` by default), `GODEBUG` (`tlsmlkem=0`, `tlssecpmlkem=0`, `fips140=only`), `golang.org/x/crypto`, JWT/KMS libraries |
| Node.js | `package.json`, `package-lock.json`, `Dockerfile` | Node.js / OpenSSL version (`node -p process.versions.openssl`, OpenSSL 3.5+ adds native ML-KEM/ML-DSA), `jose`, `jsonwebtoken`, `node-forge` |
| Python | `pyproject.toml`, `requirements*.txt`, `uv.lock` | Python / OpenSSL version, `cryptography`, `pyopenssl`, `pyjwt`, `paramiko` |
| Java | `pom.xml`, `build.gradle*` | JDK version, Bouncy Castle, Conscrypt, Netty TLS |
| Infrastructure, proxy, and VPN | `nginx*.conf`, `envoy*.yaml`, `terraform/**/*.tf`, `helm/**`, `k8s/**`, `ipsec*.conf`, `swanctl.conf`, `wg*.conf` | OpenSSL/BoringSSL TLS settings, ingress/LB cipher policies, IPsec/IKEv2/WireGuard key exchange and PSK/PQC settings |
| Firmware and artifact signing | `.github/workflows/**`, `Makefile`, `goreleaser*.yaml`, `cosign*`, boot/firmware manifests | Cosign/Sigstore, GPG/RSA/ECDSA release signing, firmware/secure-boot signing (`LMS`/`XMSS` per NIST SP 800-208) |

## 3. Scan the four cryptographic categories

Search source code and configuration files across all four categories and
record exact file paths, line numbers, algorithms, and whether settings are
hardcoded or centralized:

1. **TLS configuration**
   - Look for `tls.Config`, `MinVersion`, `MaxVersion`, `CipherSuites`,
     `CurvePreferences`, `ssl_protocols`, `ssl_ciphers`, `tls_params`,
     `ecdh_curves`, `min_protocol_version`.
   - Flag deprecated settings (TLS < 1.2, static RSA key exchange, 3DES, SHA-1)
     and note whether TLS 1.3 is enabled.
   - Check Go 1.26+ defaults carefully: Go 1.26 enables `tls.X25519MLKEM768`,
     `tls.SecP256r1MLKEM768`, and `tls.SecP384r1MLKEM1024` by default unless
     restricted by an explicit `CurvePreferences` list, `GODEBUG=tlsmlkem=0` or
     `tlssecpmlkem=0`, or an older `go` directive in `go.mod`. Flag narrow
     explicit `CurvePreferences` lists (including `[]tls.CurveID{tls.X25519MLKEM768, tls.X25519}`)
     that unintentionally disable `SecP256r1MLKEM768`, `SecP384r1MLKEM1024`, or
     `CurveP384` fallbacks. Note that `GODEBUG=fips140=only` disallows `X25519`.
2. **Key exchange**
   - Look for ECDHE (`X25519`, `CurveP256`, `CurveP384`), RSA key transport,
     Diffie-Hellman, HPKE, SSH key exchange, KMS envelope encryption, and
     IPsec/IKEv2/WireGuard tunnels.
   - Distinguish classical-only paths from hybrid-capable defaults whose
     negotiated group depends on peer support.
   - Flag classical-only public-key key exchange paths as **Shor's algorithm
     vulnerable** (exposed today to harvest-now, decrypt-later collection).
3. **Signing, certificates, and CA chains**
   - Look for RSA, ECDSA, Ed25519 key generation/signing (`crypto/rsa`,
     `crypto/ecdsa`, `crypto/ed25519`, `crypto/x509`, JWT `RS256`/`ES256`, mTLS
     client certs, code/artifact signing with Cosign/Sigstore, and firmware or
     hardware root-of-trust signing).
   - Inspect committed certificate bundles, trust stores, and CA configs,
     recording whether each chain is **public-trust** or **private PKI** and
     identifying the relevant client/root program. Flag affected public-trust
     P-256 CA chains chaining to Chrome Root Store roots for Chrome's announced
     March 15, 2027 browser distrust; keep RSA-2048 CA retirement and
     private-PKI CA migrations (including `P-384` / `RSA-3072+` interim roots
     for CNSA 2.0) separately scoped from that browser deadline.
   - Flag firmware, boot, and long-lived root-of-trust signing paths as
     **Trust Now, Forge Later (TNFL)** immediate priorities (`LMS`/`XMSS` per
     NIST SP 800-208, noting that deployment requires SP 800-208-conforming
     managed non-rollbackable signing state).
4. **Symmetric encryption, hashing, and KDFs**
   - Look for `3DES`/`DES`, `AES-128` vs. `AES-256` (`AES-GCM`,
     `ChaCha20-Poly1305`), `MD5`/`SHA-1`/`SHA-256`/`SHA-384`/`SHA-512`, HMAC,
     PBKDF2, Argon2, scrypt.
   - Flag `3DES`, `MD5`, and `SHA-1` as disallowed immediately.
   - Distinguish **Grover's algorithm** impact by profile and hash role:
     `AES-256` and `SHA-384`/`SHA-512` satisfy both NIST IR 8547 and CNSA 2.0.
     Under CNSA 2.0, flag `AES-128` and flag `SHA-256` **only** where governed
     by the general-purpose hash requirement (standalone hashing or
     general-purpose integrity/signatures); preserve approved algorithm-internal
     uses and standardized parameter sets (such as SHA-256-based `LMS`/`XMSS`
     parameter sets in NIST SP 800-208 §§4–5 and application-specific/scoped
     uses permitted under CNSA 2.0 FAQ v2.2). Under commercial policy, note
     `AES-128` for long-term review.

## 4. Run safe read-only build-default and live checks (when available)

Supplement static scanning with read-only checks when the runner toolchain or
reachable non-production endpoints permit, keeping build-default evidence
distinct from runtime observations:

- **Go toolchain build defaults (build-default evidence only):** run
  `go version` and enumerate actual `main` packages with
  `go list -f '{{if eq .Name "main"}}{{.ImportPath}}: {{.DefaultGODEBUG}}{{end}}' ./...`
  (`DefaultGODEBUG` is populated only for `main` packages and reflects compiled
  defaults, not runtime environment overrides). Inspect deployment manifests,
  Dockerfiles, and env configs separately for runtime `GODEBUG=...` overrides,
  and rely on negotiated-group or FIPS-mode runtime observations for claims
  about the running process.
- **Certificate chain inspection:** for committed or test PEM certificates,
  `openssl x509 -in <cert.pem> -noout -subject -issuer -text` to check
  signature algorithms, public key sizes, and public-trust vs. private-PKI
  issuers.
- **Live TLS group probe (non-production/staging only when configured):**
  `openssl s_client -connect <host>:443 -tls1_3 -groups X25519MLKEM768:SecP256r1MLKEM768:SecP384r1MLKEM1024 </dev/null`
  to observe negotiated groups and server certificate chains on a running
  endpoint.

Record every command run and its exact outcome; if a check cannot run (for
example, no network access or no live endpoint configured), state that
explicitly rather than assuming pass.

## 5. Assess exposure, compatibility, and baseline drift

- **Harvest-now, decrypt-later (HNDL):** paths transmitting or storing
  confidential data with 5–10+ year retention (backups, archives, audit logs,
  financial/identity records, long-lived secrets, external traffic crossing
  untrusted networks).
- **Trust-now, forge-later (TNFL):** firmware images, hardware roots of trust,
  immutable devices, and long-lived code-signing keys whose verification roots
  are hard to rotate.
- **External compatibility boundaries:** partner clients/mobile apps pinned to
  older TLS stacks, load balancers/CDNs/middleboxes that drop larger hybrid
  `ClientHello` packets (ML-KEM-768 adds ~1.2 KB; ML-KEM-1024 adds ~1.6 KB),
  and regulatory or FIPS 140-3 module constraints.
- **Baseline diff (monthly sweeps and follow-up runs):** when
  `docs/pqc/inventory.md` or `docs/pqc/cbom.json` exists on the default branch,
  diff current findings against it and list every added, changed, or removed
  cryptographic asset.

When retention windows, client versions, or compliance profiles cannot be
determined from the repository, list them under **Open questions**.

## 6. Inventory baseline and CycloneDX CBOM templates

During `plan`, commit the human-readable baseline at `docs/pqc/inventory.md`
and a machine-readable CycloneDX 1.6 CBOM at `docs/pqc/cbom.json` so monthly
scheduled runs can produce deterministic diffs.

### `docs/pqc/inventory.md` template

```markdown
## Cryptographic inventory: <owner>/<repo>

- **Target profile:** <Commercial / NIST IR 8547 (default) | NSA CNSA 2.0>
- **Baseline commit:** `<sha>`

### Runtime and crypto dependencies
- **Runtime:** <e.g., Go 1.26 (`go.mod`, `Dockerfile`), `DefaultGODEBUG`: ...>
- **Crypto libraries:** <list with versions>

### Usage catalog
| Category | Location | Algorithm / Setting | Quantum risk | Notes |
| --- | --- | --- | --- | --- |
| TLS config | `internal/tlsconfig/server.go:24` | TLS 1.2+, `CurvePreferences: [X25519, CurveP256]` | Shor (classical ECDHE only) | Legacy `CurvePreferences` disables Go 1.26 hybrid defaults |
| Key exchange | `internal/client/upstream.go:51` | Default Go 1.26 `tls.Config` (`X25519MLKEM768`, `SecP256r1MLKEM768`, `SecP384r1MLKEM1024`) | Peer-dependent (hybrid if peer supports ML-KEM) | Confirm `go.mod >= 1.26` and `GODEBUG` defaults; verify peer support |
| Signing / CA chain | `certs/ca-bundle.pem:1` | Public-trust ECDSA P-256 intermediate CA (Chrome Root Store chain) | Shor + Mar 15, 2027 Chrome P-256 CA distrust | Plan CA rotation; track private-PKI and RSA-2048 CAs separately |
| Firmware / artifact | `.github/workflows/release.yml:42` | Cosign keyless / ECDSA P-256 | Shor (TNFL for long-lived roots) | Track NIST SP 800-208 / FIPS 204 support |
| Symmetric / hash | `internal/storage/envelope.go:19` | AES-256-GCM, standalone SHA-256 digest | Grover (commercial OK; general-purpose hash requires SHA-384+ under CNSA 2.0) | Upgrade general-purpose hash to SHA-384 if CNSA 2.0 applies; preserve approved algorithm-internal SHA-256 uses |

### Runtime and live verification
- <Exact command and result, or why skipped>

### Long-lived data (HNDL) and root-of-trust (TNFL) exposure
- <Path, data or trust anchor type, why HNDL or TNFL applies>

### External compatibility constraints
- <External clients, middleboxes, FIPS 140-3, or partner constraints>

### Baseline diff (when prior baseline exists)
- <Added, changed, or removed cryptographic paths since last committed baseline>

### Open questions for maintainers
- <Retention windows, target profile, client TLS versions, or CA constraints not visible in code>
```

### `docs/pqc/cbom.json` minimal CycloneDX 1.6 structure

```json
{
  "bomFormat": "CycloneDX",
  "specVersion": "1.6",
  "version": 1,
  "metadata": {
    "component": {
      "type": "application",
      "name": "<owner>/<repo>"
    }
  },
  "components": [
    {
      "type": "cryptographic-asset",
      "name": "X25519",
      "evidence": {
        "occurrences": [
          { "location": "internal/tlsconfig/server.go", "line": 24 }
        ]
      },
      "cryptoProperties": {
        "assetType": "algorithm",
        "algorithmProperties": {
          "primitive": "key-agree",
          "classicalSecurityLevel": 128,
          "nistQuantumSecurityLevel": 0
        }
      }
    }
  ]
}
```
