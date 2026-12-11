# Conditional entry and a revision loop

Check an existing release note or draft a new one, then loop back through
`draft` until the note matches the supplied facts and word limit.

## File structure

```text
blueprint-revision-loop/
├── factory.yaml              # Defines conditional entry, draft and check prompts, and loop rules
└── workers/
    └── foreman/worker.md     # Runs both stages in one conversation
```

## How it works

The foreman runs both `draft` and `check` in the same conversation with no
attached repositories, automations, skills, or runners:

- **Conditional entry**: `blueprint.start.to` checks conditions in order (they
  are plain-English rules, not code expressions; see the
  [Open Factory Spec blueprints guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/blueprints.md)).
  If the request includes an existing draft, it starts at `check`; if it
  provides release facts for a new note, it starts at `draft`.
- **Revision loop**: `draft` writes or updates a release note of at most 40
  words using only supplied facts. `check` compares the draft against those
  facts and the word limit, returning to `draft` if corrections are needed or
  finishing when the note passes. Because one worker runs both stages in one
  conversation, `check` is a self-check rather than an independent review.
- **Missing facts**: If a required fact is missing, `check` asks for it in the
  same work item instead of inventing claims.

## Customize the example

1. Copy this directory into a repository you control and follow
   [Use an example](../../README.md#use-an-example).
2. Keep `repositories: []` and supply release facts directly in each request.
   No repository checkout, integration, secret, or toolchain is required.

## Try the paths

After applying the definition, send each request as a separate new work item to
the foreman:

| Request | Expected path and result |
| --- | --- |
| `Draft a release note. Fact: CSV exports now retain the selected date filter. Do not access external data or publish.` | `draft → check → end`; a note of at most 40 words using that fact |
| `Draft a release note from this existing draft: "CSV exports retain the selected date filter and run twice as fast." The only verified fact is that CSV exports retain the selected date filter. Do not access external data or publish.` | Starts at `check`, catches the unsupported speed claim, then loops `draft → check → end` to remove it |
| `Please handle this.` | Neither entry condition matches; the foreman asks what release note is needed instead of finishing silently |

Inspect both the stage history and the final text. Revisions should stay in the
same conversation without opening a pull request or publishing a release.
