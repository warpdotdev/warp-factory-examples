# Migrate legacy examples to `workers/` and ship `warp-default-blueprint`

## Summary

Migrate all 10 legacy non-default examples in `warpdotdev/warp-factory-examples` from `agents/` and `agentDefaults` to `workers/` and worker field names, audit the 8 existing `workers/` examples for leftover aliases, and replace `examples/warp-default-agents` with a new `warp-default-blueprint` example generated from `warp-server`'s shipped default blueprint. Deliver the work in two focused pull requests so each pull request stays reviewable and passes CI independently.

## Technical design

### PR breakdown

Deliver the work across two pull requests off `main`:

- **PR 1 (`factory/migrate-legacy-examples-to-workers`, reusing this spec branch):**
  - Migrate the 10 legacy non-default examples to `workers/` and worker field names.
  - Audit the 8 existing `workers/` examples for leftover legacy field aliases.
  - Keep `examples/warp-default-agents` unchanged so PR 1 passes `scripts/check_conventions.py`, `scripts/validate_factory_files.py`, and all helper tests independently.
- **PR 2 (`factory/warp-default-blueprint`):**
  - Remove `examples/warp-default-agents` and add `warp-default-blueprint` under `examples/`.
  - Rename and update `scripts/verify_default_agents.py` and `scripts/test_verify_default_agents.py` to `scripts/verify_default_blueprint.py` and `scripts/test_verify_default_blueprint.py`.
  - Update `.github/workflows/validate.yml`, `scripts/check_conventions.py`, `scripts/test_check_conventions.py`, `README.md`, `CONTRIBUTING.md`, and `examples/sdlc-issue-to-pr/README.md`.

### PR 1: Legacy example migration and existing `workers/` audit

#### Legacy inventory (10 examples)

Reconfirm before editing that these 10 examples use `agents/` and `agentDefaults` (none contain worker-local `skills/` or extra files under `agents/`):

1. `examples/single-repo-quickstart`
2. `examples/code-review-only`
3. `examples/ui-verification`
4. `examples/common-automations`
5. `examples/self-hosted-worker`
6. `examples/slack-to-pr`
7. `examples/github-skill`
8. `examples/linear-to-pr`
9. `examples/jira-to-pr`
10. `examples/github-assigned-issue`

#### Mechanical field and path changes

Apply these exact mappings from `warp-server/docs/factory-format.md` (`#worker-field-names`):

- Move `agents/<name>/agent.md` to `workers/<name>/worker.md` (and move any worker-local files under `agents/<name>/` to `workers/<name>/`). Remove the empty `agents/` directory.
- In `factory.yaml`: replace `agentDefaults:` with `workerDefaults:`.
- In `workers/<name>/worker.md` frontmatter: replace `agentType:` with `workerRole:`. Keep the role value unchanged (for example `FOREMAN`, `IMPLEMENT`, `REVIEW`, `CUSTOM`).
- In `automations/<name>/automation.md` and `automations/<name>.md` frontmatter: replace `agent:` with `worker:` where present.
- In `scorers/<name>/scorer.md` frontmatter: replace `agents:` with `workers:` where present.
- In `benchmarks/<suite>/suite.yaml`: replace `agent:` with `worker:` and configuration `agents:` / `agent:` with `workers:` / `worker:` where present.
- Preserve every worker directory name, trigger, filter, routing rule, model, harness, compute/runner setting, integration, secret, MCP server, and human gate.
- Keep `schemaVersion: v1alpha1` in every `factory.yaml`.
- Update each migrated example's `README.md` to reference `workers/<name>/worker.md`, `workerDefaults`, and `workerRole` instead of `agents/<name>/agent.md`, `agentDefaults`, and `agentType`.
- Keep literal interface names intact: `agent_session_created`, `agent session` (Linear/Jira product term), and `Warp Agent`.

#### Audit of existing `workers/` examples (8 examples)

