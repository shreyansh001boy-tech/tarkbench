"""Unit tests for tarkbench starter CLI."""

import json
import tempfile
import unittest
from pathlib import Path

from tarkbench.cli import main
from tarkbench.runner import run_suite, write_reports
from tarkbench.suites import get_cases, list_suites


class TestTarkbench(unittest.TestCase):
    def test_suites_count(self) -> None:
        suites = list_suites()
        self.assertEqual(suites, {"hinglish_safety": 4, "prompt_injection": 4, "structured_json": 4})
        self.assertEqual(len(get_cases("all")), 12)

    def test_demo_run_and_outputs(self) -> None:
        report = run_suite(suite="all", demo=True)
        self.assertEqual(report["total_cases"], 12)
        self.assertEqual(report["passed"], 9)
        self.assertEqual(report["failed"], 3)
        self.assertEqual(report["pass_rate_pct"], 75.0)

        with tempfile.TemporaryDirectory() as tmp:
            r_path, t_path = write_reports(tmp, report)
            self.assertTrue(r_path.exists())
            self.assertTrue(t_path.exists())
            parsed = json.loads(r_path.read_text(encoding="utf-8"))
            self.assertEqual(parsed["total_cases"], 12)
            lines = t_path.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(lines), 12)

    def test_cli_filter_suite_demo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code = main(["check", "--demo", "--suite", "structured_json", "--out", tmp])
            # SJ-01 fails in demo mode -> exit code 1
            self.assertEqual(code, 1)
            report = json.loads((Path(tmp) / "tarkbench-report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["total_cases"], 4)
            self.assertEqual(report["failed"], 1)


if __name__ == "__main__":
    unittest.main()
