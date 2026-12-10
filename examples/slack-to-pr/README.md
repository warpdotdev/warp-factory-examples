# Slack to pull request

Mention the factory in one Slack channel to request a code change. Progress,
clarifying questions, and the pull request link stay in the same thread, and a
human reviews and merges.

## File structure

```text
slack-to-pr/
├── factory.yaml                             # Repository, Slack integration, alias, and worker defaults
├── workers/
│   ├── foreman/worker.md                    # Confirms requests in the thread, delegates work, posts the PR
│   └── implementer/worker.md                # Implements the change and opens a pull request
├── automations/
│   └── slack-intake/automation.md           # Triggers on @-mentions in your-intake-channel
└── runners/
    └── linux-small.yaml                     # Linux sandbox (2 vCPUs, 4 GB RAM, node:22-bookworm-slim)
```

## How it works

- **Channel-scoped mentions**: `automations/slack-intake/automation.md` listens
  for `slack` / `app_mention` filtered to `channels: [your-intake-channel]`.
  Mentions in other channels, plain messages, direct messages, and reactions do
  not match this trigger. Warp resolves the channel name against your connected
  Slack workspace when you apply the definition, so invite the app to the
  channel first.
- **Thread-based conversation**: The foreman replies in the originating thread
  to restate the deliverable (or asks one clarifying question if the request is
  vague), delegates implementation to `implementer`, and posts the pull request
  link and verification summary back in that thread.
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

## Try the example

In your configured Slack channel, mention the factory with a concrete request:

> @Intake add a `GET /healthz` route that returns `{"status":"ok"}` with a 200,
> and a test that covers it.

The foreman should reply in the thread restating the deliverable, then return a
pull request link and verification summary once `implementer` finishes. A vague
request (such as `@Intake make the API faster`) should prompt one clarifying
question in the thread without opening a branch or pull request.

For triage, spec approval, and independent review, see
[`sdlc-issue-to-pr`](../sdlc-issue-to-pr).
