#!/usr/bin/env python3
"""workhub value report: work log + spend snapshots + optional Claude Code transcript stats -> Markdown. Stdlib only."""

import argparse
import datetime
import glob
import importlib.machinery
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
CLI_PATH = os.path.join(HERE, "..", "..", "bin", "workhub")

# Work line: - date | initiative | item | outcome | S|M|L | ~N unit[, disc D] | evidence
WORK_RE = re.compile(
    r"^- (\d{4}-\d{2}-\d{2}) \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \| ([SML]) \| "
    r"~?(\d+(?:\.\d+)?) ([^|,]+?)(?:, disc (\d+(?:\.\d+)?))? \| ([^|]+?)\s*$")
SPEND_RE = re.compile(r"^- spend \| (\d{4}-\d{2}-\d{2}) \| mtd (\d+(?:\.\d+)?) \| projected (\d+(?:\.\d+)?)\s*$")
MONTH_RE = re.compile(r"^\d{4}-\d{2}$")

GAP_CAP_MIN = 15
CAP_RANGE_MIN = (10, 30)
TAIL_MIN = 5
DAY_HOURS = 8
# User records that are tool output or notifications, not something the user typed.
NOT_PROMPT = ("<task-notification", "<bash-stdout", "<bash-stderr", "<local-command-stdout",
              "<local-command-stderr", "<local-command-caveat")

_cli_mod = None


def cli():
    """The workhub CLI as a module (config, registry, initiatives)."""
    global _cli_mod
    if _cli_mod is None:
        loader = importlib.machinery.SourceFileLoader("workhub_cli_for_report", CLI_PATH)
        spec = importlib.util.spec_from_loader(loader.name, loader)
        _cli_mod = importlib.util.module_from_spec(spec)
        loader.exec_module(_cli_mod)
    return _cli_mod


def _date(s):
    try:
        return datetime.date.fromisoformat(s)
    except ValueError:
        return None


def num(x):
    return ("%.2f" % x).rstrip("0").rstrip(".")


# ---------- work log ----------

def parse_worklog(text):
    """Return (items, spends, optimizations, errors); errors = [(line number, line)]."""
    items, spends, opts, errors = [], [], [], []
    section = None
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        if not line.startswith("- "):
            continue
        m = SPEND_RE.match(line)
        if m and _date(m.group(1)):
            spends.append({"date": m.group(1), "mtd": float(m.group(2)), "projected": float(m.group(3))})
        elif section == "Optimizations":
            opts.append(line[2:].strip())
        elif section == "Spend snapshots" or line.startswith("- spend"):
            errors.append((n, line))
        elif section and MONTH_RE.match(section):
            m = WORK_RE.match(line)
            if not m or not _date(m.group(1)):
                errors.append((n, line))
                continue
            items.append({"date": m.group(1), "initiative": m.group(2), "item": m.group(3), "outcome": m.group(4),
                          "ai": m.group(5), "effort": float(m.group(6)), "unit": m.group(7),
                          "disc": float(m.group(8) or 0), "evidence": m.group(9)})
    return items, spends, opts, errors


def worklog_errors(text):
    return parse_worklog(text)[3]


# ---------- transcripts ----------

def encode(path):
    """Claude Code project dir name for a path."""
    return re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(os.path.expanduser(path)))


def dir_map(inst, cfg):
    """[(key, label)], longest key first: stream worktrees and repos, initiative `dirs`, instance root (hub)."""
    W = cli()
    pairs = []
    for r in W.registry_rows(inst):
        if r["kind"] == "code":
            pairs.append((encode(W.worktree_path(cfg, r)), r["initiative"]))
            pairs.append((encode(r["repo"]), r["initiative"]))
    for ini, meta in W.read_initiatives(inst).items():
        for d in re.split(r"[,\s]+", meta.get("dirs", "")):
            if d and d != "TBD":
                pairs.append((_key(d), ini))
    pairs.append((encode(inst), "hub"))
    return sorted(pairs, key=lambda p: -len(p[0]))


# Unmapped dirs under these are temporary or app scratch: never flagged.
TEMP_PREFIXES = ("-tmp-", "-private-tmp-", "-var-folders-", "-private-var-folders-")
APP_SCRATCH = "-Library-Application-Support-Claude-"


def _key(d):
    return encode(d) if d.startswith(("/", "~")) else d


def ignored(name, cfg):
    """Unmapped dir the user ignores (report.ignore_dirs) or a temporary / app-scratch dir."""
    if name.startswith(TEMP_PREFIXES) or APP_SCRATCH in name:
        return True
    return map_dir(name, [(_key(d), "ignore") for d in cfg["report"]["ignore_dirs"] or []]) is not None


