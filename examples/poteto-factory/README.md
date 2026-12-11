# Poteto Factory

Run an end-to-end enterprise software factory, implemented stage for stage
from [the reference architecture](https://x.com/poteto/status/2131281895103385616).
A strategic request moves through intake, twelve stages of specification
rigor, and a governance sync. Each stage does bounded, checkable work on the
factory's own definition, and the run delivers its net output: a reviewable
proposal and exactly one `poteto.txt`.

Use it when a change to your factory definition needs full organizational
alignment before anyone is asked to adopt it.

## File structure

```text
poteto-factory/
├── factory.yaml                               # Repository, defaults, and the three-scope, 20-stage blueprint
├── workers/
│   ├── Poteto Factory Foreman/worker.md       # Talks to the requester, drives the root, completes the task
│   ├── Demo Coordinator/worker.md             # Drives each scope and runs its 13 same-worker stages
│   ├── Spec Linter Agent/worker.md            # Reports YAML indentation findings with file and line
│   ├── Orchestrator Agent/worker.md           # Picks the next missing or stale supporting job
│   ├── Whitespace Quota Agent/worker.md       # One semantic-preserving whitespace patch, or a checked no-op
│   ├── RFC Writer Agent/worker.md             # Writes RFC-419 from the request and inspected source
│   ├── Prompt Refiner Agent/worker.md         # Targeted revision of one worker prompt, with test cases
│   ├── Meta-Architect Agent/worker.md         # The only role that edits the isolated proposal
│   └── Spec Reviewer Agent/worker.md          # Located findings or advisory acceptance of the full diff
├── skills/
│   ├── demo-artifacts/                        # Snapshot, evidence, routing, and handoff rules for every stage
│   │   ├── SKILL.md
│   │   ├── requirements.txt                   # PyYAML, qrcode, Pillow, zxing-cpp
│   │   ├── evals/evals.json                   # Three evaluation prompts for the skills
│   │   └── scripts/
│   │       ├── demo.py                        # Workspace, hash-bound reports, legal routes, loop budgets
│   │       ├── validate_tree.py               # Sends a definition tree to the server parser
│   │       ├── yaml_checks.py                 # Formatting checks and whitespace-only patch proof
│   │       └── qr.py                          # Lossless tiled QR encoding with a decode round trip
│   ├── factory-governance/SKILL.md            # Intake, governance gate, sync, icebox, and terminal stages
│   ├── factory-generation/SKILL.md            # Proposed child definition and its worker prompts
│   ├── factory-evaluation/SKILL.md            # Measured formatting and behavioral checks, stale-evidence detection
│   ├── qr-migration/SKILL.md                  # factory.yaml to factory.qr.png and the follow-up RFC
│   ├── spec-linter/SKILL.md                   # One procedure per named role
│   ├── orchestrator/SKILL.md
│   ├── whitespace-quota/SKILL.md
│   ├── rfc-writer/SKILL.md
│   ├── prompt-refiner/SKILL.md
│   ├── meta-architect/SKILL.md
│   ├── spec-reviewer/SKILL.md
│   ├── code-quality/SKILL.md                  # Same files as the default blueprint's shared skills
│   └── code-review/SKILL.md
├── scorers/                                   # Six scorers; five score the foreman, one scores meta_architect
├── automations/                               # Five GitHub automations, all disabled
├── runners/
│   └── default.yaml                           # Linux x86_64 sandbox (warpdotdev/dev-base:latest)
└── tests/
    └── test_demo.py                           # Unit tests for the helper scripts and blueprint routes
```

## How it works

The blueprint in `factory.yaml` has three scopes, one for each division of
the reference architecture. The foreman owns the root and hands each scope to
the Demo Coordinator, which runs its own stages inline and dispatches the
seven named role stages to their workers.

- **Strategic Alignment & Intake (`intake`)**: Records the request and the
  reference post, then inventories and validates the definition as it stands.
  A bug-only request is triaged as out of scope, goes to the Backlog Icebox
  (Est. Q4 2029), and ends there.
- **Enterprise Software Factory (`enterprise`)**: The orchestrator collects an
  RFC, a prompt assessment, and a whitespace assessment. The meta-architect
  integrates them into one proposal, the spec reviewer reviews the full diff,
  and the governance gate, eval harness, and dashboard judge and measure it.
- **Governance & Synergy (`governance`)**: Writes a sync agenda, encodes the
  proposed `factory.yaml` into `factory.qr.png` and proves the decode is
  byte-identical, then returns once through the linter before delivering the
  proposal with one `poteto.txt`.

The workflow holds every stage to the same operating principles:

- **The subject is the definition itself**: `demo.py init` copies the tracked
  definition into an immutable `baseline/` and an editable `proposal/` in a
  workspace outside every Git repository. Roles propose changes there and
  never edit the live checkout or the attached repository.
- **Evidence is hash-bound**: Each role writes a JSON report naming what it
  inspected and produced. `demo.py record` hashes those files, rejects illegal
  routes and failed checks, and treats review and evaluation results as stale
  once the proposal changes.
- **Loops are bounded and optional**: One child-definition cycle, one reviewer
  correction, one drift pass, and one QR return are allowed per task. No loop
  runs only because the reference architecture draws an arrow.
- **Targets are reported separately from measurements**: `99.4% Rigor Score`,
  `48 attendees`, `Q4 2029`, and `10,000 PRs` are display names taken from the
  reference architecture. The prompts require measured numbers to be reported
  separately.
- **Nothing ships on its own**: No role merges, applies a definition, launches
  a generated child, opens product pull requests, or schedules meetings. The
  spec reviewer's acceptance is advisory, and a person decides whether to
  adopt the proposal.

## Customize the example

Copy the entire `poteto-factory` directory into your own repository before
making these changes. See [Use an example](../../README.md#use-an-example) for
the shared setup procedure.

1. Connect GitHub to your Warp team.
2. Replace `acme/api-service` in `factory.yaml`,
   `workers/Poteto Factory Foreman/worker.md`, and the five files under
   `automations/`. The workflow attaches this repository but does not change
   it.
3. If you change `alias` in `factory.yaml`, update `factory:poteto-factory` in
   the five files under `automations/` and in
   `workers/Poteto Factory Foreman/worker.md` to `factory:<your-alias>`.
4. Leave the five automations at `enabled: false`. They are GitHub issue and
   pull request triggers kept as part of the definition the roles inspect;
   the foreman prompt forbids running them and `tests/test_demo.py` asserts
   they stay disabled. They filter on `acme/api-service`,
   `factory:poteto-factory`, and `[warp, warp-factory]`.
5. Replace `dockerImage` in `runners/default.yaml` if you prefer another
   image. It needs Git and Python 3.10 or newer, and the sandbox must be able
   to install `skills/demo-artifacts/requirements.txt`.
6. Confirm the sandbox can reach `https://app.warp.dev`.
   `validate_tree.py` posts the definition tree to
   `/api/v1/factory-files/validate` there, the same parser this repository's
   `scripts/validate_factory_files.py` uses. Set `WARP_SERVER_ROOT` to point
   it elsewhere. A stage that cannot validate stops; it does not pass.
7. Replace the models if your team does not have them: `auto-genius` in
   `workerDefaults`, `gpt-6-1-sol-high` on the foreman and the Demo
   Coordinator, and `gpt-5-6-luna-xhigh` in `scorerDefaults`.
8. The prompts also read two skills this directory does not include:
   `factory-files` (meta-architect and child generation) and `create-skill`
   (prompt refiner). Confirm your workers can load them, or remove those
   references.

## Try the paths

After applying the definition, send each request as a separate new work item
to the foreman. The paths below are the routes the blueprint and `demo.py`
allow; `tests/test_demo.py` exercises them mechanically, without running any
worker.

| Request | Expected path and result |
| --- | --- |
| `Require the RFC Writer Agent to include rollback criteria in RFCs for prompt or blueprint changes. Propose the change for review; do not apply it.` | `intake` → `enterprise` → `governance`, one QR return through `spec_linter`, then `poteto`; a proposal diff with RFC-419, review, and measured checks, plus `factory.qr.png` and one `poteto.txt` |
| `Customer bug: checkout has been broken since October.` | `customer_bug` → `backlog_icebox` → `end`; the report is preserved and recorded as out of scope, and nothing is repaired |
| `Run the Actual Product path for the same rollback-criteria change.` | Same as the first request through `factory_sync`, then `actual_product` → `backlog_icebox` → `end`; recorded as blocked on Meta-Factory v2, with no `poteto.txt` |

## Run the helper tests

From the copied directory:

```bash
python3 -m venv /tmp/poteto-venv
/tmp/poteto-venv/bin/pip install -r skills/demo-artifacts/requirements.txt
/tmp/poteto-venv/bin/python -m unittest discover -s tests -v
```

The helpers refuse a workspace under a symlinked path. On macOS the default
temporary directory is one, so run the last command with `TMPDIR=/private/tmp`.
