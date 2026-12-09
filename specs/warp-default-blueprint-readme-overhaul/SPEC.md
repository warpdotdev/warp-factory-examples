# Overhaul `warp-default-blueprint` README and sync with `warp-server`

## Summary

Sync `examples/warp-default-blueprint` with the latest `warp-server` default blueprint seeds and rewrite `examples/warp-default-blueprint/README.md` (and `factory.yaml` description) as customer-facing documentation. This first pull request removes all internal implementation details and repetitive boilerplate, adds a commented file-tree diagram modeled on `warpdotdev/factory-spec`, and rewrites the prose so customers can understand and adopt the default blueprint without reading config dumps. It also defines the shared customer-documentation standard for follow-up pull requests covering the remaining 20 examples and the root `README.md` under issue #34.

## Product behavior

1. **No internal implementation details in customer-facing files.** `examples/warp-default-blueprint/README.md` and `examples/warp-default-blueprint/factory.yaml` must not mention `warp-server`, commit SHAs, export dates, `BuildDefaultFactorySource`, internal validator limitations (`scripts/validate_factory_files.py` not uploading `stages/*.md`), or setup-wizard worker naming trivia (`"<Factory name> Foreman"` / slug rationale).
2. **Commented file-tree diagram.** `examples/warp-default-blueprint/README.md` includes a fenced `text` block near the top showing the directory layout with Unicode box-drawing connectors (`├──`, `│`, `└──`) and aligned inline `#` comments describing every directory and key file in plain English, matching the style of `warpdotdev/factory-spec`.
3. **Plain-English, scannable prose.** The README explains what the factory does, how requests flow through the blueprint (`research` for bounded read-only questions; `work` with `triage`, `spec`, `implement`, and `review` plus human gates for code changes), and what each worker, trigger, skill, scorer, and runner does. Do not dump raw config syntax (`workerRole: FOREMAN`, raw quoted Go descriptions) or repetitive AI boilerplate.
4. **Clear replacement for "Included resources".** Replace the `## Included resources` heading and its internal split (`BuildDefaultFactorySource` output) with customer-oriented sections that explain each part of the factory in plain language (workflow, workers, triggers and integrations, skills and quality checks, runner, and customization steps).
5. **Synced default blueprint skills.** `examples/warp-default-blueprint/skills/github/SKILL.md`, `skills/slack/SKILL.md`, and `skills/ui-verification/SKILL.md` match the current `warp-server` defaults byte-for-byte, and `scripts/verify_default_blueprint.py` pins the matching `warp-server` commit SHA.
6. **Terminology and compliance.** All prose conforms to `CONTRIBUTING.md` (checked by `scripts/check_conventions.py`) and `/workspace/docs/.agents/references/compliance-claims-policy.md` (no unsupported compliance claims).

## Technical design

### 1. Sync drifted default blueprint skills and update `PINNED_REF`

Running `python3 scripts/verify_default_blueprint.py --warp-server /workspace/warp-server --ref HEAD` against `warp-server` commit `44724242f24aaf98c6a38c39671b7126d352dc7a` reports 3 drifted skill files while workers, blueprint stages/gates/transitions, scorers, automations, and runner already match:

- `examples/warp-default-blueprint/skills/github/SKILL.md`: copy verbatim from `warp-server/logic/factorysource/defaults/skills/github/SKILL.md` (adds managed-MCP guidance to read `default_branch` via `get_repository(owner, repo)` instead of assuming `main`).
- `examples/warp-default-blueprint/skills/slack/SKILL.md`: copy verbatim from `warp-server/logic/factorysource/defaults/skills/slack/SKILL.md` (replaces manual emoji-reaction guidance with `report_task_lifecycle_state`).
- `examples/warp-default-blueprint/skills/ui-verification/SKILL.md`: copy verbatim from `warp-server/logic/factorysource/defaults/skills/ui-verification/SKILL.md` (adds guidance to prune superseded media and read back updated PR descriptions).
- `scripts/verify_default_blueprint.py:34`: update `PINNED_REF` from `"92fa2019b97ca9d90d368216e84fb7f22971f77f"` to `"44724242f24aaf98c6a38c39671b7126d352dc7a"` (or the current `warp-server` `HEAD` at implementation time if newer and verified clean).

Keep `examples/warp-default-blueprint/skills/github/scripts/resolve-threads` executable (`+x`) and leave all non-drifted vendored files untouched.

### 2. Clean `examples/warp-default-blueprint/factory.yaml` description

`scripts/verify_default_blueprint.py` validates `factory.yaml`'s `blueprint` block and does not constrain the top-level `description` field. Replace `examples/warp-default-blueprint/factory.yaml:3-6`:

```yaml
description: >-
  Warp's default multi-stage blueprint for GitHub, Linear, and Slack, with a
  foreman, task worker, researcher, shared skills, automations, scorers, and a
  Linux runner.
```

Leave all other keys in `examples/warp-default-blueprint/factory.yaml` unchanged so the blueprint stays in sync with `warp-server`.

