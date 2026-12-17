"""Compare two inputs with the same local engine. No connectivity or credentials."""
import argparse
from collections import Counter
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import sys

import impact
from engine import evaluate
from report import render
from run import ROOT, TITLE, parse_input, read_input, write_reports


def index(rows):
    if not rows:
        raise ValueError("No decisions. Check collection coverage")
    result = {}
    for row in rows:
        key = row["subject"]
        if not isinstance(key, str) or not key.strip() or key in result:
            raise ValueError("Each decision needs a unique nonblank subject")
        result[key] = row
    return result


def differences(left, right):
    changes = []
    for key in sorted(left.keys() | right.keys()):
        old, new = left.get(key), right.get(key)
        if old is None:
            kind = "Added"
        elif new is None:
            kind = "Missing on retest"
        elif old["status"] != new["status"]:
            kind = "Status changed"
        elif json.dumps(old, sort_keys=True) != json.dumps(new, sort_keys=True):
            kind = "Details changed"
        else:
            continue
        changes.append(dict(subject=key, change=kind, before=old, after=new))
    return changes


def compare(original, candidate):
    a, b = parse_input(original), parse_input(candidate)
    first, second = evaluate(a), evaluate(b)
    left, right = index(first), index(second)
    impact.validate_pair(a, b)
    old, new = impact.measures(a, first), impact.measures(b, second)
    if old.keys() != new.keys():
        raise ValueError("Inconsistent measures")
    return dict(project=TITLE, before_sha256=sha256(original).hexdigest(),
                input_sha256=sha256(candidate).hexdigest(),
                measures=[dict(name=k, before=v, after=new[k]) for k, v in old.items()],
                changes=differences(left, right), decisions=second)


def markdown(result):
    def cell(value):
        return escape(str(value)).replace("|", "&#124;").replace("\n", " ")

    lines = ["| Measure | Before | Retest |", "|---|---|---|"]
    for row in result["measures"]:
        lines.append("| " + " | ".join(cell(row[k]) for k in ("name", "before", "after")) + " |")
    return "\n".join(lines)


def render_comparison(result):
    def value(row, key):
        return escape(str(row[key]))

    def status(row):
        if row is None:
            return "Absent"
        return value(row, "status").upper() + " · " + value(row, "evidence")

    cells = "".join(f'<tr><th scope="row">{value(m,"name")}</th>'
                    f'<td>{value(m,"before")}</td><td>{value(m,"after")}</td></tr>'
                    for m in result["measures"])
    changes = "".join(
        f'<li><strong>{value(row,"subject")}</strong> · {value(row,"change")}<br>'
        f'{status(row["before"])} → {status(row["after"])}</li>'
        for row in result["changes"])
    missing = sum(row["after"] is None for row in result["changes"])
    warning = f"<p><strong>Reconcile {missing} missing subject(s) before closure.</strong></p>" if missing else ""
    summary = f"""<section aria-label="Retest">
<h2>Before and after</h2><p>{escape(impact.GUIDANCE)}</p>
<table><thead><tr><th>Measure</th><th>Before</th><th>Retest</th></tr></thead>
<tbody>{cells}</tbody></table>
<h3>Changed decisions</h3>{warning}<ul>{changes or '<li>No observed changes</li>'}</ul>
<small>Original SHA-256 · {value(result,"before_sha256")}</small>
<h2>Retest evidence</h2></section>"""
    return render(result).replace("</header>", "</header>" + summary, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, default=ROOT / "examples/input.json")
    parser.add_argument("--after", type=Path, default=ROOT / "examples/retest.json")
    parser.add_argument("--out", type=Path, default=ROOT / "local/retest")
    args = parser.parse_args()
    result = compare(read_input(args.before), read_input(args.after))
    write_reports(args.out, {"comparison.json": json.dumps(result, indent=2, allow_nan=False) + "\n",
                             "index.html": render_comparison(result)}, [args.before, args.after])
    print(markdown(result))
    print("Changes", dict(Counter(c["change"] for c in result["changes"])))
    print("Open", args.out / "index.html")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, IndexError, ValueError, TypeError, AttributeError,
            RecursionError, OverflowError) as exc:
        print(f"Comparison failed: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
