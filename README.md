# Detection Engineering Platform

**What does a quieter alert queue cost in missed cases?**

![Sample outcomes](preview.svg)

Replay six labeled sign-in sequences against three thresholds. Count unique non-success events in fixed 15-minute windows per user and application. Inspect precision, recall and the specific examples behind every miss.

## Try it offline

Download or clone this repository. From the repository root, run the following with Python 3.11+ using only the standard library. The sample is fictional. No credentials or cloud account are needed.

```sh
python run.py
python -m unittest discover -v
python run.py --benchmark
```

Open `local/index.html` in a browser. Filter by outcome, search the evidence and expand a decision to see its owner and next action. 

[Example input](examples/input.json) · [Machine-readable output](examples/result.json) · [Decision logic](engine.py) · [Edge cases](test_engine.py)

## What the sample shows

| Subject | Decision | Evidence |
|---|---|---|
| Threshold 3 | REVIEW | 3 true alerts, 1 false alerts, 0 missed |
| Threshold 5 | HOLD | 2 true alerts, 0 false alerts, 1 missed |
| Threshold 7 | HOLD | 1 true alerts, 0 false alerts, 2 missed |

**Change one assumption.** Inspect the case spanning minute 15. Move its three earlier events into the second window. Threshold five will now catch it without increasing noise in this fixture.

## Review boundaries

Labels express a fictional analyst's review intent. A non-success is not proof of compromise. Minutes start at a UTC quarter hour. Python deduplicates event IDs before counting. The linked KQL assumes deduplicated input and uses threshold five. Other KQL examples have synthetic fixtures only. This is an offline replay, not a live Sentinel deployment.

Pass a local JSON file as the first argument to substitute a snapshot. Keep private inputs outside Git. Output files are overwritten in `local/` unless you specify `--out DIR`. The SHA-256 identifies input bytes, without authenticating their origin. Treat exported HTML and JSON as sensitive whenever the source is sensitive. Only consume fresh results from a completed run.

`--require-clear` returns 1 if any decision needs review or a hold. Invalid input exits nonzero. A clear decision applies only to the named check. This repository ships no scheduled jobs.

## Reproduction notes

The submitted fixture produced 3 decisions. The local run passed 7 Python tests on Python 3.12.16. The benchmark measured median 0.0190 ms | p95 0.0329 ms across 51 warm evaluations of this small fixture on one shared Linux worker. Timing excludes I/O, rendering and setup. This is a reproducibility check, not a throughput or production claim.

[Sign-in KQL](queries/signins.kql) · [Kusto fixture](fixtures/signins.kql) · [Directory and network queries](queries)

[Earlier exercises and documentation](FOUNDATIONS.md) · [All ten projects](https://github.com/efadder/security-architecture-library/blob/main/PORTFOLIO.md)
