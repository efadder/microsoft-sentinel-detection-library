"""Run an offline scenario, export evidence and optionally measure evaluation time."""
import argparse
import hashlib
import json
import statistics
import time
from pathlib import Path
from engine import evaluate
from report import render

ROOT = Path(__file__).resolve().parent
TITLE = "Detection Engineering Platform"


def run():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("input", nargs="?", type=Path, default=ROOT / "examples/input.json")
    parser.add_argument("--out", type=Path, default=ROOT / "local")
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--require-clear", action="store_true")
    args = parser.parse_args()
    raw = args.input.read_bytes()
    data = json.loads(raw)
    rows = evaluate(data)
    if not rows:
        raise ValueError("No decisions, check scope")
    report = dict(project=TITLE, input_sha256=hashlib.sha256(raw).hexdigest(), decisions=rows)
    if args.benchmark:
        times = []
        for _ in range(51):
            start = time.perf_counter_ns()
            measured = evaluate(data)
            times.append((time.perf_counter_ns() - start) / 1e6)
            if measured != rows:
                raise ValueError("Non-repeatable evaluation")
        print(f"51 runs | median {statistics.median(times):.4f} ms | p95 {sorted(times)[48]:.4f} ms")
    args.out.mkdir(exist_ok=True, parents=True)
    (args.out / "result.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf8")
    (args.out / "index.html").write_text(render(report), encoding="utf8")
    for row in rows:
        print(row["status"].upper().ljust(9), row["subject"])
    if args.require_clear and any(row["status"] != "clear" for row in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        run()
    except (ValueError, TypeError, KeyError, OSError, IndexError, AttributeError) as error:
        raise SystemExit(f"Input or output error: {error}") from error
