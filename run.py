"""Run an offline scenario, export evidence and optionally measure evaluation time."""
import argparse
import hashlib
import json
import math
import statistics
import sys
import time
from pathlib import Path
from tempfile import NamedTemporaryFile
from engine import evaluate
from report import render

ROOT = Path(__file__).resolve().parent
TITLE = "Detection Engineering Platform"


MAX_BYTES = 16 * 1024 * 1024


def read_input(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Input exceeds 16 MiB. Reduce the scope without dropping related records")
    return raw


def write_reports(out, outputs, inputs):
    """Stage all content first. Each replacement is atomic, the pair is not."""
    if out.resolve() == (ROOT / "examples").resolve():
        raise ValueError("Keep generated files outside the example folder")
    targets = [out / name for name in outputs]
    protected = {p.resolve() for p in inputs}
    protected.update(p.resolve() for p in (ROOT / "examples").glob("*.json"))
    for path in targets:
        if path.is_symlink() or path.resolve() in protected or path.is_dir():
            raise ValueError("Choose another output folder to preserve inputs and references")
    out.mkdir(exist_ok=True, parents=True)
    staged = {}
    try:
        for path, content in zip(targets, outputs.values(), strict=True):
            with NamedTemporaryFile("w", encoding="utf8", dir=out, delete=False,
                                    newline="\n") as temp:
                staged[path] = Path(temp.name)
                temp.write(content)
        for path, temp in staged.items():
            temp.replace(path)
    finally:
        for temp in staged.values():
            temp.unlink(missing_ok=True)


def parse_input(raw):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("Duplicate JSON key")
        return result

    def finite(token):
        value = float(token)
        if not math.isfinite(value):
            raise ValueError("Non-finite number")
        return value

    return json.loads(raw, object_pairs_hook=unique, parse_float=finite, parse_constant=finite)


def verify_sample(report):
    reference = parse_input((ROOT / "examples/result.json").read_bytes())
    expected = parse_input((ROOT / "examples/expected.json").read_bytes())
    if [row["status"] for row in report["decisions"]] != expected:
        raise ValueError("Decision statuses differ from examples/expected.json")
    # JSON serialization distinguishes booleans from equal-valued integers.
    if json.dumps(report, sort_keys=True) != json.dumps(reference, sort_keys=True):
        raise ValueError("Report differs from examples/result.json")


def run():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("input", nargs="?", type=Path, default=ROOT / "examples/input.json")
    parser.add_argument("--out", type=Path, default=ROOT / "local")
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--require-clear", action="store_true")
    parser.add_argument("--check", action="store_true",
                        help="Compare with both sample references without writing a report")
    args = parser.parse_args()
    raw = read_input(args.input)
    data = parse_input(raw)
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
    if args.check:
        verify_sample(report)
        print(f"Verified {len(rows)} decisions and input digest")
    else:
        output = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False)
        write_reports(args.out, {"result.json": output + "\n", "index.html": render(report)},
                      [args.input])
    for row in rows:
        print(row["status"].upper().ljust(9), row["subject"])
    if args.require_clear and any(row["status"] != "clear" for row in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        run()
    except (OverflowError, RecursionError, ValueError, TypeError, KeyError, OSError, IndexError, AttributeError) as error:
        print(f"Verification, input or output error: {error}", file=sys.stderr)
        raise SystemExit(2) from error
