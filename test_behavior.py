import unittest
from unittest.mock import patch

from behavior import Window, fit, neighbors, replay, scenario
from behavior_report import ROOT, figure, ledger


class BehaviorTest(unittest.TestCase):
    def test_frozen_reference(self):
        one = Window(1, "A", 2, 2)
        for rows in ([one, one], [one, Window(15, "B", 1, 1)]):
            with self.assertRaises(ValueError):
                fit(rows)
        with self.assertRaises(ValueError):
            neighbors(one, {})

    def test_neighbors_are_personal(self):
        reference = fit([Window(d, "A", d, 1) for d in (1, 2, 3)] + [Window(1, "B", 4, 2)])
        self.assertEqual(neighbors(Window(15, "A", 4, 2), reference), (5, [3, 2, 1]))
        self.assertIsNone(neighbors(Window(15, "B", 4, 2), reference))

    def test_changing_labels_and_row_order_preserves_ranking(self):
        windows, labels = scenario()
        expected = replay()["queues"]
        with patch("behavior.scenario", return_value=(windows[::-1], dict.fromkeys(labels, "routine"))):
            result = replay()
            changed = result["queues"]
            self.assertIsNone(result["summary"]["steady/knn"]["recall"])
        self.assertEqual([q["selected"] for q in expected], [q["selected"] for q in changed])
        self.assertFalse(any(q["hits"] for q in changed))

    def test_rollout_and_control(self):
        report = replay()
        self.assertEqual(len(report["scores"]), 192)
        self.assertEqual([s["tp"] for s in report["summary"].values()], [5, 8, 8, 6, 1, 1])
        for s in report["summary"].values():
            self.assertEqual(sum(s[k] for k in ("tp", "fp", "fn", "tn")), 96)
        day = next(q for q in report["queues"] if q["day"] == 19 and q["method"] == "knn")
        self.assertEqual([report["labels"][key] for key in day["selected"]], ["rollout"] * 3)

    def test_capacity(self):
        for n in (0, 25, True):
            with self.assertRaises(ValueError):
                replay(n)
        for n in (1, 6, 24):
            self.assertTrue(all(len(set(q["selected"])) == n for q in replay(n)["queues"]))
        self.assertEqual(replay(24)["summary"]["steady/knn"]["recall"], 1)

    def test_published_evidence(self):
        report = replay()
        self.assertEqual(figure(report), (ROOT / "behavior.svg").read_text(encoding="utf8"))
        self.assertEqual(ledger(report), (ROOT / "QUEUE.md").read_text(encoding="utf8"))
