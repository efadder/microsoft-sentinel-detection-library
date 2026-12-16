# Microsoft Sentinel Detection Library

Microsoft Sentinel KQL for identity and cloud monitoring, with synthetic tests and investigation notes.

**Purpose** · Give an analyst a small query, a reproducible expected result and a decision path. These are hunting queries for a workspace you administer. No analytics rules or response actions are deployed.

| ID | Source | Review question | Synthetic output |
|---|---|---|---|
| [ID-01](queries/signins.kql) | [SigninLogs](https://learn.microsoft.com/azure/azure-monitor/reference/tables/signinlogs) | Did a user and app pair accumulate repeated non-success results in a fixed 15-minute bin? | 1 row, 5 events |
| [ID-02](queries/roles.kql) | [AuditLogs](https://learn.microsoft.com/azure/azure-monitor/reference/tables/auditlogs) | Which directory role operations succeeded? | 1 operation |
| [AZ-01](queries/network.kql) | [AzureActivity](https://learn.microsoft.com/azure/azure-monitor/reference/tables/azureactivity) | Who changed a network security rule? | 1 write |

## Reproduce before using live data

1. In a KQL query editor, run one file from [fixtures](fixtures). The in-memory tables are synthetic and each file includes the matching query body. No workspace tables are required for the fixtures.
2. Compare the output to the table above. Run `python verify.py` locally to detect drift between fixtures and query bodies. It does not execute KQL.
3. Verify connector coverage, retention, time picker and ingestion delay. Run the matching live query in Logs using read-only permissions. An empty result alone cannot prove absence of activity.

## Analyst decisions

- **ID-01** · Review result codes and surrounding successes. Nonzero results include interruptions and user challenges. Check outages and repeated app prompts. Cross-bin bursts may be missed. Tune the threshold with historical data before alerting.
- **ID-02** · Inspect the initiating user or app, role, member, PIM activation and approval ticket. Scheduled expirations and approved administrative work can be routine. This returns all successful role management events.
- **AZ-01** · Compare the resource ID, caller and correlation ID with the change record. Confirm the resulting configuration separately. A successful write does not establish which field changed. Parent-level deployments may require other operations.

Record query revision, UTC window, analyst, evidence location and rationale. Keep real results private. Deduplicate overlapping windows by stable event IDs before converting hunts to scheduled detections.

---
[João Melo](https://github.com/efadder) · [Security portfolio](https://github.com/efadder/security-architecture-library/blob/main/PORTFOLIO.md)
