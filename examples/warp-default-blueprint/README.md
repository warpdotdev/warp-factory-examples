# Warp's default blueprint

This example reproduces the default blueprint factory that Warp seeds when you
create a new factory, exported from `warp-server` at commit
`92fa2019b97ca9d90d368216e84fb7f22971f77f` (December 4, 2026) for the
GitHub + Linear + Slack integration composition.

Explore the files to see how Warp's shipped foreman, task worker, researcher,
blueprint stages, skills, automations, and scorers fit together, or copy the
example into your own repository to customize and version it.

## Default workers

Each worker's directory name, role, default model, and description are copied
from `warp-server`:

- `foreman` (`workerRole: FOREMAN`, model `gpt-6-1-sol-high`): "Facilitates
  user communication and relays requests to the lifecycle worker and the
  researcher."
- `task-worker` (default custom role, model `gpt-6-1-sol-high`): "Owns an
  assigned task through the lifecycle stages and puts its gates and questions
  to the user through the foreman."
- `researcher` (default custom role, model `gpt-6-1-sol-low`): "Answers one
  bounded informational question with cited, read-only findings for the foreman
  to relay."

During setup, Warp names these workers `"<Factory name> Foreman"`,
`"<Factory name> Task-Worker"`, and `"<Factory name> Researcher"`. This example
uses short directory slugs (`foreman`, `task-worker`, `researcher`) to match
every other example in this repository.

## Blueprint structure

The top-level `blueprint:` block in `factory.yaml` uses `foreman` as its
top-level worker and routes incoming requests to one of two top-level stages:

- `research` (`worker: researcher`): handles bounded informational questions
  and either delivers a cited answer (`end`) or escalates to `work`.
- `work` (`worker: task-worker`): owns change requests, tracked issues, and
  pull request reviews through four nested stages (`triage`, `spec`,
  `implement`, and `review`), with human gates for `scoping` (on `triage`,
  `spec`, and `implement`), `approval` (on `spec`), and `handoff` (on `work`).

Live Warp exports store each leaf stage prompt in `stages/<stage>.md` and
reference it with `prompt: { file: stages/<stage>.md }`. This snapshot inlines
the exact seeded text under each stage's `prompt:` field in `factory.yaml`
because `scripts/validate_factory_files.py` does not yet upload `stages/*.md`.

## Included resources

This snapshot includes the full `BuildDefaultFactorySource` output for GitHub,
Linear, and Slack:

- **Shared resources** (included regardless of integrations):
  - `skills/`: `code-quality`, `code-review`, `pre-work-checks`,
    `ui-verification`
  - `scorers/`: `Code Quality` (targets `stages: [implement]`), plus
    `Efficiency`, `Task Compliance`, `Procedure Compliance`, `Verbosity`, and
    `Stage Transition Compliance` (target `workers: [task-worker, foreman]`)
  - `runners/linux-standard.yaml`: 4 vCPUs, 8 GB memory, `ubuntu:24.04`
- **Integration-dependent resources** (selected for GitHub + Linear + Slack):
  - `skills/`: `github` (including executable `scripts/resolve-threads`),
    `linear`, `slack`
  - `automations/`:
    - GitHub: `GitHub mentions and assignments`, `GitHub PR closed or merged`,
      `GitHub PR labeled` (`stage: review`), `GitHub issue labeled`, and
      `GitHub PR review submitted` (`stage: implement`)
    - Linear: `Linear agent sessions` (filtered to `your-linear-team`)
    - Slack: `Slack DMs`, `Slack app mentions`

## Customize the example

Copy the entire `warp-default-blueprint` directory into your own repository
before making these changes. See [Use an example](../../README.md#use-an-example)
for the shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` and all five GitHub automations
   under `automations/GitHub */automation.md` with a repository your Warp
   team's GitHub installation can access.
2. Replace `alias: Warp Defaults` in `factory.yaml` with your factory's handle,
   and update `"factory:Warp Defaults"` in all five GitHub automations to
   `"factory:<your-alias>"`.
3. Connect Linear and Slack to your Warp team if you keep both entries under
   `integrations` in `factory.yaml`, or remove any integration you do not use
   along with its skill directory under `skills/` and its automations under
   `automations/`.
4. Replace `your-linear-team` in `automations/Linear agent sessions/automation.md`
   with the exact name of a Linear team your Warp app can access (or remove the
   automation if you are not using Linear).
5. If you change the set of integrations or code forges, update the
   `## Selected integration skills` section at the bottom of each worker prompt
   under `workers/*/worker.md` to match.
6. Replace `dockerImage` in `runners/linux-standard.yaml` with an image that
   carries your repository's toolchain, and adjust worker or scorer models for
   your workload.
