---
name: stream-status
description: Show where the current workhub stream stands, or for a lead the whole initiative. Use when the user asks "status", "where are we", "what's next", "what's left" in a stream or lead session.
---

# Stream status

## Setup
- Stream name: from the first prompt `stream: <name>`, else env `WORKHUB_STREAM`. Neither (hub session): suggest `! workhub status` and stop.
- Run `workhub status <name>`. Answer from that output only, not from memory of the conversation.

## Answer (short)
- Status line and Updated date (age in days; flag if older than `sessions.stale_days` in `hub.config.md`).
- Open items: unfinished Steps rows, Now / Next.
- Waiting on: who, what, where to check.
- Next step: one concrete action.

Lead stream: per member stream (status, running or not, waiting on), then dependencies between streams, overlaps, and stale streams.

## Unsaved work
If this session did work not reflected in the file (no Log line for it, PR or branch missing from Steps, Status out of date, uncommitted changes in the worktree), say so and suggest `/workhub:stream-save`.