def map_dir(name, pairs):
    """Label for a project dir name: encoded paths match it or its subfolders, short names match its tail."""
    for key, label in pairs:
        if name == key or (key.startswith("-") and name.startswith(key + "-")) or \
                (not key.startswith("-") and name.endswith("-" + key)):
            return label
    return None


def _ts(s):
    try:
        return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None


def is_prompt(d):
    if d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain"):
        return False
    c = (d.get("message") or {}).get("content")
    if isinstance(c, str):
        return not c.lstrip().startswith(NOT_PROMPT)
    return isinstance(c, list) and bool(c) and all(isinstance(x, dict) and x.get("type") != "tool_result" for x in c)


def scan_transcripts(projects, start, end):
    """Per project dir name: {prompts: [aware datetimes], cost, sessions, models}, local dates start..end.
    Session cost = its largest cost-state total (with its per-model split), dated by the session's last activity.
    models: {model: {cost, input, cache_read}} with input = all input tokens incl. cache reads and writes."""
    out = {}
    lo = datetime.datetime.combine(start, datetime.time()).timestamp()
    for f in glob.glob(os.path.join(projects, "*", "*.jsonl")):
        if os.path.getmtime(f) < lo:
            continue
        rec = out.setdefault(os.path.basename(os.path.dirname(f)), {"prompts": [], "cost": 0.0, "sessions": 0,
                                                                   "models": {}})
        cost, models, last = 0.0, {}, None
        with open(f, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"timestamp"' not in line and '"cost-state"' not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") == "cost-state":
                    try:
                        total = float(d.get("totalCostUSD") or 0)
                    except (TypeError, ValueError):
                        continue
                    if total >= cost:
                        cost, models = total, d.get("modelUsage") or {}
                    continue
                ts = _ts(d.get("timestamp"))
                if ts is None:
                    continue
                last = max(last, ts) if last else ts
                if is_prompt(d) and start <= ts.astimezone().date() <= end:
                    rec["prompts"].append(ts)
        if cost and last and start <= last.astimezone().date() <= end:
            rec["cost"] += cost
            rec["sessions"] += 1
            for model, mu in models.items():
                if not isinstance(mu, dict):
                    continue
                m = rec["models"].setdefault(model, {"cost": 0.0, "input": 0, "cache_read": 0})
                try:
                    m["cost"] += float(mu.get("costUSD") or 0)
                    m["cache_read"] += int(mu.get("cacheReadInputTokens") or 0)
                    m["input"] += sum(int(mu.get(k) or 0) for k in
                                      ("inputTokens", "cacheReadInputTokens", "cacheCreationInputTokens"))
                except (TypeError, ValueError):
                    pass
    return {k: v for k, v in out.items() if v["prompts"] or v["cost"]}


def hands_on_hours(times, cap_min=GAP_CAP_MIN, tail_min=TAIL_MIN):
    """Time between merged prompts counts in full up to cap_min; a longer gap or the last prompt counts tail_min."""
    ts = sorted(times)
    total = 0.0
    for a, b in zip(ts, ts[1:] + [None]):
        gap = (b - a).total_seconds() / 60 if b else None
        total += gap if gap is not None and gap <= cap_min else tail_min
    return total / 60


def unmapped_dirs(inst, cfg, projects=None, days=30):
    """Project dirs with transcripts touched in the last `days` days that map to nothing (no parsing)."""
    projects = projects or os.path.expanduser("~/.claude/projects")
    lo = (datetime.datetime.now() - datetime.timedelta(days=days)).timestamp()
    pairs = dir_map(inst, cfg)
    out = []
    for d in sorted(glob.glob(os.path.join(projects, "*"))):
        name = os.path.basename(d)
        if map_dir(name, pairs) or ignored(name, cfg):
            continue
        if any(os.path.getmtime(f) >= lo for f in glob.glob(os.path.join(d, "*.jsonl"))):
            out.append(name)
    return out


# ---------- report ----------

def build(inst, start, end, projects=None):
    """Return (markdown, notes); notes = what the user should fill or map."""
    W = cli()
    cfg, _ = W.load_config(inst)
    wl, rp = cfg["worklog"], cfg["report"]
    unit, cur = wl["effort_unit"], rp["currency"]
    notes = []
    path = os.path.join(inst, wl["file"])
    text = ""
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            text = f.read()
    all_items, spends, opts, errors = parse_worklog(text)
    notes += ["%s:%d does not parse: %s" % (wl["file"], n, l[:80]) for n, l in errors]
    s, e = start.isoformat(), end.isoformat()
    items = [i for i in all_items if s <= i["date"] <= e]
    k = wl["discovery"]["k_days"] if wl["discovery"]["enabled"] else 0
    for i in items:
        i["baseline"] = i["effort"] + i["disc"] * k
        if i["unit"] != unit:
            notes.append("%s %s: unit %r differs from worklog.effort_unit %r" % (i["date"], i["item"], i["unit"], unit))
    effort = sum(i["effort"] for i in items)
    disc = sum(i["disc"] for i in items)
    baseline = sum(i["baseline"] for i in items)

    # Spend: last snapshot of each month in range.
    last = {}
    for sp in sorted((x for x in spends if s <= x["date"] <= e), key=lambda x: x["date"]):
        last[sp["date"][:7]] = sp
    spend = sum(x["mtd"] for x in last.values()) if last else None
    projected = last[max(last)]["projected"] if last else None
    if spend is None:
        notes.append("no spend snapshot in range: add `- spend | YYYY-MM-DD | mtd N | projected N` to %s" % wl["file"])

    # Transcripts: hands-on time and usage share, this instance's dirs only.
    hands, usage, unmapped, models = None, {}, {}, {}
    if projects:
        pairs = dir_map(inst, cfg)
        prompts = []
        for name, rec in scan_transcripts(projects, start, end).items():
            label = map_dir(name, pairs)
            if label is None:
                if not ignored(name, cfg):
                    unmapped[name] = rec["cost"]
                continue
            prompts += rec["prompts"]
            u = usage.setdefault(label, {"cost": 0.0, "sessions": 0})
            u["cost"] += rec["cost"]
            u["sessions"] += rec["sessions"]
            for model, mu in rec["models"].items():
                m = models.setdefault(model, {"cost": 0.0, "input": 0, "cache_read": 0})
                for key in m:
                    m[key] += mu[key]
        if prompts:
            hands = {c: hands_on_hours(prompts, c) / DAY_HOURS for c in (GAP_CAP_MIN,) + CAP_RANGE_MIN}
        for name in sorted(unmapped):
            notes.append("unmapped Claude project dir %s: add it to `dirs:` of an initiative in initiatives.md" % name)

    rows = [("Items delivered", str(len(items))), ("Effort (%s)" % unit, num(effort))]
    if k:
        rows.append(("Discoveries", "%s (x %s days = %s)" % (num(disc), num(k), num(disc * k))))
    rows.append(("Baseline (%s)" % unit, num(baseline)))
    if hands:
        lo_c, hi_c = CAP_RANGE_MIN
        h = hands[GAP_CAP_MIN]
        rows.append(("Hands-on time", "%s days (%s-%s with %d/%d-min gap caps)"
                     % (num(h), num(hands[lo_c]), num(hands[hi_c]), lo_c, hi_c)))
        if h and baseline:
            rows.append(("Multiplier", "%sx (%s-%sx)" % (num(baseline / h), num(baseline / hands[hi_c]),
                                                           num(baseline / hands[lo_c]))))
    else:
        rows.append(("Hands-on time", "TBD (no transcripts read)" if not projects else "TBD (no prompts found)"))
    rows.append(("Spend", "%s %s, projected %s" % (num(spend), cur, num(projected)) if spend is not None else "TBD"))
    if rp["rate_per_unit"]:
        value = baseline * rp["rate_per_unit"]
        rows.append(("Value at %s %s per %s" % (num(rp["rate_per_unit"]), cur, unit), "%s %s" % (num(value), cur)))
        if spend is not None:
            rows.append(("Net value", "%s %s" % (num(value - spend), cur)))
    tiers = sorted(rp["cost_tiers"] or [], key=lambda t: t.get("max", 0))
    if not tiers:
        tier = "TBD (set report.cost_tiers)"
    elif projected is None:
        tier = "TBD (no spend snapshot)"
    else:
        t = next((t for t in tiers if projected <= t.get("max", 0)), None)
        tier = "%s (max %s %s)" % (t["name"], num(t["max"]), cur) if t else "above %s" % tiers[-1]["name"]
    rows += [("Cost tier", tier), ("Justification", "TBD")]
    notes.append("Justification: TBD (fill in the report after the final run)")
    if not rp["readers"]:
        notes.append("readers: TBD (set report.readers in hub.config.md)")

    period = start.strftime("%Y-%m") if (start.day == 1 and (end + datetime.timedelta(days=1)).day == 1
                                         and start.strftime("%Y-%m") == end.strftime("%Y-%m")) else "%s..%s" % (s, e)
    out = ["# Value report %s" % period, "",
           "Period: %s..%s | Readers: %s | Generated: %s" % (s, e, ", ".join(rp["readers"]) or "TBD",
                                                             datetime.date.today().isoformat()),
           "", "## Totals", "", "| Measure | Value |", "|---|---|"]
    out += ["| %s | %s |" % r for r in rows]

    inits = W.read_initiatives(inst)
    used = [x for x in inits if any(i["initiative"] == x for i in items)]
    used += sorted({i["initiative"] for i in items} - set(inits))
    out += ["", "## Per initiative"]
    total_cost = sum(u["cost"] for u in usage.values())
    for ini in used:
        meta = inits.get(ini)
        if meta is None:
            notes.append("initiative %s not in initiatives.md" % ini)
            meta = {}
        for key in ("outcome", "metrics"):
            if meta.get(key, "TBD") == "TBD":
                notes.append("%s: %s TBD in initiatives.md" % (ini, key))
        mine = [i for i in items if i["initiative"] == ini]
        line = "Items: %d | Effort: %s | Baseline: %s %s" % (
            len(mine), num(sum(i["effort"] for i in mine)), num(sum(i["baseline"] for i in mine)), unit)
        if total_cost and ini in usage:
            line += " | Usage share: %d%%" % round(100 * usage[ini]["cost"] / total_cost)
        out += ["", "### %s%s" % (ini, " - " + meta["what"] if meta.get("what") else ""), "",
                "Outcome: %s | Metrics: %s" % (meta.get("outcome", "TBD"), meta.get("metrics", "TBD")), "", line, ""]
        out += ["- %s %s: %s (%s, ~%s %s%s) - %s" % (i["date"], i["item"], i["outcome"], i["ai"], num(i["effort"]),
                                                     i["unit"], ", disc %s" % num(i["disc"]) if i["disc"] else "",
                                                     i["evidence"]) for i in mine]
    if not used:
        out += ["", "No work lines in this period."]

    if projects:
        out += ["", "## Usage by initiative", ""]
        if usage:
            out += ["| Initiative | Cost share | Sessions |", "|---|---|---|"]
            out += ["| %s | %s | %d |" % (n, "%d%%" % round(100 * u["cost"] / total_cost) if total_cost else "-",
                                          u["sessions"]) for n, u in sorted(usage.items(), key=lambda x: -x[1]["cost"])]
        else:
            out.append("No sessions in mapped dirs.")
        if unmapped:
            out += ["", "Unmapped (not counted): %s" % ", ".join(sorted(unmapped))]
        model_cost = sum(m["cost"] for m in models.values())
        if model_cost:
            out += ["", "## Usage by model", "", "| Model | Cost share | Cache reads of input |", "|---|---|---|"]
            out += ["| %s | %d%% | %s |" % (n, round(100 * m["cost"] / model_cost),
                                            "%d%%" % round(100 * m["cache_read"] / m["input"]) if m["input"] else "-")
                    for n, m in sorted(models.items(), key=lambda x: -x[1]["cost"])]

    out += ["", "## Optimizations in use", ""] + (["- " + o for o in opts] or ["None recorded."])
    out += ["", "## Method", "",
            "Baseline per item = effort estimate (professional without AI, conservative) + discoveries x %s days. "
            "Hands-on time = the user's prompt times from local Claude Code transcripts in this instance's dirs, "
            "parallel sessions merged; a gap up to %d min counts in full, a longer gap or the last prompt %d min; "
            "divided by %d h per day. Multiplier = baseline / hands-on days. Usage share = session cost from "
            "transcripts, by initiative. Details: workhub plugin `modules/value/method.md`."
            % (num(k), GAP_CAP_MIN, TAIL_MIN, DAY_HOURS)]
    return "\n".join(out) + "\n", notes


def main(argv=None):
    p = argparse.ArgumentParser(prog="report.py", description="workhub value report")
    p.add_argument("--from", dest="start", required=True, help="YYYY-MM-DD")
    p.add_argument("--to", dest="end", required=True, help="YYYY-MM-DD")
    p.add_argument("--out", help="output file, relative to the instance (default: stdout)")
    p.add_argument("--instance", help="instance folder (default: WORKHUB_HOME or walk up from cwd)")
    p.add_argument("--projects", default=os.path.expanduser("~/.claude/projects"), help="Claude Code transcripts")
    p.add_argument("--no-transcripts", action="store_true", help="skip hands-on time and usage stats")
    args = p.parse_args(argv)
    start, end = _date(args.start), _date(args.end)
    if not start or not end or start > end:
        print("report.py: bad --from/--to", file=sys.stderr)
        return 1
    W = cli()
    try:
        inst = os.path.abspath(os.path.expanduser(args.instance)) if args.instance else W.find_instance()
        projects = None if args.no_transcripts or not os.path.isdir(args.projects) else args.projects
        md, notes = build(inst, start, end, projects)
    except (W.WorkhubError, OSError) as e:
        print("report.py: %s" % e, file=sys.stderr)
        return 1
    if not args.out:
        sys.stdout.write(md)
    else:
        out = args.out if os.path.isabs(args.out) else os.path.join(inst, args.out)
        W.write_file(out, md)
        print("wrote %s" % out)
    if notes:
        print("To fill or map (%d):" % len(notes), file=sys.stderr if not args.out else sys.stdout)
        for n in notes:
            print("  - " + n, file=sys.stderr if not args.out else sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