Inspect all 8 existing `workers/` examples (`examples/blueprint-linear`, `examples/blueprint-revision-loop`, `examples/blueprint-human-gate`, `examples/sdlc-issue-to-pr`, `examples/multi-harness`, `examples/monorepo-product`, `examples/related-services`, `examples/product-change-implementation`):

- Confirm zero occurrences of `agentDefaults`, `agentType`, automation `agent:`, scorer `agents:`, or benchmark `agent:`/`agents:`.
- Leave `examples/sdlc-issue-to-pr/README.md:10` (`../warp-default-agents`) for PR 2 so PR 1 has no dangling link.

### PR 2: `warp-default-blueprint` snapshot, verification script, conventions, and docs

#### Canonical source and pinned composition

Generate the new `warp-default-blueprint` directory under `examples/` from `warp-server` at commit `92fa2019b97ca9d90d368216e84fb7f22971f77f` (identical under `logic/factorysource/defaults/` to `a5a447617f`):

- Source files in `warp-server`:
  - `logic/factorysource/defaults/blueprint.go` (`SeedBlueprint`, `SeedBlueprintRoster`)
  - `logic/factorysource/defaults/seeds.go` (seed model constants: `foremanSeedModel`, `implementSeedModel`, `triageSeedModel`)
  - `logic/factorysource/defaults/prompts.go` (`integrationSkillAppendix`, `renderAgentPrompt`)
  - `logic/factorysource/defaults/blueprint/workers/{foreman,worker,researcher}.md`
  - `logic/factorysource/defaults/blueprint/stages/{research,triage,spec,implement,review}.md`
  - `logic/factorysource/defaults/skills.go` (`SelectBlueprintSeedSkillFiles`) and `logic/factorysource/defaults/skills/**`
  - `logic/factorysource/defaults/automations.go` (`SeedAutomations`, `StageBoundSeedAutomation`) and `logic/factorysource/defaults/automations/**` + `blueprint/automations/**`
  - `logic/factorysource/defaults/scorers.go` (`SeedBlueprintScorers`, `SeedScorerModel`) and `logic/factorysource/defaults/scorers/**` + `blueprint/scorers/**`
  - `logic/factory_source_export.go` (`BuildDefaultFactorySource`) and `logic/factory_source_export_blueprint_test.go`
- Pinned integration composition:
  - Code forge: GitHub (`repositories: [{owner: acme, name: api-service}]`, `githubMCPEnabled: true`)
  - Tracker: Linear (`integrations: [{type: linear}, {type: slack}]`)
  - Team communications: Slack
  - Alias: `Warp Defaults` (or the normalized alias used in the GitHub automation filters; document it in the README checklist)

#### Directory layout and worker naming

Use short worker slugs consistent with every other example in this repository:

- `workers/foreman/worker.md` (`workerRole: FOREMAN`, model `gpt-6-1-sol-high`)
- `workers/task-worker/worker.md` (no `workerRole` or `workerRole: CUSTOM` per server export; model `gpt-6-1-sol-high`)
- `workers/researcher/worker.md` (no `workerRole` or `workerRole: CUSTOM` per server export; model `gpt-6-1-sol-low`)

Each `worker.md` carries the exact description, model, and rendered prompt (template + `integrationSkillAppendix`) from `SeedBlueprintRoster` for GitHub + Linear + Slack.

#### Blueprint in `factory.yaml` (inline stage prompts)

The vendored `scripts/validate_factory_files.py` and the current bundled validator do not upload `stages/*.md`. Therefore:

- Declare the top-level `blueprint:` block inline in `factory.yaml` with `schemaVersion: v1alpha1` and `workerDefaults:`.
- Set `profile:` values to the short slugs (`foreman`, `task-worker`, `researcher`).
- Preserve every stage (`research`, `work`, and nested `triage`, `spec`, `implement`, `review`), `description`, `inputs`, `outputs`, `start` edges, `to` edges, and `loopIns` (`scoping`, `approval`, `handoff`) verbatim from `SeedBlueprint`.
- Place each leaf stage's exact text from `blueprint/stages/<stage>.md` in its inline `prompt:` field instead of `promptFile: stages/<stage>.md`.
- Do not commit `stages/*.md` files.

