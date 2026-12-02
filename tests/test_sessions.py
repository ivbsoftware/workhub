import os
import subprocess
import unittest

from test_cli import CliTest, read, wh


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class Start(CliTest):
    def setUp(self):
        super().setUp()
        origin = os.path.join(os.path.dirname(self.repo), "origin.git")
        seed = os.path.join(os.path.dirname(self.repo), "seed")
        git("init", "-q", "--bare", "-b", "main", origin)
        git("init", "-q", "-b", "main", seed)
        git("commit", "-q", "--allow-empty", "-m", "first", cwd=seed)
        git("push", "-q", origin, "main", cwd=seed)
        os.rmdir(self.repo)
        git("clone", "-q", origin, self.repo)
        git("commit", "-q", "--allow-empty", "-m", "local only", cwd=self.repo)
        self.run_cli("new", "sp-api", "side-project", "code", self.repo, "sonnet", "api")
        self.run_cli("new", "sp-docs", "side-project", "docs", "-", "haiku", "docs")
        self.cfg = wh.load_config(self.inst)[0]

    def test_plans(self):
        p = wh.start_plan(self.inst, self.cfg, "sp-api")
        wt = os.path.join(self.wt, "repo", "sp-api")
        self.assertEqual((p["cwd"], p["worktree"]), (wt, wt))
        self.assertEqual(p["argv"][:5], ["claude", "-n", "sp-api", "--model", "sonnet"])
        self.assertIn("read %s/streams/sp-api.md and %s/knowledge/_root.md first" % (self.inst, self.inst), p["argv"][5])
        self.assertEqual(p["env"]["WORKHUB_STREAM"], "sp-api")
        self.assertEqual(p["env"]["WORKHUB_HOME"], self.inst)
        p = wh.start_plan(self.inst, self.cfg, "sp-docs")
        self.assertEqual((p["cwd"], p["worktree"]), (self.inst, None))
        p = wh.start_plan(self.inst, self.cfg, "sp-lead")
        self.assertIn("you are the lead of side-project", p["argv"][5])
        p = wh.start_plan(self.inst, self.cfg, "hub")
        self.assertEqual(p["argv"], ["claude", "-n", "hub", "--model", "sonnet"])
        self.assertNotIn("WORKHUB_STREAM", p["env"])
        p = wh.start_plan(self.inst, self.cfg, "sp-docs", resume=True)
        self.assertEqual(p["argv"], ["claude", "--resume", "sp-docs", "--model", "haiku"])
        self.run_cli("archive", "sp-docs")
        with self.assertRaises(wh.WorkhubError):
            wh.start_plan(self.inst, self.cfg, "sp-docs")

    def test_worktree_at_origin_head(self):
        wt = os.path.join(self.wt, "repo", "sp-api")
        wh.create_worktree(self.repo, wt)
        self.assertEqual(git("rev-parse", "HEAD", cwd=wt), git("rev-parse", "origin/main", cwd=self.repo))
        self.assertNotEqual(git("rev-parse", "HEAD", cwd=wt), git("rev-parse", "HEAD", cwd=self.repo))
        self.assertIsNone(wh.start_plan(self.inst, self.cfg, "sp-api")["worktree"])
        self.assertIn("(exists)", self.run_cli("status", "sp-api")[1])

    def test_refuses_inside_claude(self):
        os.environ["CLAUDECODE"] = "1"
        try:
            rc, out = self.run_cli("start", "sp-docs")
        finally:
            os.environ.pop("CLAUDECODE")
        self.assertEqual(rc, 1)
        self.assertIn("in a new terminal tab run: workhub start sp-docs", out)

    def test_switches_to_running_session_inside_claude(self):
        wh.running_sessions = lambda: [{"pid": "1", "tty": "ttys007", "name": "sp-docs", "cwd": ""}]
        focused = []
        saved = wh.focus_iterm_tty, wh.terminal_mode
        wh.focus_iterm_tty = lambda tty: focused.append(tty) or True
        wh.terminal_mode = lambda cfg: "iterm"
        os.environ["CLAUDECODE"] = "1"
        try:
            rc, out = self.run_cli("start", "sp-docs")
        finally:
            os.environ.pop("CLAUDECODE")
            wh.focus_iterm_tty, wh.terminal_mode = saved
        self.assertEqual((rc, focused), (0, ["ttys007"]))
        self.assertIn("switched to its tab", out)


