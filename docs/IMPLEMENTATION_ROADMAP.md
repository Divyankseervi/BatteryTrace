# Engineering Roadmap and Acceptance Plan

This roadmap is a practical sequence for taking BatteryTrace from an academic prototype toward a credible pilot. It is not a claim that the target phases are already implemented.

## Phase 0 — Reproducible baseline and front-end integrity (this handoff)

**Work:** add the refreshed shell and page renderers; remove fallback metrics and invalid persona mappings; show synthetic-data warnings; document real API boundaries; add static regression checks and a browser acceptance checklist.

**Exit criteria:** original backend and SQL lab continue to load; all seven main pages render; API values are used without display fallbacks; role controls match `AppUser`; existing tests remain green; no console errors or horizontal overflow at desktop/tablet/mobile widths.

## Phase 1 — Identity and tenant security

- Replace `X-Demo-User` with authenticated identity (OIDC/OAuth2 or an institution-approved provider).
- Add organisation and membership tables; scope every asset, passport, relationship, event and export by tenant.
- Add server-side policy checks and audit every administrative action.
- Add MFA for privileged users and short-lived sessions.
- Prevent arbitrary role impersonation in the browser.

**Exit criteria:** tests demonstrate cross-tenant isolation, privilege escalation prevention, session expiry and secure export filtering. A penetration test is completed before any external pilot.

## Phase 2 — Evidence provenance and event signing

- Introduce evidence objects with content hash, MIME type, uploader, capture time and source-system reference.
- Distinguish `UNKNOWN`, `SELF_REPORTED`, `IMPORTED` and externally `ATTESTED` states; define the exact attestation process.
- Sign periodic event-chain tips using an independently managed key and anchor the signed tip outside the application database.
- Define append-only correction and dispute workflows.

**Exit criteria:** a verifier can validate both event content hashes and signed anchors; key rotation and revocation are tested; unauthorised evidence changes are detected.

## Phase 3 — Real-world integrations

- Import manufacturer and supplier asset identities through versioned APIs or signed batch files.
- Integrate BMS/telematics diagnostic measurements only where an identified device and a documented data contract exist.
- Integrate service and recycler systems with idempotent event ingestion.
- Add data mapping, quarantine, replay and duplicate handling.

**Exit criteria:** integration tests use partner-approved schemas; every imported measurement has a source and timestamp; replay does not duplicate events; rejected data is visible for correction.

## Phase 4 — Recall case management

- Freeze a trace run as a reproducible investigation snapshot.
- Add affected asset grouping and relationship confidence/evidence review.
- Add approval roles, case status, assigned owner, action evidence and completion tracking.
- Add export packs for internal review, with scope and warnings retained.

**Exit criteria:** a trace can be repeated from a stored case; all human decisions are audited; no external notification occurs without an explicit approval event.

## Phase 5 — Diagnostics and second-life decision support

- Establish minimum data quality and measurement provenance for SoH trends.
- Build a baseline health history view before any predictive modelling.
- Only after representative data is available, evaluate degradation models with train/test separation, calibration, drift checks and explainable uncertainty.
- Use decision support, not automatic pass/fail classification, until validated with domain experts.

**Exit criteria:** published evaluation uses a held-out dataset, explicit baselines, error metrics, calibration and documented failure modes. No predicted value is labelled as measured SoH.

## Phase 6 — Production deployment and operations

- Move from local `ThreadingHTTPServer`/SQLite to a hardened application deployment and managed relational store.
- Add secrets management, TLS, rate limits, structured logs, metrics, tracing, backups and recovery drills.
- Define retention, deletion/legal hold and incident-response policies.
- Add load tests and failure-injection tests for multi-organisation concurrency.

**Exit criteria:** deployment, backup restore and incident drills pass; security review and operational ownership are signed off.

## Test plan for the refreshed interface

| Test area | Check | Expected result |
|---|---|---|
| Initial load | Open `/` with a fresh database | Shell, navigation and role selector load |
| Navigation | Open each of the seven routes | Correct page renderer runs; active navigation state updates |
| Overview | Read summary and event endpoints | Counts match API values; no fallback KPIs are rendered |
| Role selector | Select each seeded user | Role name and action availability map to actual `AppUser.role` |
| Asset filter | Search by code and production batch | Results and count reflect `GET /api/assets` |
| Asset detail | Open `PACK-1001` | Passport v1, recorded links, diagnostic and three events appear from API data |
| Recall | Trace `NC-2024-W03` upstream | The two cells, module, pack and vehicle are returned with scope and warning metadata |
| Event ledger | Verify chain and inspect event | The verifier result is displayed; details show hashes and evidence status |
| Data quality | Open the seeded dataset | DQ-001 and DQ-002 appear; only DQ-002 offers the currently implemented guided relationship correction |
| Mutation | Record event, diagnostic or transfer in a disposable database | API validation, transaction and refresh behaviour work; no test is performed against real records |
| Responsive | 1440, 1024, 768, 390 and 360 px | No horizontal overflow; navigation and tables remain usable |
| Accessibility | Keyboard only and screen reader landmarks | Visible focus, labelled inputs, semantic tables, dialog title and status announcements |
| Security | Malicious strings in search and notes | Text is escaped; backend rejects invalid data; SQL guard remains read-only |

## Release gates

- No new endpoint is assumed by the refreshed front end; the current API remains the contract.
- Existing tests are run before and after the change.
- New frontend static tests are added to the same `unittest discover` command.
- JavaScript syntax checks are added to the existing GitHub Actions workflow.
- A browser test run is performed by Antigravity or the developer on the integrated repository before merging.
- A database backup is created before any migration or destructive test.
