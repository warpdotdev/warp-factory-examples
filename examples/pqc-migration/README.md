# Post-Quantum Cryptography (PQC) migration

Inventory cryptographic dependencies and usage into a diffable baseline and
CycloneDX CBOM, propose a phased Post-Quantum Cryptography (PQC) migration plan
aligned with NIST IR 8547 (Final, Oct 2026) or NSA CNSA 2.0 for explicit human
approval, and execute one small, reviewable remediation change per draft pull
request routed through independent security review.

## File structure

```text
pqc-migration/
├── factory.yaml                                     # Repository, Slack integration, defaults, and blueprint
├── workers/
│   ├── foreman/worker.md                            # Handles intake, approval gates, cron routing, and handoff
│   ├── assessor/worker.md                           # Inventories crypto/CBOM baseline and writes phased plan
│   ├── implementer/worker.md                        # Implements one approved change + tests (auto-genius)
│   └── reviewer/worker.md                           # Independently audits crypto safety, fallback, and tests
├── automations/
│   ├── pqc-issue-labeled/automation.md              # Triggers on issues labeled pqc-migration
│   ├── github-mention-assign/automation.md          # Triggers on labeled @warp mentions or assignments
│   ├── slack-pqc-intake/automation.md               # Triggers on Slack @-mentions in your-security-channel
│   └── monthly-crypto-inventory/automation.md       # Runs a monthly baseline diff sweep on the 1st at 09:00 UTC
├── skills/
│   ├── pqc-crypto-inventory/SKILL.md                # Multi-language crypto inventory, live checks, and CBOM playbook
│   └── pqc-migration-plan/SKILL.md                  # NIST IR 8547 / CNSA 2.0 roadmap and Go 1.26+ TLS playbook
└── runners/
    └── linux-go.yaml                                # Linux sandbox (4 vCPUs, 8 GB RAM, golang:1.26-bookworm)
```

## Prerequisites

