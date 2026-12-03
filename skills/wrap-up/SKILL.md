---
name: wrap-up
description: End-of-day wrap-up for the workhub hub: log delivered items to the work log, flag unsaved streams, note carry-over. Use when the user says "wrap up", "end of day", "log today", "what did I deliver". Argument: a date or range (default today). Hub session only.
---

# Wrap-up

## Setup
- Hub only. In a stream or lead session: suggest `/workhub:stream-save` and stop.
- Instance: `$WORKHUB_HOME`, else the nearest folder above cwd containing `hub.config.md`. Read `hub.config.md` first (`worklog`, `sources`, git).
- Range: the argument (`YYYY-MM-DD` or `YYYY-MM-DD..YYYY-MM-DD`), default today. Mention missed days (dates after the newest `daily/*.md` with `## Wrap-up`) and offer to include them.

## Collect (scripts and subagents first; only conclusions enter the context)
1. Dated Log lines in range from `streams/*.md` and `streams/archive/*.md`, per stream.
2. Code streams (registry `kind: code`): merged PRs by the user in range. Follow `${CLAUDE_PLUGIN_ROOT}/modules/sources/github.md` if the `github` source is enabled and that file exists; else `gh pr list --state merged --author @me --search "merged:<from>..<to>" --json number,title,url,mergedAt` in the stream's repo if `gh` is available; else note "PRs not checked".
3. Git activity in range in each code stream's worktree (`git -C <worktree> log --since <from> --oneline`).
4. Existing lines in the work log file (`worklog.file`) dated in range, to dedupe by evidence link and item.

## Draft work lines
Only finished items: merged PR, delivered fix or document, decision taken, problem resolved, investigation concluded. Not: started, in progress, waiting.

Format (one line per item, `|`-separated; no `|` inside fields):
`- YYYY-MM-DD | <initiative> | <work item> | <outcome, measurable where possible> | <S|M|L AI effort> | ~N <worklog.effort_unit>[, disc D] | <evidence: PR, ticket, link, doc>`

- Effort: conservative estimate of what the item would take a professional without AI, in `worklog.effort_unit`, rounded to `worklog.rounding`. When unsure, round down.
- Discovery (only if `worklog.discovery.enabled`): count of new things the item needed: 1 per new system, team, tool or codebase; 0.5 per new part of a known one; 0 for repeats. Omit `, disc D` when 0.
- Reuse of stored knowledge or scripts that saved real time: its own line, effort = cost without the stored knowledge, no disc.
- If `${CLAUDE_PLUGIN_ROOT}/modules/value/method.md` exists, it is the full method; follow it.
- Evidence: a link wherever one exists. No evidence: say so in the field.

## Show, then save
1. Show: draft lines; streams with git or PR activity in range but no Log line or `Updated:` in range (unsaved: suggest `/workhub:stream-save` in that stream); carry-over (open Now / Next, Waiting on items due).
2. Apply the user's corrections. Then append confirmed lines under `## YYYY-MM` of the work log (create the month section at the end if missing; keep line order by date).
3. `daily/<last date of range>.md` (create with `# <date>` if missing): write `## Wrap-up` with `### Items logged`, `### Gaps` (unsaved streams, PRs not checked), `### Carry-over`. A rerun replaces `## Wrap-up`. For a range, say which dates it covers.
4. Commit per `git:` in `hub.config.md`: add only changed files, `git commit -m "wrap-up: <range>"`, then `pull --rebase -q` and `push -q` if `git.remote` and a remote exists. Never force-push.

## Reply
Lines logged (count, effort total), gaps, carry-over, commit result.
