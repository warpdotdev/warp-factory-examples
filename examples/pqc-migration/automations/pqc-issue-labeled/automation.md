---
triggers:
  - provider: github
    event: issue_labeled
    filter:
      repos: [acme/tls-gateway]
      labels: [pqc-migration]
---
A maintainer labeled a GitHub issue `pqc-migration` in `acme/tls-gateway`.
Follow the blueprint `intake` stage: apply `factory:PqcMigration`, run the
cryptographic inventory, produce a phased migration plan in a draft PR, and
wait for explicit human approval at `migration-plan-approval` before modifying
any cryptographic code or configuration.
