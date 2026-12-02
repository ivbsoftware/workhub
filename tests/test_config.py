import os
import unittest

from helpers import ROOT, load_cli

wh = load_cli()


class ParseYaml(unittest.TestCase):
    def test_scalars_and_nesting(self):
        d = wh.parse_yaml(
            'a:\n  s: "x # not comment"  # comment\n  i: 3\n  f: 0.25\n  b: false\n'
            "  p: ~/build\n  n: ~\nb: plain\n"
        )
        self.assertEqual(d, {"a": {"s": "x # not comment", "i": 3, "f": 0.25, "b": False, "p": "~/build", "n": None},
                             "b": "plain"})

    def test_flow(self):
        d = wh.parse_yaml('t: [{name: "T1", max: 200}, {name: T2, max: 800}]\ne: []\nm: {tab: "#268bd2", x: [a, "b,c"]}\n')
        self.assertEqual(d["t"], [{"name": "T1", "max": 200}, {"name": "T2", "max": 800}])
        self.assertEqual(d["e"], [])
        self.assertEqual(d["m"], {"tab": "#268bd2", "x": ["a", "b,c"]})

    def test_errors(self):
        with self.assertRaises(wh.WorkhubError):
            wh.parse_yaml("a:\n  - x\n")
        with self.assertRaises(wh.WorkhubError):
            wh.parse_yaml("a: {b: 1\n")


class Config(unittest.TestCase):
    def test_template_parses_to_defaults(self):
        with open(os.path.join(ROOT, "templates", "instance", "hub.config.md"), encoding="utf-8") as f:
            raw = wh.read_config_text(f.read().replace("{{user_name}}", "Alex"))
        cfg = wh._merge(wh.DEFAULTS, raw)
        self.assertEqual(wh.unknown_keys(raw), [])
        self.assertEqual(cfg["user"]["name"], "Alex")
        expected = wh._merge(wh.DEFAULTS, {"user": {"name": "Alex"},
                                           "styles": {"initiatives": {"hub": {"theme": "light", "tab": "#268bd2",
                                                                              "badge": "HUB"}}}})
        self.assertEqual(cfg, expected)

    def test_defaults_and_unknown(self):
        raw = wh.read_config_text("x\n```yaml\nsessions:\n  stale_days: 5\n  bogus: 1\nsources:\n  mine: {module: overlay}\nzz: 1\n```\n")
        cfg = wh._merge(wh.DEFAULTS, raw)
        self.assertEqual(cfg["sessions"]["stale_days"], 5)
        self.assertEqual(cfg["sessions"]["default_model"], "sonnet")
        self.assertEqual(sorted(wh.unknown_keys(raw)), ["sessions.bogus", "zz"])


if __name__ == "__main__":
    unittest.main()
