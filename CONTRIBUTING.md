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
- Tests: `python3 -m unittest discover -s tests`.
- Scrub: the pre-commit hook runs `workhub scrub --staged`: staged files against core `scrub-words.txt`, the instance list (`WORKHUB_HOME`) and the lists in `WORKHUB_SCRUB_LISTS` (colon-separated paths, e.g. other instances' `scrub-words.txt`). Details: [docs/upstream.md](docs/upstream.md).
- CI (`.github/workflows/ci.yml`) runs `claude plugin validate . --strict`, the tests on Python 3.9 and current, and `workhub scrub .` with the core list.

## Rules

- Generic only: no employer, people or internal-tool names, no internal URLs, no instance data.
- Simplest design first; nothing beyond the spec without a decision recorded there.
- CLI: Python 3.9+, stdlib only.
