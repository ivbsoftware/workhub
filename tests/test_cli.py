import datetime
import io
import os
import re
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from helpers import load_cli

wh = load_cli()

ENV_KEYS = ["GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL", "HOME",
            "WORKHUB_HOME", "WORKHUB_WT", "WORKHUB_STREAM"]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = os.path.realpath(self.tmp.name)
        self.saved = {k: os.environ.get(k) for k in ENV_KEYS}
        self.cwd = os.getcwd()
        os.environ.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                          GIT_COMMITTER_EMAIL="t@t", HOME=os.path.join(t, "home"))
        os.environ.pop("WORKHUB_STREAM", None)
        self.inst = os.path.join(t, "inst")
        self.wt = os.path.join(t, "wt")
        self.repo = os.path.join(t, "repo")
        os.makedirs(self.repo)
        os.environ["WORKHUB_HOME"] = self.inst
        os.environ["WORKHUB_WT"] = self.wt
        self.saved_running = wh.running_sessions
        wh.running_sessions = lambda: []
        self.run_cli("init", self.inst, "--name", "Alex")
        wh.initiative_append(self.inst, "side-project", "sp", "stream", "public API")
        subprocess.run(["git", "commit", "-qam", "init"], cwd=self.inst, check=True)

    def tearDown(self):
        os.chdir(self.cwd)
        wh.running_sessions = self.saved_running
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = wh.main(list(args))
        return rc, out.getvalue() + err.getvalue()

    def git_clean(self):
        return subprocess.run(["git", "status", "--porcelain"], cwd=self.inst,
                              capture_output=True, text=True).stdout == ""


class Resolution(CliTest):
    def test_env_and_walk_up(self):
        self.assertEqual(wh.find_instance(), self.inst)
        os.environ.pop("WORKHUB_HOME")
        os.chdir(os.path.join(self.inst, "streams"))
        self.assertEqual(os.path.realpath(wh.find_instance()), self.inst)
        os.chdir(self.repo)
        with self.assertRaises(wh.WorkhubError):
            wh.find_instance()

    def test_bad_env(self):
        os.environ["WORKHUB_HOME"] = self.repo
        with self.assertRaises(wh.WorkhubError):
            wh.find_instance()


class New(CliTest):
    def test_code_stream_creates_lead(self):
        rc, out = self.run_cli("new", "sp-api", "side-project", "code", self.repo, "sonnet", "api | v1")
        self.assertEqual(rc, 0, out)
        self.assertIn("also created lead stream sp-lead", out)
        rows = {r["stream"]: r for r in wh.registry_rows(self.inst)}
        self.assertEqual(rows["sp-api"]["goal"], "api / v1")
        self.assertEqual(rows["sp-lead"]["kind"], "lead")
        self.assertEqual(rows["sp-lead"]["model"], "opus")
        self.assertIn("## Delegated", read(os.path.join(self.inst, "streams", "sp-lead.md")))
        self.assertIn("- %s stream created" % wh.today(), read(os.path.join(self.inst, "streams", "sp-api.md")))
        self.assertTrue(self.git_clean())

    def test_no_lead_when_hub_leads(self):
        rc, out = self.run_cli("new", "wh-retro", "workhub", "docs", "-", "sonnet", "x")
        self.assertEqual(rc, 0, out)
        self.assertNotIn("wh-lead", [r["stream"] for r in wh.registry_rows(self.inst)])

    def test_unknown_initiative_warns(self):
        rc, out = self.run_cli("new", "hr-kitchen", "home-renovation", "docs", "-", "sonnet", "x")
        self.assertEqual(rc, 0)
        self.assertIn("not in initiatives.md", out)

    def test_validation(self):
        self.assertEqual(self.run_cli("new", "Bad", "side-project", "docs", "-", "s", "g")[0], 1)
        self.assertEqual(self.run_cli("new", "sp-x", "side-project", "code", "/nope", "s", "g")[0], 1)
        self.assertEqual(self.run_cli("new", "sp-x", "side-project", "docs", self.repo, "s", "g")[0], 1)
        self.assertEqual(self.run_cli("new", "wh-process", "workhub", "docs", "-", "s", "g")[0], 1)
        self.assertEqual(self.run_cli("new", "sp-lead", "side-project", "lead", "-", "opus", "g")[0], 0)
        self.assertEqual(self.run_cli("new", "sp-lead2", "side-project", "lead", "-", "opus", "g")[0], 1)


