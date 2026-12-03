import datetime
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from helpers import load_cli

wh = load_cli()
rep = wh.value_module()

ENV_KEYS = ["GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL", "HOME",
            "WORKHUB_HOME", "WORKHUB_WT", "WORKHUB_STREAM"]

WORKLOG = """# Work log

Work line: `- YYYY-MM-DD | <initiative> | <work item> | <outcome> | <S|M|L AI effort> | ~N <unit> | <evidence>`

## Spend snapshots
- spend | 2026-11-15 | mtd 40 | projected 90
- spend | 2026-11-28 | mtd 80 | projected 95

## Optimizations
- small model for routine checks

## 2026-11
- 2026-11-03 | side-project | API v1 | public API live | M | ~2 pro-days, disc 1 | https://example.org/pr/1
- 2026-11-20 | side-project | docs | guide published | S | ~0.5 pro-days | https://example.org/doc
- 2026-10-31 | side-project | old | out of range | S | ~1 pro-days | none
"""


def transcript(path, cwd, prompts, cost):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for ts in prompts:
            f.write(json.dumps({"type": "user", "timestamp": ts, "cwd": cwd,
                                "message": {"role": "user", "content": "do it"}}) + "\n")
            f.write(json.dumps({"type": "user", "timestamp": ts, "message": {
                "role": "user", "content": [{"type": "tool_result", "content": "x"}]}}) + "\n")
        f.write(json.dumps({"type": "cost-state", "totalCostUSD": cost / 2}) + "\n")
        f.write(json.dumps({"type": "cost-state", "totalCostUSD": cost, "modelUsage": {
            "big": {"costUSD": cost * 0.75, "inputTokens": 10, "cacheReadInputTokens": 80,
                    "cacheCreationInputTokens": 10},
            "small": {"costUSD": cost * 0.25, "inputTokens": 50, "cacheReadInputTokens": 0}}}) + "\n")


class Parse(unittest.TestCase):
    def test_worklog(self):
        items, spends, opts, errors = rep.parse_worklog(WORKLOG + "- 2026-11-04 | x | broken line\n"
                                                        "- 2026-13-01 | a | b | c | S | ~1 d | e\n")
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0]["disc"], 1.0)
        self.assertEqual(items[0]["unit"], "pro-days")
        self.assertEqual(items[1]["effort"], 0.5)
        self.assertEqual([s["mtd"] for s in spends], [40, 80])
        self.assertEqual(opts, ["small model for routine checks"])
        self.assertEqual([n for n, _ in errors], [16, 17])
        self.assertEqual(rep.parse_worklog("## Spend snapshots\n- spend | x\n")[3], [(2, "- spend | x")])

    def test_hands_on(self):
        t0 = datetime.datetime(2026, 11, 3, 9, tzinfo=datetime.timezone.utc)
        times = [t0, t0 + datetime.timedelta(minutes=10), t0 + datetime.timedelta(minutes=40)]
        self.assertAlmostEqual(rep.hands_on_hours(times) * 60, 10 + 5 + 5)
        self.assertAlmostEqual(rep.hands_on_hours(times, 30) * 60, 10 + 30 + 5)
        self.assertEqual(rep.hands_on_hours([]), 0)

    def test_map_dir(self):
        pairs = sorted([("-a-b", "x"), ("-a-b-c", "y"), ("reno", "z")], key=lambda p: -len(p[0]))
        self.assertEqual(rep.map_dir("-a-b-c-d", pairs), "y")
        self.assertEqual(rep.map_dir("-a-b-e", pairs), "x")
        self.assertEqual(rep.map_dir("-a-bc", pairs), None)
        self.assertEqual(rep.map_dir("-home-reno", pairs), "z")
        self.assertEqual(rep.encode("/a/b.c d"), "-a-b-c-d")

    def test_prompt_filter(self):
        self.assertTrue(rep.is_prompt({"type": "user", "message": {"content": "hi"}}))
        self.assertTrue(rep.is_prompt({"type": "user", "message": {"content": "<bash-input>ls</bash-input>"}}))
        self.assertFalse(rep.is_prompt({"type": "user", "message": {"content": "<bash-stdout>x</bash-stdout>"}}))
        self.assertFalse(rep.is_prompt({"type": "user", "isMeta": True, "message": {"content": "hi"}}))
        self.assertFalse(rep.is_prompt({"type": "user", "isSidechain": True, "message": {"content": "hi"}}))
        self.assertFalse(rep.is_prompt({"type": "assistant", "message": {"content": "hi"}}))


