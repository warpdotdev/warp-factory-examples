# Post-Quantum Cryptography (PQC) migration

Use a blueprint with `workers/` to inventory cryptographic dependencies and
usage, identify long-lived data and external compatibility constraints, propose
a phased Post-Quantum Cryptography (PQC) migration plan for explicit human
approval, and demonstrate one small, reviewable change using a supported
standard library routed through human security review.

The Go 1.24 `crypto/tls` trace below is illustrative, not a recorded run. The
shared `pqc-crypto-inventory` and `pqc-migration-plan` skills also cover
Node.js, Python, Java, and proxy and ingress configurations.

## How it works

- `factory.yaml` defines `intake`, `inventory`, `plan`, `demonstrate`,
  `review`, and `handoff`, plus two native human gates:
  `migration-plan-approval` (mandatory before any cryptographic code change)
  and `crypto-review-decision` (conditional on security or compatibility
  trade-offs).
- Four automations cover multiple trigger types: GitHub issue labels, GitHub
  mentions and issue assignments, Slack app mentions, and a monthly scheduled
  cryptographic inventory sweep.
- Two reusable skills under `skills/`:
  - `pqc-crypto-inventory`: scans TLS, key exchange, signing and certificates,
    and symmetric encryption and hashing alongside long-lived data and external
    compatibility boundaries.
  - `pqc-migration-plan`: builds a three-phase roadmap (crypto agility ->
    hybrid ML-KEM key exchange -> PQC signatures) and scopes one small,
    reversible demonstration change.
- Safety boundaries: never implements custom cryptography, never removes
  classical fallback or weakens TLS settings without explicit human approval,
  keeps every PR in draft state, and routes all cryptographic changes through
  human security review.

## Directory structure

```text
factory.yaml                                 inline blueprint, acme/tls-gateway, alias PqcMigration
workers/
  foreman/worker.md                          FOREMAN, intake routing, approval gates, and handoff
  auditor/worker.md                          TRIAGE, cryptographic inventory and risk/compatibility scan
  planner/worker.md                          SPEC, phased migration plan and single demo proposal
  implementer/worker.md                      IMPLEMENT, model auto-genius, approved small PQC change + tests
  reviewer/worker.md                         REVIEW, cryptographic safety, fallback, and test audit
automations/
  pqc-issue-labeled/automation.md            github/issue_labeled (label: pqc-migration)
  github-mention-assign/automation.md        github/issue_mentioned + pull_request_mentioned + issue_assigned
  slack-pqc-intake/automation.md             slack/app_mention (channel: your-security-channel)
  monthly-crypto-inventory/automation.md     schedule/cron_fired (1st of each month, 09:00 UTC)
runners/
  linux-go.yaml                              golang:1.24-bookworm, 4 vCPU, 8 GB RAM
skills/
  pqc-crypto-inventory/SKILL.md              reusable multi-language cryptographic inventory skill
  pqc-migration-plan/SKILL.md                reusable phased PQC roadmap and rollback checklist skill
```

## Triggers and routing

| Automation | Trigger | Filter or schedule | Purpose |
| --- | --- | --- | --- |
| `pqc-issue-labeled` | `github/issue_labeled` | `repos: [acme/tls-gateway]`, `labels: [pqc-migration]` | Start a cryptographic inventory and phased migration plan from an issue |
| `github-mention-assign` | `github/issue_mentioned`, `github/pull_request_mentioned`, `github/issue_assigned` | `repos: [acme/tls-gateway]`, `mentioned`/`assignees: [warp, warp-factory]`, `labels: ["factory:PqcMigration"]` | Answer `migration-plan-approval` / `crypto-review-decision` gates or request PR revisions |
| `slack-pqc-intake` | `slack/app_mention` | `channels: [your-security-channel]` | Request a PQC inventory or migration plan in Slack and review in-thread |
| `monthly-crypto-inventory` | `schedule/cron_fired` | `0 9 1 * *` (`monthly-crypto-inventory`) | Re-scan monthly for newly added classical-only crypto usage (inventory only) |

### Human approval gates