class StatusArchive(CliTest):
    def setUp(self):
        super().setUp()
        self.run_cli("new", "sp-api", "side-project", "code", self.repo, "sonnet", "api")
        self.run_cli("new", "sp-docs", "side-project", "docs", "-", "sonnet", "docs")

    def test_status_all(self):
        wh.running_sessions = lambda: [{"pid": "1", "tty": "ttys009", "name": "sp-docs", "cwd": ""},
                                       {"pid": "2", "tty": "ttys010", "name": "", "cwd": "/x"}]
        path = os.path.join(self.inst, "streams", "sp-docs.md")
        text = read(path).replace("Updated: %s" % wh.today(), "Updated: 2000-01-01")
        wh.write_file(path, text)
        rc, out = self.run_cli("status")
        self.assertEqual(rc, 0, out)
        self.assertIn("workhub - how work is run", out)
        self.assertIn("(lead: hub)", out)
        lines = out.splitlines()
        lead = next(i for i, l in enumerate(lines) if l.startswith("sp-lead"))
        self.assertTrue(lines[lead + 1].startswith("├─ sp-api"))
        self.assertIn("worktree: not created", lines[lead + 2])
        docs = next(l for l in lines if "sp-docs" in l)
        self.assertTrue(docs.startswith("└─ sp-docs"))
        self.assertIn("ttys009", docs)
        self.assertRegex(docs, r"\d+!")
        self.assertIn("(unnamed)  ttys010  /x", out)

    def test_status_one_and_lead(self):
        rc, out = self.run_cli("status", "sp-api")
        self.assertIn("# sp-api", out)
        self.assertIn("(not created)", out)
        rc, out = self.run_cli("status", "sp-lead")
        self.assertIn("## sp-api (not running: workhub start sp-api)", out)
        self.assertIn("## sp-docs", out)
        self.assertEqual(self.run_cli("status", "nope")[0], 1)

    def test_worktree_branch(self):
        wt = os.path.join(self.wt, "repo", "sp-api")
        subprocess.run(["git", "init", "-q", "-b", "feat", wt], check=True)
        self.assertEqual(wh.code_info(wh.load_config(self.inst)[0], wh.registry_get(self.inst, "sp-api"))[1][:12],
                         "branch: feat")

    def test_archive(self):
        rc, out = self.run_cli("archive", "sp-docs")
        self.assertEqual(rc, 0, out)
        self.assertTrue(os.path.isfile(os.path.join(self.inst, "streams", "archive", "sp-docs.md")))
        self.assertFalse(os.path.exists(os.path.join(self.inst, "streams", "sp-docs.md")))
        self.assertEqual(wh.registry_get(self.inst, "sp-docs")["state"], "archived")
        self.assertNotIn("sp-docs", self.run_cli("status")[1])
        self.assertIn("# sp-docs", self.run_cli("status", "sp-docs")[1])
        self.assertEqual(self.run_cli("archive", "sp-docs")[0], 1)
        self.assertTrue(self.git_clean())


class Help(CliTest):
    def test_roles(self):
        self.run_cli("new", "sp-api", "side-project", "code", self.repo, "sonnet", "api")
        os.chdir(self.inst)
        self.assertEqual(wh.detect_role(), ("hub", None))
        os.environ["WORKHUB_STREAM"] = "sp-lead"
        self.assertEqual(wh.detect_role(), ("lead", "sp-lead"))
        os.environ["WORKHUB_STREAM"] = "sp-api"
        rc, out = self.run_cli("help")
        self.assertIn("role: stream (sp-api)", out)
        self.assertIn("/workhub:stream-save", out)
        self.assertIn("Not here (hub only): /workhub:today", out)
        self.assertNotIn("`", out)
        del os.environ["WORKHUB_STREAM"]
        sub = os.path.join(self.wt, "repo", "sp-api", "src")
        os.makedirs(sub)
        os.chdir(sub)
        self.assertEqual(wh.detect_role(), ("stream", "sp-api"))
        os.chdir(self.repo)
        self.assertEqual(wh.detect_role()[0], "terminal")

    def test_all(self):
        out = self.run_cli("help", "--all")[1]
        for role in ("Terminal:", "Hub:", "Lead:", "Stream:"):
            self.assertIn(role, out)


