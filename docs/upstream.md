# Upstream: from an instance to core

Instances hold private data; core is public and generic. Ideas move from an instance to core only as text notes, written generically and scrubbed. No instance file, code, data or log is ever copied into core.

## Flow
1. Any session notices a process problem or idea and appends one line to the process stream's `## Improvements` (`- YYYY-MM-DD | <source> | <idea or problem> | <evidence> | open`).
2. `/workhub:retro` decides it: adopted (where), rejected (why) or kept open. Instance-only changes go into `rules.local.md`, `hub.config.md` or an overlay skill in `.claude/skills/`.
3. For a change that would help any instance, `/workhub:upstream` drafts `upstream/<date>-<slug>.md` in the instance: problem, paraphrased evidence, proposed generic change, local trial. It runs `workhub scrub` and shows the note.
4. The user carries the note by hand to a core session or a core issue. Core work then follows the core contribution rules (`CONTRIBUTING.md`).

## Scrub
- `workhub scrub <paths>` or `workhub scrub --staged` checks text against denylists, case-insensitive, one term or regular expression per line, `#` comments. Exit 1 on any match, printed as `file:line:match`. Binary files and the denylist files themselves are skipped.
- Lists, all applied together:
  - core `scrub-words.txt`: generic patterns (private-key headers, token-looking secrets, email addresses);
  - the instance's `scrub-words.txt` (found via `WORKHUB_HOME` or the folder above cwd): its own words: employer, people, teams, hosts, internal tools, project names;
  - every file in `WORKHUB_SCRUB_LISTS` (colon-separated), e.g. the lists of other instances on the same machine.
- Pre-commit hook: `templates/hooks/pre-commit` runs `workhub scrub --staged`. Install by symlink so it stays current:
  - core clone: `ln -s ../../templates/hooks/pre-commit .git/hooks/pre-commit`, with `WORKHUB_SCRUB_LISTS` listing every local instance's list, so core commits are checked against all of them;
  - instance: `ln -s <clone>/templates/hooks/pre-commit <instance>/.git/hooks/pre-commit` (`workhub check` reports a missing hook once `upstream/` exists).
- CI in core runs `workhub scrub .` with the core list on every push and pull request.

A denylist catches known words only. Read every note before it leaves the instance.
