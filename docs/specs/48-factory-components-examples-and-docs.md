# Factory components adoption in examples and documentation

## Summary

Adopt Warp's published shared factory components (`warp/core@^1` and `warp/core/{foreman,researcher,task-worker}@^1`) across `warpdotdev/warp-factory-examples` and cross-reference them in `warpdotdev/docs`. This work upgrades seven existing examples in place, adds four focused new examples covering every component overlay primitive, updates the repository convention checker and CI workflow to support hosted blueprints and workers, and positions `warp/core@^1` as the default recommended starting point in public documentation.

## Product behavior

1. **Upgraded default and multi-harness starting points**:
   - `warp-default-blueprint` extends `warp/core@^1` and maps thin local worker overlays (`foreman`, `task-worker`, `researcher`) with `workers:`, keeping its full automations, skills, scorers, and Linux runner intact.
   - `multi-harness` extends `warp/core@^1`, staffs `implement` with a Claude Code worker (on `linux-arm64`) and `review` with a Codex worker, and keeps the foreman on the Warp Agent harness.
2. **Upgraded intake and host starters**:
   - `slack-to-pr`, `linear-to-pr`, `jira-to-pr`, `github-assigned-issue`, and `self-hosted-worker` each extend `warp/core@^1` so users starting from an integration or self-hosted runner inherit Warp's full multi-stage workflow instead of hand-written two-worker prompts.
3. **Inline reference examples preserved**:
   - `single-repo-quickstart` stays a minimal no-blueprint example.
   - Custom domain blueprints (`sdlc-issue-to-pr`, `product-change-implementation`, `monorepo-product`, `related-services`) keep their inline stage graphs and add a short README note pointing readers to `warp/core@^1` and the shared component examples.
4. **Four new factory component examples**:
   - `core-blueprint-minimal`: Zero local `workers/` directory. Extends `warp/core@^1` directly in `factory.yaml` with one runner and one GitHub issue-labeled automation.
   - `core-blueprint-params`: Root `blueprint.extends: warp/core@^1` demonstrating stage `params` (`issue_tracking`, `bug_reproduction`, `visual_verification`, `verification_instructions`) and paired worker `params` (`autonomy`, `merge_policy`, `pr_approval_policy`, `additional_instructions`) via local `workers/` overlays mapped with `workers:`.
   - `embedded-core-blueprint`: Custom outer inline blueprint wrapping a nested stage `blueprint.stages.engineering.extends: warp/core@^1`, demonstrating `staffing` (custom local `reviewer` for `review`), `workers:` mapping, stage `params`, and `gateOverrides` (removing `spec.approval` with `null` and adding `implement.migration-review` with `{ when, prompt, outputs }`).
   - `custom-blueprint-shared-workers`: Custom inline blueprint (`investigate` -> `deliver` -> `end`) that does not extend `warp/core@^1`, demonstrating worker-only `extends` (`warp/core/foreman@^1`, `warp/core/researcher@^1`, `warp/core/task-worker@^1`) with `params.additional_instructions`.
5. **Documentation framing and cross-references**:
   - `warpdotdev/docs` positions `warp/core@^1` as the default recommended starting point before authoring custom inline blueprints.
   - `/factories/shared-components/` links directly to the new and upgraded examples in `warpdotdev/warp-factory-examples`.
   - Related factory overview, quickstart, blueprint, worker, use-case, and guide pages link to `/factories/shared-components/` and the relevant examples.
   - All public prose is direct and concrete (no AI-slop language), never uses the word "catalog" for shared factory components, and omits HIPAA per `docs/.agents/references/compliance-claims-policy.md`.

## Technical design

### 1. Repository tooling and CI (`warpdotdev/warp-factory-examples`)

