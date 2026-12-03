# Source adapter: GitHub

Read by `/workhub:inbox`, `/workhub:today` and `/workhub:wrap-up`, usually inside one subagent per source. Read-only: never comment, review, merge or change state.

## Config
`sources.github` in `hub.config.md`: `enabled`, `host` (default `github.com`; for another host prefix every `gh` command with `GH_HOST=<host>`).

## Access
1. `gh` CLI. First `gh auth status`; not logged in = failed: "gh not logged in (run: ! gh auth login)".
2. A GitHub MCP server, if `gh` is missing and one is connected: same queries through its tools.
3. Neither: failed: "not configured".

`<T>` = the since time in UTC, ISO 8601 with `Z` (e.g. `2026-01-31T08:00:00Z`; a `+hh:mm` offset breaks in a URL query). `<me>` = `gh api user -q .login`.

## Since T (inbox)
- Notifications where the user takes part:
  `gh api "notifications?participating=true&since=<T>" --paginate --jq '.[] | {time: .updated_at, repo: .repository.full_name, title: .subject.title, type: .subject.type, reason: .reason, api: .subject.url}'`
  Link: turn `api` into a web URL (`https://api.<host>/repos/O/R/pulls/N` → `https://<host>/O/R/pull/N`; `issues/N` → `issues/N`). Who: for PRs and issues, the author of the latest comment or review after T (`gh pr view <link> --json comments,reviews`, `gh issue view <link> --json comments`); else `reason`.
- Open review requests: `gh search prs --review-requested=@me --state=open --json url,title,updatedAt,author,repository`. Include those updated after T, or all if fewer than 10.
- Drop: items whose latest activity is by `<me>`; authors ending in `[bot]`, unless the item is a failed check on the user's own open PR.

## Tracked pointers (today)
For each PR or issue URL from a stream's Waiting on or Links:
`gh pr view <url> --json state,mergedAt,reviewDecision,reviews,comments,updatedAt` (issues: `gh issue view <url> --json state,comments,updatedAt`).
Report only changes after T: merged or closed, new review decision, new comments or reviews by others (who + one-line gist), checks failing on the user's own PR (`gh pr checks <url>`).

## Merged PRs in a range (wrap-up)
`gh search prs --author=@me --merged --merged-at <from - 1 day>..<to + 1 day> --json url,title,closedAt,repository --limit 100`, then keep PRs whose `closedAt` (UTC) falls in the range in the user's local time zone. Search dates are UTC: an evening merge is already the next day there.
Map each PR to a stream: the stream's Steps rows (PR or branch column), else its repo (registry `repo`; owner/name from `gh repo view --json nameWithOwner` run in that checkout).

## Output
Return a list of items `{time, source: "github", who, what, link}`; `what` is one line (title + what changed). Then one status line: `ok` or `failed: <reason>`. A failed query is reported, never returned as an empty list.
