import unittest
from test_contract import example
from engine import evaluate


class Decisions(unittest.TestCase):

    def test_boundary(self):
        row = evaluate(example())[1]["metrics"]
        self.assertEqual(row["missed"], ["boundary"])
        self.assertEqual(row["recall"], 0.667)

    def test_dedup(self):
        d = example()
        events = d["cases"][3]["events"]
        events.append(events[0])
        self.assertEqual(evaluate(d)[1]["metrics"]["false_positives"], [])

    def test_success_ignored(self):
        d = example()
        d["cases"][0]["events"][0]["ResultType"] = "0"
        self.assertIn("repeat", evaluate(d)[1]["metrics"]["missed"])

    def test_no_predictions(self):
        d = example()
        d["thresholds"] = [100]
        self.assertIsNone(evaluate(d)[0]["metrics"]["precision"])
