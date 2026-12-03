# Source adapter: Jira (ticket tracker)

Config key `jira`. Read by `/workhub:inbox` and `/workhub:today`, usually inside one subagent per source. Read-only: never transition, assign or comment.

## Config
`sources.jira` in `hub.config.md`: `enabled`, `site` (host, e.g. `<name>.atlassian.net`), `jql_extra` (extra JQL clause ANDed to every query, e.g. `project in (ABC, DEF)`; empty = none).

## Access
1. A Jira or Atlassian MCP server, if connected: use its JQL search and issue-read tools (with comments and changelog).
2. Else a Jira CLI the instance names in `rules.local.md`, if any.
3. Neither: failed: "not configured (no Jira MCP server)".

`<T>` = since time, written in JQL format `"yyyy-MM-dd HH:mm"` in the user's time zone.

## Since T (inbox)
JQL: `(assignee = currentUser() OR reporter = currentUser() OR watcher = currentUser()) AND updated >= "<T>"` plus ` AND (<jql_extra>)` when set; order by `updated DESC`.
For each issue: comments and changelog entries after T by someone other than the user (status change, assignee change, new comment, mention). Skip issues whose only changes after T are the user's own or automation (bot accounts, rule-based updates).

## Tracked pointers (today)
For each ticket key or link in a stream's Waiting on or Links: status, assignee, and comments or transitions after T by others.

## Output
Items `{time, source: "jira", who, what, link}`; `link` = `https://<site>/browse/<KEY>`; `what` = `<KEY> <summary>: <what changed>` (one line). Then `ok` or `failed: <reason>`. A failed query is reported, never returned as an empty list.
