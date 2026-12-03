---
name: inbox
description: Sweep the workhub sources (GitHub, tracker, chat, email, calendar) for new items since the last check and sort them into streams, new work or FYI. Use when the user says "inbox", "what's new", "anything new", "check messages", "sweep". Argument `retry` re-runs only failed sources. Hub session only.
---

# Inbox

## Setup
- Hub only. In a stream or lead session: suggest running it from the hub and stop.
- Instance: `$WORKHUB_HOME`, else the nearest folder above cwd containing `hub.config.md`. Read `hub.config.md` first (`sources`, `user.name`, git) and `rules.local.md` (instance source rules).
- Note the sweep start time now in UTC (`date -u +%Y-%m-%dT%H:%M:%SZ`); it becomes the new timestamp of each source checked OK.

## Sources
- Enabled = every entry under `sources:` with `enabled: true`. `retry` argument: only those listed in `failed` in `inbox/state.json`.
- Adapter per key: `${CLAUDE_PLUGIN_ROOT}/modules/sources/<key>.md`; `jira` uses `jira-tracker.md`. An entry with `module: overlay` uses the instance skill `.claude/skills/<key>-adapter/SKILL.md`. No adapter found: failed "no adapter".
- Since: the source's timestamp in `inbox/state.json` (`{"<source>": "<ISO time>", ..., "failed": ["<source>"]}`; missing file or key = 24 hours ago).
- Run all sources in parallel, one subagent each (smallest model is enough), with: the adapter path, its config entry, the since time, the user's name, and "return items `{time, source, who, what, link}` and a status line `ok` or `failed: <reason>`; read-only". Only those results enter this context.
- A failed source: retry once. Still failing: mark failed, keep its old timestamp. Never treat a failed source as "nothing new".

## Sort each item
- Drop the user's own messages and bot noise the adapter let through; merge duplicates across sources (same link or thread).
- **Stream**: the item matches an active stream: its link, ticket key, thread or PR is in that stream's Waiting on, Links or Steps, or it clearly belongs to its goal. Unsure between streams: ask.
- **New work**: a request or topic no stream covers. Suggest a stream (name, initiative, kind, goal); create only after the user confirms, via `/workhub:stream-new`.
- **FYI**: everything else worth knowing; no action.

## Output (show first)
- **Not checked**: source, reason, `/workhub:inbox retry` (always first when non-empty).
- **Needs action**: table: who, what, link, stream (or "new"), action (with a command: `workhub start <stream>` in a new tab, or `! workhub start <stream>` if it is running).
- **New work?**: proposed streams.
- **FYI**: one line each.
- **Checked OK**: source and since time.

## Save
- `inbox/state.json`: for each source checked OK set its timestamp to the sweep start time; set `failed` to the sources that failed this run (a `retry` run keeps earlier failures it did not re-run). Keep other keys.
- Each stream item: append `- <today> hub: <who>: <what> (<link>)` to that stream's `## Log`. Never edit other parts of stream files.
- `daily/<today>.md` (create with `# <today>` if missing): append `## Inbox HH:MM` with the Needs action, New work? and Not checked lists.
- Commit per `git:` in `hub.config.md`: add only changed files, `git commit -m "inbox: <today> HH:MM"`, then `pull --rebase -q` and `push -q` if `git.remote` and a remote exists. Never force-push.
