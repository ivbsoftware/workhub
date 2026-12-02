---
name: stream-archive
description: Archive a finished workhub stream after checking loose ends. Use when the user says "done with <stream>", "archive", "close the stream", "stream finished". Hub session only; a lead proposes archiving and the hub does it.
---

# Archive a stream

## Setup
- Hub only. In a stream or lead session: suggest archiving from the hub and stop.
- Instance: `$WORKHUB_HOME`, else the nearest folder above cwd containing `hub.config.md`. Read `hub.config.md` first.
- Confirm the stream name with the user.

## Loose ends
Run `workhub status <name>` and check:
- open Waiting on items;
- code stream: worktree dirty (`git -C <worktree> status --short`), unpushed commits, open PRs for its branches (`gh pr list --head <branch> --state open`);
- deliveries missing from `worklog.md` (merged PRs, delivered fixes, decisions in Steps or Log without a work line).

Show what is open. Archive only after the user confirms. Missing deliveries: run the `/workhub:wrap-up` procedure for this stream first, if available; otherwise list them for the user.

## Archive
1. Edit the stream file: `Status: done - <one-line outcome>` (max 70 chars), `Updated:` today, append `- YYYY-MM-DD hub: archived: <reason>` to Log.
2. Run `workhub archive <name>`: marks the registry row archived, moves the file to `streams/archive/`, commits (including the edit above).
3. If it reports a remaining worktree: suggest `workhub wt-clean` in a terminal.

## Reply
One line: archived, reason, and any follow-up (worktree, open items carried over).
