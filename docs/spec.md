# workhub core: build spec

Build spec for `github.com/ivbsoftware/workhub` (MIT). A fresh Claude Code session builds the repo from this file alone. Everything here is generic; no prior code exists to copy.

## How to use this spec

1. Clone the repo and open it: `git clone https://github.com/ivbsoftware/workhub.git <clone> && cd <clone>` (`<clone>` = any local path).
2. Start Claude Code with a strong model for design work: `claude --model opus`.
3. Prompt: "Build the workhub plugin from `docs/spec.md`. Do milestone 1 of section 11 (Build order), run `claude plugin validate .`, then stop and show me the result." Then continue one milestone at a time.
4. After milestone 5, dogfood in a separate instance folder (not inside the repo): `claude plugin marketplace add <clone>`, `claude plugin install workhub@workhub`, `workhub init ~/hubs/home`. Edits to the plugin apply after `/reload-plugins`.
5. Keep this spec current: when a decision changes during the build, update the matching section in the same commit.
6. Section 12 (Open items) lists choices for the user; the building session asks instead of guessing.

## 1. Purpose and concepts

Problem: one person runs many parallel pieces of work (repos, documents, chats, tickets). One long Claude Code session per project grows a huge context, mixes topics, and loses details. Status lives in the person's head and in scattered threads.

Idea: separate coordination from work, and keep all state in plain Markdown files in a git repo. Any session can be closed, restarted, or switched to another model without losing anything; each session's context stays small and on topic.

Concepts:
- **Instance**: a folder (usually its own private git repo) holding all data for one life context, e.g. `~/hubs/work`, `~/hubs/home`. Core never holds user data.
- **Initiative**: long-running area of responsibility, e.g. `home-renovation`, `side-project`, `taxes`. Defined in the instance's `initiatives.md`. Has a short prefix used in stream names (`hr-`, `sp-`, `tx-`).
- **Stream**: one unit of ongoing work inside an initiative, e.g. `hr-kitchen`, `sp-api`. One file in `streams/`, one home folder, a default model, its own sessions.
  - kind `code`: changes a repo; gets its own git worktree.
  - kind `docs`: documents, messages, coordination; runs in the instance root.
  - kind `lead`: one per initiative (`<prefix>-lead`); cross-stream status, planning, delegation; never codes.
- **Hub session**: runs in the instance root. Knows all streams; status, daily plan, inbox, wrap-up, work log, create/archive streams. Does no stream work.
- **Stream session**: runs in the stream's home folder; first prompt `stream: <name>`; reads its stream file first; works on that stream only; saves its stream file before ending.
- **Lead session**: like a stream session for a `lead` stream; runs in instance root.
- **Knowledge files**: durable facts shared across streams: `knowledge/<initiative>.md` and `knowledge/_root.md` (all streams). Written only on the user's choice.
- **Daily plan**: `daily/YYYY-MM-DD.md`: morning plan, inbox sweeps, evening wrap-up.
- **Work log**: one line per delivered item; feeds reports and self-review.
- **Retro**: periodic process review; reads an improvements inbox, proposes max 3 changes.
- **Process improvements inbox**: a section in a dedicated process stream file (default `streams/<prefix>-process.md`, created by `workhub init`) where any session appends one line per process idea/problem.

Why it holds up: only one habit needs discipline (stream sessions save their stream file). When missed, the hub sees a stale `Updated:` date and checks real state (git, PRs, tickets, messages). Nothing silently breaks.

Layers (what lives where):

| Layer | Holds | Read by |
|---|---|---|
| user `~/.claude/CLAUDE.md` | personal preferences, pointer to instance(s) | every session |
| repo `CLAUDE.md` + repo memory | how that repo works | sessions in that repo |
| instance `REGISTRY.md` | list of streams | hub, CLI |
| instance `streams/<name>.md` | status, steps, waiting on, log | that stream + hub |
| instance `knowledge/*.md` | durable shared facts | stream sessions at start |
| instance `worklog.md` | delivered items with evidence | hub, reports |
| ticket tracker / code host | team-visible tickets, PRs | everyone; hub cross-checks |

## 2. Decisions