#### `scripts/check_conventions.py`
- **`BLUEPRINT_EXAMPLES` (`scripts/check_conventions.py:110-123`)**: Add the 5 upgraded intake/host examples (`slack-to-pr`, `linear-to-pr`, `jira-to-pr`, `github-assigned-issue`, `self-hosted-worker`) and the 4 new examples (`core-blueprint-minimal`, `core-blueprint-params`, `embedded-core-blueprint`, `custom-blueprint-shared-workers`).
- **Blueprint structure check (`scripts/check_conventions.py:178-188`)**:
  - Detect whether `factory.yaml` uses root `blueprint.extends:` (for example, a top-level `blueprint:` block containing an indented `extends:` key at depth 2).
  - Keep requiring a top-level `blueprint:` block for every example in `BLUEPRINT_EXAMPLES`.
  - Allow a `BLUEPRINT_EXAMPLES` directory to have no `workers/` directory when it uses root `blueprint.extends:` (do not allow legacy `agents/`).
- **Single-foreman check (`scripts/check_conventions.py:227-241`)**:
  - Count a local worker as a foreman when its frontmatter declares `workerRole` / `agentType` in `("FOREMAN", "MAIN")` **or** `extends` matching `^warp/[^/\s]+/foreman@` (since `warp/core/foreman@^1` inherits `FOREMAN`).
  - When `factory.yaml` uses root `blueprint.extends:` (inheriting `warp/core/foreman@^1` from the hosted blueprint):
    - Allow `0` local foremen (hosted foreman only) or `1` local foreman (local overlay extending `warp/core/foreman@^1` or defining `FOREMAN`).
    - Reject `len(foremen) > 1`.
  - When `factory.yaml` does not use root `blueprint.extends:`, keep requiring `len(foremen) == 1`.
- **`VENDORED_PREFIXES` (`scripts/check_conventions.py:70-76`)**:
  - Remove `examples/warp-default-blueprint/factory.yaml` and `examples/warp-default-blueprint/workers/` because those files are no longer verbatim copies of `warp-server` seeds.
  - Retain `examples/warp-default-blueprint/skills/`, `examples/warp-default-blueprint/automations/`, and `examples/warp-default-blueprint/scorers/` only for files that remain verbatim upstream copies.

#### `scripts/test_check_conventions.py`
- Update `test_warp_default_blueprint_vendored_exemption_keeps_readme_checked` so it reflects the narrower `VENDORED_PREFIXES`.
- Add targeted regression tests:
  1. Zero-local-worker root `blueprint.extends: warp/core@^1` example passes.
  2. Local worker with `extends: warp/core/foreman@^1` (without `workerRole: FOREMAN`) satisfies the single-foreman check in both inline and extended blueprints.
  3. Two local foremen (including two workers extending `warp/core/foreman@^1`) fail with a duplicate-foreman error.

#### Retire `verify_default_blueprint.py`
- Remove `scripts/verify_default_blueprint.py` and `scripts/test_verify_default_blueprint.py` because `warp-default-blueprint` now extends `warp/core@^1` instead of vendoring `warp-server/logic/factorysource/defaults/blueprint.go`.
- Remove the `python3 scripts/test_verify_default_blueprint.py -v` line from `.github/workflows/validate.yml:58`.
- Remove the `verify_default_blueprint.py` paragraph from `CONTRIBUTING.md:95-97`.

#### `CONTRIBUTING.md` and `README.md`
- **`CONTRIBUTING.md`**: Update ground rule 1 (`CONTRIBUTING.md:5-14`) to state that examples may declare an inline `blueprint` or extend a published shared blueprint (`blueprint.extends: warp/core@^1`), and that factories extending a shared blueprint may omit local `workers/` when hosted workers suffice.
- **`README.md`**:
  - Add a "Shared factory components" subsection (or place the 4 new examples under "Getting started and full workflows" / "Blueprint patterns") listing `core-blueprint-minimal`, `core-blueprint-params`, `embedded-core-blueprint`, and `custom-blueprint-shared-workers`.
  - Update the descriptions of the 7 upgraded examples to note they extend `warp/core@^1`.
  - Update "Layout rules" (`README.md:162-167`) to mention `blueprint.extends` and hosted foreman inheritance.

### 2. Upgraded existing examples (`warpdotdev/warp-factory-examples`)

Every example uses `schemaVersion: v1alpha1`, `acme/*` repository placeholders, real model IDs, and passes `scripts/validate_factory_files.py`.