class Check(CliTest):
    def setUp(self):
        super().setUp()
        self.saved_pr = wh.pr_state
        wh.pr_state = lambda wt, branch: "MERGED"
        self.run_cli("new", "sp-api", "side-project", "code", self.repo, "sonnet", "api")
        self.run_cli("new", "sp-docs", "side-project", "docs", "-", "sonnet", "docs")

    def tearDown(self):
        wh.pr_state = self.saved_pr
        super().tearDown()

    def messages(self):
        return [(l, m) for l, m in wh.check_instance(self.inst) if "cheat sheet" not in m]

    def test_fresh_instance(self):
        self.assertEqual(self.messages(), [("INFO", "instance has no git remote: add a private one and push"),
                                           ("INFO", "no wrap-up recorded yet (/workhub:wrap-up)")])
        rc, out = self.run_cli("check")
        self.assertEqual(rc, 0, out)
        self.assertRegex(out, r"check: 0 FAIL, \d+ WARN, \d+ INFO")

    def test_problems(self):
        old = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
        streams = os.path.join(self.inst, "streams")
        os.remove(os.path.join(streams, "sp-docs.md"))
        wh.write_file(os.path.join(streams, "stray.md"), "# stray\n")
        path = os.path.join(streams, "sp-api.md")
        wh.write_file(path, read(path).replace("Updated: %s" % wh.today(), "Updated: %s" % old))
        rows = wh.registry_rows(self.inst)
        rows.append(dict(rows[-1], stream="hr-x", initiative="home", kind="docs", repo="-"))
        rows.append(dict(rows[-1], stream="sp-old", state="archived"))
        wh.registry_write(self.inst, rows)
        wh.write_file(os.path.join(streams, "hr-x.md"), "# hr-x\n")
        proc = os.path.join(streams, "wh-process.md")
        wh.write_file(proc, read(proc).replace(
            "## Retros", "- %s | hub | idea | ev | open\n- %s | hub | new idea | ev | open\n\n## Retros"
            % (old, wh.today())))
        wh.write_file(os.path.join(self.inst, "daily", old + ".md"), "# x\n\n## Wrap-up\n")
        wh.write_file(os.path.join(self.inst, "hub.config.md"),
                      read(os.path.join(self.inst, "hub.config.md")).replace("user:", "bogus: 1\nuser:"))
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", "c"], cwd=self.repo, check=True)
        for args in (["-b", "feat", "sp-api"], ["--detach", "gone"]):
            subprocess.run(["git", "worktree", "add", "-q"] + args[:-1] + [os.path.join(self.wt, "repo", args[-1])],
                           cwd=self.repo, check=True)
        res = self.messages()
        self.assertEqual([l for l, _ in res], sorted((l for l, _ in res), key=wh.LEVELS.index))
        text = "\n".join("%s %s" % r for r in res)
        for want in ["FAIL sp-docs: registry row has no stream file",
                     "FAIL streams/stray.md: stream file without registry row",
                     "FAIL hr-x: initiative home not in initiatives.md",
                     "WARN hr-x: no Status line", "WARN hr-x: missing or invalid Updated",
                     "WARN sp-api: stale", "WARN sp-old: archived, but no file",
                     "WARN initiative home has no lead",
                     "WARN wh-process: 1 improvements open > 14 days, oldest %s" % old,
                     "WARN last wrap-up %s, 30 days ago" % old,
                     "WARN hub.config.md: unknown key bogus",
                     "WARN worktree repo/gone: no live code stream",
                     "INFO worktree repo/sp-api: branch feat is merged",
                     "WARN instance has uncommitted changes"]:
            self.assertIn(want, text)
        self.assertEqual(self.run_cli("check")[0], 1)

    def test_cheatsheet(self):
        msgs = [m for _, m in wh.check_instance(self.inst) if "cheat sheet" in m]
        listed = {n for _, t in wh.cheatsheet() for n in re.findall(r"/workhub:([\w-]+)", t)}
        skills = set(os.listdir(os.path.join(wh.PLUGIN_ROOT, "skills")))
        self.assertEqual(len(msgs), len(listed ^ skills))


