---
triggers:
  - provider: schedule
    event: cron_fired
    schedule:
      name: monthly-crypto-inventory
      cron: "0 9 1 * *"
---
Run the monthly cryptographic inventory refresh for `acme/tls-gateway`. Scan
dependencies, TLS configurations, key exchange settings, and signing paths to
detect newly added classical-only cryptographic usage or regressions since the
previous inventory. Post an updated inventory summary without modifying code or
opening a migration pull request.
