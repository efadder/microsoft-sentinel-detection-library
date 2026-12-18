# When a rollout fills the investigation queue

A SOC lead can review three sign-in windows a day. Would a behavioral model make better use of those slots than a count of failed sign-ins?

![Before rollout, volume finds 5 of 12 and both behavioral methods find 8. During rollout the counts become 6, 1 and 1.](behavior.svg)

**Decision for this exercise** · Keep the count rule as a fallback. Run the behavioral methods in observation mode. The nearest-neighbor model earns no extra hits over the median rule in either period, and both crowd out relevant cases during the rollout.

[Every decision](QUEUE.md) · [Python](behavior.py) · [Tests](test_behavior.py) · [Português](GUIA.md)

## Reproduce in Python 3.11+

```sh
python behavior.py
python behavior.py --budget 6
python behavior.py --audit
python -m unittest test_behavior -v
```

The audit includes scores, reference days, labels and queues. The tests recompute the SVG and decision ledger in memory. Maintainers can regenerate both files with `python behavior_report.py` after reviewing any changes.

## Read the misses

**Day 15.** U04 touched eight apps with eleven failures. Two routine users had twelve failures each. Ranking by volume pushed U04 out. The third-neighbor distance of 11 recovered U04. A password reset also took a slot.

**Day 19.** A legitimate rollout expanded app usage. U09, U03 and U15 took every slot in the neighbor queue. All three labeled cases were missed, including U23 with sixteen failures. A change calendar could help reviewers interpret this pattern. Automatically suppressing every user involved in a rollout would need a separate safety test.

| Period | Ranking | Hits | False alerts | Misses | True negatives | Precision | Recall |
|---|---|---:|---:|---:|---:|---:|---:|
| Before | Failures | 5 | 7 | 7 | 77 | 41.7% | 41.7% |
| Before | Median | 8 | 4 | 4 | 80 | 66.7% | 66.7% |
| Before | kNN | 8 | 4 | 4 | 80 | 66.7% | 66.7% |
| Rollout | Failures | 6 | 6 | 6 | 78 | 50.0% | 50.0% |
| Rollout | Median | 1 | 11 | 11 | 73 | 8.3% | 8.3% |
| Rollout | kNN | 1 | 11 | 11 | 73 | 8.3% | 8.3% |

Precision and recall coincide here because each day has three review slots and three injected positives. Doubling capacity raises kNN hits during rollout from one to two at the cost of twelve additional reviews over four days.

## Experiment design

- **Sampling.** 24 synthetic identities, one window per identity per day. Freeze 336 observations on days 1–14. Score the following 192 windows without updating the reference. The same identities appear throughout. The exercise assumes complete history.
- **Ground truth.** The generator introduces three patterns per test day, a burst, increased application breadth and a small uptick in failures. A reset and a planned rollout are benign by construction. No real person, tenant, incident or fraud outcome is represented.
- **Controls.** Rank by failure count, distance to each user's coordinate-wise medians, or distance to their third-nearest historical window. For both distances add absolute failure difference to twice the absolute app-count difference. Weights and k are illustrative. The second control isolates the value of the additional model complexity.
- **Evaluation.** Select the highest scores per day. Break ties by synthetic ID. Compare with labels only after selection. Scores convey distance in this feature space, with no calibrated likelihood. Day 19 introduces a deliberate shift in legitimate behavior.
- **Limits.** The generator and scoring choices share an author. This is a stress test with strong assumptions, no independent validation and no live Sentinel integration. A pilot would require independently adjudicated time periods, coverage for new identities, cost of missed cases, workload, privacy review and a rollback decision. Verify whether existing tooling already meets the need.

## Reading trail

Original implementation inspired by Kolosnjaji, Xiao, Xu and Zarras, [Artificial Intelligence for Cybersecurity](https://www.oreilly.com/library/view/artificial-intelligence-for/9781805124962/), chapters 8–10 and 14–18. The [companion repository](https://github.com/PacktPublishing/Artificial-Intelligence-for-Cybersecurity) is a separate resource. No book code or datasets are bundled here. Compare the scope with [Microsoft Sentinel UEBA](https://learn.microsoft.com/en-us/azure/sentinel/enable-entity-behavior-analytics).
