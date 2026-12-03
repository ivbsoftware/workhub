# workhub

A Claude Code plugin for running many parallel pieces of work without one huge session. A **hub** session keeps status, plans the day and logs deliveries; each **stream** (one unit of work) gets its own small session. All state lives in plain Markdown files in a private git repo (an **instance**), so any session can be closed, restarted or switched to another model without losing anything.

Status: in development (pre-0.1). Design: [docs/spec.md](docs/spec.md).

## Install

```
claude plugin marketplace add ivbsoftware/workhub
claude plugin install workhub@workhub
```

From a local clone: `claude plugin marketplace add <clone>` instead of the first line.

## Quickstart

```
workhub init ~/hubs/home          # create an instance (private git repo with your data)
workhub new hr-kitchen home-renovation docs - sonnet "pick contractor"
workhub start hr-kitchen          # in a new terminal tab
workhub start hub                 # the hub session, in another tab
```

Inside a session, `! workhub help` prints the commands for the role you are in. Mac setup (iTerm2 colors, status line, reply style): [docs/setup-mac.md](docs/setup-mac.md).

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
