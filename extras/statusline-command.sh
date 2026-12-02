#!/bin/sh
# Statusline: workhub stream, model, cwd, git branch, context%, session cost, 5h and 7d rate-limit usage.
# Reads the JSON Claude Code pipes in on stdin.

input=$(cat)

eval "$(printf '%s' "$input" | jq -r '
  @sh "model=\(.model.display_name // "?")",
  @sh "cwd=\(.workspace.current_dir // .cwd // "?")",
  @sh "ctx=\(.context_window.used_percentage // "")",
  @sh "cost=\(.cost.total_cost_usd // "")",
  @sh "h5=\(.rate_limits.five_hour.used_percentage // "")",
  @sh "h5r=\(.rate_limits.five_hour.resets_at // "")",
  @sh "d7=\(.rate_limits.seven_day.used_percentage // "")",
  @sh "d7r=\(.rate_limits.seven_day.resets_at // "")"
')"

DIM='\033[2m'; RST='\033[0m'; BOLD='\033[1m'
GRN='\033[32m'; YEL='\033[33m'; RED='\033[31m'; BLU='\033[1;34m'

hue() {
  if [ "$1" -ge 80 ]; then printf '%b' "$RED"
  elif [ "$1" -ge 50 ]; then printf '%b' "$YEL"
  else printf '%b' "$GRN"; fi
}

until_reset() {
  [ -z "$1" ] && return
  secs=$(( $1 - $(date +%s) ))
  [ "$secs" -le 0 ] && { printf 'now'; return; }
  d=$(( secs / 86400 )); h=$(( secs % 86400 / 3600 )); m=$(( secs % 3600 / 60 ))
  if [ "$d" -gt 0 ]; then printf '%dd%dh' "$d" "$h"
  elif [ "$h" -gt 0 ]; then printf '%dh%dm' "$h" "$m"
  else printf '%dm' "$m"; fi
}

out="$model  ${DIM}$(printf '%s' "$cwd" | sed "s|^$HOME|~|")${RST}"
[ -n "$WORKHUB_STREAM" ] && out="${BOLD}${WORKHUB_STREAM}${RST}  $out"

branch=$(git -C "$cwd" --no-optional-locks symbolic-ref --short HEAD 2>/dev/null)
[ -n "$branch" ] && out="$out ${BLU}git:(${RED}${branch}${BLU})${RST}"

if [ -n "$ctx" ]; then
  c=$(printf '%.0f' "$ctx")
  out="$out  $(hue "$c")ctx:${c}%${RST}"
fi

[ -n "$cost" ] && out="$out  ${DIM}\$$(printf '%.2f' "$cost")${RST}"

[ -n "$h5" ] && out="$out  $(hue "$h5")5h:${h5}%${RST}${DIM}($(until_reset "$h5r"))${RST}"
[ -n "$d7" ] && out="$out  $(hue "$d7")7d:${d7}%${RST}${DIM}($(until_reset "$d7r"))${RST}"

printf "%b" "$out"
