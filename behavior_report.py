"""Generate the audit table and accessible GitHub figure from the same replay."""
from pathlib import Path
from behavior import replay

ROOT = Path(__file__).resolve().parent


def figure(report):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="342" viewBox="0 0 1000 342" role="img">',
             '<title>Flagged test cases that made the daily review queue</title>',
             '<desc>Each square is one of twelve synthetic positives per period. Filled squares are hits.</desc>',
             '<rect width="1000" height="342" rx="18" fill="#0d1b30"/>',
             '<g font-family="DejaVu Sans, sans-serif" fill="#f5f8ff">']

    def label(x, y, title, size=18, color="#f5f8ff", weight=400):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{title}</text>')

    label(34, 39, "DETECTION ENGINEERING    /    UEBA", 16, "#79decb", 700)
    label(724, 39, f'SYNTHETIC   •   {report["budget"]} REVIEWS / DAY', 15, "#acbfd6")
    label(34, 85, "Which cases reach the analyst?", 32, weight=700)
    for j, (phase, name, color) in enumerate([("steady", "Before rollout", "#6ee5cc"),
                                              ("rollout", "During rollout", "#ffb46a")]):
        x = 258 + j * 364
        label(x, 131, name, 19, color, 700)
        for i, (method, title) in enumerate([("volume", "Failure count"), ("median", "Median deviation"),
                                             ("knn", "3rd neighbor")]):
            y = 172 + 47 * i
            if j == 0:
                label(34, y, title, 20)
            stats = report["summary"][phase + "/" + method]
            hits, total = stats["tp"], stats["tp"] + stats["fn"]
            for n in range(total):
                fill = color if n < hits else "#31445e"
                parts.append(f'<rect x="{x+21*n}" y="{y-17}" width="17" height="19" rx="3" fill="{fill}"/>')
            label(x+264, y, f"{hits}/{total}", 20, weight=700)
    label(34, 317, "Filled squares count hits among 12 labeled cases in each four-day period.", 18, "#b9cce1")
    return "\n".join(parts + ["</g></svg>", ""])


def ledger(report):
    lines = ["# Daily queue audit", "", f"Fixture SHA-256 · `{report['data_sha256']}`", "",
             "| Day | Rank by | In queue order | Hits | False alerts | Missed |",
             "|---|---|---|---|---|---|"]
    for row in report["queues"]:
        cells = [", ".join(row[key]) or "—" for key in ("selected", "hits", "false_alerts", "misses")]
        lines.append(f'| {row["day"]} | {row["method"]} | ' + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    report = replay()
    (ROOT / "behavior.svg").write_text(figure(report), encoding="utf8", newline="\n")
    (ROOT / "QUEUE.md").write_text(ledger(report), encoding="utf8", newline="\n")