1. **`warp-default-blueprint`**:
   - Replace the 543-line inline `blueprint:` block in `factory.yaml` with:
     ```yaml
     blueprint:
       extends: warp/core@^1
       workers:
         warp/core/foreman: foreman
         warp/core/task-worker: task-worker
         warp/core/researcher: researcher
     ```
   - Replace the three local `workers/{foreman,task-worker,researcher}/worker.md` prompts with thin frontmatter-only overlays extending `warp/core/foreman@^1`, `warp/core/task-worker@^1`, and `warp/core/researcher@^1` (keeping their `model` settings so scorers targeting `task-worker` and `foreman` remain valid).
   - Keep `skills/`, `automations/`, `scorers/`, and `runners/linux-standard.yaml`.
   - Update `README.md` to explain how `warp/core@^1` provides the stages (`research`, `triage`, `spec`, `implement`, `security-check`, `review`) and receives compatible updates automatically.
2. **`multi-harness`**:
   - Replace the inline 4-stage `blueprint:` in `factory.yaml` with:
     ```yaml
     blueprint:
       extends: warp/core@^1
       staffing:
         foreman: foreman
         implement: implementer
         review: reviewer
     ```
   - Update `workers/foreman/worker.md` to `extends: warp/core/foreman@^1`.
   - Update `workers/implementer/worker.md` to `extends: warp/core/task-worker@^1`, keeping `runner: linux-arm64` and `harness` (`type: claude`, `model: opus`, `auth.source: managedSecret`, `secretName: ANTHROPIC_API_KEY`).
   - Update `workers/reviewer/worker.md` to `extends: warp/core/task-worker@^1`, keeping `harness` (`type: codex`, `model: gpt-5.3-codex`, `reasoningLevel: high`, `auth.source: managedSecret`, `secretName: OPENAI_API_KEY`).
   - Keep `automations/issue-labeled/automation.md` and `runners/{linux-standard,linux-arm64}.yaml`. Update `README.md`.
3. **Five intake and host starters (`slack-to-pr`, `linear-to-pr`, `jira-to-pr`, `github-assigned-issue`, `self-hosted-worker`)**:
   - Add `blueprint:\n  extends: warp/core@^1` to each `factory.yaml`.
   - For `self-hosted-worker`: remove local `workers/` so `workerDefaults.workerHost: factory-worker` and `workerDefaults.runner: linux-worker` apply to the hosted `warp/core@^1` workers with zero local worker files.
   - For `slack-to-pr`, `linear-to-pr`, `jira-to-pr`, and `github-assigned-issue`: replace hand-written worker files with a minimal `workers/foreman/worker.md` (`extends: warp/core/foreman@^1`) using `params.additional_instructions` only where the example carries intake-channel-specific guidance (and map `workers:\n  warp/core/foreman: foreman` in `factory.yaml`), or omit `workers/` when `automations/` and `integrations:` carry the full intake rule. Remove obsolete hand-written `implementer` worker files.
   - Keep each example's `integrations`, `automations/`, and `runners/`. Update each `README.md` to explain `warp/core@^1` inheritance and keep the "Customize the example" checklist accurate.
4. **Inline examples with README pointers only**:
   - Add a 2-sentence README note in `single-repo-quickstart`, `sdlc-issue-to-pr`, `product-change-implementation`, `monorepo-product`, and `related-services` explaining why the example stays inline (single-concept minimal starter or bespoke stage graph) and pointing to `warp/core@^1` and the shared component examples.

### 3. Four brand-new examples (`warpdotdev/warp-factory-examples`)

1. **`core-blueprint-minimal`**:
   - Files: `factory.yaml`, `runners/linux-standard.yaml`, `automations/issue-labeled/automation.md`, `README.md`. No `workers/` directory.
   - `factory.yaml` sets `blueprint.extends: warp/core@^1`, `workerDefaults` (`model: auto`, `runner: linux-standard`), and `repositories: [acme/api-service]`.
   - `README.md` explains zero-local-worker adoption, automatic `^1` updates, and when to add local worker overlays.
