# A human decision gate

Pause before writing an incident update so a human can choose the target
audience or cancel: `prepare → audience-choice gate → write → end`.

## File structure

```text
blueprint-human-gate/
├── factory.yaml              # Defines prepare and write stages and the audience-choice gate
└── workers/
    └── foreman/worker.md     # Runs both stages and relays the gate prompt
```

## How it works

The foreman runs both stages in one conversation with no attached repositories,
automations, skills, or runners:

1. **`prepare`**: Summarizes the supplied incident facts without drafting the
   update, then opens the `audience-choice` gate.
2. **`audience-choice` gate**: Asks the requester to pick customers, the
   internal incident channel, or cancellation. Questions or unrelated replies
   keep the gate open without advancing.
3. **`write`** (or **`end`**): Canceling ends the workflow immediately.
   Choosing an audience runs `write`, which produces a customer update without
   internal component names or an internal update that retains them.

## Customize the example

1. Copy this directory into a repository you control and follow
   [Use an example](../../README.md#use-an-example).
2. Keep `repositories: []` and test with fictional incident facts. No repository
   checkout, integration, secret, or toolchain is required.

## Try the gate

After applying the definition, start a new work item with the foreman and send:

```text
Prepare an incident update. Facts: checkout timed out from 09:10 to 09:28 UTC.
Restarting the cart-cache service restored checkout. The cause is unknown.
Do not access external data, choose an audience for me, or publish the update.
```

The `prepare` stage should present the facts and open `audience-choice` without
writing the update yet:

1. Reply `What are my options?` in the same conversation. The foreman should
   answer without closing the gate or starting `write`.
2. Reply `Use customers.` The gate resolves and `write` returns a customer
   update with the outage times and recovery, omitting `cart-cache` and any
   unconfirmed cause.
3. In a new work item, repeat the request and reply `Use the internal incident
   channel.` The update should retain `cart-cache`.
4. In another new work item, repeat the request and reply `Cancel the update.`
   The workflow should end without running `write`.

A gate collects a human decision; it does not publish the update or grant
publishing permissions. For the portable gate and blueprint format, see the
[Open Factory Spec blueprints guide](https://github.com/warpdotdev/open-factory-spec/blob/main/docs/blueprints.md).
