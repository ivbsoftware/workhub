# Procedures: what to use when

`! workhub help` in any session prints the commands for the role you are in; `workhub help --all` lists all.

## Situations

| Situation | Where | Use |
|---|---|---|
| Start of the day | hub | `/workhub:today` (`quick`: instance files only, no sources) |
| What came in since the last check | hub | `/workhub:inbox` (`retry` re-runs failed sources) |
| Open a stream or the hub | terminal tab | `workhub start <stream>` / `workhub start hub`; `-r` resumes without a first prompt |
| Jump to a running session | anywhere | `! workhub start <stream>` (switches to its tab in iTerm2, else prints its terminal) |
| Where is this stream | stream | `/workhub:stream-status` |
| Stopping, or a PR opened or merged | stream | `/workhub:stream-save` |
| Overview of all streams | anywhere | `! workhub status`; one stream: `! workhub status <stream>` |
| New piece of work | hub, or a lead for its initiative | `/workhub:stream-new` |
| Work finished | hub | `/workhub:stream-archive`, then `workhub wt-clean` for its worktree |
| A fact other streams need | any | `/workhub:share-fact` (initiative, all streams, or named streams) |
| A process problem or idea | any | one line in the process stream's `## Improvements` |
| End of the day, or missed days | hub | `/workhub:wrap-up [date or range]` |
| Weekly | hub | `/workhub:retro` |
| Monthly | hub | `/workhub:report [YYYY-MM]` |
| Something looks off | hub | `workhub check` (fast, mechanical), then `/workhub:doctor` (judgment) |
| A change core should get | hub | `/workhub:upstream` (scrubbed text note, carried by hand) |

## Rhythm
- **Daily**: today in the morning, inbox when needed, stream sessions for the work, wrap-up in the evening. Missed wrap-ups are caught by the next today and by `check`.
- **Weekly**: retro: findings, at most three changes, decisions on the process improvements inbox.
- **Monthly**: report: complete the work log, add a spend snapshot, generate, fill TBDs.

## Code streams
- `workhub start <stream>` creates the worktree on first start (detached at fresh `origin/HEAD`) and opens the session there.
- Per step: branch from the fresh default branch in the worktree, commit, PR; `/workhub:stream-save` after opening and after merging.
- `workhub status` shows each code stream's branch and PR state (with `gh`); `workhub wt-clean` removes clean worktrees whose PR is merged, asking per worktree (in a plain terminal).

## Sources
- Enable sources in `hub.config.md` under `sources:` (`github`, `jira`, `slack`, `email`, `calendar`). GitHub uses the `gh` CLI (`gh auth login`); the others need an MCP server for that service connected to Claude Code.
- An instance-specific source: write an overlay skill `.claude/skills/<key>-adapter/SKILL.md` following the shape of the core adapters (`modules/sources/*.md`) and list it as `<key>: {enabled: true, module: overlay}`.
- A source that fails is reported as "not checked", never as "nothing new"; its timestamp in `inbox/state.json` stays, so the next sweep covers the gap.

## Value tracking
- Work lines follow `modules/value/method.md`; wrap-up drafts them, you correct them.
- Usage stats read local Claude Code transcripts. Map transcript folders to initiatives with `dirs:` in `initiatives.md`; ignore other work on the same machine with `report.ignore_dirs`.

## Setup and terminals
- Mac setup (iTerm2 colors and badges, status line, reply style): [setup-mac.md](setup-mac.md).
- `workhub styles --apply` writes iTerm2 profiles per initiative; elsewhere `start` only sets the tab title.
- Scrub hook for an instance that writes upstream notes: [upstream.md](upstream.md).
