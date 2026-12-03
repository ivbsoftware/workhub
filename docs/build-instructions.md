# Build instructions (for the Claude session building workhub)

This file is the standing instruction set for the session that builds the plugin. Read it at the start of every session and again after every `/clear`. It overrides earlier pasted prompts.

## Read first

1. This file.
2. `docs/spec.md` (what to build; section 11 = build order, section 12 = open items).
3. `docs/setup-mac.md` (machine setup, status line, reply style, check).

## Rules

- **Paths**: use the actual clone path (`git rev-parse --show-toplevel`) wherever the docs say `~/src/workhub`. Make the docs path-neutral when you touch them (e.g. `<clone>`).
- **One milestone at a time** (spec section 11). After each: run `claude plugin validate .` and the tests that exist, run the scrub check, commit, give a short summary, then wait for the user's "next".
- **Git**: milestones 1-6 were committed straight to `main` as a bootstrap exception (ended with milestone 6). Now workhub work goes through the `wh-core` stream and its worktree like any other repo: branch, PR, merge. Ask before every push. If `gh` isn't logged in as `ivbsoftware`, ask the user to run `! gh auth login`.
- **Ask, don't guess**: section 12 open items and anything unclear.
- **Keep the spec current**: when a decision changes, update `docs/spec.md` in the same commit.
- **Generic only**: no employer, people or internal-tool names, no internal URLs. The scrub check enforces it from milestone 1.
- **Simplest design first**: nothing beyond the spec unless the user asks.
- **Status line**: ship the script from `setup-mac.md` as `extras/statusline-command.sh`; `workhub init` offers to install it.
- **Persistence**: anything a later session must know goes into this file or the spec, not only into chat.

## Order of work

1. **Setup**: set up this Mac per `docs/setup-mac.md` sections 1-4 (prerequisites, iTerm2, Claude settings, reply style in global `~/.claude/CLAUDE.md`). List the steps the user must do personally (installs needing a password, macOS permissions) and wait for confirmation.
2. **Milestone 1** (skeleton), plus a **minimal scrub check**: a denylist grep (word list in a config file; empty-safe) run as a pre-commit hook, so every later commit is checked. The full scrub/upstream feature stays in milestone 11.
3. **Milestones 2-12** in order. Milestone 6 creates the home hub (`workhub init ~/hubs/home`) and installs the plugin from the local clone; after it, run the check in `setup-mac.md` section 5.

## Status (milestone 12 done, 2026-12-02: release 0.1.0)

- Milestones 1-6 done on `main` (bootstrap). Plugin installed from the local clone (`claude plugin marketplace add <clone>`; it is read from the clone, edits apply at next session start or `/reload-plugins`). Home hub: `~/hubs/home` (local git only), `WORKHUB_HOME` and `<clone>/bin` on PATH via `~/.zshrc`.
- From milestone 7 on, build work is the code stream `wh-core` (initiative `workhub`, model opus) in the home hub. Start it from a terminal tab with `workhub start wh-core`; it works in its worktree (`<paths.worktrees>/workhub/wh-core`), never in the main checkout. Per milestone: branch from fresh `origin/main`, validate + tests + scrub, commit, PR (ask before push), merge, `git -C <clone> pull` so the installed plugin and PATH pick it up. Track progress in the `wh-core` stream file (`/workhub:stream-save`), not here.
- Milestones 7-12 done through PRs; 0.1.0 released. Further work: issues and process improvements, same per-change flow. Releases: bump `version` in `plugin.json`, PR, then `claude plugin tag` and a GitHub release.

## After /clear or in a new session

Say where you are: read this file, then the `wh-core` stream file (`workhub status wh-core`) and `git log --oneline -10`, then state the current milestone and the next step before doing anything.
