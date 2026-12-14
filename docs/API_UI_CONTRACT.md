# UI-to-API Contract

The refresh does not require new backend endpoints.

| UI screen / action | Existing API | Expected fields used |
|---|---|---|
| Overview | `GET /api/summary` | assets, battery_packs, active_passports, events, by_status, issues, issues_high, audit, attention, as_of |
| Overview recent activity | `GET /api/events?limit=7` | event_id, asset_code, event_type, event_at, organization, evidence_status |
| Overview / asset register | `GET /api/assets?limit=200` | asset_code, asset_type, manufacturer, chemistry, capacity_kwh, batch_code, status, passport_id, latest_soh, latest_cycles, open_parents, current_location |
| Asset detail | `GET /api/lineage/{asset_code}` | asset, passport, passport_history, relationships, nodes, events, tests, carbon, minerals |
| Recall analysis | `GET /api/recall` | scope, counts, affected, warnings, truncated, method, disclaimer |
| Recall CSV | `GET /api/recall.csv` | Existing CSV export contract |
| Recall JSON | Existing recall response | The UI serialises the returned object; no server mutation |
| Event ledger | `GET /api/events` | paginated event rows including prev_hash and event_hash |
| Chain verification | `GET /api/audit/verify` | ok, checked, first_bad_event_id, reason, tip_hash |
| Data quality | `GET /api/issues`, `GET /api/rules` | rule_id, code, severity, asset_code, detail, evidence, suggestion, limits, sql |
| Record lifecycle event | `POST /api/events` | asset_code, event_type, event_at, location, organization, notes, evidence_status, idempotency_key |
| Record diagnostic | `POST /api/diagnostics` | asset_code, test_time, state_of_health_pct, cycle_count and optional telemetry fields |
| Transfer component | `POST /api/transfers` | child_code, new_parent_code, effective_date, reason, location, idempotency_key |
| Close a conflicting link | `POST /api/relationships/close` | relationship_id, valid_to, reason |

## Error handling

All API writes are validated by the backend. The UI displays the returned message in the active dialog, keeps the form open and re-enables the submit button. It does not assume the write succeeded before the API response is received.

## Evidence semantics

`SELF_REPORTED` and `UNKNOWN` are displayed as returned. The prototype rejects a self-service request to mark evidence `VERIFIED`; an external attestation mechanism has not been implemented.
