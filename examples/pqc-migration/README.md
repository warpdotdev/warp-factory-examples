# Post-Quantum Cryptography (PQC) migration

Inventory cryptographic dependencies and usage, propose a phased Post-Quantum
Cryptography (PQC) migration plan for explicit human approval, and demonstrate
one small, reviewable change using a supported standard library routed through
human security review.

## File structure

```text
pqc-migration/
├── factory.yaml                                     # Repository, Slack integration, defaults, and blueprint
├── workers/
│   ├── foreman/worker.md                            # Handles intake, approval gates, and security handoff
│   ├── auditor/worker.md                            # Inventories crypto usage, data retention, compatibility
│   ├── planner/worker.md                            # Writes phased roadmap and single demo proposal
│   ├── implementer/worker.md                        # Implements approved demo change + tests (auto-genius)
│   └── reviewer/worker.md                           # Audits crypto safety, fallback preservation, and tests
├── automations/
│   ├── pqc-issue-labeled/automation.md              # Triggers on issues labeled pqc-migration
│   ├── github-mention-assign/automation.md          # Triggers on labeled @warp mentions or assignments
│   ├── slack-pqc-intake/automation.md               # Triggers on Slack @-mentions in your-security-channel
│   └── monthly-crypto-inventory/automation.md       # Runs an inventory-only sweep on the 1st at 09:00 UTC
├── skills/
│   ├── pqc-crypto-inventory/SKILL.md                # Multi-language cryptographic inventory playbook
│   └── pqc-migration-plan/SKILL.md                  # Phased PQC roadmap and rollback checklist playbook
└── runners/
    └── linux-go.yaml                                # Linux sandbox (4 vCPUs, 8 GB RAM, golang:1.24-bookworm)
```

## How it works

The blueprint in `factory.yaml` runs six stages: `intake` → `inventory` →
`plan` → `demonstrate` → `review` → `handoff`.

- **Inventory (`inventory`)**: `auditor` uses `pqc-crypto-inventory` to catalog
  TLS, key exchange, signing and certificates, and symmetric ciphers and
  hashing usage with file paths and line numbers, alongside long-lived data
  exposure and external compatibility constraints. Monthly scheduled runs stop
  after handoff without opening a code pull request.
- **Phased plan and mandatory gate (`plan`)**: `planner` uses
  `pqc-migration-plan` to commit `docs/pqc/migration-plan.md` to a draft pull
  request (Phase 1: crypto agility, Phase 2: hybrid ML-KEM key exchange with
  classical fallback, Phase 3: PQC signatures) and proposes one small
  demonstration change. The `migration-plan-approval` gate pauses until a human
  explicitly approves the committed plan revision, requests edits, or chooses
  plan-only.
- **Scoped demonstration and security audit (`demonstrate`, `review`)**:
  `implementer` applies only the approved standard-library change (such as Go
  1.24 `crypto/tls` `tls.X25519MLKEM768` with classical fallback), adds
  loopback handshake tests, and documents rollback steps. `reviewer` audits
  safety and fallback preservation, pausing at `crypto-review-decision` if a
  security or compatibility trade-off needs human judgment. Every pull request
  stays in draft state and routes through human security review.
- **Triggers**: Starts from GitHub issues labeled `pqc-migration`, Slack
  mentions in `your-security-channel`, or the monthly cron schedule. Follow-up
  GitHub mentions and assignments in `github-mention-assign` require both
  `mentioned` or `assignees` (`[warp, warp-factory]`) and
  `labels: ["factory:PqcMigration"]`.

## Customize the example

Copy the entire `pqc-migration` directory into your own repository before
making these changes. See [Use an example](../../README.md#use-an-example) for
the shared setup procedure.

1. Connect GitHub and Slack to your Warp team (or remove `slack` from
   `factory.yaml` and delete `automations/slack-pqc-intake/` if you only use
   GitHub).
2. Replace `acme/tls-gateway` in `factory.yaml`, `workers/foreman/worker.md`,
   `workers/auditor/worker.md`, and all automations under `automations/`.
3. Set `alias` in `factory.yaml` and update `"factory:PqcMigration"` in
   `automations/github-mention-assign/automation.md`, `factory.yaml`, and
   `workers/foreman/worker.md` to `"factory:<your-alias>"`.
4. Create the `pqc-migration` and `factory:<your-alias>` labels in your GitHub
   repository.
5. Replace `your-security-channel` in
   `automations/slack-pqc-intake/automation.md` with your Slack channel name.
6. Replace `dockerImage` in `runners/linux-go.yaml` if your repository uses
   another runtime (the shared skills also cover Node.js, Python, Java, and
   proxy configs), and update `go test ./...` in `factory.yaml` and
   `workers/implementer/worker.md` to match your test command.