class WtClean(CliTest):
    def setUp(self):
        super().setUp()
        git("init", "-q", "-b", "main", cwd=self.repo)
        git("commit", "-q", "--allow-empty", "-m", "first", cwd=self.repo)
        base = os.path.join(self.wt, "repo")
        self.detached = os.path.join(base, "a")
        self.dirty = os.path.join(base, "b")
        self.branch = os.path.join(base, "c")
        git("worktree", "add", "-q", "--detach", self.detached, cwd=self.repo)
        git("worktree", "add", "-q", "--detach", self.dirty, cwd=self.repo)
        wh.write_file(os.path.join(self.dirty, "x.txt"), "x")
        git("worktree", "add", "-q", "-b", "feat", self.branch, cwd=self.repo)
        self.saved_pr = wh.pr_state

    def tearDown(self):
        wh.pr_state = self.saved_pr
        super().tearDown()

    def test_classify_and_remove(self):
        wts = {os.path.basename(w["path"]): w for w in wh.list_worktrees(self.wt)}
        self.assertEqual(sorted(wts), ["a", "b", "c"])
        self.assertEqual(os.path.realpath(wts["a"]["main"]), os.path.realpath(self.repo))
        self.assertEqual(wh.classify_worktree(wts["a"]), (True, "clean, detached"))
        self.assertEqual(wh.classify_worktree(wts["b"])[0], False)
        wh.pr_state = lambda wt, branch: "OPEN"
        self.assertEqual(wh.classify_worktree(wts["c"]), (False, "PR open"))
        wh.pr_state = lambda wt, branch: "MERGED"
        self.assertEqual(wh.classify_worktree(wts["c"]), (True, "clean, PR merged"))
        rc, out = self.run_cli("wt-clean")
        self.assertIn("keep    repo/b [detached]: uncommitted changes", out)
        self.assertIn("removable repo/a", out)
        self.assertIn("removed", wh.remove_worktree(wts["a"], "a"))
        self.assertFalse(os.path.exists(self.detached))
        msg = wh.remove_worktree(wts["c"], "c")
        self.assertIn("branch deleted", msg)


class Styles(unittest.TestCase):
    def test_profiles(self):
        cfg = wh._merge(wh.DEFAULTS, {"styles": {"initiatives": {
            "hub": {"theme": "light", "tab": "#268bd2", "badge": "HUB"},
            "home-renovation": {"theme": "solarized-dark", "tab": "#cb4b16", "badge": "stream"}}}})
        profiles = {p["Name"]: p for p in wh.build_profiles(cfg)["Profiles"]}
        self.assertEqual(sorted(profiles), ["Hub", "Stream default", "Stream home-renovation"])
        self.assertEqual(profiles["Hub"]["Badge Text"], "HUB")
        self.assertNotIn("Badge Text", profiles["Stream home-renovation"])
        self.assertAlmostEqual(profiles["Stream home-renovation"]["Tab Color"]["Red Component"], 0xcb / 255)
        self.assertEqual(wh.profile_name("other", cfg["styles"]["initiatives"]), "Stream default")
        self.assertNotIn("Normal Font", profiles["Hub"])
        self.assertNotIn("Background Color", profiles["Stream default"])
        self.assertIn("Background Color", profiles["Stream home-renovation"])
        styles = cfg["styles"]["initiatives"]
        self.assertEqual(wh.badge_for("other", styles), "stream")
        self.assertEqual(wh.badge_for("hub", {}), "")
        self.assertEqual(wh.badge_for("hub", styles), "HUB")
        font = wh._merge(cfg, {"styles": {"font": "Menlo"}})
        self.assertEqual(wh.build_profiles(font)["Profiles"][0]["Normal Font"], "Menlo 12")
        bad = wh._merge(wh.DEFAULTS, {"styles": {"initiatives": {"x": {"theme": "neon"}}}})
        with self.assertRaises(wh.WorkhubError):
            wh.build_profiles(bad)


if __name__ == "__main__":
    unittest.main()
