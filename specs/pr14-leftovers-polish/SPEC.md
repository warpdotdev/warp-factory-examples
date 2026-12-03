# Close PR #14 and polish remaining consistency leftovers

## Summary
Close the superseded draft PR #14 (`factory/repository-blueprint-examples`) and land one small polish and consistency PR on `main`. Most of PR #14's non-exercise changes already landed through PRs #17, #18 (incorporating #19), #21, #22, and #23, and the disposable-fork exercises were dropped when PR #20 closed. This work finishes the remaining consistency leftovers without adding exercises or migrating the remaining `agents/` examples.

## Technical design

### 1. Close superseded draft PR #14
- Post one concise closing comment on `warpdotdev/warp-factory-examples#14` explaining that its non-exercise changes already landed in #17, #18, #21, #22, and #23, the disposable-fork exercises were dropped in #20, and the remaining consistency polish is tracked in this PR.
- Close PR #14 via `gh pr close 14 --repo warpdotdev/warp-factory-examples`. Do not delete or rewrite merged history.

### 2. Remove legacy numeric H1 prefixes from 11 example READMEs
PR #17 removed numeric directory prefixes (`00-` through `26-`), and the 8 blueprint examples already use unnumbered H1 headings. Update line 1 of the remaining 11 example READMEs to match:

- `examples/warp-default-agents/README.md:1`: `# 00: Warp's default agents` → `# Warp's default agents`
- `examples/single-repo-quickstart/README.md:1`: `# 01: Single-repo quickstart` → `# Single-repo quickstart`
- `examples/code-review-only/README.md:1`: `# 04: Code review only` → `# Code review only`
- `examples/ui-verification/README.md:1`: `# 05: UI verification` → `# UI verification`
- `examples/common-automations/README.md:1`: `# 06: Common automations` → `# Common automations`
- `examples/self-hosted-worker/README.md:1`: `# 07: Self-hosted worker` → `# Self-hosted worker`
- `examples/slack-to-pr/README.md:1`: `# 08: Slack to pull request` → `# Slack to pull request`
- `examples/github-skill/README.md:1`: `# 09: Version a GitHub skill` → `# Version a GitHub skill`
- `examples/linear-to-pr/README.md:1`: `# 10: Linear to pull request` → `# Linear to pull request`
- `examples/jira-to-pr/README.md:1`: `# 11: Jira to pull request` → `# Jira to pull request`
- `examples/github-assigned-issue/README.md:1`: `# 12: GitHub assigned issue` → `# GitHub assigned issue`

### 3. Add `sdlc-issue-to-pr` cross-link to 5 single-stage intake READMEs
Append the following two-line cross-link at the end of each single-stage intake README so readers can find the full multi-stage blueprint workflow:

```markdown
For triage, committed-spec approval, and independent review of revisions, see
[`sdlc-issue-to-pr`](../sdlc-issue-to-pr).
```

Target files:
- `examples/single-repo-quickstart/README.md`
- `examples/slack-to-pr/README.md`
- `examples/linear-to-pr/README.md`
- `examples/jira-to-pr/README.md`
- `examples/github-assigned-issue/README.md`

### 4. Enforce consistency checks in `scripts/check_conventions.py` and update docs
Update `scripts/check_conventions.py`:
- Generalize the directory numeric-prefix check (`scripts/check_conventions.py:97`) from `r"^[0-9]{2}-"` to `r"^[0-9]+-"`.
- Add a check in `check_structure` that rejects numeric-prefixed H1 headings (`r"^#\s+[0-9]+:"`) on line 1 (or any top-level H1) of `examples/<name>/README.md`.
- Define `BLUEPRINT_EXAMPLES` covering the 8 blueprint examples:
  ```python
  BLUEPRINT_EXAMPLES = {
      "blueprint-linear",
      "blueprint-revision-loop",
      "blueprint-human-gate",
      "sdlc-issue-to-pr",
      "multi-harness",
      "monorepo-product",
      "related-services",
      "product-change-implementation",
  }
  ```
- In `check_structure`, verify that every directory in `BLUEPRINT_EXAMPLES`:
  - declares a top-level `blueprint:` key in `factory.yaml` (`re.search(r"^blueprint:\s*$", text, re.M)` or `re.search(r"^blueprint:", text, re.M)`), and
  - uses `workers/` rather than legacy `agents/`.
- Update the module docstring (`scripts/check_conventions.py:9-15`) so it mentions `workers:`/`agents:` scorer entries, blueprint example checks, unnumbered README H1s, and "directory rename" instead of "renumbering".

