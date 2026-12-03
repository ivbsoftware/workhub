---
name: doctor
description: Audit a workhub instance against reality and the rules, then fix what the user approves. Use when the user says "doctor", "check workhub", "audit", "is everything consistent", "health check". Hub session only; best on the strongest model.
---

# Doctor

## Setup
- Hub only. In a stream or lead session: suggest running it from the hub and stop.
- Instance: `$WORKHUB_HOME`, else the nearest folder above cwd containing `hub.config.md`. Read `hub.config.md` first.
- Judgment work: if the session runs a small model, say once that the strongest model fits better (`/model opus`), then continue.

## 1. Mechanical check
Run `workhub check`. Keep its FAIL / WARN / INFO lines as found; do not repeat its work by hand.

## 2. What scripts can't see
Use subagents for heavy reading (one per area); only conclusions come back, each with evidence (file and line, link, command output).
- **Status vs reality**, per active stream (`workhub status <name>`): Log lines newer than `Updated:` or contradicting Status; Steps rows saying open where the PR is merged or closed (`gh pr view <url> --json state`); Waiting on items without a checkable pointer; worktree on a merged branch.
- **Registry**: models per kind (leads on `sessions.lead_model`, others usually `sessions.default_model`; flag outliers, don't change them); goals that no longer match the stream file.
- **Docs and skills vs CLI**: commands named in the instance `CLAUDE.md`, `rules.local.md` and overlay skills (`.claude/skills/`) exist in `workhub --help` and the plugin's skills.
- **Rules followed**:
  - no status, task lists or plans in code repos (`CLAUDE.md`, docs) or in repo memory (`~/.claude/projects/<dir>/memory/`) of registry repos and their worktrees;
  - `worklog.md`, `REGISTRY.md` and `daily/` changed only by hub commits (`git log --format='%h %s' -- <file>`: `save: <stream>` commits touching them are violations);
  - `knowledge/*.md` changed only by share-fact commits;
  - no uncommitted or unpushed instance edits (from check).
- **User setup**: `~/.claude/CLAUDE.md` points at this instance; `WORKHUB_HOME` set in the shell profile.
- **Improvements**: open lines in the process stream's `## Improvements`; name those that look decided or stale.

## 3. Report (show first)
Two numbered lists:
- **Mechanical fixes**: deterministic, no judgment (commit pending files, add a missing `initiatives.md` section with `TBD`s, move an archived file into `streams/archive/`, add a `hub: doctor:` Log line for a confirmed fact).
- **Judgment fixes**: need the user's call (stale stream: pause or archive, model change, rule change, wrong goal).
Each item: what, evidence, proposed fix. Facts separate from inferences ("likely, not verified").

## 4. Apply only what the user approves
- Stream contradictions: append `- <today> hub: doctor: <fact> (<evidence>)` to that stream's Log. Never edit another stream's Status, Steps or sections; the stream fixes those at its next save.
- `hub.config.md`, `rules.local.md`, docs: only on explicit approval.
- Commit per `git:` in `hub.config.md`: add only changed files, `git commit -m "doctor: <summary>"`, then `pull --rebase -q` and `push -q` if `git.remote` and a remote exists. Never force-push.
- Re-run `workhub check`; reply with its summary line and what is left open.