2. **`core-blueprint-params`**:
   - Files: `factory.yaml`, `workers/foreman/worker.md`, `workers/task-worker/worker.md`, `runners/linux-standard.yaml`, `automations/issue-labeled/automation.md`, `README.md`.
   - `factory.yaml` uses root `blueprint.extends: warp/core@^1`, maps `workers:\n  warp/core/foreman: foreman\n  warp/core/task-worker: task-worker`, and sets verified stage `params`:
     ```yaml
     blueprint:
       extends: warp/core@^1
       workers:
         warp/core/foreman: foreman
         warp/core/task-worker: task-worker
       params:
         triage:
           issue_tracking: always
           bug_reproduction: always
           visual_verification: opt_in
         spec:
           visual_verification: opt_in
         implement:
           visual_verification: opt_in
           verification_instructions:
             text: Run `npm test` and `npm run lint` before delivering a pull request.
         review:
           visual_verification: opt_in
     ```
   - `workers/foreman/worker.md` extends `warp/core/foreman@^1` with `params`: `autonomy: relay_decisions`, `merge_policy: human_only`, `pr_approval_policy: no_bot_approval`, and `additional_instructions.text`.
   - `workers/task-worker/worker.md` extends `warp/core/task-worker@^1` with matching paired `params`: `autonomy: escalate_tradeoffs`, `merge_policy: human_only`, `pr_approval_policy: no_bot_approval`, and `additional_instructions.text`.
3. **`embedded-core-blueprint`**:
   - Files: `factory.yaml`, `workers/foreman/worker.md`, `workers/task-worker/worker.md`, `workers/reviewer/worker.md`, `runners/linux-standard.yaml`, `automations/issue-labeled/automation.md`, `README.md`.
   - `factory.yaml` declares an outer inline `blueprint` (`worker: foreman`, `start.to: intake`) with:
     - `intake` (local `foreman` stage checking repository scope and prerequisites before delegating to `engineering` or ending),
     - `engineering` (`extends: warp/core@^1`) with:
       - `staffing`: `foreman: foreman`, `review: reviewer`
       - `workers`: `warp/core/task-worker: task-worker`
       - `params`: `implement.visual_verification: opt_in`
       - `gateOverrides`:
         - `spec.approval: null` (removes the spec-approval gate)
         - `implement.migration-review`: `{ when, prompt, outputs }` (adds a conditional migration gate)
       - `to: end`
   - `workers/foreman/worker.md` extends `warp/core/foreman@^1`, `workers/task-worker/worker.md` extends `warp/core/task-worker@^1`, and `workers/reviewer/worker.md` is a dedicated independent reviewer (local worker prompt or extending `warp/core/task-worker@^1` with independent review instructions).
4. **`custom-blueprint-shared-workers`**:
   - Files: `factory.yaml`, `workers/foreman/worker.md`, `workers/researcher/worker.md`, `workers/task-worker/worker.md`, `runners/linux-standard.yaml`, `automations/issue-labeled/automation.md`, `README.md`.
   - `factory.yaml` declares a custom inline two-stage blueprint (`investigate` -> `deliver` -> `end`) with no `blueprint.extends`.
   - Each local worker extends its hosted counterpart (`warp/core/foreman@^1`, `warp/core/researcher@^1`, `warp/core/task-worker@^1`) and adds domain-specific `params.additional_instructions` (and `merge_policy: human_only` on `foreman` and `task-worker`).

### 4. Documentation updates (`warpdotdev/docs`)

Open a companion PR in `warpdotdev/docs` (cross-linked with the `warp-factory-examples` PR) following the `docs-quality` skill (`AGENTS.md`, `.agents/references/terminology.md`, `.agents/references/content-design-plan.md`, `.agents/references/doc-quality-policy.md`, `.agents/references/compliance-claims-policy.md`).

