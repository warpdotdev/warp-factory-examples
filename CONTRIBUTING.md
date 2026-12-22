# Contributing

## Ground rules for examples

- Each example is either:
  - A complete, independently registerable **factory root**: one `factory.yaml`,
    and either a shared blueprint (`blueprint.extends: warp/core@^1` or
    `<alias>/<name>`, which may omit local `workers/` when inherited workers
    suffice) or local workers under `workers/` (or legacy `agents/`) with
    exactly one `FOREMAN` (`workerRole: FOREMAN`,
    `extends: warp/core/foreman@^1`, or legacy `agentType: FOREMAN` / `MAIN`).
    Do not combine `workers/` and `agents/` in the same factory.
  - A complete **shared-component source package** (such as
    `examples/shared-components-source`): a `warp-factory-component-exports.yaml`
    manifest with exported component directories (`blueprints/`, `workers/`,
    `settings/`, `runners/`, `automations/`, `scorers/`, `routers/`, `skills/`)
    and no `factory.yaml`. Examples that define multi-stage routing or human gates
  either extend a published shared blueprint or declare an inline `blueprint`
  in `factory.yaml`. For exact `v1alpha1` fields,
  see the [Warp Factories definition reference](https://docs.warp.dev/factories/factory-as-code/).
  For the portable specification behind the format (`v1alpha1` examples are not
  directly interchangeable with `0.1` documents), see the
  [Open Factory Spec](https://github.com/warpdotdev/open-factory-spec/blob/main/SPEC.md).
- Every factory root (`factory.yaml`) must pass
  `scripts/validate_factory_files.py` against `warp-server`'s `v1alpha1`
  parser. The validator defers state-dependent checks (model IDs, secret names,
  environment IDs, runner availability, integration availability, and external
  shared-source resolution unless `--factory-uid` with `WARP_API_KEY` is
  supplied) to the apply path, so passing does not mean the tree applies as
  committed.
- Shared-component source packages (`warp-factory-component-exports.yaml`, no
  `factory.yaml`) are not factory roots and are validated by
  `scripts/check_conventions.py` (manifest schema, bundle members, exported
  paths, settings restrictions, and internal references).
- Use real Warp Agent model IDs and harness model names only. Do not commit
  fake MCP server IDs, environment IDs, or cloud provider values in YAML;
  show those fields in README snippets instead. Managed secret names and
  self-hosted worker IDs may appear only when the example's README tells
  the reader to create them first.
- Placeholders are `acme/*` repositories by default. A placeholder outside
  that list is allowed only when it cannot be mistaken for a working value
  (e.g. a name like `your-intake-channel`) and the example README's
  "Customize the example" checklist names it directly. Every placeholder,
  and every other prerequisite the committed files cannot satisfy on their own
  (connecting an integration, creating a secret, resolving a Linear team
  name), must appear in that checklist.
- Keep prompts short and pedagogical. Teach the shape of a good stage prompt
  (role, non-responsibilities, input, output, procedure) rather than
  shipping a production prompt library.
- One concept per example. If a new example mostly repeats an existing one,
  extend the existing README instead.
<!-- terminology-allow-begin -->
- Match the product's terminology; the
  [Warp Factories documentation](https://docs.warp.dev/factories/) is the source of truth.
  - The default blueprint Warp creates defines a foreman, a task worker, and a
    researcher. Describe their configured responsibilities, not an AI team,
    workforce, or set of teammates. Retain shipped role names.
  - The built-in harness is **the Warp Agent harness**. The name "Oz"
    appears only as the `oz` CLI binary in shell commands and the literal
    `type: oz` schema value in YAML. Do not use it in prose.
  - **Warp Factories** is the infrastructure platform and is always written
    in full. An individual **factory** is a lowercase common noun describing
    the workflows a customer configures, not a team of agents. Verbatim product
    strings are quoted as they ship even when they break the rule (the
    setup wizard renders "<Factory name> Foreman").
  - **Factory Blueprints** is the feature name; use lowercase `blueprint` or
    `blueprints` for individual definitions once context is clear.
  - **Factory Workers** is the feature name; use lowercase `worker` or
    `workers` when describing files under `workers/` and `workerDefaults`.
  - **Factory Components** is the capitalized product name and takes plural
    agreement ("Factory Components give," "are," "provide"). Use natural
    "Warp-hosted" vs. "hosting your own" framing (see
    [Using Factory Components](https://docs.warp.dev/factories/shared-components/)
    and
    [Hosting your own Factory Components](https://docs.warp.dev/factories/shared-components/hosting-your-own/));
    keep individual component kinds (`blueprint`, `worker`, `runner`, `router`,
    `settings`, `scorer`, `automation`, `skill`) lowercase.
  - Files copied verbatim from elsewhere are exempt; see below.
<!-- terminology-allow-end -->

For copy changes, read the docs repository's
[positioning guidance](https://github.com/warpdotdev/docs/blob/main/.agents/rules/warp-positioning.md),
[glossary](https://github.com/warpdotdev/docs/blob/main/.agents/references/terminology.md),
and [writing guide](https://github.com/warpdotdev/docs/blob/main/AGENTS.md).
These govern framing, names, and voice; this repository owns its file format
and validation. Do not copy docs-site MDX conventions into examples or use
positioning as evidence of shipped behavior.

Keep generic agents and default roles lowercase and unbolded in prose and
list lead terms. Preserve proper feature names and literal interface spelling.
Quote non-clickable field labels; keep bold for clickable UI controls and
feature-list lead terms that are not agent names or field labels.

## Before opening a PR

Validate every factory root (`factory.yaml`) against the server parser, mirroring
CI's separate paths (shared-component source packages with
`warp-factory-component-exports.yaml` are validated by `check_conventions.py`;
examples with `imports/<alias>.yaml` are deferred on `app.warp.dev` until
`app.warp.dev` advertises `import.schema.json` in `v1alpha1`, and can be checked
locally against `staging.warp.dev` when reachable):

```bash
prod_has_imports=$(curl -sf https://app.warp.dev/api/v1/factory-files/schemas/v1alpha1 \
  | python3 -c 'import json,sys; print("yes" if "import.schema.json" in json.load(sys.stdin).get("documents",{}) else "no")')
status=0
for ex in examples/*/; do
  [ -f "${ex}factory.yaml" ] || continue
  if [ -d "${ex}imports" ] && [ "$prod_has_imports" != "yes" ]; then
    echo "Deferring prod parser check for $ex until app.warp.dev advertises import.schema.json"
    continue
  fi
  python3 scripts/validate_factory_files.py "$ex" || status=1
done
test "$status" -eq 0
```

Install the helper script dependencies and check the repository conventions
(including shared-component source packages):

```bash
python3 -m pip install -r scripts/requirements.txt
python3 scripts/check_conventions.py
```

This checks the ground rules a script can check: unnumbered example
directories and README headings, runner references, scorer worker/agent
names, one foreman per example, `blueprint:` and `workers/` declarations on
blueprint examples, `examples/` links, and the terminology rules. Prose that
must name a banned term can fence itself off with
`<!-- terminology-allow-begin -->` / `<!-- terminology-allow-end -->`.

CI runs both checks on every PR. CI also fails when the server's schema
version moves past `v1alpha1`; that means the examples need a version-bump
PR, not a workaround.

`scripts/validate_factory_files.py` is a copy of the validator bundled with
Warp's `factory-files` skill. Update it by re-copying it from a current
Warp build, not by editing it here.

## Optional: confirm an example applies

If your Warp team can register a GitHub-backed definition, copy the example
into a real repository, work through its "Customize the example" checklist,
register a factory pointing at it, and fire a cheap trigger. Not required
to open a PR; note in the PR description whether you did it.
