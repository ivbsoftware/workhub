# workhub instance config

Settings for this instance, in the YAML block below. Missing keys use the defaults shown here; `workhub check` reports unknown keys. Change only on request or after an approved retro change.

```yaml
user:
  name: "{{user_name}}"          # display name used in prompts and outputs
paths:
  worktrees: "~/build/wt"        # root for code-stream worktrees: <root>/<repo>/<stream>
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
  github: {enabled: true, host: "github.com"}
  jira: {enabled: false, site: "", jql_extra: ""}
  slack: {enabled: false, user_id: "", via: "mcp"}
  email: {enabled: false, via: "mcp"}
  calendar: {enabled: false, via: "mcp"}
  # instance overlay: <key>: {enabled: true, module: overlay} -> .claude/skills/<key>-adapter/SKILL.md
worklog:
  file: worklog.md
  effort_unit: "pro-days"        # name of the human-effort estimate column
  rounding: 0.25
  discovery: {enabled: true, k_days: 2}
report:
  enabled: true
  readers: []                    # approvers/readers named in the report header
  rate_per_unit: 0               # money per effort unit; 0 = omit money
  currency: "USD"
  cost_tiers: []                 # e.g. [{name: "T1", max: 200}, {name: "T2", max: 800}]
  spend_source: manual           # manual snapshots appended to worklog
  ignore_dirs: []                # transcript dirs never counted or flagged: paths ("~/x") or short names
styles:                          # optional, iTerm2 only; apply with `workhub styles`
  font: ""                       # empty = inherit from the default iTerm2 profile
  font_size: 0                   # 0 = 12 when font is set
  initiatives:                   # per initiative: theme (unset = inherit), tab color, badge
    hub: {tab: "#268bd2", badge: "HUB"}   # badge: "stream" = stream name (default), "" = none
```
