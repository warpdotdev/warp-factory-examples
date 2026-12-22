---
triggers:
  - provider: schedule
    event: cron_fired
    schedule:
      name: monthly-crypto-inventory
      cron: "0 9 1 * *"
---
Run the monthly cryptographic inventory refresh for `acme/tls-gateway`. Scan
dependencies, TLS and proxy configurations, key exchange settings, CA chains,
signing paths, and symmetric/hash usage, and compare findings against the
committed baseline (`docs/pqc/inventory.md` and `docs/pqc/cbom.json`) when
present to detect newly added classical-only usage or regressions. Route the
report to the dedicated tracking GitHub issue titled `Monthly PQC cryptographic
inventory` with label `factory:PqcMigration` in `acme/tls-gateway` (creating it
if none is open, otherwise commenting on it) and post a short summary to
`your-security-channel` in Slack when Slack is configured. Do not modify code
or open a migration pull request.
