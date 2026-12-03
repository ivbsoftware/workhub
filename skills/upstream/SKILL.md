---
name: upstream
description: Draft a scrubbed, text-only note proposing a generic change to workhub core, from an adopted process improvement in this instance. Use when the user says "upstream", "propose to core", "send this to workhub", "make this generic". Hub session only.
---

# Upstream note

## Setup
- Hub only. In a stream or lead session: suggest adding an improvement line to the process stream instead; stop.
- Instance: `$WORKHUB_HOME`, else the nearest folder above cwd containing `hub.config.md`. Read `hub.config.md` first.
- Rules: `${CLAUDE_PLUGIN_ROOT}/docs/upstream.md`. Core never receives instance data or code: only a text note.

## 1. Pick the idea
- Candidates: lines in the process stream's `## Improvements` with status `adopted (...)` or `done`, plus anything the user names. Show them; the user picks one (or several that form one change).
- Skip ideas that only make sense for this instance (its sources, people, tools): those belong in `rules.local.md` or an overlay, not core.

## 2. Draft
Write `upstream/<today>-<slug>.md` in the instance (`<slug>`: 2-5 lowercase words with `-`):
```
# <generic title>

## Problem
<what goes wrong or costs time, in generic terms>

## Evidence
<paraphrased: how often, what it caused; no names, links, hosts, ticket keys, project or tool names>

## Proposed change
<what to change in core: which skill, CLI command, template or doc; the behavior after the change>

## Tried in an instance
<how it was applied locally and what happened; generic terms>
```
Generic means: no employer, people, team, customer or project names; no internal hosts, URLs, ticket keys or tool names; no quotes from messages; no numbers that identify someone. Replace with roles and kinds ("a teammate", "the ticket tracker", "a chat thread").

## 3. Scrub and review
- Run `workhub scrub upstream/<file>` (core + instance denylists). Hits: rewrite those parts, run again until clean.
- Read the note once more for identifying details a denylist cannot catch (unusual facts, dates tied to events). Fix them.
- Show the final note to the user. Suggest new denylist words for the instance `scrub-words.txt` if the draft contained identifying terms; add them only if the user agrees.

## 4. Save
- On the user's OK: in the process stream, change the idea's status to `adopted (<where>; upstream/<file>)` if not yet set that way, and append `- <today> hub: upstream note upstream/<file>` to its Log.
- Commit per `git:` in `hub.config.md`: add only changed files, `git commit -m "upstream: <slug>"`, then `pull --rebase -q` and `push -q` if `git.remote` and a remote exists. Never force-push.
- Reply: the file path and how to carry it: the user copies the note into a core session ("propose this change") or a core issue by hand. Never open issues, PRs or core edits from the instance.
