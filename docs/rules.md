# Rules

The instance's `CLAUDE.md` (from the template) carries a short form of these rules into every session; instance-only rules go into `rules.local.md`.

## Sessions

| Session | Runs in | Does | Never |
|---|---|---|---|
| Hub | instance root | status, daily plan, inbox, wrap-up, work log, stream create/archive, reports, retro, doctor | stream work (code, outbound messages, investigations) |
| Stream | worktree (code) or instance root (docs) | one stream's work | another stream's work; editing `REGISTRY.md` or `worklog.md` |
| Lead | instance root | one initiative: cross-stream status, planning, investigations, delegation, creating its streams after user approval | code; other initiatives; archiving (proposes, the hub does it) |

- A stream session starts with `stream: <name>` (`workhub start <name>` sends it), reads its stream file and knowledge files first, and runs `/workhub:stream-save` before closing and after a PR is opened or merged.
- Something that affects another stream: one `<source>: <fact>` line in that stream's Log.
- Messages to a running session: SendMessage if it is listed by ListAgents; else a Log line, plus the `workhub start <stream>` command for the user. Don't resume with `-r` when there are new Log lines: a resumed session gets no first prompt and does not re-read its file.
- Model: the registry default at start; the user may switch mid-session (the prompt cache rebuilds once per switch).

## Who writes what

| File | Written by |
|---|---|
| `REGISTRY.md` | hub (`workhub new` / `archive`, stream-new / stream-archive skills); a lead for its own initiative via stream-new |
| `streams/<name>.md` | that stream's sessions; the hub appends `hub:` Log lines; a lead appends `<lead>:` lines; other streams append `<stream>:` lines |
| `daily/*.md` | hub only |
| `worklog.md` | hub only (wrap-up; spend snapshots from the user's numbers) |
| `initiatives.md` | hub, facts only, `TBD` otherwise |
| `knowledge/*.md` | only `/workhub:share-fact`, on the user's choice (sessions may suggest) |
| process stream `## Improvements` | any session appends one line; statuses changed by the retro |
| `retro/*.md` | `/workhub:retro` |
| `reports/*.md` | `/workhub:report` |
| `upstream/*.md` | `/workhub:upstream` |
| `hub.config.md`, `rules.local.md`, docs | user request or an approved retro change only |

Logs are append-only: never edit or delete a Log line.

## What goes where
- Code repos: structure and durable knowledge only (architecture, conventions, decisions, runbooks). No status, task lists or plans.
- Repo memory (Claude memory per project dir): knowledge about that repo. No status.
- Instance: everything that changes daily.
- Knowledge files: durable facts across repos for an initiative. Claude memory is per project dir, so worktrees don't share it; knowledge files fill that gap.

## Git
- Code: the main checkout stays on the default branch and is never edited. One worktree per code stream at `<paths.worktrees>/<repo>/<stream>`, created detached at a fresh `origin/HEAD`. Each step: ticket (optional), branch from the fresh default branch, commit, PR. Parallel steps: an extra worktree `<stream>-<step>`, removed after merge (`workhub wt-clean`). Commit, push, PR and ticket actions: state the plan, act after the user approves.
- Instance repo: direct commits to main. Add only changed files, commit, `git pull --rebase -q`, push (per `git:` in `hub.config.md`). On conflicts keep both lines (logs are append-only). Never force-push.

## Writing
- Facts with sources; mark guesses ("likely, not verified"); keep verified facts apart from inferences.
- Neutral wording about people. No meta-narrative, no time estimates, no `---` separators.
- The instance is private: never paste stream files into shared channels.

## Context and models
- Default a mid-tier model; the strongest model for design, hard root-causing, retro, doctor and leads; the smallest for routine checks (source subagents).
- One work item per session; clear when switching topics; compact at natural breakpoints.
- Push heavy log, data and code reading into subagents; only conclusions enter the main context.
- Prefer CLI output (`workhub status`) over reading many files.
- Keep the prompt cache warm: avoid editing `CLAUDE.md` or settings mid-session.
- If the instance has an external search or assistant tool (an overlay), prefer one condensed query to many raw reads.
