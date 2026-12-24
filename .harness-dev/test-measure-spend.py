#!/usr/bin/env python3
"""Tests for measure-spend.py against hand-priced fixture transcripts."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".harness-dev/measure-spend.py"
FIXTURES = ROOT / ".harness-dev/fixtures/measure-spend"


def run(*extra):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--project", "/tmp/demo", "--since", "2026-12-10",
         "--until", "2026-12-11", "--root", str(FIXTURES), *extra],
        capture_output=True, text=True)
    return result


class MeasureSpendTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        result = run("--json")
        assert result.returncode == 0, result.stderr
        cls.report = json.loads(result.stdout)

    def test_hand_computed_report(self):
        r = self.report
        self.assertEqual(r["price_date"], "2026-12-11")
        # main: message A repeated; last usage counted once: 1M*4 + 100k*20 = 4.00 + 2.00 = 6.00
        #   (the 2026-12-12 call B is out of range). Opus 5.5 prices 4 / 5 / 8 / 0.20 / 20.
        # worker w1: 5m write 1M*2.50 = 2.50, 1h write 1M*4.00 = 4.00 -> 6.50 (sonnet 5.5);
        #   the unknown-model call adds nothing. Feature worker (haiku): 10M*0.10 + 1M*0.50 = 1.50.
        # orchestrator o1: 40k*5=0.20; 100k*0.2=0.02; 0.02; 50k*8+10k*0.2=0.402; 30k*5=0.15 -> 0.792
        # orchestrator o2 (continuation): 20k*5=0.10; 500k*0.2=0.10 -> 0.20
        # unknown role (no meta): 1M*2 = 2.00 (sonnet)
        # total: 6 + 8.00 + 0.992 + 2 = 16.992
        self.assertAlmostEqual(r["total_usd"], 16.992, places=6)
        self.assertEqual(set(r["by_role"]),
                         {"main", "harness:worker", "harness:orchestrator", "unknown"})
        self.assertAlmostEqual(r["by_role"]["main"], 6.0, places=6)
        self.assertAlmostEqual(r["by_role"]["harness:worker"], 8.0, places=6)
        self.assertAlmostEqual(r["by_role"]["harness:orchestrator"], 0.992, places=6)
        self.assertAlmostEqual(r["by_role"]["unknown"], 2.0, places=6)
        # opus 6 + 0.992; sonnet 2.5 + 4 + 2; haiku 1.5
        self.assertEqual(set(r["by_model"]),
                         {"claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"})
        self.assertAlmostEqual(r["by_model"]["claude-opus-5-5"], 6.992, places=6)
        self.assertAlmostEqual(r["by_model"]["claude-sonnet-5-5"], 8.5, places=6)
        self.assertAlmostEqual(r["by_model"]["claude-haiku-5-5"], 1.5, places=6)
        # in-range calls: 1 + 3 + 5 + 2 + 1 + 1
        self.assertEqual(r["calls"], 13)
        self.assertEqual(r["milestones"], ["M25", "M26a"])
        self.assertAlmostEqual(r["by_milestone"]["M25"], 7.492, places=6)  # 6.5 + 0.792 + 0.2
        self.assertAlmostEqual(r["by_milestone"]["M26a"], 1.5, places=6)
        self.assertEqual(set(r["by_milestone"]), {"M25", "M26a"})
        self.assertEqual(r["orchestrator_cache_rebuilds"], 1)
        self.assertEqual(r["orchestrator_calls_before_first_worker"],
                         {"runs": [2], "median": 2})
        # continuation 0.20 / orchestrators 0.992
        self.assertAlmostEqual(r["continuation_share"], 0.2 / 0.992, places=6)

    def test_cache_write_prices_differ(self):
        # same 1M-token write on sonnet: 5m = 2.50, 1h = 4.00; together the worker is 6.50,
        # and the feature-worktree haiku worker is 1.50 -> 8.00 for the role.
        self.assertAlmostEqual(self.report["by_role"]["harness:worker"], 8.0, places=6)
        self.assertNotEqual(2.5 * 2, 2.5 + 4.0)
        models = self.load_script().PRICES["models"]["claude-sonnet-5-5"]
        self.assertEqual((models["cache_write_5m"], models["cache_write_1h"]), (2.5, 4.0))

    def test_unknown_model_named_and_not_priced(self):
        self.assertEqual(self.report["unknown_models"], {"claude-mystery-1": 1})
        self.assertNotIn("claude-mystery-1", self.report["by_model"])
        self.assertAlmostEqual(self.report["total_usd"], 16.992, places=6)

    def test_text_report_names_unknown_model(self):
        result = run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("claude-mystery-1", result.stdout)

    @staticmethod
    def load_script():
        spec = importlib.util.spec_from_file_location("measure_spend", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_price_table_is_one_dated_dict(self):
        prices = self.load_script().PRICES
        self.assertIsInstance(prices, dict)
        self.assertEqual(prices["date"], "2026-12-11")
        self.assertIsInstance(prices["models"], dict)

    def test_no_skill_or_agent_names_the_script(self):
        for folder in ("agents", "skills"):
            for path in (ROOT / folder).rglob("*"):
                if path.is_file():
                    try:
                        text = path.read_text()
                    except UnicodeDecodeError:
                        continue
                    self.assertNotIn("measure-spend.py", text, str(path))


if __name__ == "__main__":
    unittest.main()