1. **`migration-plan-approval` (mandatory on `plan`):** The planner commits
   `docs/pqc/migration-plan.md` to a draft pull request and pauses. No
   cryptographic code or configuration is touched until a human explicitly
   approves the committed plan revision and the proposed single demonstration
   change (or chooses to stop at plan-only).
2. **`crypto-review-decision` (conditional on `review`):** If independent
   review finds a cryptographic trade-off or external compatibility risk (such
   as middlebox `ClientHello` size constraints or FIPS module restrictions),
   the reviewer escalates the options to a human security reviewer before
   proceeding.

## Runner configuration

All workers share `runners/linux-go.yaml`, which runs `golang:1.24-bookworm`
with 4 vCPU and 8 GB of RAM. Go 1.24 includes standard-library hybrid
post-quantum key exchange (`tls.X25519MLKEM768` in `crypto/tls`), allowing
`implementer` and `reviewer` to compile and run loopback TLS handshake tests
without external cryptographic dependencies. Swap the Docker image if your
target repository uses another runtime (for example, Node.js with OpenSSL 3.5+
or Python).

## Customize the example

1. Copy `examples/pqc-migration` into your definition repository, following
   [Use an example](../../README.md#use-an-example).
2. Connect GitHub and Slack to your Warp team. See
   [Connect GitHub to your factory](https://docs.warp.dev/factories/integrations/github/)
   and [Slack integration](https://docs.warp.dev/factories/integrations/slack/).
3. Replace `acme/tls-gateway` in `factory.yaml`, `workers/foreman/worker.md`,
   `workers/auditor/worker.md`, and all automation files under `automations/`.
4. Set `alias` in `factory.yaml` (currently `PqcMigration`) and update the
   matching `factory:PqcMigration` routing label in
   `automations/github-mention-assign/automation.md`, `factory.yaml`, and
   `workers/foreman/worker.md`.
5. Create the `pqc-migration` and `factory:PqcMigration` labels in your GitHub
   repository.
6. Replace `your-security-channel` in
   `automations/slack-pqc-intake/automation.md` with your Slack channel name
   (or delete that automation and remove `integrations: [{ type: slack }]` if
   you only use GitHub).
7. Adjust `runners/linux-go.yaml` if your repository uses a different language
   or toolchain, and update the test command (`go test ./...`) in `factory.yaml`
   and `workers/implementer/worker.md` to match.

## Validate the example

Run these checks from the repository root:

```bash
python3 scripts/validate_factory_files.py examples/pqc-migration
python3 scripts/check_conventions.py
```

The validator checks schema syntax, trigger providers/events, filter keys, and
blueprint structure against the Warp parser. State-dependent checks (Slack
channel resolution, GitHub repository access, and label existence) run when you
apply the definition.

## Worked trace (illustrative)

The trace below assumes `acme/tls-gateway` is a Go 1.24 ingress gateway whose
server TLS settings live in `internal/tlsconfig/server.go` and whose tests run
with `go test ./...`.

### 1. Sample trigger

A platform security engineer opens issue #84 and adds the `pqc-migration` label
(or mentions `@warp` in `#your-security-channel`):

```text
Title: Assess PQC readiness and propose a hybrid TLS rollout for tls-gateway

We want a cryptographic inventory of acme/tls-gateway, a phased PQC migration
plan accounting for long-lived audit streams and partner TLS clients, and one
small reviewable PR demonstrating hybrid ML-KEM key exchange.
```

### 2. Cryptographic inventory (`inventory`)

The auditor scans `go.mod`, source imports, TLS configs, and signing helpers
and reports:

```markdown
## Cryptographic inventory: acme/tls-gateway

### Runtime and crypto dependencies
- **Runtime:** Go 1.24.1 (`go.mod`, `Dockerfile`)
- **Crypto libraries:** Go stdlib `crypto/tls`, `crypto/ecdsa`, `crypto/aes`; `github.com/golang-jwt/jwt/v5` v5.2.1

### Usage catalog
| Category | Location | Algorithm / Setting | Quantum risk | Notes |
| --- | --- | --- | --- | --- |
| TLS config | `internal/tlsconfig/server.go:18` | `MinVersion: tls.VersionTLS12`, `CurvePreferences: [tls.X25519, tls.CurveP256]` | Shor (classical ECDHE only) | Explicit `CurvePreferences` omits `tls.X25519MLKEM768` |
| Key exchange | `internal/proxy/upstream.go:42` | Default Go 1.24 `tls.Config` (`tls.X25519MLKEM768` hybrid-capable by default) | Peer-dependent (hybrid if peer supports ML-KEM, else classical ECDHE) | Verified no `GODEBUG=tlsmlkem=0` or restrictive `CurvePreferences`; depends on backend peer |
| Signing / certs | `internal/auth/jwt.go:29` | ECDSA P-256 (`ES256`) | Shor (future forgery) | 15-minute access tokens |
| Symmetric / hash | `internal/audit/seal.go:31` | AES-256-GCM, SHA-256 | Grover (quantum-resistant at 256-bit) | No immediate PQC change required |

### Long-lived data exposure
- External ingress (`internal/tlsconfig/server.go:18`) carries customer audit
  exports retained for 7 years (high priority against harvest-now,
  decrypt-later collection).

### External compatibility constraints
- Partner webhook clients include older TLS 1.2 and classical-only TLS 1.3
  stacks, so classical `tls.X25519` and `tls.CurveP256` fallback must remain
  enabled.

### Open questions for maintainers
- Are any edge load balancers or middleboxes in front of `tls-gateway` known to
  drop TLS 1.3 `ClientHello` messages larger than 1.5 KB?
- Does this service require a FIPS 140-3 validated cryptographic module mode?
```

### 3. Phased migration plan and human approval gate (`plan`)

The planner opens draft pull request #87 on branch
`factory/pqc-migration-hybrid-tls` committing `docs/pqc/migration-plan.md` with
three phases:

- **Phase 1 (Immediate):** Keep TLS 1.3 preferred on `internal/tlsconfig/server.go`
  and add automated handshake tests covering supported versions and curves.
- **Phase 2 (Near-term):** Enable Go 1.24 stdlib hybrid key exchange
  `tls.X25519MLKEM768` ahead of `tls.X25519` and `tls.CurveP256` in
  `internal/tlsconfig/server.go`, preserving classical fallback for partner
  clients.
- **Phase 3 (Medium-term):** Track NIST FIPS 204 (ML-DSA) / FIPS 205 (SLH-DSA)
  support across Go, our CA, and JWT verifiers before migrating signing keys.

The factory pauses at `migration-plan-approval` and asks the maintainer on
issue #84 to approve the committed plan and the proposed single demonstration
change (`internal/tlsconfig/server.go` + `internal/tlsconfig/server_test.go`).

A maintainer replies on issue #84:

```text
@warp approved docs/pqc/migration-plan.md at commit 4a8c19e. No FIPS module
requirement on this gateway, and our edge ALB passes TLS 1.3 passthrough
frames cleanly. Go ahead with the single tls.X25519MLKEM768 demonstration PR.
```

### 4. Small, reviewable PQC demonstration (`demonstrate`)

The implementer reads the approved plan on branch
`factory/pqc-migration-hybrid-tls` and updates `internal/tlsconfig/server.go`
to prefer `tls.X25519MLKEM768` with classical fallback:

```go
package tlsconfig

import "crypto/tls"

// NewServerConfig returns the gateway's TLS configuration, preferring NIST
// FIPS 203 hybrid post-quantum key exchange (X25519MLKEM768) on TLS 1.3 while
// preserving classical X25519 and P-256 fallback for external compatibility.
func NewServerConfig(certs []tls.Certificate) *tls.Config {
	return &tls.Config{
		MinVersion:   tls.VersionTLS12,
		Certificates: certs,
		CurvePreferences: []tls.CurveID{
			tls.X25519MLKEM768,
			tls.X25519,
			tls.CurveP256,
		},
	}
}
```

It adds `internal/tlsconfig/server_test.go` with loopback TLS handshakes that
verify:
1. A TLS 1.3 client restricted to `CurvePreferences: []tls.CurveID{tls.X25519MLKEM768}`
   completes the handshake against `NewServerConfig`, proving the server accepts
   hybrid `X25519MLKEM768` (on Go 1.25+, tests can also assert
   `state.CurveID == tls.X25519MLKEM768` directly).
2. A classical-only client restricted to `CurvePreferences: []tls.CurveID{tls.X25519}`
   still completes the handshake via fallback.

It runs `go test -v ./...` and updates draft PR #87:

```markdown
## Summary
Adds the phased PQC migration plan (`docs/pqc/migration-plan.md`) and
demonstrates Phase 2 hybrid post-quantum key exchange (`tls.X25519MLKEM768`)
with classical fallback in `internal/tlsconfig/server.go`. Closes #84.

## Changes
- `docs/pqc/migration-plan.md`: approved inventory and 3-phase PQC roadmap.
- `internal/tlsconfig/server.go`: adds `tls.X25519MLKEM768` first in
  `CurvePreferences`, retaining `tls.X25519` and `tls.CurveP256` fallback and
  existing `MinVersion: tls.VersionTLS12`.
- `internal/tlsconfig/server_test.go`: loopback handshake tests for hybrid
  `X25519MLKEM768` negotiation and classical `X25519` fallback.

## Verification
- `go test -v ./...`: PASS (14 passed, 0 failed, including
  `TestServerConfigHybridMLKEM768` and `TestServerConfigClassicalFallback`)
- `go vet ./...`: clean

## Rollback
Remove `tls.X25519MLKEM768` from `CurvePreferences` in
`internal/tlsconfig/server.go` (or revert this single commit) to return to
classical-only `X25519` / `CurveP256` negotiation without changing client
configs.

## Review routing
Kept in draft state for human security and engineering review.
```

### 5. Independent review and handoff (`review` -> `handoff`)

The reviewer verifies that no custom cryptography was introduced, classical
fallback and minimum TLS version are intact, `go test ./...` passes on the
current head, and rollback steps are accurate. The foreman posts the final
summary on issue #84 linking draft PR #87 and explicitly requests human
security review before marking ready or merging.

## First-run checks

1. Label a test issue `pqc-migration` and confirm the factory produces an
   inventory and `docs/pqc/migration-plan.md` in a draft PR, then pauses at
   `migration-plan-approval` without editing cryptographic code.
2. Confirm an unrelated comment does not unblock `migration-plan-approval`.
3. Reply with explicit approval naming the committed plan revision and confirm
   `demonstrate` updates the same draft PR with one small supported-library
   change, passing tests, and rollback instructions.
4. Trigger `monthly-crypto-inventory` (or inspect its schedule) and confirm it
   produces an inventory summary without opening a code PR.
5. Confirm every delivered pull request stays in draft state and routes through
   human security review.

## Set up with an agent

<!-- terminology-allow-begin -->
Replace the uppercase placeholders, then send this to your foreman or a coding
agent connected through [Factory MCP](https://docs.warp.dev/factories/factory-mcp/):
<!-- terminology-allow-end -->

```text title="Set up the PQC migration factory"
Copy `examples/pqc-migration` from `warpdotdev/warp-factory-examples`,
including factory.yaml, workers/, automations/, runners/, and skills/.
Use OWNER/REPO as the work repository and DEFINITION_PATH for the definition.
Replace acme/tls-gateway in factory.yaml, worker prompts, and automations.
Set alias to ALIAS and update factory:PqcMigration to factory:ALIAS.
Replace your-security-channel with SLACK_CHANNEL (or remove Slack if unused).
Use RUNNER_IMAGE for my runtime; my test command is TEST_COMMAND.
Keep the mandatory migration-plan-approval gate before any crypto code changes,
the conditional crypto-review-decision gate, classical fallback preservation,
independent review, and draft-only PRs routed through human security review.
Validate the complete substituted tree. Open a definition PR, then list the
GitHub labels, Slack channel, and application steps that still need me.
Do not apply a live configuration without separate authorization.
```
