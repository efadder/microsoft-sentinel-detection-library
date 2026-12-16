"""Check fixture parity only. Run the fixtures in a Kusto editor for semantic validation."""
from pathlib import Path

files = sorted(Path("queries").glob("*.kql"))
if len(files) != 3:
    raise SystemExit("Expected three hunts")
for query in files:
    source, body = query.read_text().split("\n", 1)
    sample = (Path("fixtures") / query.name).read_text()
    if not sample.endswith("\n" + body) or source in sample:
        raise SystemExit(f"Fixture drift in {query.name}")
    print(query.name, "matches")
