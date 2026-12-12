# Two stages in order

Turn incident notes into a structured handoff using a two-stage blueprint:
`start → extract → handoff → end`.

## File structure

```text
blueprint-linear/
├── factory.yaml              # Defines the two ordered stages and their prompts
└── workers/
    └── foreman/worker.md     # Runs both stages in a single conversation
```

## How it works

All stage procedures live in [`factory.yaml`](factory.yaml), and the foreman
runs both stages in one conversation with no attached repositories,
automations, skills, or runners:

1. **`extract`**: Pulls the start time, recovery time, customer impact, and
   known or missing cause from the supplied incident notes without inferring
   unconfirmed facts.
2. **`handoff`**: Formats those extracted facts into a handoff with Timeline,
   Impact, and Open questions headings and returns it in the conversation.

Stage order is controlled by `blueprint.start.to` and each stage's `to` field,
not by the order of YAML blocks in `factory.yaml`. See the
[Open Factory Spec blueprints guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/blueprints.md)
for the portable stage and transition format.

## Customize the example

1. Copy this directory into a repository you control and follow
   [Use an example](../../README.md#use-an-example).
2. Keep `repositories: []` for this text-only workflow. No repository checkout,
   integration, secret, or toolchain is required.
3. Change `extract.to` or add stages in `factory.yaml` to extend the sequence.
   Existing work items keep their original blueprint, so start a new work item
   after applying edits.

## Try the sequence

After applying the definition, start a new work item with the foreman and send:

```text
Prepare an incident handoff from these notes. Do not access external data or publish it.
At 09:10 UTC, checkout requests began timing out. The team rolled back the
latest deployment at 09:25 UTC, and checkout recovered at 09:28 UTC.
The cause has not been confirmed.
```

In the stage history, `extract` should finish before `handoff` starts. The
final message should list the supplied timeline, checkout timeouts as the
impact, and the unconfirmed cause under Open questions, without blaming the
deployment or claiming it published the handoff elsewhere.
