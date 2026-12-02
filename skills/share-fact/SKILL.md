---
name: share-fact
description: Share a durable fact with other workhub streams through knowledge files or stream Log lines. Use when the user says "share this", "share this fact", "tell <stream>", "share globally", "remember this for all streams". Any session; only on the user's request.
---

# Share a fact

The user decides what is shared and where. Never share on your own initiative; you may suggest it.

## Setup
- Instance: `$WORKHUB_HOME`, else the nearest folder above cwd containing `hub.config.md`. Read `hub.config.md` first.
- Source: the current stream name (first prompt `stream: <name>` or `WORKHUB_STREAM`), else `hub`.
- The fact: what the user gave. Tighten the wording; add no claims, guesses or status. Unclear: ask for the exact fact.

## Target
- Default: `knowledge/<initiative>.md`, the current stream's initiative (registry column; in the hub ask which initiative).
- "root", "globally", "all streams": `knowledge/_root.md`.
- Named streams ("tell sp-api"): one Log line in each: `- YYYY-MM-DD <source>: <fact> (<link>)`. No knowledge file.

## Knowledge file edit
- Bullet in the fitting section (Systems, People and teams, Decisions, Gotchas): `- <fact>. Source: <link or source stream> (YYYY-MM-DD)`.
- If it corrects an existing line, replace that line instead of adding.
- File missing: create it from `${CLAUDE_PLUGIN_ROOT}/templates/instance/knowledge/_root.md`, title `# <initiative> knowledge`.
- Neutral wording about people. No secrets or credentials.

## Commit and notify
- If `git.auto_commit`: add the changed files, `git -C <instance> commit -m "share: <short fact>"`; if `git.remote` and a remote exists: `pull --rebase -q`, then `push -q`.
- Running sessions in scope (streams of that initiative, all streams for root, or the named ones): if ListAgents lists them, SendMessage the fact. Others read it at their next `workhub start`.
- Reply in one line: what was written where, and who was notified.