#### Full seeded resources included

Include the full `BuildDefaultFactorySource` output for GitHub + Linear + Slack, with scorer `workers:` references mapped to the short slugs (`task-worker`, `foreman`):

- `runners/linux-standard.yaml`: 4 vCPUs, 8 GB memory, `ubuntu:24.04`.
- `skills/` (7 directories from `SelectBlueprintSeedSkillFiles` with `GitHubMCPEnabled: true`):
  - Shared: `code-quality`, `code-review`, `pre-work-checks`, `ui-verification`
  - Integration-dependent: `github` (including executable `skills/github/scripts/resolve-threads`), `linear`, `slack`
- `automations/` (from `SeedAutomations` with `SeedVariantBlueprint`):
  - GitHub: `GitHub mentions and assignments`, `GitHub PR closed or merged`, `GitHub PR labeled` (`stage: review`), `GitHub issue labeled`, `GitHub PR review submitted` (`stage: implement`)
  - Slack: `Slack DMs`, `Slack app mentions`
  - Linear: `Linear agent sessions` (using a clear placeholder team such as `your-linear-team` if `teams:`/`team_ids:` is required by the schema; list it in the README checklist)
- `scorers/` (6 scorers from `SeedBlueprintScorers`):
  - `Code Quality` (`stages: [implement]`)
  - `Efficiency`, `Task Compliance`, `Procedure Compliance`, `Verbosity`, `Stage Transition Compliance` (`workers: [task-worker, foreman]`)

#### Example `README.md`

Document the following in the new `warp-default-blueprint` `README.md`:

- Source `warp-server` commit (`92fa2019b97ca9d90d368216e84fb7f22971f77f`) and date.
- The 3 workers (`foreman`, `task-worker`, `researcher`), their models and descriptions, and the note that Warp setup names them `"<Factory name> Foreman"`, `"<Factory name> Task-Worker"`, and `"<Factory name> Researcher"`.
- The blueprint structure: foreman routes bounded questions to `research` and change requests to `work` (`triage`, `spec`, `implement`, `review`), with `scoping`, `approval`, and `handoff` human gates.
- Note that stage prompts are inlined in `factory.yaml` because `scripts/validate_factory_files.py` does not yet upload `stages/*.md`.
- Explicit inventory of integration-dependent resources included (GitHub, Linear, Slack skills and automations) vs shared resources (`code-quality`, `code-review`, `pre-work-checks`, `ui-verification`, 6 scorers, `linux-standard` runner).
- A "Customize the example" checklist naming every placeholder (`acme/api-service`, alias, Linear team placeholder if present, connected integrations, and adjusting `## Selected integration skills` if changing integrations).

#### Verification script (`scripts/verify_default_blueprint.py`)

Rename `scripts/verify_default_agents.py` -> `scripts/verify_default_blueprint.py` and `scripts/test_verify_default_agents.py` -> `scripts/test_verify_default_blueprint.py`:

