import io
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout

from helpers import load_cli

wh = load_cli()

GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class Init(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = os.path.join(self.tmp.name, "home")
        os.makedirs(self.home)
        self.env = {k: os.environ.get(k) for k in list(GIT_ENV) + ["HOME"]}
        os.environ.update(GIT_ENV, HOME=self.home)

    def tearDown(self):
        for k, v in self.env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def run_init(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = wh.main(["init", *args])
        return rc, buf.getvalue()

    def test_creates_instance(self):
        inst = os.path.join(self.tmp.name, "hub")
        rc, out = self.run_init(inst, "--name", "Alex")
        self.assertEqual(rc, 0)
        for rel in ["hub.config.md", "CLAUDE.md", "REGISTRY.md", "initiatives.md", "worklog.md", "rules.local.md",
                    "knowledge/_root.md", "scrub-words.txt", ".gitignore", "streams/wh-process.md"]:
            self.assertTrue(os.path.isfile(os.path.join(inst, rel)), rel)
        cfg, raw = wh.load_config(inst)
        self.assertEqual(cfg["user"]["name"], "Alex")
        reg = read(os.path.join(inst, "REGISTRY.md"))
        self.assertIn("| wh-process | workhub | docs | - | sonnet | active |", reg)
        self.assertIn("## workhub\n- prefix: wh\n", read(os.path.join(inst, "initiatives.md")))
        stream = read(os.path.join(inst, "streams", "wh-process.md"))
        self.assertIn("Updated: %s" % wh.today(), stream)
        self.assertIn("## Improvements", stream)
        self.assertNotIn("{{", stream)
        log = subprocess.run(["git", "log", "--oneline"], cwd=inst, capture_output=True, text=True).stdout
        self.assertIn("workhub init", log)
        clean = subprocess.run(["git", "status", "--porcelain"], cwd=inst, capture_output=True, text=True).stdout
        self.assertEqual(clean, "")
        self.assertIn("export WORKHUB_HOME=%s" % inst, out)

    def test_refuses_existing(self):
        inst = os.path.join(self.tmp.name, "hub")
        self.assertEqual(self.run_init(inst, "--name", "A")[0], 0)
        self.assertEqual(self.run_init(inst, "--name", "A")[0], 1)

    def test_refuses_inside_core(self):
        self.assertEqual(self.run_init(os.path.join(wh.PLUGIN_ROOT, "x"), "--name", "A")[0], 1)


class StableRoot(unittest.TestCase):
    def test_cache_maps_to_marketplace(self):
        with tempfile.TemporaryDirectory() as t:
            cache = os.path.join(t, "plugins", "cache", "workhub", "workhub", "0.1.0")
            market = os.path.join(t, "plugins", "marketplaces", "workhub")
            self.assertEqual(wh.stable_root(cache), cache)
            os.makedirs(os.path.join(market, "bin"))
            open(os.path.join(market, "bin", "workhub"), "w").close()
            self.assertEqual(wh.stable_root(cache), market)
            self.assertEqual(wh.stable_root("/src/workhub"), "/src/workhub")


if __name__ == "__main__":
    unittest.main()
