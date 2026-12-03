# Source adapter: calendar

Read by `/workhub:inbox` and `/workhub:today`, usually inside one subagent per source. Read-only: never accept, decline, create or move events.

## Config
`sources.calendar` in `hub.config.md`: `enabled`, `via: mcp`.

## Access
1. A calendar MCP server, if connected (any provider): its event list/search tools.
2. None: failed: "not configured (no calendar MCP server)".

`<T>` = since time.

## Since T (inbox)
Changes after T that need attention: new invitations without a response, events moved or cancelled, new comments or notes on events the user attends.

## Today (today)
The user's events for today, in time order, excluding declined ones and all-day markers without content. Flag overlaps and events that touch a stream (title or attendees match a stream's goal, Waiting on or Links).

## Output
Items `{time, source: "calendar", who, what, link}`; `time` = event start (for "today") or change time (for "since T"); `who` = organizer; `what` = title + what changed or `needs response`; `link` = event link. Then `ok` or `failed: <reason>`. A failed query is reported, never returned as an empty list.
