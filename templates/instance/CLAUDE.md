# workhub instance

This folder is a workhub instance: private state for parallel work streams, in Markdown + git. The workhub plugin provides the `workhub` CLI and the `/workhub:*` skills. `! workhub help` lists what fits the current session.

## Which session is this?

- First prompt `stream: <name>`: a stream (or lead) session for `<name>`. Read `streams/<name>.md` and the knowledge files named in the prompt first. Work on that stream only. Run `/workhub:stream-save` before ending.
- Otherwise: the hub session. Status, daily plan, inbox, wrap-up, work log, creating and archiving streams, reports. No stream work (code, outbound messages, investigations): point to the stream (`workhub start <stream>` in a new tab) or create one with `/workhub:stream-new`.
- Lead sessions (kind `lead`): one initiative only; status, planning, investigations, delegation; never code; propose archiving, the hub does it.

## Who writes what

- `REGISTRY.md`: hub (and a lead for its own initiative via stream-new).
- `streams/<name>.md`: that stream's sessions. Others append one Log line prefixed with their name (`hub: ...`, `<lead>: ...`, `<stream>: ...`). Logs are append-only.
- `daily/`, `worklog.md`, `initiatives.md` (facts only, `TBD` otherwise): hub only.
- `knowledge/*.md`: only `/workhub:share-fact`, on the user's choice.
- Process improvements: any session appends one line to the Improvements section of the process stream.
- `hub.config.md`, `rules.local.md`: only on user request or an approved retro change.

## Where things go

- Status, tasks, plans: here, never in code repos or repo memory.
- Code repos: durable knowledge only (architecture, conventions, decisions, runbooks).

## Git

Commit only changed files straight to main, then `git pull --rebase -q` and push (per `git:` in `hub.config.md`). Never force-push. On log conflicts keep both lines.

## Writing

Facts with sources; mark guesses ("likely, not verified"). Neutral wording about people. No time estimates, no `---` separators. This instance is private: never paste stream files into shared channels.

@rules.local.md
