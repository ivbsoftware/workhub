---
name: report
description: Monthly value report for the workhub hub from the work log, spend snapshots and Claude Code usage. Use when the user says "report", "value report", "monthly report", "ROI". Argument: YYYY-MM (default last month). Hub session only.
---

# Value report

## Setup
- Hub only. In a stream or lead session: suggest running it from the hub and stop.
- Instance: `$WORKHUB_HOME`, else the nearest folder above cwd containing `hub.config.md`. Read `hub.config.md` first. `report.enabled: false`: say so and stop.
- Month: the argument `YYYY-MM`, default last month. From = first day, to = last day (today if the month is current).
- Method: `${CLAUDE_PLUGIN_ROOT}/modules/value/method.md`.

## 1. Complete inputs
- Work log: days in the month after the newest `daily/*.md` with `## Wrap-up`, up to the end of the month: run the `/workhub:wrap-up` procedure for them first (ask once).
- `workhub check`: fix work-log FAIL lines before reporting.
- Spend: a `- spend | YYYY-MM-DD | mtd N | projected N` line dated in the month. Missing and `report.spend_source: manual`: ask the user for month-to-date and projected spend (in `report.currency`), append the line under `## Spend snapshots`.

## 2. Generate
Run from the instance root:
`python3 ${CLAUDE_PLUGIN_ROOT}/modules/value/report.py --from <from> --to <to> --out reports/<YYYY-MM>.md`
It prints the path and a "To fill or map" list.

## 3. Fill gaps with the user
Show the Totals table and the "To fill or map" list. For each item, ask the user (group questions, one round if possible):
- initiative `outcome` / `metrics` TBD: the user's words go into `initiatives.md` (facts only, `TBD` if they skip);
- unmapped Claude project dirs: which initiative (add the dir to its `dirs:` line), or leave unmapped;
- `report.readers` or `cost_tiers` unset: only on the user's request into `hub.config.md`;
- work lines that look wrong (effort, unit): correct in `worklog.md` with the user.
Regenerate after changes. Then the user may write the Justification in the report file; never invent it.

## 4. Save
- Commit per `git:` in `hub.config.md`: add only changed files (`reports/<YYYY-MM>.md`, `worklog.md`, `initiatives.md`), `git commit -m "report: <YYYY-MM>"`, then `pull --rebase -q` and `push -q` if `git.remote` and a remote exists. Never force-push.
- Reply: the Totals table, what is still TBD, the file path. The instance is private: if the user wants to share the report, they copy it themselves.