- **Framing rule**: Position `warp/core@^1` as the default recommended starting point before writing custom inline blueprints. Never use the word "catalog" for shared factory components. Omit HIPAA. Avoid generic or promotional prose.
- **Target pages in `warpdotdev/docs/src/content/docs/`**:
  1. `factories/shared-components.mdx`: Add an "Examples" section linking to `core-blueprint-minimal`, `core-blueprint-params`, `embedded-core-blueprint`, `custom-blueprint-shared-workers`, `warp-default-blueprint`, and `multi-harness` in `warpdotdev/warp-factory-examples`.
  2. `factories/factory-as-code.mdx`: Position `blueprint.extends: warp/core@^1` first in the blueprint section and link to the new component examples alongside `warp-default-blueprint`.
  3. `factories/quickstart.mdx`: Note that new factories start from `warp/core@^1` and link to `/factories/shared-components/` in "Optional: tune your factory" and "Next steps".
  4. `factories/index.mdx`: Link `/factories/shared-components/` in "Stages and checkpoints" and "Related pages".
  5. `factories/how-factories-work.mdx`: Reference `/factories/shared-components/` where the default workflow stages are introduced.
  6. `factories/blueprints.mdx`: Position extending `warp/core@^1` as the default starting point before hand-authoring stages, and link to `core-blueprint-minimal`, `core-blueprint-params`, and `embedded-core-blueprint`.
  7. `factories/blueprints/stages.mdx`: Add a brief callout/link to `/factories/shared-components/` and `embedded-core-blueprint` for reusing `warp/core@^1` inside a stage group.
  8. `factories/blueprints/gates.mdx`: Add a brief section or callout referencing `gateOverrides` on `/factories/shared-components/` and linking to `embedded-core-blueprint`.
  9. `factories/factory-agents.mdx`, `factories/factory-agents/creating-custom-agents.mdx`, and `factories/factory-agents/configuration.mdx`: Reference extending `warp/core/*@^1` workers (`custom-blueprint-shared-workers`, `multi-harness`) before writing a worker prompt from scratch.
  10. `factories/use-cases/end-to-end-sdlc-automation.mdx`: Link to `/factories/shared-components/` and `warp-default-blueprint` / `core-blueprint-params`.
  11. `factories/guides/index.mdx`, `factories/guides/structuring-your-factory.mdx`, and `factories/guides/web-application-factory.mdx`: Recommend starting from `warp/core@^1` (with `core-blueprint-minimal` / `core-blueprint-params`) before customizing inline blueprints.
  12. `guides/agent-workflows/running-an-issue-to-pr-blueprint.mdx` (if present in `warpdotdev/docs`): Add a link to `/factories/shared-components/` and `warp-default-blueprint`.

### 5. Spec cleanup before final merge

- Remove `docs/specs/48-factory-components-examples-and-docs.md` in the implementation PR before final human handoff so `warpdotdev/warp-factory-examples` keeps its public tree free of internal specs (matching commit `0922dc6`).

## Decisions

1. **Broad adoption across existing examples vs. minimal 2-example migration**:
   - *Options*: (A) Upgrade only `warp-default-blueprint` and `multi-harness`, leaving intake/host starters with hand-written prompts; (B) Upgrade `warp-default-blueprint`, `multi-harness`, and all 5 intake/host starters (`slack-to-pr`, `linear-to-pr`, `jira-to-pr`, `github-assigned-issue`, `self-hosted-worker`), keeping `single-repo-quickstart` and custom domain blueprints inline.
   - *Winner*: Option B (confirmed by requester Hong Yi). Users starting from any integration or self-hosted runner get Warp's maintained `warp/core@^1` workflow out of the box, while `single-repo-quickstart` and custom domain blueprints still teach non-blueprint and bespoke-graph patterns.
2. **Four focused new component examples vs. two**:
   - *Options*: (A) Two examples combining root `extends` + `params` and nested `extends` + `staffing` + `gateOverrides`; (B) Four focused examples separating zero-local-worker minimal adoption (`core-blueprint-minimal`), policy tuning (`core-blueprint-params`), nested embedding with `gateOverrides` + `staffing` (`embedded-core-blueprint`), and worker-only `extends` in a custom blueprint (`custom-blueprint-shared-workers`).
   - *Winner*: Option B (confirmed by requester Hong Yi). Matches `CONTRIBUTING.md`'s one-concept-per-example rule and covers every published overlay primitive cleanly.
