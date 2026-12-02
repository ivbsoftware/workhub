# Contributing

The spec is [docs/spec.md](docs/spec.md); keep it current in the same commit when a decision changes.

## Dev setup

```
git clone https://github.com/ivbsoftware/workhub.git <clone>
cd <clone>
ln -s ../../templates/hooks/pre-commit .git/hooks/pre-commit
claude plugin marketplace add <clone>      # loads in place; /reload-plugins after edits
claude plugin install workhub@workhub
```

## Before each commit

- `claude plugin validate .`
- Tests in `tests/` (once they exist).
- Scrub: the pre-commit hook checks staged files against `scrub-words.txt` plus the lists in `WORKHUB_SCRUB_LISTS` (colon-separated paths, e.g. your instance's `scrub-words.txt`).

## Rules

- Generic only: no employer, people or internal-tool names, no internal URLs, no instance data.
- Simplest design first; nothing beyond the spec without a decision recorded there.
- CLI: Python 3.9+, stdlib only.
