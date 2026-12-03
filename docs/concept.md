# Concept

## Problem
One person runs many parallel pieces of work: repos, documents, chats, tickets. One long Claude Code session per project grows a huge context, mixes topics and loses details. Status lives in the person's head and in scattered threads.

## Idea
Separate coordination from work, and keep all state in plain Markdown files in a git repo. Any session can be closed, restarted or switched to another model without losing anything; each session's context stays small and on topic.

## Concepts
- **Instance**: a folder, usually its own private git repo, holding all data for one life context (`~/hubs/work`, `~/hubs/home`). The plugin (core) never holds user data.
- **Initiative**: a long-running area of responsibility (`home-renovation`, `side-project`), with a short prefix used in stream names (`hr-`, `sp-`). Defined in `initiatives.md`. Initiatives group streams; knowledge, the work log, reports and terminal styles are per initiative.
- **Stream**: one unit of ongoing work inside an initiative (`hr-kitchen`, `sp-api`): one file in `streams/`, a default model, its own sessions. Kinds:
  - `code`: changes a repo; works in its own git worktree;
  - `docs`: documents, messages, coordination; works in the instance root;
  - `lead`: one per initiative (`<prefix>-lead`): cross-stream status, planning, delegation; never codes. An initiative can instead set `lead: hub`.
- **Hub session**: runs in the instance root; knows all streams. Status, daily plan, inbox, wrap-up, work log, creating and archiving streams, reports. Does no stream work.
- **Stream session**: runs in the stream's folder, first prompt `stream: <name>`; reads its stream file first, works on that stream only, saves its stream file before ending. A **lead session** is the same for a lead stream.
- **Knowledge files**: durable facts shared across streams: `knowledge/<initiative>.md` and `knowledge/_root.md` (all streams). Written only when the user chooses to share a fact.
- **Daily file**: `daily/YYYY-MM-DD.md`: morning plan, inbox sweeps, evening wrap-up.
- **Work log**: one line per delivered item with evidence; feeds the monthly value report and the retro.
- **Process stream** (`wh-process`): its Improvements section is the inbox for process ideas from any session; the retro decides them.

## Layers

| Layer | Holds | Read by |
|---|---|---|
| user `~/.claude/CLAUDE.md` | personal preferences, pointer to the instance | every session |
| repo `CLAUDE.md` + repo memory | how that repo works | sessions in that repo |
| instance `REGISTRY.md` | list of streams | hub, CLI |
| instance `streams/<name>.md` | status, steps, waiting on, log | that stream + hub |
| instance `knowledge/*.md` | durable shared facts | stream sessions at start |
| instance `worklog.md` | delivered items with evidence | hub, reports |
| ticket tracker / code host | team-visible tickets, PRs | everyone; the hub cross-checks |

## Why it holds up
Only one habit needs discipline: stream sessions save their stream file (`/workhub:stream-save`). When that is missed, the hub sees a stale `Updated:` date and checks real state (git, PRs, tickets, messages). `workhub check` and `/workhub:doctor` find drift. Nothing silently breaks.

## A day
1. Morning, in the hub: `/workhub:today` shows what is running, what changed overnight, and up to five actions with the command for each.
2. Work happens in stream sessions, one per tab (`workhub start <stream>`). Each saves its file when it stops or opens a PR.
3. During the day, `/workhub:inbox` in the hub sorts new messages, reviews and tickets into streams.
4. Evening, in the hub: `/workhub:wrap-up` logs what was delivered.
5. Weekly `/workhub:retro`, monthly `/workhub:report`, `/workhub:doctor` when something looks off.

More: [rules.md](rules.md) (who does what), [procedures.md](procedures.md) (what to use when), [formats.md](formats.md) (files).