Update `scripts/test_check_conventions.py`:
- Add unit tests proving:
  1. A numeric-prefixed H1 heading in `examples/<name>/README.md` is caught.
  2. A `BLUEPRINT_EXAMPLES` entry missing a top-level `blueprint:` block in `factory.yaml` is caught.
  3. A `BLUEPRINT_EXAMPLES` entry using legacy `agents/` instead of `workers/` is caught.

Update `CONTRIBUTING.md:80-83`:
- Update the summary of `scripts/check_conventions.py` checks to include unnumbered example README headings and required `blueprint:` declarations on blueprint examples.

## Decisions

### Single leftovers PR instead of splitting PR #14 again
- **Option A (chosen):** Close PR #14 and land one small leftovers PR on `main`.
  - Advantages: PRs #17, #18, #21, #22, and #23 already delivered the split cleanly on `main`; avoids duplicating merged work or resolving 155-file conflicts.
  - Disadvantages: PR #14 closes unmerged.
- **Option B (rejected):** Rebase and split PR #14 directly.
  - Advantages: Reuses PR #14's branch history.
  - Disadvantages: Conflicts across 68 files with `main` and reintroduces legacy `agents/` paths, stale pinned SHAs, draft caveats, and dropped exercises.

### Keep the remaining 11 non-blueprint examples on `agents/` for now
- **Option A (chosen):** Leave the 11 non-blueprint examples on their current `agents/` layout in this PR.
  - Advantages: Keeps the diff small, focused, and easy to review; avoids touching `examples/warp-default-agents` (which is pinned to the product's default-agent snapshot checked by `scripts/verify_default_agents.py`).
  - Disadvantages: The repository continues to contain both `workers/` (8 blueprint examples) and legacy `agents/` (11 single-agent/intake examples) until a dedicated migration PR.
- **Option B (rejected):** Migrate all remaining 11 examples to `workers/` in this PR.
  - Advantages: Full layout uniformity in one pass.
  - Disadvantages: Large diff across 11 examples and breaks the pinned `warp-default-agents` verification unless upstream defaults change first.

## Assumptions
- **Assumption:** Removing the `# 00:` through `# 12:` H1 prefixes, adding the 5 `sdlc-issue-to-pr` cross-links, and adding the `check_conventions.py` checks are all wanted in the single leftovers PR (the requester confirmed closing PR #14 and making one small polish and consistency leftovers PR without excluding any of the three listed items).
- **Assumption:** PR #14 can be closed during implementation once this spec is approved, rather than waiting until the leftovers PR merges.
- **Assumption:** The committed spec file (`specs/pr14-leftovers-polish/SPEC.md`) stays on the branch as the durable reference during implementation and review, and is removed before merge only if requested in review.

## Out of scope
- Adding disposable-fork exercises or homework walkthroughs to any example README (explicitly excluded by the requester; dropped in closed PR #20).
- Migrating the 11 non-blueprint examples from `agents/` to `workers/`.
- Editing `scripts/validate_factory_files.py` or `examples/github-skill/skills/github/SKILL.md` (both are vendored upstream copies per `CONTRIBUTING.md`).
- Editing `examples/warp-default-agents/` agent definitions (pinned to upstream defaults).
- Modifying `warpdotdev/docs` (companion PR `warpdotdev/docs#1066` is already merged).

## Validation criteria
- `python3 scripts/check_conventions.py` exits 0 with `Conventions OK: structure, example links, and terminology.`
- `python3 -m unittest discover -s scripts -p 'test_*.py' -v` exits 0 with all existing tests plus the 3 new `test_check_conventions.py` tests passing.
- `for ex in examples/*/; do python3 scripts/validate_factory_files.py "$ex" || exit 1; done` exits 0 for all 19 example directories.
- `git grep -nE '^# [0-9]+:' -- 'examples/*/README.md'` returns no matches.
- `git grep -n '\.\./sdlc-issue-to-pr' -- examples/single-repo-quickstart/README.md examples/slack-to-pr/README.md examples/linear-to-pr/README.md examples/jira-to-pr/README.md examples/github-assigned-issue/README.md` returns 5 matches (one per intake README).
- `GH_PAGER=cat gh pr view 14 --repo warpdotdev/warp-factory-examples --json state -q .state` returns `CLOSED`, and PR #14 carries a closing comment linking to #17, #18, #21, #22, #23, and the new leftovers PR.
- `git diff --check` exits 0 with no whitespace errors.
