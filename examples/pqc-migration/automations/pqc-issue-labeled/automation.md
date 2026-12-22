---
triggers:
  - provider: github
    event: issue_labeled
    filter:
      repos: [acme/tls-gateway]
      labels: [pqc-migration]
---
A maintainer labeled a GitHub issue `pqc-migration` in `acme/tls-gateway`.
Follow the blueprint `intake` stage: apply `factory:PqcMigration`, determine
the target compliance profile (Commercial / NIST IR 8547 default unless NSA
CNSA 2.0 is requested), run the cryptographic inventory, commit the diffable
baseline (`docs/pqc/inventory.md` and `docs/pqc/cbom.json`) and phased
migration plan (`docs/pqc/migration-plan.md`) in a draft PR, and wait for
explicit human approval at `migration-plan-approval` before modifying any
cryptographic code or configuration.
