# Mac setup for workhub sessions

How to set up a Mac so workhub sessions look and behave the same everywhere: colored tab per initiative, tab named after the stream, status line showing the stream, and Claude replying in the same compact style.

## 1. Prerequisites

```
brew install git gh jq python3
npm install -g @anthropic-ai/claude-code    # or the native installer from claude.com/claude-code
gh auth login                               # GitHub account that owns your repos
claude                                      # log in once, then /exit
```

## 2. iTerm2: do you need it?

Not required. workhub works in any terminal; without iTerm2 you only lose the visual extras.

| Feature | iTerm2 | Other terminals |
|---|---|---|
| Sessions, streams, hub, skills | yes | yes |
| Tab named after the stream | yes (AppleScript) | escape-code title only (may not show) |
| Tab color + background theme per initiative | yes (dynamic profiles) | no |
| Badge (big faint stream name in the window) | yes | no |
| `workhub start` jumps to an already-running stream's tab | yes | prints its tty instead |

Recommended when you run several sessions in parallel: the colors make it obvious which tab is which.

Install:

```
brew install --cask iterm2
```

Then in iTerm2:
1. First time `workhub start` runs, macOS asks to let iTerm2 control iTerm2 (Automation). Allow it; that is how tabs get renamed and focused.
2. Run `workhub styles` once. It writes `~/Library/Application Support/iTerm2/DynamicProfiles/workhub.json`; iTerm2 loads it automatically (profiles "Hub", "Stream <initiative>", "Stream default").
3. Optional: set "Hub" as the default profile (Settings → Profiles → select → Other Actions → Set as Default).

Customize colors in the instance config `styles:` block (theme, tab color, badge per initiative), then rerun `workhub styles`. Example themes: `light`, `solarized-light`, `solarized-dark`, `light-green`. Badge `stream` = show the stream name; any other text = fixed badge; empty = none.

Always open sessions with `workhub start <stream>` (or `workhub start hub`) in a new tab (Cmd+T), never from inside Claude. `start` applies the profile, names the tab, sets `WORKHUB_STREAM`, and sets `CLAUDE_CODE_DISABLE_TERMINAL_TITLE=1` so Claude doesn't overwrite the tab name.

## 3. Claude Code settings

`~/.claude/settings.json` (merge with what's there):

```json
{
  "theme": "light",
  "statusLine": { "type": "command", "command": "sh ~/.claude/statusline-command.sh" },
  "cleanupPeriodDays": 400
}
```

- `theme`: match the iTerm themes (`light` for light backgrounds, `dark` for dark).
- `cleanupPeriodDays`: keeps session transcripts long enough for retros and usage stats.

### Status line

`~/.claude/statusline-command.sh` shows: stream name (bold) · folder · git branch · context left (yellow ≤20%) · model.

```sh
#!/bin/sh
input=$(cat)
cwd=$(echo "$input" | jq -r '.workspace.current_dir // .cwd // ""')
dir=$(basename "$cwd")
branch=$(git -C "$cwd" --no-optional-locks symbolic-ref --short HEAD 2>/dev/null)
remaining=$(echo "$input" | jq -r '.context_window.remaining_percentage // empty')
model=$(echo "$input" | jq -r '.model.display_name // ""')
CYAN='\033[0;36m'; BOLD_BLUE='\033[1;34m'; RED='\033[0;31m'; YELLOW='\033[0;33m'; BOLD='\033[1m'; RESET='\033[0m'
line=""
[ -n "$WORKHUB_STREAM" ] && line="$(printf "${BOLD}%s${RESET} " "$WORKHUB_STREAM")"
line="$line$(printf "${CYAN}%s${RESET}" "$dir")"
[ -n "$branch" ] && line="$line $(printf "${BOLD_BLUE}git:(${RED}%s${BOLD_BLUE})${RESET}" "$branch")"
if [ -n "$remaining" ]; then
  r=$(printf '%.0f' "$remaining")
  if [ "$r" -le 20 ]; then line="$line $(printf "${YELLOW}ctx:%s%%${RESET}" "$r")"; else line="$line ctx:${r}%"; fi
fi
[ -n "$model" ] && line="$line [$model]"
printf "%b" "$line"
```

Build note: ship this script in the repo (e.g. `extras/statusline-command.sh`) and have `workhub init` offer to install it.

## 4. Reply style (global CLAUDE.md)

Claude's formatting comes from `~/.claude/CLAUDE.md`, loaded in every session. Template (edit to taste; keep it short, it costs tokens in every request):

```markdown
Be extremely concise. Sacrifice grammar for the sake of concision.

Never use blockquotes ('> ') or block-prefix characters at line start. Quote with code blocks, quotation marks, or indentation.

## Workhub
Hub instance: `~/hubs/home` (rules in its docs). If the first prompt is `stream: <name>`: read the stream file first, stay in that stream, run /workhub:stream-save before ending.
Status, open tasks, plans go to the hub, never into repo files or repo memory.

## Writing
- No time estimates; describe scope and sequencing.
- No `---` separators; Mermaid only for real diagrams.
- Plain words first (what happened, what it means for me), details after; no jargon or IDs without saying what they are.
- Links for tickets and PRs, never bare keys or numbers.
- Separate verified facts from inferences ("confirmed: …", "likely, not verified: …").
- Propose the simplest design that works first.

## Git
- State the plan before ticket/PR/branch/push actions; execute once approved.
- Code changes happen in worktrees, never in a repo's main checkout.

## Model routing and context hygiene
- Default Sonnet; Opus for design and hard root-causing; Haiku for small/background work. Pick the model at session start (switching discards the prompt cache).
- One work item per session; /clear when moving to an unrelated item; /compact at natural breakpoints.
- Push heavy log/data/code reading into subagents; only conclusions enter the main context.
- Don't edit CLAUDE.md, settings or MCP config mid-session (breaks the cache).
```

## 5. Check

1. `workhub init ~/hubs/home`, then `workhub new hm-test home docs - sonnet "test"`.
2. New tab: `workhub start hm-test`. Expect: tab named `hm-test`, initiative color (iTerm), status line starting with **hm-test**.
3. Ask something; replies should be short, no blockquotes or `---`.
4. `/workhub:stream-save`, exit, `workhub status` shows the update. Then `workhub archive hm-test`.
