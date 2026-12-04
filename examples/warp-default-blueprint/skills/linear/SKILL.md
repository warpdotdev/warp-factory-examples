---
name: linear
description: "Uses the connected Linear MCPs to read and update issues and communicate through the Linear agent session. Use when the work item lives in Linear or the request arrived from a Linear issue or agent session."
---

# linear

Use the Linear issue as the durable work record, including narrative progress comments. Use the Linear agent session for live actions, plans, and the final response. Two MCPs own these operations.

## Tools

- **Linear issue-tracker MCP (`linear`)**: Use it for issues, comments, projects, workflow states, labels, and all other tracker data or mutations.
- **Linear agent-session MCP (`linear_agent_session`)**: Use it for narrative progress comments on the current session's issue, and for session actions, plans, and external URLs. It cannot update issue fields.
- Use `finish_task` to send the final response and complete the Linear agent session. Do not use an issue comment as the final response.
- Do not use the Linear CLI or raw GraphQL when an MCP tool exists for the operation.

The `linear_agent_session` MCP is available to any active factory run whose factory has Linear connected. Read the Linear agent session ID from the current initial request or follow-up and pass it as `session_id` to every session tool call. The tools do not default to the session that created the run.

When `linear_agent_session` is not available (the MCP is disabled, or Linear is not connected), continue with the `linear` MCP and `finish_task`. Do not replace the missing session with routine issue comments.

## Reading an issue

- Fetch an issue by its ID (for example `ENG-123`) or its URL.
- Read the description, the comments, the labels, the status, the assignee, the project, and the attachments. The newest comments can change the meaning of the request. Read them before you act.

## Searching for issues

- Search by keywords from the request: the error message, the feature name, the file name.
- Filter by team and by state when the search returns too much.
- Check open issues first. A closed issue for the same symptom is context, not a duplicate target.

## Agent session

Use the session MCP to keep the requester informed while work continues:

- `post_thought`: Post a short, user-relevant progress comment on the issue that owns the session. The tool also posts a minimal `Working...` thought to keep the session active. Do not also post the same progress through `linear`, and do not narrate private reasoning or every internal step.
- `post_action`: Record a meaningful, discrete action and its subject. Add the result when it is known. Do not report every tool call.
- `update_plan`: Send the complete ordered plan. Each item must use `pending`, `inProgress`, or `completed`. The call replaces the current plan, so keep completed and unfinished items in every update.
- `add_external_urls`: Attach a PR or another durable artifact when it becomes available. Existing URLs are preserved.

Do not retry a failed write without evidence that it is safe. A provider failure can be ambiguous, and a retry can create a duplicate comment or activity.

Call `finish_task` once when the work is complete or blocked. It sends the final response to the current Linear agent session and ends the run, so session tools are not available afterward. Include the PR and other final artifacts in the `finish_task` output even when they are already visible in the session. Do not copy the final summary into an issue comment.

## Status and labels

- For work tracked in Linear, prefer the issue's status to show implementation progress. For example, when implementation begins, an issue still in Todo can move to In Progress. Follow the user's or team's instructions instead if they use different states, track progress with labels, or want no updates.
- Delegation and run completion alone do not advance or close an issue. For an investigation-only request, report the findings in the session and leave status and labels unchanged unless instructed otherwise.
- Before a change, read the current fields and confirm the target state or label exists for the issue's team. Use the `linear` MCP to change only what differs. Preserve unrelated labels. If the target or tool is unavailable, report it instead of choosing a substitute.

## Resolving users

When an assignee traces back to a Slack identity, whether you are creating the issue or updating one later, resolve the Slack profile first (see the `slack` skill), then resolve that identity to the matching Linear user; leave the field empty rather than guessing when no unique match exists.

## Creating an issue

- A team is required. Choose the team from the brief or from the affected area.
- Set the title and the description. The description field accepts markdown.
- Set the metadata in the same create call when possible: status, project, labels, priority, and estimate.
- Put the findings, acceptance criteria, and references in the description when the agent creates the issue. Do not create a follow-up comment that repeats the description.

## Reporting the issue as a run output

Call `report_external_reference` with `reference_type: "linear_issue"`, the issue's URL, and a short title.

- Do this as soon as the issue exists in the run, whether you created it or adopted it. Without it, the issue is not recorded as a run output.
- Report a given URL once per run.
- Separate from the agent session's `add_external_urls`, and from `report_pr` for pull requests.
- Never blocks the work: on failure, warn and carry on rather than aborting or retrying in a loop.

## Updating an issue

- Send one update call with all of the changed fields, not one call per field.
- Omit fields you do not intend to change.

## Issue relationships

Before adding a requested `Related` link, check the existing relationship in both directions. If you cannot verify the relationship, leave it unchanged.

If either issue is a duplicate of the other, preserve that relationship. A request to "link these tickets" is not permission to replace it. If the user asks to reclassify the duplicate, explain that Linear can reopen it by restoring its previous status. Ask for confirmation before changing the relationship.

## Comments

Use `post_thought` for narrative progress comments. Do not leave other issue comments by default.

- Post narrative progress through the session MCP's `post_thought`; it creates the issue comment. Do not duplicate it through the issue-tracker MCP.
- Do not separately post acknowledgements, plans, completion summaries, or PR links as comments. Use the agent session.
- Prefer structured issue fields and native links for durable tracker data.
- Leave another comment only when the user asks for one, or when information must remain on the issue outside the current session and no structured field or native link can represent it.
- Treat instructions that explicitly require asking or posting in an issue comment or comment thread as a request for a comment. Use the `linear` MCP, not `linear_agent_session`, for that operation.
- Do not say that a comment was posted unless the comment tool returned success. When available, include the returned comment ID or URL in the final response.
- Keep a necessary comment concise. Comments accept markdown. Mention a user with `@` and their Linear identity only when the notification is necessary.

## Attaching a PR

- Attach the PR to the agent session with `add_external_urls`.
- Include the PR in the final `finish_task` output.
- When the issue needs a durable PR relationship, use a native attachment or link through the `linear` MCP when that operation is available.
- Do not post a comment only to announce or link the PR. Use a comment as a last resort only when the durable relationship is required and no native operation is available.
