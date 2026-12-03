# workhub

A Claude Code plugin for running many parallel pieces of work without one huge session. A **hub** session keeps status, plans the day and logs deliveries; each **stream** (one unit of work) gets its own small session. All state lives in plain Markdown files in a private git repo (an **instance**), so any session can be closed, restarted or switched to another model without losing anything.

Version 0.1.0. How it works: [docs/concept.md](docs/concept.md).

## Requirements
- Claude Code, git, Python 3.9+ (the macOS `python3` is enough; no packages).
- Optional: `gh` (GitHub status and inbox), MCP servers for other sources (tracker, chat, email, calendar), iTerm2 on macOS (colors and badges per initiative).

## Install

```
claude plugin marketplace add ivbsoftware/workhub
claude plugin install workhub@workhub
```

Update: `claude plugin marketplace update workhub`, then `claude plugin update workhub@workhub` and restart sessions. From a local clone: `claude plugin marketplace add <clone>` (loads in place; `/reload-plugins` after edits).

## First run

`workhub` is on the PATH inside Claude sessions. For the first run in a plain terminal, call it from the plugin's marketplace folder:

```
~/.claude/plugins/marketplaces/workhub/bin/workhub init ~/hubs/home
```

It creates the instance (a git repo with templates and the process stream `wh-process`) and prints the lines to add to `~/.zshrc`: `WORKHUB_HOME` and a PATH entry for `workhub`. Optional: the scrub pre-commit hook and the status line it offers. Add a private remote to the instance repo when you have one.

## Quickstart

```
workhub start hub                 # terminal tab 1: the hub session
```
In the hub: `/workhub:stream-new` (e.g. "a docs stream hr-kitchen in a new initiative home-renovation: pick a contractor"); it prints the start command.
```
workhub start hr-kitchen          # terminal tab 2: the stream session
```
In the stream: work, then `/workhub:stream-save`. Back in the hub: `/workhub:today` in the morning, `/workhub:wrap-up` in the evening, `workhub check` any time.

Inside a session, `! workhub help` prints the commands for the role you are in.

## Docs
- [concept.md](docs/concept.md): problem, idea, concepts, a day.
- [rules.md](docs/rules.md): sessions, who writes what, git, writing, context.
- [procedures.md](docs/procedures.md): what to use when.
- [formats.md](docs/formats.md): all files and the config.
- [upstream.md](docs/upstream.md): scrub and upstream notes.
- [setup-mac.md](docs/setup-mac.md): iTerm2, status line, reply style.
- [spec.md](docs/spec.md): build spec; [CONTRIBUTING.md](CONTRIBUTING.md).

## Cheat sheet

<!-- cheatsheet -->
- [terminal] `workhub init <path>` - create an instance
- [terminal] `workhub start <stream|hub>` - open a session in this tab (`-r` resumes)
- [terminal] `workhub status [stream]` - all streams, or one in detail
- [terminal] `workhub wt-clean` - remove merged, clean worktrees
- [terminal] `workhub styles` - build iTerm2 profiles per initiative
- [terminal] `workhub check` - health check of the instance
- [terminal] `workhub scrub <paths>` - check text against the denylists (`--staged` for commits)
- [hub] `/workhub:today` - morning plan (`quick` skips sources)
- [hub] `/workhub:inbox` - sweep sources, sort new items into streams
- [hub] `/workhub:wrap-up` - end of day: log deliveries to the work log
- [hub] `/workhub:stream-new` - create a stream
- [hub] `/workhub:stream-archive` - archive a finished stream
- [hub] `/workhub:retro` - periodic process review
- [hub] `/workhub:doctor` - audit instance against reality
- [hub] `/workhub:report` - monthly value report
- [hub] `/workhub:upstream` - draft a scrubbed note proposing a change to core
- [lead] `/workhub:stream-new` - create a stream in own initiative
- [lead] `/workhub:stream-status` - cross-stream status of the initiative
- [lead] `/workhub:stream-save` - save the lead file
- [stream] `/workhub:stream-status` - where this stream is
- [stream] `/workhub:stream-save` - save the stream file (before closing)
- [lead] `/workhub:share-fact` - share a fact with other streams
- [stream] `/workhub:share-fact` - share a fact with other streams
<!-- /cheatsheet -->

## License

MIT
