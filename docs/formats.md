# File formats

All instance files are Markdown (plus one JSON state file). The CLI reads and writes `REGISTRY.md`, stream headers and `initiatives.md`; skills follow the formats below.

## Instance layout
```
<instance>/
├── hub.config.md            config (YAML block)
├── CLAUDE.md                hub-session instructions (from the template)
├── rules.local.md           instance-only rules
├── REGISTRY.md              list of streams
├── initiatives.md
├── worklog.md
├── streams/<name>.md, streams/archive/<name>.md
├── knowledge/_root.md, knowledge/<initiative>.md
├── daily/YYYY-MM-DD.md
├── retro/YYYY-MM-DD.md
├── reports/YYYY-MM.md
├── upstream/YYYY-MM-DD-<slug>.md
├── inbox/state.json
├── scrub-words.txt          instance denylist
└── .claude/skills/          instance overlays (extra skills, source adapters)
```

## hub.config.md
Markdown with one fenced `yaml` block. Missing keys use the defaults below; `workhub check` warns on unknown keys. Parser: a stdlib YAML subset (block maps, flow maps and lists, quoted or plain scalars, `#` comments; no block lists).

```yaml
user:
  name: "Alex"                   # display name in prompts and outputs
paths:
  worktrees: "~/build/wt"        # code-stream worktrees: <root>/<repo>/<stream>
  repos: "~/build"               # default parent for main checkouts (hint only)
git:
  auto_commit: true              # skills and CLI commit after edits
  remote: true                   # also pull --rebase + push, when a remote exists
sessions:
  default_model: sonnet          # registry default for new streams and the hub
  lead_model: opus
  stale_days: 3                  # active stream older than this = stale (!)
  terminal: auto                 # auto | iterm | none
sources:
  github:  {enabled: true, host: "github.com"}
  jira:    {enabled: false, site: "", jql_extra: ""}
  slack:   {enabled: false, user_id: "", via: "mcp"}
  email:   {enabled: false, via: "mcp"}
  calendar: {enabled: false, via: "mcp"}
  # overlay: <key>: {enabled: true, module: overlay} -> .claude/skills/<key>-adapter/SKILL.md
worklog:
  file: worklog.md
  effort_unit: "pro-days"
  rounding: 0.25
  discovery: {enabled: true, k_days: 2}
report:
  enabled: true
  readers: []                    # named in the report header
  rate_per_unit: 0               # money per effort unit; 0 = omit money
  currency: "USD"
  cost_tiers: []                 # e.g. [{name: "T1", max: 200}, {name: "T2", max: 800}]
  spend_source: manual
  ignore_dirs: []                # transcript dirs never counted or flagged
styles:                          # iTerm2 only
  font: ""                       # empty = inherit from the default profile
  font_size: 0
  initiatives:
    hub: {tab: "#268bd2", badge: "HUB"}
    home-renovation: {theme: solarized-light, tab: "#cb4b16", badge: stream}
```
Environment overrides: `WORKHUB_HOME` (instance), `WORKHUB_WT` (worktree root), `WORKHUB_SCRUB_LISTS` (extra denylists, colon-separated).

## REGISTRY.md
Intro line, legend, one table; header order fixed.
```
| stream | initiative | kind | repo | model | state | goal |
|---|---|---|---|---|---|---|
| hr-kitchen | home-renovation | docs | - | sonnet | active | pick contractor and schedule kitchen work |
| sp-api | side-project | code | ~/build/side-project | sonnet | active | public API v1 |
| sp-lead | side-project | lead | - | opus | active | lead of side-project: cross-stream status, planning, delegation; no code |
```
`kind`: code | docs | lead. `state`: active | paused | archived. `repo`: main checkout path for code, `-` otherwise. Names: `[a-z0-9][a-z0-9-]*`, convention `<prefix>-<topic>`.

## initiatives.md
One section per initiative; facts only, `TBD` where unknown.
```
## home-renovation
- prefix: hr
- dirs: home-reno            # Claude transcript dirs mapped here (paths or short names, comma-separated)
- lead: stream               # or "hub": the hub acts as lead
- status: active
- what: kitchen and bathroom renovation
- outcome: TBD
- metrics: TBD
- stakeholders: TBD
- timeline: TBD
```

## Stream file
```
# <stream>

Initiative: <id> | Kind: code|docs | Repo: <path or -> | Model: <model>
Goal: <one line>
Status: now: <task or -> | queued: <N>[ | waiting: <item> on <who>]
Updated: YYYY-MM-DD

## Steps
| Step | Ticket | Branch | PR | Status |
|---|---|---|---|---|

## Now / Next

## Waiting on
- <who> - <what> - <where to check: thread link, ticket link, PR URL>

## Links

## Log
- YYYY-MM-DD <fact, with link>
```
- Status line at most 70 characters, one "now". queued = could do, not started. waiting = the next step is someone else's.
- Every Waiting on item has a checkable pointer; `/workhub:today` checks exactly these.
- Log is append-only. Lines from others are prefixed: `hub: ...`, `<lead>: ...`, `<other-stream>: ...`.

**Lead file**: same header; sections `Plan` (priorities, order, dependencies), `Delegated` (table: Date | Stream | Task | How | Status), `Findings`, `Waiting on`, `Log`.

**Process stream**: a stream file plus `## Improvements` and `## Retros` (table: Date | Period | Changes adopted). Improvement line:
```
- YYYY-MM-DD | <source session> | <idea or problem> | <evidence> | open
```
Status: open, adopted (where), rejected (why), done.

## Knowledge file
```
# <initiative or root> knowledge

Shared facts chosen by the user via /workhub:share-fact. Facts only, with sources; no status.

## Systems
## People and teams
## Decisions
## Gotchas
- <fact>. Source: <link or source stream> (YYYY-MM-DD)
```

## Daily file
`# YYYY-MM-DD`, then:
- `## Plan` with `### Running now`, `### Not running`, `### Changed since`, `### Today` (written by today; a rerun replaces it);
- `## Inbox HH:MM` per sweep (appended by inbox);
- `## Wrap-up` with `### Items logged`, `### Gaps`, `### Carry-over` (written by wrap-up).

## Work log
Header with a method pointer, then `## Spend snapshots`, `## Optimizations`, `## YYYY-MM` per month.
```
- YYYY-MM-DD | <initiative> | <work item> | <outcome> | <S|M|L> | ~N <effort_unit>[, disc D] | <evidence>
- spend | YYYY-MM-DD | mtd 120 | projected 300
```
Rules: `modules/value/method.md`. `workhub check` fails on lines that don't parse.

## Retro file
```
# Retro <start>..<end>
## Findings (max 3, each with evidence)
## Changes proposed (max 3: what, where, expected effect)
## Last retro's changes: worked / didn't
## Inbox decisions
## Numbers
```

## Report
`reports/YYYY-MM.md`, generated by `modules/value/report.py`: header (period, readers), Totals, Per initiative, Usage by initiative and by model, Optimizations in use, Method.

## Upstream note
`upstream/YYYY-MM-DD-<slug>.md`: `## Problem`, `## Evidence` (paraphrased), `## Proposed change`, `## Tried in an instance`. See [upstream.md](upstream.md).

## inbox/state.json
```json
{"github": "2026-01-31T08:00:00Z", "slack": "2026-01-31T08:00:00Z", "failed": ["email"]}
```
Per source: UTC time of its last successful check; `failed`: sources that failed in the last sweep.