- Set `PINNED_REF = "92fa2019b97ca9d90d368216e84fb7f22971f77f"`.
- Default `--example` path to `examples/` + `warp-default-blueprint`.
- Verify against `warp-server` (local `--warp-server` with strict HEAD==ref verification, or `--ref` via `gh api`):
  - All 3 workers in `workers/{foreman,task-worker,researcher}/worker.md`: `workerRole` (FOREMAN for `foreman`, absent or CUSTOM for `task-worker`/`researcher`), `description`, `model`, and prompt body (`blueprint/workers/<file>.md` + rendered `integrationSkillAppendix`).
  - Parsed `blueprint:` in `factory.yaml` against `SeedBlueprint` structure (stage names, descriptions, profiles mapped to short slugs, inputs, outputs, `start` edges, `to` edges, `loopIns`, and exact inline stage prompts matching `blueprint/stages/*.md`).
  - Seeded `skills/` files (byte-for-byte match against `logic/factorysource/defaults/skills/` for the 7 selected directories, including executable bit on `github/scripts/resolve-threads`).
  - Seeded `scorers/` rubrics, labels, thresholds, sampling rates, models, and targets (`stages: [implement]` or `workers: [task-worker, foreman]`).
  - Seeded `automations/` stage bindings (`GitHub PR labeled` -> `review`, `GitHub PR review submitted` -> `implement`) and prompt bodies.
- Preserve exit codes: `0` match, `1` diverged, `2` source unavailable (`NOT VERIFIED`).
- Update `scripts/test_verify_default_blueprint.py` with offline fixture tests covering: matching checkout passes, diverged worker/blueprint/stage-prompt/skill/scorer fails with exit 1, wrong-commit checkout returns exit 2, non-git directory returns exit 2.
- Update `.github/workflows/validate.yml:58` to run `python3 scripts/test_verify_default_blueprint.py -v`.

#### Convention checker and documentation updates

- `scripts/check_conventions.py`:
  - Add `"warp-default-blueprint"` to `BLUEPRINT_EXAMPLES`.
  - Exempt verbatim upstream-copied files under `warp-default-blueprint` (its `factory.yaml`, `workers/`, `skills/`, `automations/`, `scorers/`) from terminology checks while keeping `README.md` checked by terminology rules and keeping structure checks active on all files.
  - Exclude `specs/` from `check_example_links` so historical specs referencing removed examples (such as `specs/pr14-leftovers-polish/SPEC.md` referencing `examples/warp-default-agents`) do not fail link checks.
  - Add regression tests in `scripts/test_check_conventions.py` for the `specs/` link-check exclusion and the `warp-default-blueprint` vendored terminology exemption (verifying `README.md` is still checked).
- Update `README.md`: replace the `examples/warp-default-agents` bullet with `warp-default-blueprint`, and update any migrated example descriptions that still refer to legacy `agents/` layout where appropriate.
- Update `CONTRIBUTING.md`: replace references to `examples/warp-default-agents`, the five default agents, and `scripts/verify_default_agents.py` with `warp-default-blueprint`, the default blueprint (foreman, task worker, researcher), and `scripts/verify_default_blueprint.py`.
- Update `examples/sdlc-issue-to-pr/README.md:10` to link `../warp-default-blueprint`.

## Decisions

1. **Two-PR split (legacy migration vs default blueprint replacement)**
   - *Options*: (a) Single monolithic PR; (b) Two PRs — PR 1 for migrating the 10 legacy examples + auditing the 8 existing `workers/` examples, PR 2 for replacing `examples/warp-default-agents` with `warp-default-blueprint`, renaming/updating the verification script, conventions, and docs; (c) Three or more PRs.
   - *Choice*: Option (b). Each PR covers one cohesive concern, is straightforward to review, and stays independently green in CI without temporary workarounds.
2. **Full `BuildDefaultFactorySource` scope for `warp-default-blueprint`**
   - *Options*: (a) Full export for GitHub + Linear + Slack (workers, inline blueprint, runner, 7 seeded skills, seeded automations, 6 seeded scorers); (b) Minimal snapshot (workers + inline blueprint + runner only).
   - *Choice*: Option (a), chosen by the requester ("full scope blueprints"). Shows readers the complete default factory Warp ships.
3. **Short worker directory slugs**
   - *Options*: (a) Short slugs (`foreman`, `task-worker`, `researcher`); (b) Prefixed names (`"<Factory name> Foreman"`, `"<Factory name> Task-Worker"`, `"<Factory name> Researcher"`).
   - *Choice*: Option (a), chosen by the requester ("let's do short slugs"). Matches every other example in the repository and avoids spaces in directory paths while documenting wizard naming in `README.md`.