class Scrub(CliTest):
    def setUp(self):
        super().setUp()
        os.environ.pop("WORKHUB_SCRUB_LISTS", None)
        wh.write_file(os.path.join(self.inst, "scrub-words.txt"), "# instance words\nAcmeCorp\n")
        self.extra = os.path.join(self.repo, "extra.txt")
        wh.write_file(self.extra, "secret-host\\.example\n")

    def tearDown(self):
        os.environ.pop("WORKHUB_SCRUB_LISTS", None)
        super().tearDown()

    def test_files(self):
        wh.write_file(os.path.join(self.repo, "a.md"), "fine\nworks at acmecorp now\n")
        wh.write_file(os.path.join(self.repo, "b.md"), "mail " + "someone" + "@" + "example.com\n")
        with open(os.path.join(self.repo, "bin.dat"), "wb") as f:
            f.write(b"\0AcmeCorp")
        os.chdir(self.repo)
        rc, out = self.run_cli("scrub", ".")
        self.assertEqual(rc, 1)
        self.assertIn("a.md:2:acmecorp", out)
        self.assertIn("b.md:1:someone" + "@" + "example.com", out)
        self.assertNotIn("bin.dat", out)
        self.assertNotIn("extra.txt", out)
        os.environ["WORKHUB_SCRUB_LISTS"] = self.extra + ":/nope.txt"
        wh.write_file(os.path.join(self.repo, "a.md"), "see secret-host.example\n")
        os.remove(os.path.join(self.repo, "b.md"))
        rc, out = self.run_cli("scrub", "a.md")
        self.assertEqual(rc, 1)
        self.assertIn("a.md:1:secret-host.example", out)
        self.assertIn("list not found, skipped: /nope.txt", out)
        wh.write_file(os.path.join(self.repo, "a.md"), "clean\n")
        rc, out = self.run_cli("scrub", "a.md")
        self.assertEqual(rc, 0, out)
        self.assertIn("scrub: clean", out)

    def test_staged_and_hook(self):
        os.chdir(self.repo)
        subprocess.run(["git", "init", "-q"], check=True)
        wh.write_file(os.path.join(self.repo, "a.md"), "AcmeCorp\n")
        wh.write_file(os.path.join(self.repo, "scrub-words.txt"), "AcmeCorp\n")
        subprocess.run(["git", "add", "a.md", "scrub-words.txt"], check=True)
        wh.write_file(os.path.join(self.repo, "a.md"), "clean in worktree, dirty in index\n")
        rc, out = self.run_cli("scrub", "--staged")
        self.assertEqual(rc, 1)
        self.assertIn("a.md:1:AcmeCorp", out)
        self.assertNotIn("scrub-words.txt:", out)
        hook = os.path.join(wh.TEMPLATES, "hooks", "pre-commit")
        r = subprocess.run(["sh", hook], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("commit blocked", r.stderr)
        subprocess.run(["git", "add", "a.md"], check=True)
        r = subprocess.run(["sh", hook], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bad_pattern(self):
        wh.write_file(os.path.join(self.inst, "scrub-words.txt"), "bad[\n")
        rc, out = self.run_cli("scrub", self.repo)
        self.assertEqual(rc, 1)
        self.assertIn("bad pattern", out)

    def test_check_hook_info(self):
        os.makedirs(os.path.join(self.inst, "upstream"))
        self.assertIn("no scrub pre-commit hook", "\n".join(m for _, m in wh.check_instance(self.inst)))
        os.symlink(os.path.join(wh.TEMPLATES, "hooks", "pre-commit"),
                   os.path.join(self.inst, ".git", "hooks", "pre-commit"))
        self.assertNotIn("no scrub pre-commit hook", "\n".join(m for _, m in wh.check_instance(self.inst)))


class Running(unittest.TestCase):
    def test_parse(self):
        p = wh.parse_claude_cmd
        self.assertEqual(p("claude -n sp-api --model sonnet stream: x"), "sp-api")
        self.assertEqual(p("/opt/homebrew/bin/claude --name=hub"), "hub")
        self.assertEqual(p("node /usr/lib/claude --resume sp-x"), "sp-x")
        self.assertEqual(p("claude --model opus"), "")
        self.assertEqual(p("claude --continue"), "")
        self.assertIsNone(p("/Applications/Claude.app/Contents/MacOS/Claude"))
        self.assertIsNone(p("grep claude"))


if __name__ == "__main__":
    unittest.main()