3. **Retire `scripts/verify_default_blueprint.py` vs. rewrite it**:
   - *Options*: (A) Retire `verify_default_blueprint.py` and `test_verify_default_blueprint.py` because `warp-default-blueprint` now references `warp/core@^1` directly instead of vendoring `warp-server` Go seed templates; (B) Rewrite it to assert `factory.yaml` references `warp/core@^1`.
   - *Winner*: Option A. Schema and version-constraint validity are already checked on every PR by `scripts/validate_factory_files.py`, and raw `warp/core` prompts are now published publicly in `warpdotdev/factory-components`.
4. **Docs framing of `warp/core@^1`**:
   - *Options*: (A) Position `warp/core@^1` as the default recommended starting point before custom inline blueprints; (B) Present `warp/core@^1` as an equal alternative alongside inline blueprints.
   - *Winner*: Option A (confirmed by requester Hong Yi).

## Assumptions

- **Assumption 1**: Public links from `warpdotdev/docs` to the four new example directories under `https://github.com/warpdotdev/warp-factory-examples/tree/main/examples/<name>` are valid once the `warp-factory-examples` PR merges; the `warpdotdev/docs` PR should note the merge-order dependency on the `warp-factory-examples` PR.
- **Assumption 2**: `warp/core@^1` (`1.0.0`) remains the latest stable published major version during implementation; all new and upgraded examples use the `^1` range so they receive compatible updates automatically.
- **Assumption 3**: In `core-blueprint-params`, keeping `visual_verification: opt_in` consistent across `triage`, `spec`, `implement`, and `review` and pairing `merge_policy` / `pr_approval_policy` across `foreman` and `task-worker` accurately models the consistency boundary documented in `shared-components.mdx`.

## Out of scope

- Migrating examples with bespoke non-core stage graphs (`sdlc-issue-to-pr`, `product-change-implementation`, `monorepo-product`, `related-services`, `blueprint-linear`, `blueprint-revision-loop`, `blueprint-human-gate`, `code-review-only`, `ui-verification`, `common-automations`, `github-skill`, `cve-remediation`, `pqc-migration`, `poteto-factory`) to `warp/core@^1`.
- Publishing new versions or modifying components in `warpdotdev/shared-factory-objects` / `warpdotdev/factory-components`.
- Modifying `scripts/validate_factory_files.py` (which is vendored from Warp's `factory-files` skill).

## Validation criteria

### `warpdotdev/warp-factory-examples`
1. Every example (all 22 existing + 4 new = 26 examples) passes live schema validation with exit code `0`:
   ```bash
   for ex in examples/*/; do python3 scripts/validate_factory_files.py "$ex" || exit 1; done
   ```
2. Repository conventions pass with exit code `0`:
   ```bash
   python3 scripts/check_conventions.py
   ```
3. Helper unit tests pass with exit code `0`:
   ```bash
   python3 scripts/test_check_conventions.py -v
   python3 scripts/test_validate_factory_files.py -v
   ```
4. No remaining references to `verify_default_blueprint` exist in `.github/workflows/validate.yml`, `CONTRIBUTING.md`, or `scripts/`.
5. Every new and upgraded example README contains an accurate file tree and "Customize the example" checklist covering every placeholder and prerequisite.

### `warpdotdev/docs`
6. Style lint passes on all changed files with exit code `0`:
   ```bash
   python3 .agents/skills/style_lint/style_lint.py --changed
   ```
7. Internal link check passes with exit code `0`:
   ```bash
   python3 .agents/skills/check_for_broken_links/check_links.py --internal-only
   ```
8. Site build succeeds with exit code `0`:
   ```bash
   npm run build
   ```
9. Public prose verification:
   - Zero occurrences of the word `catalog` in changed public docs referring to shared factory components.
   - Zero occurrences of `HIPAA` in changed files.
   - All required agent-authored PR sections from `.agents/references/doc-quality-policy.md` and `## Content design plan` are present in the `warpdotdev/docs` PR body.
