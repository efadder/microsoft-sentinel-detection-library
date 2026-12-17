# Detection Engineering Platform

**What does a quieter alert queue cost in missed cases?**

![Sample outcomes](preview.svg)

Replay six labeled sign-in sequences against three thresholds. Count unique non-success events in fixed or sliding 15-minute windows per user and application. Inspect precision, recall and the specific examples behind every miss.

## Decision experiment

**Can a window boundary hide a labeled case?** Six events occur in minutes 12 through 17. Fixed bins count three on each side of minute 15. A sliding window counts all six. At threshold five this recovers one of three positive cases, with zero false alerts in both runs. Six labeled cases cannot establish production accuracy.

| Window | Threshold | Precision | Recall | Missed cases | False alerts |
|---|---|---|---|---|---|
| fixed | 3 | 75.0% | 100.0% | None | challenge |
| fixed | 5 | 100.0% | 66.7% | boundary | None |
| fixed | 7 | 100.0% | 33.3% | repeat, boundary | None |
| sliding | 3 | 75.0% | 100.0% | None | challenge |
| sliding | 5 | 100.0% | 100.0% | None | None |
| sliding | 7 | 100.0% | 33.3% | repeat, boundary | None |

Run [experiment.py](experiment.py) to reproduce the table using only the included sample. The [contract tests](test_contract.py) compare its output with this page.

## Try it offline

Download or clone this repository. From the repository root, run the following with Python 3.11+ using only the standard library. The sample is fictional. No credentials or cloud account are needed.

```sh
python run.py --check
python experiment.py
python -m unittest discover -v
python run.py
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

Set window to fixed (default) or sliding. Sliding mode sorts each user and application pair, then counts events in the last 15 minutes, excluding the instant exactly 15 minutes earlier. Only the Python experiment uses sliding windows.

Labels express a fictional analyst's review intent. A non-success is not proof of compromise. Minutes start at a UTC quarter hour. Python deduplicates event IDs before counting. The linked KQL assumes deduplicated input and uses threshold five. Other KQL examples have synthetic fixtures only. This is an offline replay, not a live Sentinel deployment.

Pass a local JSON file as the first argument to substitute a snapshot. Keep private inputs outside Git. Output files are overwritten in `local/` unless you specify `--out DIR`. The SHA-256 identifies input bytes, without authenticating their origin. Treat exported HTML and JSON as sensitive whenever the source is sensitive. Only consume fresh results from a completed run.

`--require-clear` returns 1 if any decision needs review or a hold. Invalid input, a reference mismatch or an I/O error returns 2. A clear decision applies only to the named check. This repository ships no scheduled jobs.

Run `python verify.py` to compare the KQL query bodies with their fixtures. It does not execute Kusto queries.

## Reproduction notes

`python run.py --check` compares the input digest, ordered decisions, owners, evidence, actions and metrics with [the saved report](examples/result.json) and checks [expected statuses](examples/expected.json). It writes no report. A match means the example was reproduced, including any holds. The loader rejects duplicate JSON keys and non-finite numbers.

Use `python run.py --benchmark` to time 51 local evaluations. The timing excludes file access and rendering.

[Sign-in KQL](queries/signins.kql) · [Kusto fixture](fixtures/signins.kql) · [Directory and network queries](queries)

[Earlier exercises and documentation](FOUNDATIONS.md) · [All ten projects](https://github.com/efadder/security-architecture-library/blob/main/PORTFOLIO.md)
