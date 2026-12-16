import json
import unittest
from pathlib import Path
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
