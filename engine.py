"""Replay non-success counts against labeled cases and report threshold tradeoffs."""
from collections import Counter
from report import decision


def peak(events):
    windows, seen = Counter(), {}
    for event in events:
        key = event["id"]
        if key in seen and seen[key] != event:
            raise ValueError("Conflicting event IDs")
        if key in seen:
            continue
        seen[key] = event
        if event["UserId"] and event["ResultType"] not in ("0", "", None):
            if type(event["minute"]) is not int or not isinstance(event["ResultType"], str):
                raise ValueError("Expected an integer minute and a string result code")
            windows[event["UserId"], event["AppDisplayName"], event["minute"] // 15] += 1
    return max(windows.values(), default=0)


def evaluate(data):
    labels = {}
    for case in data["cases"]:
        key = case["case"]
        if key in labels or type(case["expected"]) is not bool:
            raise ValueError("One boolean label per case")
        labels[key] = case["expected"], peak(case["events"])
    if {v[0] for v in labels.values()} != {True, False}:
        raise ValueError("Both label classes required")
    rows = []
    for threshold in data["thresholds"]:
        if type(threshold) is not int or threshold < 1:
            raise ValueError("Invalid threshold")
        missed, noise, tp = [], [], 0
        for name, (expected, count) in labels.items():
            if count >= threshold:
                if expected:
                    tp += 1
                else:
                    noise.append(name)
            elif expected:
                missed.append(name)
        precision = round(tp / (tp + len(noise)), 3) if tp or noise else None
        recall = round(tp / (tp + len(missed)), 3)
        status = "hold" if missed else "review" if noise else "clear"
        rows.append(decision(status, f"Threshold {threshold}",
                             f"{tp} true alerts, {len(noise)} false alerts, {len(missed)} missed",
                             "Review the named cases with an analyst before selecting a threshold.",
                             "Detection engineering", precision=precision, recall=recall,
                             missed=missed, false_positives=noise))
    return rows
