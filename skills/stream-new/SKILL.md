---
name: stream-new
description: Create a new workhub stream (unit of work) in the instance registry. Use when the user says "new stream", "create a stream", "start a stream for", "track this as a stream". Hub session, or a lead session for its own initiative.
---

# Create a stream

## Setup
- Instance: `$WORKHUB_HOME`, else the nearest folder above cwd containing `hub.config.md`. Read `hub.config.md`, `initiatives.md` and `REGISTRY.md` first.
- Role: hub (no `stream:` first prompt) or lead (stream of kind `lead`). In a lead: own initiative only. In a plain stream session: decline and point to the hub.

## Gather
Infer from the conversation; ask only what is missing, in one question:
- name: `<prefix>-<topic>`, lowercase `[a-z0-9-]`, prefix from `initiatives.md`.
- initiative: existing id, or a new one (hub only).
- kind: `code` if it changes a repo (gets a worktree), else `docs`. `lead`: one per initiative, usually auto-created.
- repo: main checkout path, code only; `-` otherwise.
- model: `sessions.default_model` unless the user says otherwise (`sessions.lead_model` for leads).
- goal: one line.

## New initiative (hub only)
Append to `initiatives.md`:
```
## <id>
- prefix: <prefix>
- dirs: TBD
- lead: stream
- status: active
- what: <the user's words>
- outcome: TBD
- metrics: TBD
- stakeholders: TBD
- timeline: TBD
```
`lead: hub` if the user wants the hub to act as lead (no lead stream). Facts only; `TBD` for anything not given.

## Create
1. Run `workhub new <name> <initiative> <kind> <repo|-> <model> "<goal>"`. It writes the registry row and stream file, auto-creates `<prefix>-lead` if the initiative has none (unless `lead: hub`), and commits.
2. Fill known facts into the new file: Steps (tickets, PRs), Waiting on (with checkable pointers), Links, plus Log lines with sources.
3. In a lead: append `- YYYY-MM-DD <lead>: handoff: <task, context, links>` to the new stream's Log and a row to the lead file's `## Delegated` table (Date | Stream | Task | How | Status).
4. Commit changed files (`initiatives.md`, stream files) if `git.auto_commit`: `git -C <instance> commit -m "new: <name> details"`; pull --rebase and push if `git.remote` and a remote exists.

## Reply
Name, kind, initiative; mention an auto-created lead; then the start command for a new terminal tab: `workhub start <name>`.
