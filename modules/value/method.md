# Value method: work log and report

How workhub records delivered work and turns it into a monthly value report. Used by `/workhub:wrap-up` (writes work lines), `/workhub:report` (runs `report.py`) and `workhub check` (validates lines). Parameters live in `hub.config.md` under `worklog:` and `report:`.

## Work log (`worklog.md`)
Sections: `## Spend snapshots`, `## Optimizations`, then one `## YYYY-MM` per month. Written by the hub only.

Work line, one per delivered item:
`- YYYY-MM-DD | <initiative> | <work item> | <outcome> | <S|M|L> | ~N <effort_unit>[, disc D] | <evidence>`

- **Delivered only**: merged PR, delivered fix or document, decision taken, problem resolved, investigation concluded. Not started, in progress or waiting work.
- **Initiative**: an id from `initiatives.md`.
- **Outcome**: what changed for someone, measurable where possible ("kitchen quote accepted, 3 bids compared", not "worked on quotes").
- **AI effort** S/M/L: how much AI work the item took (S = one short session, M = a session or two, L = several sessions or long runs).
- **Effort** `~N <effort_unit>`: what the item would take a competent professional without AI, from start to done. Conservative: when unsure, take the lower estimate. Round to `worklog.rounding`.
- **Discovery** `disc D` (if `worklog.discovery.enabled`): new ground the item needed: 1 per new system, team, tool or codebase; 0.5 per new part of a known one; 0 for repeats (omit). It stands for the ramp-up a professional would need on top of the effort.
- **Reuse**: when stored knowledge or scripts (knowledge files, skills, earlier work) saved real time, add a separate line for the reuse: effort = what it would have cost without the stored knowledge, no disc.
- **Evidence**: PR, ticket, doc or message link. None: say so.
- `|` is the separator; never inside a field. No `|` in evidence titles.

Spend snapshot, from numbers the user gives (`report.spend_source: manual`):
`- spend | YYYY-MM-DD | mtd <amount> | projected <amount>` (amounts in `report.currency`, month to date and projected month total).

Optimizations: free bullets under `## Optimizations`, one per practice in use that saves cost or time (e.g. "small model for routine checks", "subagents for log reading").

## Numbers
- **Baseline** per item = effort + disc × `worklog.discovery.k_days`. Totals sum items in the period.
- **Hands-on time** (optional): the user's prompt timestamps from local Claude Code transcripts (`~/.claude/projects/*/*.jsonl`) in this instance's dirs, all sessions merged into one timeline (parallel sessions count once). Each prompt counts the time to the next prompt if that gap is at most 15 min, else a 5-min tail; the last prompt counts the tail. Hours ÷ 8 = days. Shown with 10- and 30-min caps as a range.
- **Multiplier** = baseline ÷ hands-on days. No extra factor for parallel sessions: merging the timeline already credits them, a factor would count them twice.
- **Spend**: last snapshot of each month in the period (mtd), projected from the last one. Net value = baseline × `report.rate_per_unit` − spend, only if the rate is above 0.
- **Cost tier**: the first entry of `report.cost_tiers` whose `max` covers the projected spend.
- **Usage share** (optional): session cost from transcripts (`cost-state` records, a session dated by its last activity), by initiative; and by model, with the share of input tokens served from the prompt cache (cache reads ÷ all input incl. cache reads and writes).

## Mapping transcript dirs
Claude Code keeps one transcript folder per working directory, named after the path with every non-alphanumeric character replaced by `-`. A folder maps to:
1. the initiative of a code stream whose worktree or repo contains it (registry);
2. an initiative whose `dirs:` in `initiatives.md` lists it: an absolute path (`~/build/x`, covers subfolders) or a short name matching the end of the folder name (`home-reno`); comma-separated;
3. `hub` for the instance root.
Anything else is unmapped: not counted, listed by `report.py` and `workhub check` so the user can map it, unless it is ignored: listed in `report.ignore_dirs` (same forms as `dirs:`; for other work on the same machine), or a temporary or app-scratch folder (under `/tmp`, `/private/tmp`, `/var/folders`, or the Claude app's scratch space). Ignoring applies only to otherwise unmapped folders.

## Limits
Transcript format and retention (`cleanupPeriodDays` in Claude Code settings) are outside workhub's control; hands-on time and usage are optional and tolerant: missing or unreadable transcripts give `TBD`, never a failure. Effort estimates are judgment; keep them conservative and show evidence so readers can check.
