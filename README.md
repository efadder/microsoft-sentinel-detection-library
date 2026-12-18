# Detection Engineering Platform

## Behavioral analytics under drift

**Three reviews per day. Which signals deserve a slot?** A legitimate application rollout cuts nearest-neighbor hits from 8 to 1 out of 12. A simpler median rule ties the model in both periods.

[![Synthetic daily review comparison](behavior.svg)](BEHAVIOR.md)

[Read the case study](BEHAVIOR.md) · [Audit every miss](QUEUE.md) · [Run the model](behavior.py) · [Guia PT-BR](GUIA.md)

Run `python behavior.py` to reproduce the numbers, then `python behavior.py --budget 6` to test the cost of doubling capacity.

## Sign-in windows

**What does a quieter alert queue cost in missed cases?**

![Sample outcomes](preview.svg)

Replay six labeled sign-in sequences against three thresholds. Count unique non-success events in fixed or sliding 15-minute windows per user and application. Inspect precision, recall and the specific examples behind every miss.

[Guia em português](GUIA.md) · [Before](examples/input.json) · [Retest](examples/retest.json) · [Measurement code](impact.py)

## Impact and retest

The same six cases are replayed with sliding windows. The event cluster straddling a quarter hour is now detected. The other thresholds still have tradeoffs.

| Measure | Before | Retest |
|---|---|---|
| Missed cases at threshold 5 | 1 | 0 |
| False alerts at threshold 5 | 0 | 0 |
| Recall at threshold 5 | 66.7% | 100.0% |

**Decision rule.** Compare the same labeled cases at threshold five. Check misses and false alerts together before selecting a window.

Run the following from the repository root with Python 3.11 or later. The core demo uses the standard library and synthetic inputs. No sign-in or package installation is needed.

```sh
python run.py --check
python retest.py
python -m unittest discover -v
```

Open `local/retest/index.html` to inspect the differences, owners and next actions. The accompanying `comparison.json` contains both input hashes, the measures, the changed records and the complete second evaluation. Hold and review outcomes can be expected in a successful test.

### Repeat with your own scenario

Keep `cases` identical across the two runs. Use stable event IDs, integer minutes, string result codes and a boolean label per case. Include both label classes and threshold 5. The comparison focuses on that threshold. The report still lists every threshold.

Copy both samples to a private working directory. Retain the same identifiers and scope, change one assumption and run the command below from this repository. The paths are examples for files in the ignored `local/` directory.

```sh
python retest.py --before local/before.json --after local/after.json --out local/review
```

Use the same labeled inputs for both windows. Rows match by exact decision subject. A renamed or missing subject requires reconciliation. A changed status alone cannot establish remediation. The command exits 0 after generating a comparison or 2 on an input or execution error. Only consume output from a successful run. Files are replaced individually, so an interrupted run may leave different generations in the folder.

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

## Inspect a single run

```sh
python experiment.py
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

Set window to fixed (default) or sliding. Sliding mode sorts each user and application pair, then counts events in the last 15 minutes, excluding the instant exactly 15 minutes earlier. Sliding windows run in Python. The KQL example uses fixed bins.

Labels express a fictional analyst's review intent. A non-success is not proof of compromise. Minutes start at a UTC quarter hour. Python deduplicates event IDs before counting. The linked KQL assumes deduplicated input and uses threshold five. Other KQL examples have synthetic fixtures only. This is an offline replay, not a live Sentinel deployment.

The input limit is 16 MiB per JSON file. Pass a local JSON file as the first argument to substitute a snapshot. Keep private inputs outside Git. Output files are overwritten in `local/` unless you specify `--out DIR`. The SHA-256 identifies input bytes, without authenticating their origin. Treat exported HTML and JSON as sensitive whenever the source is sensitive. Only consume fresh results from a completed run.

`--require-clear` returns 1 if any decision needs review or a hold. Invalid input, a reference mismatch or an I/O error returns 2. A clear decision applies only to the named check. This repository ships no scheduled jobs.

Run `python verify.py` to compare the KQL query bodies with their fixtures. It does not execute Kusto queries.

## Reproduction notes

`python run.py --check` compares the input digest, ordered decisions, owners, evidence, actions and metrics with [the saved report](examples/result.json) and checks [expected statuses](examples/expected.json). It writes no report. A match means the example was reproduced, including any holds. The loader rejects duplicate JSON keys and non-finite numbers.

Use `python run.py --benchmark` to time 51 local evaluations. The timing excludes file access and rendering.

[Sign-in KQL](queries/signins.kql) · [Kusto fixture](fixtures/signins.kql) · [Directory and network queries](queries)

[Earlier exercises and documentation](FOUNDATIONS.md) · [All ten projects](https://github.com/efadder/security-architecture-library/blob/main/PORTFOLIO.md)