- **Distribution**: Claude Code plugin named `workhub`. The repo is also its own marketplace. Install: `claude plugin marketplace add ivbsoftware/workhub` then `claude plugin install workhub@workhub`.
- **Skills** are namespaced by the plugin: `/workhub:today`, `/workhub:inbox`, `/workhub:wrap-up`, `/workhub:stream-new`, `/workhub:stream-save`, `/workhub:stream-status`, `/workhub:stream-archive`, `/workhub:share-fact`, `/workhub:retro`, `/workhub:doctor`, `/workhub:report`. Later: `/workhub:upstream`. No `hub-` prefix.
- **Plugin file formats** (verified against code.claude.com plugin docs, Dec 2026):
  - `.claude-plugin/plugin.json`: only `name` required. Use `name`, `version`, `description`, `author` (`{name}` required inside), `homepage`, `repository`, `license: "MIT"`, `keywords`. Kebab-case name; names starting `claude-`/`anthropic-` are reserved.
  - `.claude-plugin/marketplace.json`: required `name`, `owner` (`{name}`), `plugins` array; each entry needs `name` and `source`. Relative `source` is written from the marketplace root (the dir containing `.claude-plugin/`), must start `./`, no `..`. Entry `name` must equal the manifest `name`.
  - Default layout at plugin root: `skills/<name>/SKILL.md`, `hooks/hooks.json`, `bin/` (files there are on the Bash tool's PATH while the plugin is enabled), `commands/`, `agents/`. Only `plugin.json` goes inside `.claude-plugin/`.
  - `${CLAUDE_PLUGIN_ROOT}` is substituted inline in skill Markdown bodies; it is NOT in the Bash tool environment, so skills write the path literally via the substitution.
  - A `CLAUDE.md` at plugin root is not loaded as context and `claude plugin validate` warns; put contributor guidance in `CONTRIBUTING.md`.
  - Commands: `claude plugin validate .` (add `--strict` in CI), `claude plugin marketplace add ./path` (local, loads in place; edits apply on next session or `/reload-plugins`), `claude plugin install workhub@workhub`, `claude plugin list`, `claude plugin details workhub`.
- **Core vs instance**: core = framework (CLI, skills, templates, docs, modules). Data lives in instance folders, one per life context. Instance located by `WORKHUB_HOME`, else by walking up from cwd to a folder containing `hub.config.md`, else error with a hint to run `workhub init`.
- **Instance config**: `hub.config.md` (Markdown with one fenced YAML block; human-readable, parsed by the CLI). Holds user display name, paths, enabled source modules + params, work-log format, report module on/off + params, optional terminal styling.
- **Generic modules in core**: value/ROI tracking (work log to monthly report, parameters per instance) and source adapters (Slack, Jira, GitHub, email, calendar), each a Markdown adapter description that skills follow, enabled per instance.
- **Overlays**: instance-specific skills, sources (e.g. an internal search tool), and rules live in the instance's `.claude/skills/` and `rules.local.md`, never in core.
- **CLI**: one Python 3 script `workhub` (stdlib only) with subcommands `status`, `new`, `start`, `archive`, `check`, `help`, `wt-clean`, `styles`, plus `init`, `scrub`. No hard-coded home paths. iTerm integration optional, macOS-only, auto-disabled elsewhere.
- **Upstream flow**: ideas from instances reach core only as text-only scrubbed notes (no code or data copy). Core ships a denylist scrub check (word list configurable per instance) and a pre-commit hook template. Later skill `/workhub:upstream` drafts such a note.
- **State in files**: Markdown + git, single writer per file, append-only logs. No database (revisit only if many agents write concurrently or multi-user).
- **Simplest design first**: new process needs go into an existing skill or rhythm point; a new command only by explicit user request or a retro decision.

## 3. Repo layout

```
workhub/                         # repo root = marketplace root = plugin root
├── .github/workflows/ci.yml     # validate --strict, tests (3.9, current), scrub
├── .claude-plugin/
│   ├── plugin.json
│   └── marketplace.json         # one entry: {"name":"workhub","source":"./"}
├── bin/
│   └── workhub                  # Python CLI, executable, stdlib only
├── skills/
│   ├── today/SKILL.md
│   ├── inbox/SKILL.md
│   ├── wrap-up/SKILL.md
│   ├── stream-new/SKILL.md
│   ├── stream-save/SKILL.md
│   ├── stream-status/SKILL.md
│   ├── stream-archive/SKILL.md
│   ├── share-fact/SKILL.md
│   ├── retro/SKILL.md
│   ├── doctor/SKILL.md
│   ├── report/SKILL.md
│   └── upstream/SKILL.md
├── modules/
│   ├── sources/                 # adapter descriptions read by inbox/today
│   │   ├── slack.md
│   │   ├── jira-tracker.md
│   │   ├── github.md
│   │   ├── email.md
│   │   └── calendar.md
│   └── value/
│       ├── method.md            # work-log + report method
│       └── report.py            # parses work log, writes report (stdlib)
├── templates/
│   ├── instance/                # copied by `workhub init`
│   │   ├── hub.config.md
│   │   ├── CLAUDE.md            # hub-session instructions
│   │   ├── REGISTRY.md
│   │   ├── initiatives.md
│   │   ├── worklog.md
│   │   ├── rules.local.md
│   │   ├── knowledge/_root.md
│   │   ├── scrub-words.txt
│   │   └── .gitignore
│   ├── stream.md
│   ├── lead.md
│   ├── process-stream.md
│   └── hooks/pre-commit         # scrub hook template
├── extras/
│   └── statusline-command.sh    # status line; `workhub init` offers to install
├── docs/
│   ├── concept.md
│   ├── rules.md                 # sessions, who writes what, git, writing
│   ├── procedures.md            # what to use when
│   ├── formats.md               # all file formats (section 5)
│   ├── upstream.md
│   ├── setup-mac.md             # iTerm2, status line, reply style
│   ├── build-instructions.md    # for the session building core
│   └── spec.md                  # this file
├── tests/                       # unittest for CLI + report
├── README.md                    # install, quickstart, cheat sheet block
├── CONTRIBUTING.md
├── LICENSE                      # MIT, copyright ivbsoftware
└── scrub-words.txt              # core's own denylist (generic: secrets patterns)
```

- README contains a cheat sheet between `<!-- cheatsheet -->` and `<!-- /cheatsheet -->`; `workhub help` prints it filtered by role; `workhub check` verifies every skill appears in it.
- `bin/workhub` is on PATH inside Claude sessions automatically. For plain terminals: `workhub init` prints a one-line PATH/alias suggestion pointing at the installed plugin's `bin/` (or the user symlinks it into `~/.local/bin`).

## 4. Instance layout and config

```
<instance>/                      # e.g. ~/hubs/home, private git repo
├── hub.config.md
├── CLAUDE.md                    # from template; says "this is a hub session" + read rules
├── rules.local.md               # instance-only rules (optional)
├── REGISTRY.md
├── initiatives.md
├── worklog.md
├── streams/<name>.md, streams/archive/
├── knowledge/_root.md, knowledge/<initiative>.md
├── daily/YYYY-MM-DD.md
├── retro/YYYY-MM-DD.md
├── reports/YYYY-MM.md
├── inbox/state.json
├── scrub-words.txt              # instance denylist for upstream notes
└── .claude/skills/              # instance overlays (extra skills/sources)
```

Config schema (`hub.config.md`, YAML block inside):

```yaml
user:
  name: "Alex"                   # display name used in prompts/outputs
paths:
  worktrees: "~/build/wt"        # root for code-stream worktrees; <root>/<repo>/<stream>
  repos: "~/build"               # default parent for main checkouts (hint only)
git:
  auto_commit: true              # skills commit + pull --rebase + push after edits
  remote: true                   # false = commit only, no push
sessions:
  default_model: sonnet          # registry default for new streams
  lead_model: opus
  stale_days: 3                  # active stream older than this = stale (!)
  terminal: auto                 # auto | iterm | none
sources:                         # enabled source modules + params
  github:  {enabled: true, host: "github.com"}
  jira:    {enabled: false, site: "", jql_extra: ""}
  slack:   {enabled: false, user_id: "", via: "mcp"}
  email:   {enabled: false, via: "mcp"}
  calendar: {enabled: false, via: "mcp"}
worklog:
  file: worklog.md
  effort_unit: "pro-days"        # name of the human-effort estimate column
  rounding: 0.25
  discovery: {enabled: true, k_days: 2}
report:
  enabled: true
  readers: []                    # approvers/readers named in the report header, e.g. ["manager"]
  rate_per_unit: 0               # money per effort unit; 0 = omit money
  currency: "USD"
  cost_tiers: []                 # e.g. [{name: "T1", max: 200}, {name: "T2", max: 800}]
  spend_source: manual           # manual snapshots appended to worklog
  ignore_dirs: []                # transcript dirs never counted or flagged: paths ("~/x") or short names
styles:                          # optional, iTerm only
  font: ""                       # empty = inherit from the default iTerm2 profile
  font_size: 0                   # 0 = 12 when font is set
  initiatives:                   # theme unset = inherit colors; badge default: stream name (hub: none)
    hub: {tab: "#268bd2", badge: "HUB"}
    home-renovation: {theme: solarized-light, tab: "#cb4b16", badge: stream}
```

- Unknown keys: `workhub check` WARNs. Missing optional sections use defaults above.
- Parser: stdlib subset of YAML (block maps, flow maps and lists, quoted/plain scalars, `#` comments); no block lists.
- Env overrides: `WORKHUB_HOME` (instance), `WORKHUB_WT` (worktree root).

## 5. File formats

**REGISTRY.md**: intro line, column legend, one table. CLI reads/writes it; header order fixed.

```
| stream | initiative | kind | repo | model | state | goal |
|---|---|---|---|---|---|---|
| hr-kitchen | home-renovation | docs | - | sonnet | active | pick contractor and schedule kitchen work |
| sp-api | side-project | code | ~/build/side-project | sonnet | active | public API v1 |
| sp-lead | side-project | lead | - | opus | active | lead of side-project: cross-stream status, planning, delegation; no code |
```
- `state`: active | paused | archived. `repo` = main checkout path for code, `-` otherwise. Name regex `[a-z0-9][a-z0-9-]*`, convention `<prefix>-<topic>`.

**Stream file** (`templates/stream.md`):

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
- <who> - <what> - <where to check: thread link/id, ticket key, PR URL>

## Links

## Log
- YYYY-MM-DD <fact, with link>
```
- Status line ≤70 chars. One "now". queued = could do, not started. waiting = next step is someone else's.
- Log is append-only. Foreign lines are prefixed: `hub: ...`, `<lead>: ...`, `<other-stream>: ...`.
- Waiting on items carry a checkable pointer; `/workhub:today` reads exactly these.

**Lead file** (`templates/lead.md`): same header; sections `Plan` (priorities, order, dependencies), `Delegated` (table: Date | Stream | Task | How (message / Log line) | Status), `Findings`, `Waiting on`, `Log`.

**initiatives.md**: one `## <id>` section each, bullets:
```
## home-renovation
- prefix: hr
- dirs: home-reno            # Claude project dir names mapped here (for usage stats)
- lead: stream               # or "hub" = hub acts as lead
- status: active
- what: kitchen and bathroom renovation
- outcome: TBD
- metrics: TBD
- stakeholders: TBD
- timeline: TBD
```
- Facts only; `TBD` where the user has not supplied a value.

**worklog.md**: header with method pointer, then sections `## Spend snapshots`, `## Optimizations`, `## YYYY-MM`. Work line (pipe-separated, parsed by `report.py`):
```
- YYYY-MM-DD | <initiative> | <work item> | <outcome, measurable where possible> | <S|M|L AI effort> | ~N <effort_unit>[, disc D] | <evidence: PR, ticket, link, doc>
- spend | YYYY-MM-DD | mtd 120 | projected 300
```

**Knowledge file**:
```
# <initiative or root> knowledge

Shared facts chosen by the user via /workhub:share-fact. Facts only, with sources; no status.

## Systems
## People and teams
## Decisions
## Gotchas
- <fact>. Source: <link or source stream> (YYYY-MM-DD)
```

**Daily file** `daily/YYYY-MM-DD.md`: `# YYYY-MM-DD`, `## Plan` (Running now / Not running / Changed since / Today), `## Inbox HH:MM` (appended per sweep), `## Wrap-up` (items logged, gaps, carry-over).

**Retro file** `retro/YYYY-MM-DD.md`:
```
# Retro <start>..<end>
## Findings (max 3, each with evidence)
## Changes proposed (max 3: what, where, expected effect)
## Last retro's changes: worked / didn't
## Inbox decisions
## Numbers
```

**Process stream** (`templates/process-stream.md`): stream file plus `## Improvements` and `## Retros` (table: Date | Period | Changes adopted). Improvement line:
```
- YYYY-MM-DD | <source session> | <idea or problem> | <evidence> | open
```
Status values: open, adopted (where), rejected (why), done.

**inbox/state.json**: `{"<source>": "<ISO time of last successful check>", ..., "failed": ["<source>"]}`.

## 6. Rules

Sessions:

| Session | Runs in | Does | Never |
|---|---|---|---|
| Hub | instance root | status, daily plan, inbox, wrap-up, work log, stream create/archive, reports | stream work (code, outbound messages, investigations) |
| Stream | worktree (code) or instance root (docs) | one stream's work | another stream's work; edit REGISTRY or worklog |
| Lead | instance root | one initiative: cross-stream status, planning, investigations, delegation, creating its streams after user approval | code; other initiatives; archiving (proposes, hub does it) |

- Stream session starts with `stream: <name>`, reads its stream file + knowledge files first; runs `/workhub:stream-save` before closing.
- Something affecting another stream: one `<source>: <fact>` line in that stream's Log.
- Messages to a running session: SendMessage if listed by ListAgents; else a Log line, and give the user the `workhub start <stream>` command (never resume with `-r` when there are new Log lines: a resumed session gets no first prompt and does not re-read its file).
- Model: registry default at start; the user may switch mid-session (cache rebuilds once per switch).

Who writes what:

| File | Written by |
|---|---|
| `REGISTRY.md` | hub (CLI `new`/`archive`, stream-new/archive skills); a lead for its own initiative via stream-new |
| `streams/<name>.md` | that stream's sessions; hub appends `hub:` Log lines; lead appends `<lead>:` lines; other streams append `<stream>:` lines |
| `daily/*.md` | hub only |
| `worklog.md` | hub only (wrap-up, spend snapshots on user numbers) |
| `initiatives.md` | hub, facts only, `TBD` otherwise |
| `knowledge/*.md` | only `/workhub:share-fact`, on the user's choice (sessions may suggest) |
| process stream Improvements | any session appends one line; statuses changed by retro |
| `retro/*.md` | `/workhub:retro` |
| `hub.config.md`, `rules.local.md`, docs | user request or approved retro change only |

What goes where:
- Code repos: structure and durable knowledge only (architecture, conventions, decisions, runbooks). No status, task lists, or plans.
- Repo memory: knowledge about that repo. No status.
- Instance: everything that changes daily.
- Knowledge files: durable cross-repo facts for an initiative. Claude memory is per project dir, so worktrees do not share it; knowledge files fill that gap.

Git:
- Code: main checkout stays on the default branch, never edited. One worktree per code stream at `<worktrees>/<repo>/<stream>` (created detached at fresh `origin/HEAD`). Each step: ticket (optional) then branch from fresh default branch, commit, PR. Parallel steps: extra worktree `<stream>-<step>`, removed after merge. Commit/push/PR/ticket actions: state the plan, act after user approval.
- Instance repo: direct commits to main. Add only changed files, commit, `git pull --rebase -q`, push. Conflicts: keep both lines (logs are append-only). Never force-push.

Writing:
- Facts with sources; mark guesses ("likely, not verified"). Separate verified facts from inferences.
- Neutral wording about people. No meta-narrative, no time estimates, no `---` separators.
- Instance is private; never paste stream files into shared channels.

Context hygiene and model routing (generic guidance in `docs/procedures.md`):
- Default a mid-tier model; strongest model for design, hard root-causing, retro, doctor, leads; smallest for routine checks.
- One work item per session; clear when switching topics; compact at natural breakpoints.
- Push heavy log/data reading into subagents; only conclusions enter the main context.
- Prefer CLI output (`workhub status`) over reading many files.
- Keep the prompt cache warm: avoid editing CLAUDE.md/settings mid-session.
- Prefer one condensed query to an external search/assistant tool over many raw reads, if the instance has one (overlay).

## 7. CLI spec (`bin/workhub`)

General: Python 3.9+, stdlib only. Resolves instance (section 2). `workhub <sub> ...`. Exit 1 on error with a one-line message. Running-session detection: `ps` processes on a terminal whose command is `claude` (or `node`/`bun` running `claude`), map `-n/--name/-r/--resume <name>` args to tty; unnamed sessions reported with cwd. Commands that change the instance (`new`, `archive`) commit only the files they touched per `git:` config (`auto_commit`; pull --rebase + push only if `remote` and a git remote exists).

- **`init [path] [--name NAME]`**: create an instance from `templates/instance/`. Printed paths (PATH line, hook, status line) use the marketplace clone (`<config>/plugins/marketplaces/workhub`) when the CLI runs from a versioned install copy, so they survive updates (path default cwd; name default `git config user.name`), create the process initiative `workhub` (prefix `wh`, `lead: hub`) and its stream `wh-process` (docs), `git init -b main`, initial commit, print setup hints (export `WORKHUB_HOME`, PATH line, optional pre-commit hook install, push once a private remote exists), offer to install `extras/statusline-command.sh` (interactive only; existing file kept as `.bak`; settings.json not edited). Refuse if `hub.config.md` or any template file exists, or if the path is inside the core clone.
- **`status [stream]`**:
  - No arg: table of non-archived streams grouped by initiative (initiative header shows `what`, and `(lead: hub)` or `(no lead)`); lead first, tree glyphs for members. Columns: STREAM, RUNNING (tty or `-`), MODEL, STATE, AGE (days since `Updated:`, `!` if active and > stale_days), STATUS (first 70 chars). Code streams: second line with worktree branch and PR state (via `gh` if available, else branch only). Footer: "Other running sessions" (named non-stream + unnamed with cwd). Optional usage line if the value module can compute it; never fail status on it.
  - With stream: print the stream file; code stream adds worktree path (exists/not created) and branch/PR. Lead: lead file, then each member's Status, Now/Next, Waiting on, running or not, and how to reach it.
- **`new <stream> <initiative> <code|docs|lead> <repo|-> <model> "<goal>"`**: validate name regex, kind, repo exists for code (`-` required otherwise), unique name (archived included), one non-archived lead per initiative; `|` in the goal becomes `/`. Append registry row (state active), write stream file from template (fill header, Status `now: - | queued: 0`, Updated today, first Log line "stream created"). If initiative has no lead and `lead:` is not `hub`, also create `<prefix>-lead` (lead_model). Warn if initiative missing from initiatives.md. Print `workhub start <name>`.
- **`start [-r] <stream|hub>`**: if the session is already running: focus its tab (iTerm) or print its tty; this works from anywhere, including inside a Claude session (`! workhub start <stream>`). Otherwise refuse when run inside a Claude session (env `CLAUDECODE=1` or no tty): print the command to run in a new terminal tab. Code stream: create worktree if missing (fetch, detached at `origin/HEAD`; `remote set-head --auto` if unset; local `HEAD` with a note when there is no origin). A worktree exists when `<path>/.git` exists. cd to home folder, apply style (optional), set tab title and env `WORKHUB_STREAM` (streams), `WORKHUB_HOME` (always; code worktrees live outside the instance), `CLAUDE_CODE_DISABLE_TERMINAL_TITLE=1`, then exec `claude -n <name> --model <model> "<first prompt>"`. First prompt (stream): `stream: <name> - read <instance>/streams/<name>.md and <knowledge files that exist> first, then summarize status and next step`. Lead: `stream: <name> - you are the lead of <initiative>: follow Lead sessions in rules; run workhub status <name>, read knowledge, show cross-stream status and next steps`. `hub`: cd instance root, `claude -n hub --model <default_model>`, print role-filtered help first. `-r`: `claude --resume <name> --model <model>` with no prompt.
- **`archive <stream>`**: set state archived, move file to `streams/archive/`, warn if worktree remains (suggest `wt-clean`).
- **`wt-clean`**: for each worktree under the root: branch, dirty flag, PR state. Removable = clean and (PR merged or detached with no branch). Ask y/N per removable one (only in an interactive terminal outside Claude; otherwise list them as removable); `git worktree remove`, then `git branch -d` (keep and explain if not fully merged, e.g. squash merges). Others listed as `keep`.
- **`check`**: deterministic health check; prints FAIL/WARN/INFO sorted, summary, exit 1 on any FAIL. Checks: registry row without stream file (FAIL); stream file without row (FAIL); archived without archive file (WARN); initiative not in initiatives.md (FAIL); code repo missing (FAIL); missing Status/invalid Updated (WARN); stale active streams (WARN); initiative without lead (WARN); orphan or dirty worktrees, merged branches still checked out (WARN/INFO); worklog lines that won't parse (FAIL); unmapped usage (WARN, if value module enabled); instance uncommitted or unpushed (WARN); last wrap-up > 3 days (WARN); improvements open > 14 days (WARN); skills missing from README cheat sheet and vice versa (WARN); config unknown keys (WARN); scrub hook not installed while upstream is in use (`upstream/` exists) (INFO). Also: no wrap-up recorded yet (INFO), instance without git remote (INFO), branch without upstream (WARN).
- **`help [--all]`**: print the README cheat sheet filtered by role. Role detection: `WORKHUB_STREAM` env, else cwd (instance root = hub, under worktree root = stream from path), else terminal. Lines are tagged `[terminal]`, `[hub]`, `[lead]`, `[stream]`. Non-terminal roles also list the terminal lines. Stream/lead roles also print "Not here (hub only): ...". Usable in a session as `! workhub help` (no tokens).
- **`styles [--apply]`**: iTerm only (macOS). Build dynamic profiles per initiative from `styles` config (theme, tab color, badge, font): "Hub", "Stream <initiative>", "Stream default". Profiles set only what is configured (font, theme colors, tab color, fixed badge); everything else is inherited from the default iTerm2 profile. Without `--apply` preview only; `--apply` writes `~/Library/Application Support/iTerm2/DynamicProfiles/workhub.json`. Themes: light, dark, solarized-light, solarized-dark, light-green. `start` switches the tab profile via escape codes; badge `stream` (the default for streams without a `badge` key) is set per tab by `start`, other badge text lives in the profile, `""` = none. No-op with a message elsewhere.
- **Terminal mode** (`sessions.terminal`): `auto` = iTerm features only when `TERM_PROGRAM=iTerm.app` on macOS and the profiles file exists (so off until `styles --apply`); `none` = tab title escape codes only.
- **`scrub [path...] [--staged]`**: case-insensitive regex match (a plain word matches as a substring) of core + instance `scrub-words.txt` + `WORKHUB_SCRUB_LISTS` files (one term or regex per line, `#` comments) against files (directories walked, `.git` skipped) or the staged content of changed files; binary files and the denylist files themselves skipped; print file:line:match; exit 1 on hits; a bad regex is an error. Used by the pre-commit hook, CI and `/workhub:upstream`.

## 8. Skills

Each `SKILL.md` has frontmatter `name` and `description` (trigger words included). Skills read `hub.config.md` first, call `workhub` CLI where possible, follow `modules/sources/*.md` via `${CLAUDE_PLUGIN_ROOT}`, and commit the instance per the git rule. Outputs are shown first, then saved.

- **today** (hub; "today", "morning", "plan the day"; arg `quick`): run `workhub status`; check missed wrap-ups (newest daily with `## Wrap-up`, list gap dates); unless quick, collect Waiting on/Links items of active streams and check each via the enabled source adapters in parallel since the newest daily file, then run the inbox procedure and merge. Output tables: Running now (stream, terminal, status, go-there command), Not running (status/next, start command; mark paused), Changed since (what happened with source link, stream, action, command), Today (max 5 actions with commands). Failed sources listed as "not checked - retry". Save to `daily/<today>.md` `## Plan`; append `hub:` Log lines only for status-changing facts.
- **inbox** (hub; "inbox", "what's new"; arg `retry`): for each enabled source, since = its timestamp in `inbox/state.json` (default 24 h). Run in parallel; retry a failing source once; still failing = mark failed, keep old timestamp, never treat as "nothing new". Drop the user's own messages and bot noise. Sort each item: stream (append `hub: <date> <who>: <what> (<link>)` to its Log), new work (suggest a stream, create only on confirmation), FYI. Output: Not checked, Needs action table, New work?, FYI, Checked OK. Save state, Log lines, append to daily under `## Inbox HH:MM`.
- **wrap-up** (hub; "wrap up", "end of day"; arg date or range): collect dated stream Log lines (incl. archive), merged PRs by the user per registry repo (GitHub adapter), existing worklog lines (dedupe). Draft work lines for finished items only (merged PR, delivered fix, decision, resolved problem, concluded investigation) in the worklog format with conservative effort estimate and discovery count per `modules/value/method.md`. Append; flag streams with git/PR activity but no stream-file update; write `## Wrap-up` to daily; show lines for correction.
- **stream-new** (hub or lead; "new stream"): gather name, initiative (add `initiatives.md` section with `TBD`s if new), kind, repo, model, goal; ask only what can't be inferred. Run `workhub new`. Fill Steps/Waiting/Links with known facts. Mention auto-created lead. Print start command. In a lead: own initiative only, add handoff Log line and Delegated row.
- **stream-save** (stream/lead; "save", before closing, after PR open/merge): requires `stream: <name>` session, else "Not a stream session". Edit only that stream file: Status line rules, Updated today, Steps changes, replace stale Now/Next/Waiting/Links (each waiting item with a checkable pointer), append dated Log facts with links, cross-stream lines in other streams' Logs. Never write knowledge files (suggest share-fact). Never touch REGISTRY/worklog. Commit, one-line confirmation.
- **stream-status** (stream/lead; "status", "where are we"): run `workhub status <name>`; answer from that output only (not memory): Status + Updated, open items, waiting on, next step; lead: per member stream, then dependencies/overlaps/stale. Flag unsaved work, suggest stream-save.
- **stream-archive** (hub; "done", "archive"): confirm name; check loose ends (open PR, dirty worktree, open Waiting on) and archive only after confirmation; set final Status, Log `archived: <reason>`; ensure deliveries are in worklog (run wrap-up for this stream if not); `workhub archive`; suggest `wt-clean` if a worktree remains.
- **share-fact** (any; "share this", "tell <stream>", "share globally"): user decides; write only the given fact (tighten, no added claims). Target: default `knowledge/<initiative>.md`; "root/globally/all streams" = `_root.md`; named streams = Log line each. Bullet with source and date in fitting section; replace a line it corrects; create file from template if missing. Commit; SendMessage running sessions in scope; one-line reply.
- **retro** (hub, strongest model; "retro"; arg range, default last 7 days): gather via scripts first: worklog lines, daily Plan vs Wrap-up, status/waits/stale, process Improvements, previous retro, optional usage stats and user corrections (if value module provides them). Analyze delivery, flow (recurring waits, plan-vs-done gap, context switching), AI use (strong-model share on routine work, cache, context size), collaboration themes. Decide each open improvement. Write retro file; apply only approved changes; update Improvements statuses and Retros table.
- **doctor** (hub, strongest model; "check workhub", "audit"): run `workhub check`; then review what scripts can't see: stream status vs reality (PRs, Log lines newer than Status), registry model defaults, docs/skills drift vs CLI, rules followed (status leaking into repos/memory, worklog written by streams, uncommitted instance edits), user CLAUDE.md pointer, open improvements. Report Mechanical fixes and Judgment fixes; apply only approved; stream contradictions fixed by `hub: <date> doctor: <fact>` lines; re-run check.
- **report** (hub; "report"; arg YYYY-MM; only if `report.enabled`): ensure work log complete (wrap-up for missing days); ensure a spend snapshot exists (ask the user if `spend_source: manual`); run `python3 ${CLAUDE_PLUGIN_ROOT}/modules/value/report.py --from --to --out reports/<YYYY-MM>.md`; list every `TBD`/unmapped item for the user to fill, update initiatives, regenerate.

## 9. Modules

Value / ROI tracking (`modules/value/`):
- Input: `worklog.md` work lines + spend snapshots + `initiatives.md`.
- Per item baseline = effort estimate + disc × `k_days` (discovery = new system, team, tool, codebase the item needed; 1 per new, 0.5 per new part of a known one; 0 for repeats). Reuse of stored knowledge/scripts that saved real time gets its own line (effort = cost without stored knowledge, no disc).
- Optional hands-on time: derived from the user's prompt timestamps in local Claude Code transcripts (`~/.claude/projects/*/*.jsonl`), parallel sessions merged; a gap up to the cap (default 15 min) counts in full, a longer gap and the last prompt count a 5 min tail; ÷ 8 h; range shown with 10/30-min caps. Multiplier = baseline ÷ hands-on days. No extra parallelism factor (double-counts). Only transcript dirs mapped to the instance count (mapping order in `modules/value/method.md`).
- Optional usage stats: per-initiative share of token cost from transcripts (session cost from `cost-state` records, dated by last activity), mapped via `dirs` and the registry (worktree dirs map through their stream); unmapped flagged by `report.py` and as one `check` WARN (dirs active in 30 days), except unmapped dirs in `report.ignore_dirs` and temporary or app-scratch dirs.
- Report sections: header (period, readers), totals (items, effort units, discoveries, multiplier, spend, net value if `rate_per_unit` > 0), per initiative (outcome, metrics, items with evidence), cost tier and justification fields from config (`TBD` until filled), usage by initiative and by model (cost share, prompt-cache share of input; feeds the retro's AI-use analysis), optimizations in use, method note.
- `report.py`: stdlib; exposes the work-line regex so `workhub check` validates lines.

Source adapters (`modules/sources/<name>.md`): each describes, for the skills to follow:
- Purpose and which config params it needs.
- How to query "since T" items addressed to the user, preferring an available MCP server, else a CLI (`gh`), else skip with "not configured".
- Query templates (generic): GitHub: notifications since T + open review requests + merged PRs by the user in a range + `gh pr view` for tracked PRs. Jira: JQL `(assignee = currentUser() OR reporter = currentUser() OR watcher = currentUser()) AND updated >= "<T>"` + `jql_extra`. Slack: DMs, mentions of `user_id`, threads the user is in, after T; read a thread only when needed; for tracked thread pointers, fetch replies since T (retry with parent if pointer is a reply). Email and calendar: items needing attention since T via whatever MCP is configured.
- Output contract: list of `{time, source, who, what, link}`; failures reported, never silent.
- Layout: one file per config key (`jira` → `jira-tracker.md`), self-contained because a subagent reads only its adapter. Sections: Config, Access, Since T (inbox), Tracked pointers (today), plus Merged PRs in a range (GitHub, for wrap-up) and Today (calendar). Adapters are read-only.
- Running: `/workhub:inbox` owns source resolution, the per-source subagents (smallest model), the one retry and `inbox/state.json`; `/workhub:today` reuses that section and then runs the inbox procedure.
- Overlays: an instance may add `.claude/skills/<source>-adapter/SKILL.md` and list it under `sources:` with `module: overlay`; inbox/today run it like core adapters.

## 10. Scrub and upstream

- Core never receives instance data or code. Ideas flow as text notes: problem, evidence (paraphrased, no names/links), proposed generic change.
- `scrub-words.txt`: core ships generic patterns (secret-looking tokens, private-key headers, email addresses); each instance adds its own words (employer, people, hosts, internal tools, project names).
- `workhub scrub` checks files or the staged diff against core + instance lists; exit 1 on hits.
- `templates/hooks/pre-commit`: calls `workhub scrub --staged` with the instance list path; install into the core clone (`.git/hooks/pre-commit`) on machines that also hold an instance, so core commits are checked against every local instance list (configured via `WORKHUB_SCRUB_LISTS`, colon-separated). The hook resolves the CLI from the clone it is symlinked from, else `workhub` on PATH; neither found blocks the commit with a hint. Install by symlink (core clone and instance); `workhub check` reports a missing hook once the instance has `upstream/` notes. Details for users: `docs/upstream.md`.
- CI in core: `claude plugin validate . --strict`, tests, scrub with core list.
- Later `/workhub:upstream` skill: from the process stream's adopted improvements, draft a scrubbed note to `upstream/<date>-<slug>.md` in the instance, run scrub, show to the user; the user carries it to a core session or issue by hand.

## 11. Build order

1. **Skeleton**: repo tree, LICENSE, README with cheat sheet block, `plugin.json`, `marketplace.json` (source `./`); `claude plugin validate .` passes.
2. **Templates + init**: instance templates; `workhub init` creates an instance and process stream; config parser with defaults.
3. **CLI core**: instance resolution, registry read/write, `status`, `new`, `archive`, `help`; tests on a temp instance.
4. **Sessions**: `start` (worktree creation, first prompts, running detection, refuse-inside-Claude), `wt-clean`; terminal integration off by default, `styles` for iTerm.
5. **Stream skills**: stream-save, stream-status, share-fact, stream-new, stream-archive.
6. **Dogfood loop**: `claude plugin marketplace add <clone>`, `claude plugin install workhub@workhub`; `workhub init ~/hubs/home`; create 2-3 streams (e.g. `hr-kitchen` docs, `sp-api` code); run a full day: start, save, status. Edits apply on `/reload-plugins`.
7. **Hub skills without sources**: today (quick), wrap-up, doctor; `check`.
8. **Source adapters**: GitHub first (CLI `gh`), then Jira (`jira-tracker.md`), Slack, email, calendar as MCP-backed descriptions; inbox and full today; failure handling and `state.json`.
9. **Value module**: method doc, `report.py`, report skill, worklog validation in `check`; optional transcript-based hands-on and usage stats.
10. **Retro**: process stream format, retro skill, Retros table.
11. **Scrub/upstream**: `scrub`, pre-commit template, CI job; then `/workhub:upstream`.
12. **Release**: version 0.1.0 in `plugin.json`, docs complete, install from GitHub on a clean machine (`claude plugin marketplace add ivbsoftware/workhub`).

## 12. Open items

- Home instance sources: TBD by the user (which email, calendar, chat, task tools; which have MCP servers).
- Whether to expose `WORKHUB_HOME` as plugin `userConfig` (type `directory`) instead of an env var; env var alone does not reach plain terminals, `userConfig` does not reach the CLI outside Claude. Possibly both.
- Multiple instances at once (work + home on one machine): `workhub start` across instances, or one hub per instance only.
- Terminal integration beyond iTerm (tmux, other terminals): out of scope for 0.1.
- Hands-on/usage stats depend on Claude Code transcript format and retention (`cleanupPeriodDays`); keep optional and tolerant.
- Process improvement candidates to evaluate in the first retro: a defined place for a stream's large working files (e.g. `streams/<name>.files/`); explicit "ready vs blocked" state per stream in `status`.
