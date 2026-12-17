import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from retest import compare, render_comparison, ROOT


class RepeatReview(unittest.TestCase):
    def setUp(self):
        self.before = (ROOT / "examples/input.json").read_bytes()
        self.after = (ROOT / "examples/retest.json").read_bytes()

    def test_impact(self):
        result = compare(self.before, self.after)
        self.assertEqual([(m["before"], m["after"]) for m in result["measures"]],
                         [(1, 0), (0, 0), ('66.7%', '100.0%')])
        self.assertEqual(len(result["changes"]), 3)

    def test_repeatable_and_no_change(self):
        result = compare(self.before, self.before)
        self.assertEqual(result["changes"], [])
        self.assertEqual(result["before_sha256"], result["input_sha256"])
        self.assertEqual(result, compare(self.before, self.before))

    def test_missing_subject_is_never_a_fix(self):
        from retest import differences
        row = {"status": "hold", "subject": "demo"}
        change, = differences({"demo": row}, {})
        self.assertEqual(change["change"], "Missing on retest")
        self.assertIsNone(change["after"])

    def test_duplicate_decision_keys_are_rejected(self):
        from retest import index
        with self.assertRaises(ValueError):
            index([{"subject": "demo"}] * 2)

    def test_html_escapes_both_snapshots(self):
        result = compare(self.before, self.after)
        result["changes"][0]["before"]["evidence"] = "<untrusted>"
        result["measures"][0]["after"] = "<untrusted>"
        html = render_comparison(result)
        self.assertNotIn("<untrusted>", html)
        self.assertIn("&lt;untrusted&gt;", html)

    def test_generated_metrics_match_readme(self):
        from retest import markdown
        self.assertIn(markdown(compare(self.before, self.after)),
                      (ROOT / "README.md").read_text(encoding="utf8"))

    def test_cli_round_trip_and_invalid_input(self):
        with TemporaryDirectory() as tmp:
            cmd = [sys.executable, str(ROOT / "retest.py"), "--out", tmp]
            run = subprocess.run(cmd, cwd=tmp, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            report = Path(tmp) / "comparison.json"
            self.assertEqual(json.loads(report.read_bytes()), compare(self.before, self.after))
            html = (Path(tmp) / "index.html").read_text(encoding="utf8")
            self.assertIn("Retest evidence", html)
            bad = Path(tmp) / "bad.json"
            bad.write_text("{}", encoding="utf8")
            failed = subprocess.run(cmd + ["--after", str(bad)], capture_output=True)
            self.assertEqual(failed.returncode, 2)
            self.assertEqual(json.loads(report.read_bytes()), compare(self.before, self.after))

    def test_preserve_source_and_references(self):
        from run import write_reports
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "result.json"
            source.write_bytes(self.before)
            with self.assertRaises(ValueError):
                write_reports(Path(tmp), {"result.json": "changed"}, [source])
            self.assertEqual(source.read_bytes(), self.before)

    def test_oversized_file_rejected(self):
        from unittest.mock import patch
        from run import read_input
        with patch("run.MAX_BYTES", 4), self.assertRaises(ValueError):
            read_input(ROOT / "examples/input.json")

    def test_prevent_misleading_comparison(self):
        d = json.loads(self.after)
        d["cases"][0]["case"] = "renamed"
        with self.assertRaises(ValueError):
            compare(self.before, json.dumps(d).encode())
