import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from run import parse_input, verify_sample
from engine import evaluate
from report import render, decision


def example():
    return json.loads(Path("examples/input.json").read_text())


class Contract(unittest.TestCase):
    def test_expected_outcomes(self):
        rows = evaluate(example())
        expected = json.loads(Path("examples/expected.json").read_text())
        self.assertEqual([r["status"] for r in rows], expected)

    def test_empty_is_not_clear(self):
        with self.assertRaises((ValueError, KeyError)):
            evaluate({})

    def test_escape_evidence(self):
        row = decision("review", "<label>", "a & b", "<action>", "x", test="<value>")
        html = render(dict(project="example", input_sha256="demo", decisions=[row]))
        self.assertIn("&lt;value&gt;", html)
        self.assertNotIn("<label>", html)
        self.assertIn("a &amp; b", html)

    def test_ambiguous_json_rejected(self):
        for raw in ('{"row":{"key":1,"key":2}}', '[NaN]', '[Infinity]', '[-1e500]'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_input(raw)

    def test_drift_even_when_status_is_unchanged(self):
        report = parse_input(Path("examples/result.json").read_bytes())
        report["decisions"][0]["owner"] = "Different team"
        with self.assertRaises(ValueError):
            verify_sample(report)

    def test_read_only_reproduction(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "report"
            cmd = [sys.executable, "run.py", "--check", "--out", str(out)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(out.exists())

    def test_policy_and_execution_failures_have_distinct_codes(self):
        cmd = [sys.executable, "run.py", "--check", "--require-clear"]
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 1)
        with TemporaryDirectory() as tmp:
            bad = Path(tmp) / "invalid.json"
            bad.write_text('{"key":1,"key":2}', encoding="utf8")
            self.assertEqual(subprocess.run(cmd + [str(bad)], capture_output=True).returncode, 2)

    def test_documented_experiment(self):
        from experiment import table
        self.assertIn(table(), Path("README.md").read_text(encoding="utf8"))
