# Source adapter: email

Read by `/workhub:inbox` and `/workhub:today`, usually inside one subagent per source. Read-only: never send, archive, label or mark as read.

## Config
`sources.email` in `hub.config.md`: `enabled`, `via: mcp`.

## Access
1. An email MCP server, if connected (any provider): its search and message/thread read tools.
2. None: failed: "not configured (no email MCP server)".

`<T>` = since time; if the search supports only dates, search from T's date and filter by received time ≥ T.

## Since T (inbox)
Messages received after T in the inbox where the user is in To or Cc, that likely need attention: a question or request to the user, a reply in a thread the user wrote in, a decision, a deadline.
Drop: messages sent by the user, newsletters and marketing (List-Unsubscribe header, no-reply senders), automated notifications already covered by another enabled source (e.g. GitHub or Jira mail when those sources are enabled), receipts and alerts unless the user's rules say otherwise.

## Tracked pointers (today)
Thread links, message IDs or exact subjects from a stream's Waiting on or Links: new replies after T by others.

## Output
Items `{time, source: "email", who, what, link}`; `who` = sender name; `what` = subject + one-line gist; `link` = web link to the thread if the server gives one, else the message ID. Then `ok` or `failed: <reason>`. A failed query is reported, never returned as an empty list.
