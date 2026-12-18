"""Compare three daily investigation queues on synthetic sign-in telemetry."""
import argparse
import hashlib
import json
from statistics import median
from collections import defaultdict
from dataclasses import astuple, dataclass

FIT_END = 14
K = 3


@dataclass(frozen=True, order=True)
class Window:
    day: int
    actor: str
    failures: int
    apps: int

    @property
    def key(self):
        return f"D{self.day}-{self.actor}"


def scenario():
    """Two weeks of reference observations, then eight batches. Keep labels separate."""
    windows, labels = [], {}
    for day in range(1, 23):
        for i in range(24):
            actor = f"U{i:02}"
            noise = hashlib.sha256(f"{day}/{actor}".encode()).digest()
            failures = (9 if i % 4 == 0 else 1) + noise[0] % 4
            apps = 1 + noise[1] % 3
            if day > FIT_END:
                offset = (i - 5 * day) % 24
                label = {0: "burst", 1: "breadth", 2: "subtle"}.get(offset, "routine")
                if label == "burst":
                    failures += 15
                elif label == "breadth":
                    apps += 6
                elif label == "subtle":
                    failures += 3
                elif day >= 19 and i % 3 == 0:
                    apps += 8
                    label = "rollout"
                elif offset == 7:
                    failures += 6
                    label = "password-reset"
                labels[f"D{day}-{actor}"] = label
            windows.append(Window(day, actor, failures, apps))
    return windows, labels


def fit(history):
    profiles = defaultdict(dict)
    for row in history:
        if not 1 <= row.day <= FIT_END or row.day in profiles[row.actor]:
            raise ValueError("Expected unique historical windows before evaluation")
        profiles[row.actor][row.day] = row
    return profiles


def neighbors(row, profiles):
    """kth Manhattan distance. One additional app weighs two failed sign-ins."""
    if row.day <= FIT_END:
        raise ValueError("Cannot evaluate a reference day")
    distances = sorted((abs(row.failures - ref.failures) + 2 * abs(row.apps - ref.apps),
                        ref.day) for ref in profiles.get(row.actor, {}).values())
    if len(distances) < K:
        return None
    return distances[K - 1][0], [day for _, day in distances[:K]]


def replay(budget=3):
    if type(budget) is not int or not 1 <= budget <= 24:
        raise ValueError("Daily capacity must be between 1 and 24")
    windows, labels = scenario()
    history = fit(w for w in windows if w.day <= FIT_END)
    scored = defaultdict(list)
    for row in windows:
        if row.day > FIT_END:
            refs = history[row.actor].values()
            deviation = (abs(row.failures - median(r.failures for r in refs))
                         + 2 * abs(row.apps - median(r.apps for r in refs)))
            score, days = neighbors(row, history)
            scored[row.day].append(dict(key=row.key, volume=row.failures, apps=row.apps,
                                        median=deviation, knn=score, nearest_days=days))
    results = []
    for day, rows in sorted(scored.items()):
        for method in ("volume", "median", "knn"):
            ranked = sorted(rows, key=lambda r: (-r[method], r["key"]))
            selected = [r["key"] for r in ranked[:budget]]
            # The evaluator sees the labels only after the queue is fixed.
            positives = sorted(r["key"] for r in rows
                               if labels[r["key"]] in {"burst", "breadth", "subtle"})
            hits = sorted(set(selected) & set(positives))
            results.append(dict(day=day, method=method, selected=selected, hits=hits,
                                misses=sorted(set(positives) - set(selected)),
                                false_alerts=sorted(set(selected) - set(positives))))
    summary = {}
    for period, first, last in (("steady", 15, 18), ("rollout", 19, 22)):
        for method in ("volume", "median", "knn"):
            group = [r for r in results if first <= r["day"] <= last and r["method"] == method]
            tp, fp, fn = (sum(len(r[k]) for r in group) for k in ("hits", "false_alerts", "misses"))
            summary[f"{period}/{method}"] = dict(tp=tp, fp=fp, fn=fn, tn=24*len(group)-tp-fp-fn,
                                                 precision=round(tp/(tp+fp), 4), recall=round(tp/(tp+fn), 4) if tp+fn else None)
    raw = json.dumps([list(map(astuple, windows)), labels], sort_keys=True).encode()
    return dict(budget=budget, data_sha256=hashlib.sha256(raw).hexdigest(), summary=summary,
                queues=results, labels=labels, scores=[r for batch in scored.values() for r in batch])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=int, choices=range(1, 25), default=3)
    parser.add_argument("--audit", action="store_true", help="Include every rank input and decision")
    args = parser.parse_args()
    report = replay(args.budget)
    print(json.dumps(report if args.audit else {k: report[k] for k in ("budget", "data_sha256", "summary")},
                     indent=2))
