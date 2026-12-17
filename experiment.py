"""Can a window boundary hide a labeled case?"""
from engine import evaluate
from run import ROOT, parse_input


def compare():
    data = parse_input((ROOT / "examples/input.json").read_bytes())
    for window in ("fixed", "sliding"):
        for row in evaluate(data | {"window": window}):
            m = row["metrics"]
            precision = "Undefined" if m["precision"] is None else f'{m["precision"]:.1%}'
            yield (window, row["subject"].split()[-1], precision, f'{m["recall"]:.1%}',
                   ", ".join(m["missed"]) or "None", ", ".join(m["false_positives"]) or "None")


def table():
    lines = ["| Window | Threshold | Precision | Recall | Missed cases | False alerts |", "|---|---|---|---|---|---|"]
    for row in compare():
        lines.append("| " + " | ".join(map(str, row)) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(table())