- **Warp Factories**: A Warp team with access to
  [Warp Factories](https://docs.warp.dev/factories/) and a GitHub repository
  where you can commit this directory.
- **GitHub integration**: Connect the GitHub App to your Warp team and grant it
  access to your target repository.
- **Slack integration (optional)**: Connect Slack to your Warp team and invite
  the Warp Slack app to your security channel before applying the factory. If
  you only use GitHub, remove `slack` from `factory.yaml` and delete
  `automations/slack-pqc-intake/`.
- **Runtime**: The default runner (`runners/linux-go.yaml`) uses
  `golang:1.26-bookworm` so `tls.ConnectionState.CurveID` (Go 1.25+) and
  standard-library TLS 1.3 hybrid defaults (`X25519MLKEM768`,
  `SecP256r1MLKEM768`, `SecP384r1MLKEM1024`) are available out of the box. Swap
  the image if your target repository uses another language.

## How it works

The blueprint in `factory.yaml` runs six stages across four workers: `intake` →
`inventory` → `plan` → `remediate` → `review` → `handoff`.

- **Inventory and baseline diff (`inventory`)**: `assessor` runs read-only
  using `pqc-crypto-inventory` to catalog TLS, key exchange (including
  IPsec/VPN/WireGuard), signing and CA chains (recording public-trust vs.
  private PKI, flagging affected public-trust P-256 CA chains ahead of Chrome's
  March 15, 2027 distrust, and scoping RSA-2048 and private-PKI CA retirement
  separately), firmware/artifact signing (NIST SP 800-208, Cosign/Sigstore),
  and symmetric/hash usage with exact file paths and line numbers. When
  available, it runs read-only checks (main-package `DefaultGODEBUG`
  build-default inspection, separate runtime `GODEBUG` override checks,
  certificate inspection, or `openssl s_client` against configured
  non-production endpoints) and diffs against any committed
  `docs/pqc/inventory.md` and `docs/pqc/cbom.json`.
- **Phased plan, CBOM, and mandatory gate (`plan`)**: `assessor` uses
  `pqc-migration-plan` to commit `docs/pqc/inventory.md`,
  `docs/pqc/cbom.json` (CycloneDX 1.6), and `docs/pqc/migration-plan.md` to a
  draft pull request aligned with either **Commercial / NIST IR 8547**
  (default) or **NSA CNSA 2.0** (when requested). It proposes one small,
  reversible remediation change (the first demonstration step on an initial
  run, or the next uncompleted item on a follow-up run). The
  `migration-plan-approval` gate pauses until a human explicitly approves the
  committed revision, requests plan edits (routed via `intake` → `plan` or
  `plan` → `plan`), or chooses plan-only.
- **Scoped remediation and independent review (`remediate`, `review`)**:
  `implementer` applies only the approved change using supported standard
  libraries (avoiding narrow Go `CurvePreferences` lists that disable Go 1.26+
  built-in hybrid groups), adds loopback TLS handshake tests asserting
  `tls.ConnectionState.CurveID` for hybrid negotiation and classical fallback,
  and documents rollback steps. `reviewer` independently verifies cryptographic
  safety, profile alignment, and tests, pausing at `crypto-review-decision` if
  a security or compatibility trade-off requires human judgment. Every pull
  request stays in draft state and never auto-merges.
- **Monthly scheduled sweep (`monthly-crypto-inventory`)**: Runs `inventory` →
  `handoff` on the 1st of each month at 09:00 UTC without opening a code pull
  request. `foreman` routes the summary and baseline diff to a dedicated GitHub
  tracking issue titled `Monthly PQC cryptographic inventory` (labeled
  `factory:PqcMigration`) in the target repository and posts a short alert to
  `your-security-channel` when Slack is configured.

## Customize the example

Copy the entire `pqc-migration` directory into your own repository before
making these changes. See [Use an example](../../README.md#use-an-example) for
the shared setup procedure.

1. Connect GitHub and Slack to your Warp team (or remove `slack` from
   `factory.yaml`, delete `automations/slack-pqc-intake/`, and remove the Slack
   alert sentence from `factory.yaml`, `workers/foreman/worker.md`, and
   `automations/monthly-crypto-inventory/automation.md` if you only use
   GitHub).
2. Replace `acme/tls-gateway` in `factory.yaml`, `workers/foreman/worker.md`,
   `workers/assessor/worker.md`, and all automations under `automations/`.
3. Set `alias` in `factory.yaml` and update `"factory:PqcMigration"` in
   `automations/github-mention-assign/automation.md`,
   `automations/monthly-crypto-inventory/automation.md`, `factory.yaml`, and
   `workers/foreman/worker.md` to `"factory:<your-alias>"`.
4. Create the `pqc-migration` and `factory:<your-alias>` labels in your GitHub
   repository.
5. Update `mentioned: [warp, warp-factory]` and
   `assignees: [warp, warp-factory]` in
   `automations/github-mention-assign/automation.md` to match the GitHub handle
   or bot login(s) your team mentions or assigns.
6. Replace `your-security-channel` in
   `automations/slack-pqc-intake/automation.md`,
   `automations/monthly-crypto-inventory/automation.md`, `factory.yaml`, and
   `workers/foreman/worker.md` with your Slack channel name, and invite the
   Warp Slack app to that channel.
7. Review `automations/monthly-crypto-inventory/automation.md`: confirm the
   monthly report destination (the `Monthly PQC cryptographic inventory`
   tracking issue and/or your Slack channel), adjust the cron schedule, or
   delete the automation directory if you do not want scheduled sweeps.
8. Choose your default compliance profile in `skills/pqc-crypto-inventory/SKILL.md`
   and `skills/pqc-migration-plan/SKILL.md`: **Commercial / NIST IR 8547** is
   the default; mention **CNSA 2.0** in an issue or Slack request (or edit the
   skills to make CNSA 2.0 your default) if your repository targets NSA CNSA
   2.0 / NSS requirements.
9. Replace `dockerImage` in `runners/linux-go.yaml` if your repository uses
   another runtime (the shared skills also cover Node.js, Python, Java, proxy,
   and VPN configs), and update `go test ./...` in `factory.yaml`,
   `workers/implementer/worker.md`, and `workers/reviewer/worker.md` to match
   your test command.

## First-run walkthrough

1. Open an issue in your target repository (for example, *"Inventory
   cryptography and propose a PQC migration plan"*; mention `CNSA 2.0` if you
   want the NSA CNSA 2.0 profile instead of the NIST IR 8547 commercial
   default) and apply the `pqc-migration` label.
2. Wait for the factory to apply `factory:<your-alias>`, run `inventory`, and
   open a draft pull request committing `docs/pqc/inventory.md`,
   `docs/pqc/cbom.json`, and `docs/pqc/migration-plan.md`.
3. Inspect the committed plan and proposed single scoped change in the draft
   PR. Reply on the issue or PR mentioning your configured bot handle to
   **approve** the plan, **request edits** (which re-runs `plan` on the same
   draft PR), or **stop at plan-only**.
4. After approval, `implementer` applies the scoped change with unit and
   loopback TLS handshake tests, `reviewer` audits the diff independently, and
   `foreman` hands off the draft PR with exact test results and rollback steps
   for human security review and merge.
5. Once merged, future monthly sweeps diff against `docs/pqc/inventory.md` and
   `docs/pqc/cbom.json`, and you can open or mention an issue asking the
   factory to execute the next uncompleted item in `docs/pqc/migration-plan.md`.

## Limitations

- **External infrastructure visibility**: Static repository scans cannot inspect
  external load balancers, CDNs, HSMs, cloud KMS key policies, certificate
  authorities outside the repo, or partner client TLS stacks. Live
  `openssl s_client` checks only run when a reachable non-production endpoint
  is configured and accessible from the runner.
- **No compliance certification or validation**: This template assists with
  engineering inventory, planning, and code changes. Using it does not grant or
  imply FIPS 140-3, NSA CNSA 2.0, or other regulatory certification or
  validation for your systems or for Warp.
- **Slack channel aliases**: Slack channel names in
  `automations/slack-pqc-intake/automation.md` resolve when the factory is
  applied and require the Warp Slack app to be invited to the target channel.