### 3. Rewrite `examples/warp-default-blueprint/README.md`

Rewrite `examples/warp-default-blueprint/README.md` as customer-facing documentation with this structure:

1. **Title and intro**: One short paragraph explaining what the default blueprint does (handles questions through read-only research and turns change requests into reviewed pull requests across GitHub, Linear, and Slack) and how to use it (read to understand Warp's defaults, or copy into your repository to customize).
2. **`## File structure`**: A fenced `text` tree matching `warpdotdev/factory-spec`:

```text
warp-default-blueprint/
├── factory.yaml                                    # Repositories, integrations, defaults, and blueprint workflow
├── workers/
│   ├── foreman/worker.md                           # Talks with users, routes requests, relays questions and PRs
│   ├── task-worker/worker.md                       # Runs triage, spec, implement, and review for changes
│   └── researcher/worker.md                        # Answers bounded read-only questions with citations
├── skills/                                         # Shared instructions loaded by workers on demand
│   ├── code-quality/SKILL.md                       # Code quality standard for implementation and review
│   ├── code-review/SKILL.md                        # Review criteria, severities, and finding format
│   ├── pre-work-checks/SKILL.md                    # Existing-work discovery and scoping checklist
│   ├── ui-verification/SKILL.md                    # Visual proof standard for UI changes
│   ├── github/                                     # GitHub PR, branch, and review-thread workflow
│   │   ├── SKILL.md
│   │   └── scripts/resolve-threads                 # Helper to reply to and resolve PR review threads
│   ├── linear/SKILL.md                             # Linear issue tracking and agent-session updates
│   └── slack/SKILL.md                              # Slack thread communication and formatting
├── automations/                                    # Event triggers that start or resume factory runs
│   ├── GitHub issue labeled/automation.md          # Starts work when an issue gets the factory label
│   ├── GitHub mentions and assignments/automation.md # Starts work on @-mentions or assignments
│   ├── GitHub PR labeled/automation.md             # Routes labeled PRs directly to the review stage
│   ├── GitHub PR review submitted/automation.md    # Routes submitted PR reviews back to implement
│   ├── GitHub PR closed or merged/automation.md    # Closes out tracked work when a PR finishes
│   ├── Linear agent sessions/automation.md         # Starts work from Linear agent sessions in one team
│   ├── Slack app mentions/automation.md            # Starts work when someone @-mentions the factory
│   └── Slack DMs/automation.md                     # Starts work from direct messages to the factory
├── scorers/                                        # Automated rubrics that evaluate completed runs
│   ├── Code Quality/scorer.md                      # Evaluates implementation stage output
│   ├── Efficiency/scorer.md                        # Evaluates task-worker and foreman efficiency
│   ├── Procedure Compliance/scorer.md              # Checks adherence to stage procedures
│   ├── Stage Transition Compliance/scorer.md       # Checks valid blueprint stage transitions
│   ├── Task Compliance/scorer.md                   # Checks whether the final output meets the request
│   └── Verbosity/scorer.md                         # Checks concise communication
└── runners/
    └── linux-standard.yaml                         # Default Linux sandbox (4 vCPUs, 8 GB RAM, ubuntu:24.04)
```

3. **`## How it works`**: Concise plain-English explanation of the two paths:
   - **Questions (`research`)**: The foreman routes bounded informational questions to the researcher, which inspects repositories read-only and returns a cited answer (or escalates to `work` when a change is needed).
   - **Changes (`work`)**: The task worker moves requests through `triage`, `spec`, `implement`, and `review`, pausing for human input at scoping, spec approval, and PR handoff gates. Entry can skip directly to `spec`, `implement`, or `review` when appropriate (for example, reviewing an existing PR).
4. **`## Workers`**: Three short bullets describing `foreman`, `task-worker`, and `researcher` in plain English (what each does and which default model it uses) without config syntax or internal naming notes.
5. **`## Triggers and integrations`**: Plain-English overview of the GitHub, Linear, and Slack triggers included out of the box, and how to drop integrations you do not use (remove the entry in `factory.yaml`, its skill under `skills/`, and its automations under `automations/`).
6. **`## Skills, scorers, and runner`**: Brief explanation of what the shared skills, automated scorers, and Linux runner provide so customers know what they can keep, edit, or swap (for example, replacing `ubuntu:24.04` with a language toolchain image).
7. **`## Customize the example`**: Numbered, actionable checklist covering every placeholder and prerequisite (`acme/api-service`, `alias: Warp Defaults` and `"factory:Warp Defaults"`, connecting or removing Linear/Slack, `your-linear-team`, updating `## Selected integration skills` in `workers/*/worker.md` if integrations change, and updating `runners/linux-standard.yaml` `dockerImage`).

### 4. Shared documentation standard for follow-up PR(s)

Follow-up PR(s) tracked on issue #34 will apply the same standard across the remaining 20 examples and root `README.md`:

- Add commented `factory-spec`-style file trees to the 3 other examples that lack them (`blueprint-linear`, `blueprint-revision-loop`, `blueprint-human-gate`) and upgrade the 17 bare-indented trees to Unicode connectors (`├──`, `│`, `└──`) with aligned `#` comments.
- Remove internal provenance and implementation details (`examples/github-skill/README.md` `## Snapshot provenance` section and internal wording in root `README.md`).
- Replace stale `👀` reaction wording in `examples/slack-to-pr/README.md` to match current Slack lifecycle reporting.
- Tighten config-dump prose and remove repetitive boilerplate across newer examples (`product-change-implementation`, `cve-remediation`, `pqc-migration`, `related-services`, `github-assigned-issue`, `monorepo-product`, `linear-to-pr`, `slack-to-pr`, `jira-to-pr`).

## Decisions

### PR 1 scopes strictly to `warp-default-blueprint`
- **Option A (chosen):** Deliver `examples/warp-default-blueprint` sync and README overhaul in PR 1, and handle the remaining 20 examples and root `README.md` in separate follow-up PR(s).
  - Advantages: Matches the requester's priority ("`warp-default-blueprint` is probably the most important one to start with"), keeps the diff small and easy to review, and establishes the README standard before rolling it out to 20 other examples.
  - Disadvantages: Requires one or more follow-up PRs to finish issue #34.
- **Option B (rejected):** Rewrite all 21 example READMEs and root `README.md` in a single PR.
  - Advantages: Completes issue #34 in one merge.
  - Disadvantages: Large, noisy diff that slows review of the highest-priority example.

### Keep `PINNED_REF` in `scripts/verify_default_blueprint.py` while stripping internal details from customer-facing files
- **Option A (chosen):** Keep `warp-server` references and `PINNED_REF` in `scripts/verify_default_blueprint.py` (an internal maintainer drift-detection script), and remove all `warp-server`, commit SHA, and internal implementation references from `examples/warp-default-blueprint/README.md` and `factory.yaml`.
  - Advantages: Customers see clean, self-contained documentation while maintainers retain automated drift verification.
  - Disadvantages: None for customers.
- **Option B (rejected):** Remove `PINNED_REF` or `scripts/verify_default_blueprint.py`.
  - Advantages: Eliminates all `warp-server` mentions across the repo.
  - Disadvantages: Breaks maintainer drift detection and `scripts/test_verify_default_blueprint.py`.

### Omit internal `stages/*.md` vs inline prompt explanation from the README
- **Option A (chosen):** Do not mention `stages/<stage>.md` or `scripts/validate_factory_files.py` upload behavior in `examples/warp-default-blueprint/README.md`.
  - Advantages: Removes internal tooling trivia that confuses customers adopting the template.
  - Disadvantages: None; customers see stage prompts directly in `factory.yaml`.
- **Option B (rejected):** Keep a shortened note explaining why prompts are inline in `factory.yaml`.
  - Advantages: Documents a difference from live UI exports.
  - Disadvantages: Directly violates the requirement to omit internal implementation details.

## Assumptions

- **Assumption:** The committed spec file (`specs/warp-default-blueprint-readme-overhaul/SPEC.md`) remains on the branch as the durable reference during implementation and review, matching `specs/pr14-leftovers-polish/SPEC.md` and `specs/workers-migration-and-default-blueprint/SPEC.md`.
- **Assumption:** At implementation time, if `/workspace/warp-server` `HEAD` has advanced beyond `44724242f24aaf98c6a38c39671b7126d352dc7a`, the implementer syncs to the checked-out `HEAD` and updates `PINNED_REF` to that SHA so `verify_default_blueprint.py` exits 0.

## Out of scope

- Updating the other 20 example READMEs and root `README.md` (deferred to follow-up PR(s) under issue #34).
- Editing `scripts/validate_factory_files.py` or non-drifted vendored files in `examples/warp-default-blueprint/`.
- Changing `warp-server` seed definitions or `scripts/verify_default_blueprint.py` verification logic beyond updating `PINNED_REF`.

## Validation criteria

1. `python3 scripts/verify_default_blueprint.py --warp-server /workspace/warp-server --ref HEAD` exits 0 (`OK`).
2. `python3 scripts/validate_factory_files.py examples/warp-default-blueprint` exits 0.
3. `python3 scripts/check_conventions.py` exits 0 with `Conventions OK: structure, example links, and terminology.`
4. `python3 -m unittest discover -s scripts -p 'test_*.py' -v` exits 0 with all unit tests passing.
5. `git grep -niE 'warp-server|BuildDefaultFactorySource|92fa2019|44724242|stages/\*\.md|validate_factory_files|<Factory name>' -- examples/warp-default-blueprint/README.md examples/warp-default-blueprint/factory.yaml` returns no matches.
6. `examples/warp-default-blueprint/README.md` contains a fenced `text` file tree using `├──` and `└──` connectors with aligned `#` comments, and contains no `Included resources` heading.
7. `git diff --check` exits 0 with no whitespace errors.
