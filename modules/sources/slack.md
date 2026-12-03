# Source adapter: Slack (chat)

Read by `/workhub:inbox` and `/workhub:today`, usually inside one subagent per source. Read-only: never post, react or mark as read.

## Config
`sources.slack` in `hub.config.md`: `enabled`, `user_id` (the user's member ID, `U...`), `via: mcp`.

## Access
1. A Slack MCP server, if connected: its message search and conversation/thread read tools.
2. None: failed: "not configured (no Slack MCP server)". Empty `user_id`: failed: "user_id not set".

`<T>` = since time. Slack search `after:` is date-only and exclusive: search `after:<day before T>`, then keep messages with timestamp ≥ T.

## Since T (inbox)
- Direct messages and group DMs to the user after T.
- Mentions: messages containing `<@user_id>` after T.
- Threads the user is in: new replies after T in threads where the user posted or was mentioned.
Read a whole thread only when the single message is unclear. Drop the user's own messages, bots and app messages, and channel joins.

## Tracked pointers (today)
Thread links from a stream's Waiting on or Links (`https://<workspace>.slack.com/archives/<channel>/p<ts>`, optional `?thread_ts=<parent>`): fetch replies after T in that thread. If the link points to a reply, use its parent (`thread_ts`); if fetching replies fails, retry once with the parent ts.

## Output
Items `{time, source: "slack", who, what, link}`; `who` = display name; `what` = one-line gist (not the full text); `link` = message permalink. Then `ok` or `failed: <reason>`. A failed query is reported, never returned as an empty list.
