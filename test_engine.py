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

    def test_sliding_window_recovers_boundary_case(self):
        rows = evaluate(example() | {"window": "sliding"})
        self.assertEqual(rows[1]["status"], "clear")
        self.assertEqual(rows[1]["metrics"]["recall"], 1)
        self.assertEqual(rows[1]["metrics"]["false_positives"], [])

    def test_exactly_fifteen_minutes_apart(self):
        from engine import peak
        event = example()["cases"][0]["events"][0]
        self.assertEqual(peak([event | {"id": "late", "minute": 16}, event], "sliding"), 1)
        self.assertEqual(peak([event | {"id": "late", "minute": 15}, event], "sliding"), 2)

    def test_partition_and_duplicate(self):
        from engine import peak
        event = example()["cases"][0]["events"][0]
        rows = [event, event, event | {"id": "other", "AppDisplayName": "Other"}]
        self.assertEqual(peak(rows, "sliding"), 1)

    def test_unknown_window(self):
        with self.assertRaises(ValueError):
            evaluate(example() | {"window": "other"})

    def test_same_threshold_counted_only_once(self):
        for values in ([], [5, 5]):
            with self.assertRaises(ValueError):
                evaluate(example() | {"thresholds": values})

    def test_no_empty_event_id(self):
        d = example()
        d["cases"][0]["events"][0]["id"] = ""
        with self.assertRaises(ValueError):
            evaluate(d)
