# BatteryTrace — Product Blueprint

## Product direction

**Working product name:** BatteryTrace — Evidence-aware Battery Lifecycle Intelligence.

**Product statement:** Give manufacturers, service teams, fleet operators, recyclers and reviewers one consistent way to inspect a battery's identity, component ancestry, passport versions and lifecycle evidence, then use that record to investigate defects and end-of-life decisions.

This direction extends the existing prototype without pretending that features on the roadmap already exist.

## Who uses it

- **Manufacturer operations:** register assets, establish component relationships, record manufacture and issue the initial passport version.
- **Service operations:** inspect battery history, record diagnostics, document repair and update component placement.
- **Recycler / second-life operations:** inspect previous use, record repurposing or recycling and preserve passport succession.
- **Auditor / evaluator:** inspect lifecycle rows, rule findings, passport versions and hash-chain verification without being granted write actions in the domain permission matrix.
- **Platform administrator (future):** manage organisations, users, integration credentials, retention and audit anchors. This role is not part of the current implementation.

## Product modules

### 1. Asset registry
The canonical searchable register of cells, modules, packs, vehicles and storage systems. Search must be useful by code, batch, manufacturer, chemistry and status. The refresh shows missing values explicitly and links every asset code to its detail page.

### 2. Passport workspace
A focused view of the active passport and its predecessor chain. It should make status changes understandable, with a reason and a linked lifecycle event. Future work can add signed issuer attestations and an externally resolvable QR identifier.

### 3. Lineage workbench
The asset detail page shows the selected asset, open parents, open children, dated relationship history, passport succession, diagnostics and events. The user must be able to tell current links from historical links without conflating the two.

### 4. Recall analysis
A batch or asset code is the query scope. The user chooses upstream/downstream direction, relationship time mode and bounded traversal depth. The result includes paths and uncertainty warnings. A future version may add affected-customer notification queues, review/approval states and remediation tracking, but the current project only returns trace results and exports.

### 5. Evidence ledger
The event list supports search, details and hash-chain verification. Future work should add externally anchored chain tips, signed evidence and a verification report that distinguishes source authenticity from stored-record integrity.

### 6. Data quality console
Seven explicit rules expose findings and limits. The interface must not offer a repair button unless a matching backend operation exists. Corrections should produce a dated event instead of erasing history.

### 7. System and data model lab
The current Architecture Lab remains as an educational inspection surface for schema, SQL, normalization, ACID behaviour, benchmarks and optional Neo4j projection.

## High-value product extension: evidence-aware recall workbench

This is the strongest product extension beyond the current project. The existing recall engine already calculates a connected asset set from a component or batch. The next product layer should turn that result into a controlled work item:

1. Open an investigation with a batch/asset scope and the trace parameters.
2. Freeze the input scope and output snapshot for review.
3. Group affected assets by type, status, last known organisation and relationship uncertainty.
4. Attach source evidence and mark each link as self-reported, imported or externally attested.
5. Route the investigation to a reviewer.
6. Record a human approval or rejection and an action plan.
7. Track the resolution of each affected asset.

No automatic vehicle shutdown, customer notification or regulatory filing should be triggered until identity, authorisation, evidence provenance and human approval are implemented.

## Figma structure

The editable Figma baseline has five frames:

- Fleet overview (`3:2`)
- Asset and lineage (`3:91`)
- Recall simulation (`3:174`)
- Event ledger (`3:249`)
- Data quality (`3:325`)

Design specification: `figma/DESIGN_SYSTEM.json` and `figma/FIGMA_HANDOFF.md`.

## Current implementation versus target

| Capability | Current repository | Product target |
|---|---|---|
| Asset registry | Working local SQLite register | Multi-organisation canonical identity and external identifiers |
| Passport history | Version succession and status rules | Signed issuer provenance, public/controlled QR resolver |
| Lineage | Dated relationships and SQL traversal | Evidence-backed transfers and completeness monitoring |
| Recall | Bounded recursive CTE, warnings and export | Reviewable investigations and tracked remediation |
| Event integrity | Append-only table and SHA-256 chain | Signed/externally anchored audit history |
| Diagnostics | Manually entered SoH and cycle measurements | BMS/telematics ingestion with device identity and validation |
| Data quality | Seven rules and one guided relationship close | Rule orchestration, remediation history and ownership |
| Identity/access | Four demo users and role permissions, not authentication | Identity provider, tenant-scoped RBAC, MFA and audit |
| Deployment | Local Python server and SQLite | Hardened API deployment, managed database, monitoring and backups |

## Product principles

1. Never display an invented number in a KPI slot.
2. Always show the source or definition behind a metric.
3. Separate current relationships from historical relationships.
4. Keep original events immutable; append corrections.
5. Treat missing evidence as uncertainty, not as a negative fact.
6. Do not advertise regulatory compliance based only on fields in a sample database.
7. Require human review before any operational action that could affect people, vehicles or assets.
