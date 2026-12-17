---
triggers:
  - provider: github
    event: issue_mentioned
    filter:
      repos: [acme/tls-gateway]
      mentioned: [warp, warp-factory]
      labels: ["factory:PqcMigration"]
  - provider: github
    event: pull_request_mentioned
    filter:
      repos: [acme/tls-gateway]
      mentioned: [warp, warp-factory]
      labels: ["factory:PqcMigration"]
  - provider: github
    event: issue_assigned
    filter:
      repos: [acme/tls-gateway]
      assignees: [warp, warp-factory]
      labels: ["factory:PqcMigration"]
---
A maintainer mentioned or assigned the factory on a labeled GitHub issue or
pull request in `acme/tls-gateway`. Continue the matching work item and pending
blueprint stage. If `migration-plan-approval` or `crypto-review-decision` is
waiting, treat only an explicit decision as answering it. Route plan revision
requests on an active open draft PR directly to `plan` on the same branch and
PR. Route follow-up requests to execute the next uncompleted item in
`docs/pqc/migration-plan.md` through `inventory` and then `plan` (carrying the
selected item forward) so current-source findings and baselines are refreshed
first. Route concrete same-plan code revision requests to `remediate` on the
same branch and PR, followed by independent `review`.
