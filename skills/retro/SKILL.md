---
name: retro
description: Periodic process review of how work is run with workhub: findings, max 3 changes, decisions on the process improvements inbox. Use when the user says "retro", "retrospective", "process review", "what should we change". Argument: date range (default last 7 days). Hub session only; best on the strongest model.
---

# Retro

## Setup
- Hub only. In a stream or lead session: suggest adding an improvement line to the process stream and running the retro from the hub; stop.
- Instance: `$WORKHUB_HOME`, else the nearest folder above cwd containing `hub.config.md`. Read `hub.config.md` first.
- Judgment work: if the session runs a small model, say once that the strongest model fits better (`/model opus`), then continue.
- Range: the argument (`YYYY-MM-DD..YYYY-MM-DD`), default the last 7 days ending today. Previous retro: the newest `retro/*.md`.
- Process stream: the stream file with `## Improvements` and `## Retros` (default `streams/wh-process.md`).

## 1. Gather (scripts and subagents first; only conclusions enter the context)
- Delivery: work lines dated in range from the work log (`worklog.file`): count, effort, per initiative.
- Plan vs done: in `daily/*.md` in range, `### Today` items of `## Plan` against `### Items logged` and `### Carry-over` of `## Wrap-up`; days without a wrap-up.
- Flow: `workhub status` and `workhub check` (stale streams, old improvements); `## Waiting on` items and Log lines in range of all streams (incl. `streams/archive/`): recurring waits (same who or what on several days), streams touched per day (context switching), `hub: doctor:` lines.
- Numbers: `python3 ${CLAUDE_PLUGIN_ROOT}/modules/value/report.py --from <from> --to <to>` to stdout (totals, hands-on time, usage by initiative and by model). Transcripts missing: note it, continue.
- Inbox: open lines in the process stream's `## Improvements` (`- YYYY-MM-DD | <source> | <idea or problem> | <evidence> | open`).
- Previous retro: its `## Changes proposed` and which were adopted (Retros table).

## 2. Analyze
- **Delivery**: what got done, against plans; gaps between plan and done, and their causes where the files show them.
- **Flow**: recurring waits (on whom, about what; neutral wording), stale streams, context switching, days without wrap-up.
- **AI use**: strong-model share on routine work (registry models and usage by model against the kind of work), prompt-cache share, sessions that ran long instead of being split or compacted.
- **Collaboration**: themes in who the work waits on and how it was unblocked.
- **Last retro's changes**: for each adopted change, did it work (evidence) or not.
- **Improvements**: per open line, propose adopt (where), reject (why) or keep open.
Facts with evidence; mark inferences ("likely, not verified").

## 3. Draft (show first)
Draft `retro/<today>.md`:
```
# Retro <from>..<to>
## Findings (max 3, each with evidence)
## Changes proposed (max 3: what, where, expected effect)
## Last retro's changes: worked / didn't
## Inbox decisions
## Numbers
```
- Changes: simplest design first. Put a new process need into an existing skill, rule or rhythm point (today, wrap-up, stream-save); a new command only if the user asks for it. Where = the file to change: `hub.config.md`, `rules.local.md`, an instance overlay in `.claude/skills/`, or core (core changes go to the user as an upstream note, never edited from here).
- Numbers: the report.py totals and usage tables, plan-vs-done counts, open improvements count.

## 4. Apply only what the user approves
- Ask per change and per inbox decision. Record each answer.
- Approved instance changes: edit the named file (`hub.config.md`, `rules.local.md`, overlays are allowed here because the retro approved them).
- Process stream `## Improvements`: change the last field of each decided line to `adopted (<where>)`, `rejected (<why>)` or `done`; never delete lines. New ideas from the retro: add as lines with `open` or the decided status.
- Process stream `## Retros`: append `| <today> | <from>..<to> | <changes adopted, or none> |`; Log: `- <today> hub: retro <from>..<to>: <N> changes adopted (retro/<today>.md)`; `Updated:` today.
- Write `retro/<today>.md` with the decisions filled in.
- Commit per `git:` in `hub.config.md`: add only changed files, `git commit -m "retro: <from>..<to>"`, then `pull --rebase -q` and `push -q` if `git.remote` and a remote exists. Never force-push.

## Reply
Findings (one line each), changes adopted, inbox decisions, file path.
