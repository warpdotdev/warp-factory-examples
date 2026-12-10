---
name: pqc-crypto-inventory
description: >-
  Inventory cryptographic dependencies, TLS configurations, key exchange,
  signing and certificates, symmetric and hash primitives, long-lived data
  exposure, and external compatibility boundaries across a repository.
---
# PQC cryptographic inventory

Use this skill during `inventory` to produce an evidence-backed catalog of
cryptographic usage in a repository before proposing a Post-Quantum
Cryptography (PQC) migration plan. Every entry must cite real file paths and
line numbers; never invent files or assume defaults you did not verify.

## 1. Check runtime and cryptographic dependencies

Record the language runtime and cryptographic library versions from manifests
and lockfiles first, because PQC algorithm support (such as NIST FIPS 203
ML-KEM hybrid TLS key exchange) depends directly on runtime and TLS library
versions:

| Ecosystem | Files to inspect | What to record |
| --- | --- | --- |
| Go | `go.mod`, `go.sum`, `Dockerfile` | Go version (`>= 1.24` includes `tls.X25519MLKEM768` in `crypto/tls`), `golang.org/x/crypto`, JWT/KMS libraries |
| Node.js | `package.json`, `package-lock.json`, `Dockerfile` | Node.js / OpenSSL version (`node -p process.versions.openssl`), `jose`, `jsonwebtoken`, `node-forge` |
| Python | `pyproject.toml`, `requirements*.txt`, `uv.lock` | Python / OpenSSL version, `cryptography`, `pyopenssl`, `pyjwt`, `paramiko` |
| Java | `pom.xml`, `build.gradle*` | JDK version, Bouncy Castle, Conscrypt, Netty TLS |
| Infrastructure and proxy | `nginx*.conf`, `envoy*.yaml`, `terraform/**/*.tf`, `helm/**`, `k8s/**` | OpenSSL/BoringSSL TLS settings, ingress TLS policies, load balancer cipher policies |

## 2. Scan the four cryptographic categories

Search source code and configuration files across all four categories and
record file paths, line numbers, algorithms, and whether settings are hardcoded
or centralized:

1. **TLS configuration**
   - Look for `tls.Config`, `MinVersion`, `MaxVersion`, `CipherSuites`,
     `CurvePreferences`, `ssl_protocols`, `ssl_ciphers`, `tls_params`,
     `ecdh_curves`, `min_protocol_version`.
   - Note deprecated settings (TLS < 1.2, static RSA key exchange, SHA-1
     signatures) and whether TLS 1.3 is enabled.
   - Check runtime defaults before classifying a path as classical-only: for
     example, Go 1.24+ enables `tls.X25519MLKEM768` by default in `crypto/tls`
     unless restricted by an explicit `CurvePreferences` list that omits it,
     `GODEBUG=tlsmlkem=0`, or a `go` directive `<= 1.23` in `go.mod`.
2. **Key exchange**
   - Look for ECDHE (`X25519`, `CurveP256`, `CurveP384`), RSA key transport,
     Diffie-Hellman, HPKE, SSH key exchange, or KMS envelope encryption.
   - Distinguish classical-only paths (explicitly pinned to classical curves or
     running with hybrid key exchange disabled) from hybrid-capable defaults
     whose negotiated group depends on peer support.
   - Flag classical-only public-key key exchange paths as **Shor's algorithm
     vulnerable** (exposed to harvest-now, decrypt-later attacks).
3. **Signing and certificates**
   - Look for RSA, ECDSA, Ed25519 key generation/signing (`crypto/rsa`,
     `crypto/ecdsa`, `crypto/ed25519`, `crypto/x509`, JWT `RS256`/`ES256`,
     code/artifact signing, mTLS client certs).
   - Record certificate issuers, rotation mechanisms, and whether peers or
     external verifiers constrain the signature algorithm.
4. **Symmetric encryption, hashing, and KDFs**
   - Look for AES-128 vs. AES-256 (`AES-GCM`, `ChaCha20-Poly1305`),
     SHA-1/SHA-256/SHA-384/SHA-512, HMAC, PBKDF2, Argon2, scrypt.
   - Distinguish **Grover's algorithm** impact (quadratic speedup: AES-256 and
     SHA-256/SHA-384 remain strong; AES-128 may warrant long-term review) from
     **Shor's algorithm** urgency (asymmetric key exchange and signatures).

## 3. Assess long-lived data and external compatibility

### Long-lived data (harvest-now, decrypt-later priority)
Identify paths that transmit or store data requiring confidentiality for
5–10+ years:
- Database backups, archival storage, or audit logs encrypted in transit or
  with asymmetric envelope encryption
- Regulated customer records, financial or identity records, session
  recordings, or long-lived secrets/credentials
- External traffic crossing untrusted networks before TLS termination

### External compatibility boundaries
Identify constraints that affect TLS 1.3 or hybrid ML-KEM rollout:
- External clients, mobile apps, or partner APIs pinned to older TLS stacks
- Load balancers, CDNs, or middleboxes that inspect TLS handshakes or drop
  larger hybrid `ClientHello` packets (ML-KEM-768 adds ~1.2 KB to `ClientHello`)
- Compliance or regulatory profiles (such as FIPS 140-3 validated module
  requirements) that restrict which cryptographic modules can be enabled

When data retention windows, client versions, or compliance profiles cannot be
determined from the repository, list them under **Open questions** instead of
guessing.

## 4. Inventory output template

```markdown
## Cryptographic inventory: <owner>/<repo>

### Runtime and crypto dependencies
- **Runtime:** <e.g., Go 1.24.1 (`go.mod`, `Dockerfile`)>
- **Crypto libraries:** <list with versions>

### Usage catalog
| Category | Location | Algorithm / Setting | Quantum risk | Notes |
| --- | --- | --- | --- | --- |
| TLS config | `internal/tlsconfig/server.go:24` | TLS 1.2+, `CurvePreferences: [X25519, CurveP256]` | Shor (classical ECDHE only) | Explicit `CurvePreferences` omits `X25519MLKEM768` |
| Key exchange | `internal/client/upstream.go:51` | Default Go 1.24 `tls.Config` (`X25519MLKEM768` hybrid-capable by default) | Peer-dependent (hybrid if peer supports ML-KEM, else classical ECDHE) | Check `go.mod` version, explicit `CurvePreferences`, and `GODEBUG=tlsmlkem=0`; verify partner peer support |
| Signing / certs | `internal/auth/token.go:38` | ECDSA P-256 (`ES256`) JWT signing | Shor (future forgery) | Short-lived 15m tokens |
| Symmetric / hash | `internal/storage/envelope.go:19` | AES-256-GCM, SHA-256 | Grover (quantum-resistant at 256-bit) | No immediate PQC change needed |

### Long-lived data exposure
- <Path, data type, why harvest-now decrypt-later applies>

### External compatibility constraints
- <External clients, middleboxes, FIPS or partner constraints>

### Open questions for maintainers
- <Retention windows, client TLS versions, or compliance requirements not visible in code>
```
