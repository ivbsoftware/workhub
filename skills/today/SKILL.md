---
name: today
description: Morning plan for the workhub hub: what is running, what changed, what to do today. Use when the user says "today", "morning", "plan the day", "what's on today". Argument `quick` skips source checks. Hub session only.
---

# Today

## Setup
- Hub only. In a stream or lead session: suggest `/workhub:stream-status` and stop.
- Instance: `$WORKHUB_HOME`, else the nearest folder above cwd containing `hub.config.md`. Read `hub.config.md` first (sources, `sessions.stale_days`, git).
- Mode: `quick` if the argument says so, else full.
- Since: the date of the newest `daily/YYYY-MM-DD.md`, else yesterday.

## Gather
1. Run `workhub status`: streams, running sessions (tty), age, status. Use its output, not memory.
2. Missed wrap-ups: newest `daily/*.md` containing `## Wrap-up`; list the dates after it up to yesterday as gaps (suggest `/workhub:wrap-up <first>..<last>`).
3. Changed since (files): Log lines dated since `since` in active stream files, including `hub:` and cross-stream lines; streams whose `Updated:` moved.
4. Full mode only:
   - Collect `## Waiting on` and `## Links` pointers of active streams.
   - For each source enabled under `sources:` in `hub.config.md`, follow its adapter `${CLAUDE_PLUGIN_ROOT}/modules/sources/<source>.md` (or the instance overlay skill named there) to check those pointers since `since`. Run sources in parallel, one subagent each; only conclusions come back.
   - A source without an adapter, or failing after one retry: list it under "Not checked - retry"; never treat it as "nothing new".
   - Then run the inbox procedure (`/workhub:inbox` skill) if it is installed, and merge its items into Changed since.

## Output (show first)
Tables, short cells, a command in every row where one helps:
- **Running now**: stream, terminal (tty), status, go there: `! workhub start <stream>`.
- **Not running**: stream, status / next step, start: `workhub start <stream>` (new tab). Mark paused and stale (`!`) streams.
- **Changed since <since>**: what happened (with source link), stream, action, command.
- **Today**: max 5 actions, most important first, each with its command.
- Missed wrap-ups and "Not checked - retry" sources, if any.

## Save
- `daily/<today>.md`: create with `# <today>` if missing; write the output under `## Plan` with `### Running now`, `### Not running`, `### Changed since`, `### Today`. A rerun replaces `## Plan`; keep `## Inbox HH:MM` and `## Wrap-up` sections.
- Status-changing facts from sources only (PR merged, reply arrived, ticket moved): append `- <today> hub: <fact> (<link>)` to that stream's Log. Never edit other parts of stream files.
- Commit per `git:` in `hub.config.md`: add only changed files, `git commit -m "today: <today>"`, then `pull --rebase -q` and `push -q` if `git.remote` and a remote exists. Never force-push.