class Report(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = os.path.realpath(self.tmp.name)
        self.saved = {k: os.environ.get(k) for k in ENV_KEYS}
        os.environ.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                          GIT_COMMITTER_EMAIL="t@t", HOME=os.path.join(t, "home"))
        os.environ.pop("WORKHUB_STREAM", None)
        self.inst = os.path.join(t, "inst")
        self.projects = os.path.join(t, "projects")
        self.repo = os.path.join(t, "repo")
        os.makedirs(self.repo)
        os.environ["WORKHUB_HOME"] = self.inst
        os.environ["WORKHUB_WT"] = os.path.join(t, "wt")
        with redirect_stdout(io.StringIO()):
            wh.main(["init", self.inst, "--name", "Alex"])
        wh.initiative_append(self.inst, "side-project", "sp", "hub", "public API")
        with redirect_stdout(io.StringIO()):
            wh.main(["new", "sp-api", "side-project", "code", self.repo, "sonnet", "api"])
        wh.write_file(os.path.join(self.inst, "worklog.md"), WORKLOG)
        cfg = wh.load_config(self.inst)[0]
        wt = wh.worktree_path(cfg, wh.registry_get(self.inst, "sp-api"))
        transcript(os.path.join(self.projects, rep.encode(wt), "s1.jsonl"), wt,
                   ["2026-11-03T10:00:00Z", "2026-11-03T10:10:00Z"], 3.0)
        transcript(os.path.join(self.projects, rep.encode(self.inst), "s2.jsonl"), self.inst,
                   ["2026-11-03T10:05:00Z"], 1.0)
        transcript(os.path.join(self.projects, "-elsewhere-x", "s3.jsonl"), "/elsewhere/x",
                   ["2026-11-03T12:00:00Z"], 5.0)

    def tearDown(self):
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def test_build(self):
        md, notes = rep.build(self.inst, datetime.date(2026, 11, 1), datetime.date(2026, 11, 30), self.projects)
        self.assertIn("# Value report 2026-11", md)
        self.assertIn("| Items delivered | 2 |", md)
        self.assertIn("| Effort (pro-days) | 2.5 |", md)
        self.assertIn("| Baseline (pro-days) | 4.5 |", md)
        self.assertIn("| Spend | 80 USD, projected 95 |", md)
        self.assertIn("| Cost tier | TBD (set report.cost_tiers) |", md)
        # merged timeline 10:00, 10:05, 10:10 -> 5 + 5 + 5-min tail = 15 min = 0.03 days
        self.assertIn("| Hands-on time | 0.03 days", md)
        self.assertIn("| Multiplier | 144x", md)
        self.assertIn("| side-project | 75% | 1 |", md)
        self.assertIn("| hub | 25% | 1 |", md)
        self.assertIn("Unmapped (not counted): -elsewhere-x", md)
        self.assertIn("| big | 75% | 80% |", md)
        self.assertIn("| small | 25% | 0% |", md)
        self.assertIn("- 2026-11-03 API v1: public API live (M, ~2 pro-days, disc 1) - https://example.org/pr/1", md)
        self.assertNotIn("out of range", md)
        self.assertIn("- small model for routine checks", md)
        joined = "\n".join(notes)
        for want in ("unmapped Claude project dir -elsewhere-x", "side-project: outcome TBD",
                     "readers: TBD", "Justification: TBD"):
            self.assertIn(want, joined)

    def test_ignore(self):
        path = os.path.join(self.inst, "hub.config.md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        wh.write_file(path, text.replace("ignore_dirs: []", 'ignore_dirs: ["/elsewhere"]'))
        transcript(os.path.join(self.projects, "-private-tmp-scratch", "s4.jsonl"), "/private/tmp/scratch",
                   ["2026-11-03T12:00:00Z"], 1.0)
        md, notes = rep.build(self.inst, datetime.date(2026, 11, 1), datetime.date(2026, 11, 30), self.projects)
        self.assertNotIn("Unmapped", md)
        self.assertNotIn("unmapped", "\n".join(notes))
        self.assertIn("| side-project | 75% | 1 |", md)
        cfg = wh.load_config(self.inst)[0]
        self.assertEqual(rep.unmapped_dirs(self.inst, cfg, self.projects), [])

    def test_money_and_tier(self):
        path = os.path.join(self.inst, "hub.config.md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        text = text.replace("rate_per_unit: 0", "rate_per_unit: 100").replace(
            "cost_tiers: []", 'cost_tiers: [{name: "T1", max: 50}, {name: "T2", max: 200}]')
        wh.write_file(path, text)
        md, _ = rep.build(self.inst, datetime.date(2026, 11, 1), datetime.date(2026, 11, 30))
        self.assertIn("| Net value | 370 USD |", md)
        self.assertIn("| Cost tier | T2 (max 200 USD) |", md)
        self.assertIn("| Hands-on time | TBD (no transcripts read) |", md)

    def test_cli_and_check(self):
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            rc = rep.main(["--from", "2026-11-01", "--to", "2026-11-30", "--out", "reports/2026-11.md",
                           "--projects", self.projects])
        self.assertEqual(rc, 0, out.getvalue())
        self.assertTrue(os.path.isfile(os.path.join(self.inst, "reports", "2026-11.md")))
        self.assertIn("To fill or map", out.getvalue())
        with open(os.path.join(self.inst, "worklog.md"), "a", encoding="utf-8") as f:
            f.write("- 2026-11-21 | side-project | no pipes enough\n")
        os.makedirs(os.path.join(os.environ["HOME"], ".claude"))
        os.symlink(self.projects, os.path.join(os.environ["HOME"], ".claude", "projects"))
        res = "\n".join("%s %s" % r for r in wh.check_instance(self.inst))
        self.assertIn("FAIL worklog.md:16: line does not parse: - 2026-11-21", res)
        self.assertIn("WARN usage: 1 Claude project dirs active in 30 days map to no initiative", res)
        self.assertIn("-elsewhere-x", res)


if __name__ == "__main__":
    unittest.main()
