---
name: stream-save
description: Save the current workhub stream's state to its stream file (status, steps, waiting on, log). Use when the user says "save", "save stream", "stream save", before closing a stream or lead session, and after a PR is opened or merged. Stream and lead sessions only.
---

# Save the stream file

## Setup
- Stream name: from the session's first prompt `stream: <name>`, else env `WORKHUB_STREAM`. Neither: reply "Not a stream session" and stop.
- Instance: `$WORKHUB_HOME`, else the nearest folder above cwd containing `hub.config.md`. Read its `hub.config.md` (git settings) first.
- Read `<instance>/streams/<name>.md` fresh from disk: other sessions may have appended Log lines.

## Check real state (code streams)
In the worktree: `git status --short`, current branch, `gh pr view --json number,state,url` if a branch exists. Use these facts, not memory.

## Edit only this stream file
- `Status:` line, max 70 chars: `now: <task or -> | queued: <N>[ | waiting: <item> on <who>]`. One "now". queued = could do, not started. waiting = the next step is someone else's.
- `Updated:` today (YYYY-MM-DD).
- `## Steps`: add or update rows (Step | Ticket | Branch | PR | Status), with links.
- `## Now / Next`, `## Waiting on`, `## Links`: replace stale content with the current state. Each Waiting on item: `- <who> - <what> - <where to check: thread link, ticket link, PR URL>`; every item needs a checkable pointer.
- `## Log`: append `- YYYY-MM-DD <fact, with link>` for what happened this session. Facts only. Never edit or delete existing Log lines.
- Lead file: update `## Plan`, `## Delegated`, `## Findings` instead of Steps.

## Other files
- A fact that affects another stream: append one line to that stream's Log only: `- YYYY-MM-DD <name>: <fact> (<link>)`.
- A process idea or problem: may append one line to the process stream's `## Improvements`: `- YYYY-MM-DD | <name> | <idea or problem> | <evidence> | open`.
- Never write knowledge files (suggest `/workhub:share-fact` for a durable shared fact), `REGISTRY.md`, `worklog.md` or `daily/`.

## Commit
If `git.auto_commit`: `git -C <instance> add <changed files>`, `git -C <instance> commit -m "save: <name>"`; if `git.remote` and `git -C <instance> remote` is non-empty: `pull --rebase -q`, then `push -q`. Log conflicts: keep both lines. Never force-push.

## Reply
One line: `Saved <name>: <Status line>` plus the commit result.
