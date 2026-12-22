# Slack to pull request

Mention the factory in one Slack channel to request a code change or ask a
codebase question. This example extends
[`warp/core@^1`](https://docs.warp.dev/factories/shared-components/) so intake
moves through Warp's maintained research, triage, spec, implementation,
security-check, and review workflow while keeping all replies in the same Slack
thread.

## File structure

```text
slack-to-pr/
├── factory.yaml                             # Repository, Slack integration, defaults, and warp/core@^1 blueprint
├── workers/
│   └── foreman/worker.md                    # Extends warp/core/foreman@^1 with Slack thread-reply rules
├── skills/
│   └── core-skills.yaml                     # References required warp/core and Slack skills
├── automations/
│   └── slack-intake/automation.md           # Triggers on @-mentions in your-intake-channel
└── runners/
    └── linux-small.yaml                     # Linux sandbox (2 vCPUs, 4 GB RAM, node:22-bookworm-slim)
```

## How it works

- **Shared `warp/core@^1` workflow**: `factory.yaml` extends `warp/core@^1` and
  maps `warp/core/foreman` to the local `foreman` overlay. The hosted
  `warp/core/task-worker` and `warp/core/researcher` workers run directly with
  `workerDefaults` without local prompt files.
- **Channel-scoped mentions**: `automations/slack-intake/automation.md` listens
  for `slack` / `app_mention` filtered to `channels: [your-intake-channel]`.
  Mentions in other channels, plain messages, direct messages, and reactions do
  not match this trigger. Warp resolves the channel name against your connected
  Slack workspace when you apply the definition, so invite the app to the
  channel first.
- **Thread-based conversation**: `workers/foreman/worker.md` adds thread-reply
  guidance via `params.additional_instructions` so every acknowledgement,
  clarifying question, and pull request link stays in the originating thread.
- **Thread follow-ups**: Plain replies in a thread that already has an active
  work item continue the same work without needing another `@`-mention. To
  require an `@`-mention on replies too, set
  `slack.autoRespondToThreadReplies: false` under `integrations` in
  `factory.yaml`.
- **Additional filters**: `app_mention` also supports `users` and `keywords`
  (combined with AND). Avoid adding a `message_posted` trigger on the same
  channel, since a channel mention emits both events.
- **Account linking**: Anyone who mentions the factory must link their Slack
  account to their Warp account and belong to the factory's Warp team.

## Customize the example

Copy the entire `slack-to-pr` directory into your own repository before making
these changes. See [Use an example](../../README.md#use-an-example) for the
shared setup procedure.

1. Replace `acme/api-service` in `factory.yaml` with a repository your Warp
   team's GitHub installation can access.
2. Connect Slack to your Warp team from the factory's **Settings** (see the
   [Slack integration docs](https://docs.warp.dev/factories/integrations/slack/)),
   and invite the Slack app to your intake channel.
3. Replace `your-intake-channel` in `automations/slack-intake/automation.md`
   with the exact channel name.
4. Set `alias` in `factory.yaml` to the handle the app answers to in Slack.
5. Have each requester link their Slack account to their Warp account (the app
   prompts them on their first mention).
6. Replace `dockerImage` in `runners/linux-small.yaml` with an image for your
   stack, and optionally set `workerDefaults.model`.
7. Keep `skills/core-skills.yaml` (optionally pinning a ref in `source`) or
   replace it with local copies of the required `warp/core` and Slack skills
   under `skills/`.

## Try the example

In your configured Slack channel, mention the factory with a concrete request:

> @Intake add a `GET /healthz` route that returns `{"status":"ok"}` with a 200,
> and a test that covers it.

The foreman should reply in the thread restating the deliverable, then return a
pull request link and verification summary once the task worker finishes. A
vague request (such as `@Intake make the API faster`) should prompt a
clarifying question in the thread before implementation starts.

To tune `warp/core@^1` policy parameters (autonomy, issue tracking, merge
policy), see [`examples/core-blueprint-params`](../core-blueprint-params).