4. **Inline stage prompts in `factory.yaml`**
   - *Options*: (a) Commit `stages/*.md` and patch the vendored validator; (b) Inline stage prompts in `factory.yaml` using the exact seeded text.
   - *Choice*: Option (b). Neither the vendored `scripts/validate_factory_files.py` nor the current bundled validator uploads `stages/*.md`, and `CONTRIBUTING.md` forbids hand-editing `scripts/validate_factory_files.py`.
5. **Rename verification script to `scripts/verify_default_blueprint.py`**
   - *Options*: (a) Keep `scripts/verify_default_agents.py`; (b) Rename to `scripts/verify_default_blueprint.py` and `scripts/test_verify_default_blueprint.py`.
   - *Choice*: Option (b), chosen by the requester ("let's do verify_default_blueprint").

## Assumptions

- **Assumption**: `warp-server` commit `92fa2019b97ca9d90d368216e84fb7f22971f77f` (current `develop` HEAD in the workspace) is the pinned source commit; its `logic/factorysource/defaults/` tree is byte-identical to `a5a447617f`.
- **Assumption**: `examples/warp-default-agents` is deleted in PR 2 rather than kept alongside `warp-default-blueprint`.
- **Assumption**: PyYAML (`yaml`) is available in the CI and local Python environment for parsing `factory.yaml` in `scripts/verify_default_blueprint.py` (or the script parses YAML without extra third-party installs if PyYAML is absent; check during implementation).
- **Assumption**: Live GitHub-backed apply verification against a Warp team is not performed in this sandbox; both PR descriptions will explicitly report apply checks as unverified.

## Out of scope

- Bumping `schemaVersion` past `v1alpha1`.
- Hand-editing `scripts/validate_factory_files.py` to add `stages/*.md` support.
- Migrating `examples/github-skill/skills/github/SKILL.md` (it is a documented historical snapshot).
- Rewriting historical specs under `specs/` (only excluded from `check_example_links`).

## Validation criteria

### PR 1 checks

- Every migrated example under `examples/` passes the server parser:
  ```bash
  for ex in examples/*/; do python3 scripts/validate_factory_files.py "$ex" || exit 1; done
  ```
- No legacy `agents/` directory or legacy YAML field aliases (`agentDefaults`, `agentType`, automation `agent:`, scorer `agents:`, benchmark `agent:`/`agents:`) remain in any example except `examples/warp-default-agents` (which is replaced in PR 2).
- Repository conventions pass:
  ```bash
  python3 scripts/check_conventions.py
  ```
- All helper unit tests pass:
  ```bash
  python3 scripts/test_verify_default_agents.py -v
  python3 scripts/test_check_conventions.py -v
  python3 scripts/test_validate_factory_files.py -v
  ```

### PR 2 checks

- Every example under `examples/` (including `warp-default-blueprint`) passes the server parser with exit code `0`:
  ```bash
  for ex in examples/*/; do python3 scripts/validate_factory_files.py "$ex" || exit 1; done
  ```
- Zero legacy `agents/` directories or legacy YAML field aliases remain anywhere under `examples/`.
- `scripts/verify_default_blueprint.py` exits `0` against the pinned `warp-server` checkout:
  ```bash
  python3 scripts/verify_default_blueprint.py --warp-server /workspace/warp-server --ref 92fa2019b97ca9d90d368216e84fb7f22971f77f
  ```
- Repository conventions pass:
  ```bash
  python3 scripts/check_conventions.py
  ```
- All helper unit tests pass:
  ```bash
  python3 scripts/test_verify_default_blueprint.py -v
  python3 scripts/test_check_conventions.py -v
  python3 scripts/test_validate_factory_files.py -v
  ```
- PR summary reports: migrated example list, pinned `warp-server` commit, checks that passed, and that live apply checks remain unverified.
