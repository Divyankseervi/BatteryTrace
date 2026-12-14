# BatteryTrace — Problem Analysis and Solution Traceability

## Product framing

BatteryTrace is a battery lifecycle traceability prototype. Its core job is to connect an asset's identity, passport history, component relationships and lifecycle events into one inspectable record. It should help a user answer four practical questions:

1. What is this battery or component, and which passport version belongs to it?
2. Where was it installed over time, and what does it contain now?
3. Which other assets are connected to a component or production batch?
4. Can the stored lifecycle history and its integrity checks be inspected?

The current repository implements a substantial local prototype. The supplied starter records are synthetic. They are useful for exercising the workflows, but they are not a source of operational truth.

---

## Problem 1 — Battery identity and passport history become fragmented

### What actually goes wrong
A battery can move through manufacturing, assembly, vehicle installation, repair, repurposing and recycling. If each organisation maintains its own spreadsheet or service system, the identifier and the supporting records can drift apart. A repurposed battery can also carry forward a passport that describes its previous use rather than its current lifecycle state.

The difficult part is not simply storing a PDF passport. The system must preserve the relationship between versions: which version was active, why a later version was issued, and which earlier version it superseded. Recycling is a terminal lifecycle transition in the current model and should close the active passport.

### BatteryTrace solution
- `Asset` gives each cell, module, battery pack, vehicle or storage system a unique `asset_code`.
- `Passport` stores version number, status, issue date and `previous_passport_id`.
- A partial unique index permits at most one ACTIVE passport per asset.
- A uniqueness constraint prevents duplicate version numbers for an asset.
- Database triggers validate the predecessor belongs to the same asset and is an earlier version.
- `REPURPOSED` creates a new passport version and supersedes the previous active version in the same transaction.
- `RECYCLED` closes the active passport and the asset's open relationships atomically.

### Why this is the selected solution
A passport version is lifecycle data, not an attachment that can safely be overwritten. Keeping versions as separate rows gives the application an inspectable history and lets the database reject invalid version chains. The application does not claim the passport content is legally certified; it enforces the model's version and status rules.

### Evidence and tests
The current test suite checks one-active-passport enforcement, same-asset predecessor rules, repurposing version creation, recycling closure and rollback behaviour if a later write fails. The seeded `PACK-3001` row is deliberately inconsistent: it is RECYCLED while its passport remains ACTIVE. Rule DQ-001 identifies that contradiction.

### Current limitation
There is no externally trusted issuer signature, identity provider, QR resolver service or standards certification. An internally consistent passport row is not the same as a legally verified digital battery passport.

---

## Problem 2 — Component relationships change, so a static bill of materials is misleading

### What actually goes wrong
Cells are assembled into modules, modules into packs, and packs can be installed in a vehicle or moved into a stationary storage system. A module may be removed from one pack and installed in another. A static parent-child column only describes one point in time and can make an old installation appear current.

The same component should not have two simultaneously active parents in the physical hierarchy. At the same time, the data model must preserve the old relationship after a transfer so an as-of-date query can reconstruct the earlier configuration.

### BatteryTrace solution
- `AssetRelationship` stores a parent, child, relationship type, `valid_from` and nullable `valid_to`.
- The validity convention is a half-open interval: `[valid_from, valid_to)`. The start date is included; the end date is excluded.
- `HierarchyRule` defines which asset types may be connected (for example, a pack contains modules and a module contains cells).
- Database triggers reject invalid hierarchy assignments and new overlapping parent intervals.
- The transfer service closes the previous open link and inserts the new link in one transaction.
- Historical links remain stored after they are closed.

### Why this is the selected solution
Time-bounded relationships let one data model answer both current-state and historical questions. A transfer is not represented as an update that erases the earlier parent; it is represented as the end of one interval and the beginning of another. The hierarchy rule table makes allowed relationships explicit and prevents arbitrary type combinations.

### Evidence and tests
The tests cover correct transfer sequencing, historical overlap, interval boundaries, invalid parent types and recall results in different time modes. Seeded defect DQ-002 deliberately gives `MOD-4001-A` two open parents (`PACK-4001` and `PACK-5001`).

### Current limitation
The prototype can enforce structural and temporal rules, but it cannot know which parent is physically correct without authoritative transfer evidence. The repair workflow must therefore ask an operator to verify the physical record before closing a link.

---

## Problem 3 — A component or batch defect can affect assets several levels away

### What actually goes wrong
A manufacturing defect can start at cell or batch level. The affected product may no longer be sitting in the original module or pack. Components may have been moved, repurposed or recycled. A flat lookup by the current battery code is not enough to identify every connected vehicle or storage unit.

An overly confident recall list is also dangerous. Missing relationships, conflicting parents, historical links and depth limits can all make a query incomplete or over-inclusive.

### BatteryTrace solution
- The recall service resolves either asset codes or a production `batch_code` into starting assets.
- A recursive SQL CTE traverses `AssetRelationship` in either direction.
- `CURRENT` uses open links, `AS_OF` uses links valid on a supplied date, and `ALL` includes recorded historical links.
- A path guard prevents an asset from being revisited in the same path.
- A maximum depth is enforced.
- Results include a shortest recorded path, counts and warnings for missing parents/hosts, multiple parents, historical links and depth truncation.
- CSV and JSON exports preserve the query scope and result.

### Why this is the selected solution
The relational database remains the authoritative data store. A recursive CTE is easy to run locally, is covered by the existing SQL test harness, and supports temporal selection without a separate graph service. The repository also contains an optional Neo4j read projection, but it is not required to run the application and is not the benchmark used for the relational traversal experiment.

### Worked seeded example
Batch `NC-2024-W03` resolves to cells `CELL-1001-A1` and `CELL-1001-A2`. In an upstream trace, the recorded paths connect the cells to `MOD-1001-A`, then `PACK-1001`, then `VEH-2048`. The API test asserts that the resulting five-asset set is exactly this expected set.

### Evidence and tests
The repository tests check CURRENT, AS_OF and ALL traversal, branching, shared ancestors, historical moves, disconnected records, depth limits, cycles, missing links and independent ground truth fixtures. The benchmark documentation explicitly describes the single-machine synthetic scope and does not claim a PostgreSQL-versus-Neo4j comparison.

### Current limitation
Recall completeness is only as good as recorded asset identities and links. The output is a traceability analysis, not a regulatory recall notice and not proof that every affected product has been found.

---

## Problem 4 — A lifecycle history can be silently edited after it is recorded

### What actually goes wrong
A lifecycle timeline is only useful when later readers can tell whether the stored rows have changed. A conventional event table allows edits and deletes unless additional safeguards are applied. Simply displaying an event as “verified” does not make the source information true.

### BatteryTrace solution
- `LifecycleEvent` stores the actor, event type, date, location, organisation, notes and evidence metadata.
- Each row stores `prev_hash` and `event_hash`.
- The event hash is SHA-256 over the previous hash and canonical event fields.
- The first event starts from a fixed genesis hash.
- Database triggers reject UPDATE and DELETE on event rows.
- The verifier recomputes the chain in event order and reports the first broken row.
- Writes use explicit transactions, so an event is not committed if a later lifecycle, passport or relationship update fails.

### Why this is the selected solution
The prototype needs a low-dependency integrity mechanism that is easy to explain and test. A hash chain makes certain after-the-fact record changes detectable without requiring blockchain infrastructure. It does not solve trust at the point of data entry.

### Evidence and tests
The repository tests validate the genesis link, predecessor hash, event content digest, append-only triggers and rollback after injected failures. The dashboard exposes a chain verification action.

### Current limitation
The chain does not prove the original event was true. A database administrator can rebuild the database and recompute the chain. Removing only the newest tail may not be detected unless the latest hash is anchored somewhere outside the database. In production, the chain tip should be periodically signed or anchored in an independent audit store.

---

## Problem 5 — Legacy data defects and incomplete evidence can hide inside a working database

### What actually goes wrong
A relational database can enforce rules for new writes but still contain older imported or manually entered records that violate current expectations. Examples include a recycled asset with an active passport, a component assigned to two open parents, a missing active passport or an event dated before an asset was created.

A list of generic error messages is not enough to repair the data responsibly. The reviewer needs the rule, affected asset, evidence row, suggested action and a statement of what the rule cannot prove.

### BatteryTrace solution
The current application includes seven rule definitions:

| Rule | Finding | What it checks |
|---|---|---|
| DQ-001 | Recycled asset has active passport | Contradiction between asset status and passport status |
| DQ-002 | Multiple open parents | More than one open parent relationship for a child |
| DQ-003 | Battery has no active passport | Required active passport is missing for selected non-terminal battery statuses |
| DQ-004 | Passport chain invalid | Predecessor missing, on another asset, or not an earlier version |
| DQ-005 | Audit chain broken | Event hash chain fails recomputation |
| DQ-006 | Historical parent intervals overlap | Time intervals overlap across parent links |
| DQ-007 | Event before asset creation | Event date precedes the asset's creation date |

The UI groups findings by severity and shows rule ID, affected asset, details, evidence, suggestion and limitations. Only DQ-002 exposes the guided close-link action because that is the repair path currently implemented by the backend.

### Why this is the selected solution
A data-quality finding should be actionable without hiding uncertainty. The UI intentionally does not label every finding as repairable: DQ-001 requires passport evidence review, DQ-006 may need a dated correction, and DQ-005 requires investigation of the chain. A one-click generic “fix” would be unsafe.

### Evidence and tests
The default seed deliberately includes exactly two findings: DQ-001 and DQ-002. API tests assert those codes and require the rule ID and evidence to be present. The relationship-close workflow is tested against the double-parent seed defect.

### Current limitation
The rule catalogue is an explicit and small rule set. It is not a full regulatory rules engine, a fraud detector or an automated reconciliation service.

---

## Cross-cutting issue — The old dashboard overstated what its data could support

The earlier front end mixed actual API values with fallback constants and product catalogue copy. For example, the service view could display a fallback fleet-health percentage when no valid API value existed, and the recycler view contained a fixed mineral recovery percentage. Some old role identifiers also did not match the four demo users seeded by `db.py`. These are presentation defects because a user could mistake a fixed illustration for a database measurement.

The refresh changes the overview to show only values returned by the API, uses the actual seeded role IDs (`U-MFR`, `U-SVC`, `U-REC`, `U-AUD`), and labels the workspace as a synthetic local dataset. The existing API endpoints remain the data source. Fields that are missing are displayed as “Not recorded” or “—”, not replaced with fabricated values.

## Solution traceability summary

| Problem | Primary implementation | UI location | Verification |
|---|---|---|---|
| Passport history | `Passport`, index and triggers, `record_event` | Asset detail | Passport chain / repurpose / recycle tests |
| Time-varying lineage | `AssetRelationship`, `HierarchyRule`, transfer service | Asset detail | Interval and transfer tests |
| Recall propagation | `recall.py` recursive CTE | Recall analysis | Ground-truth, temporal and cycle tests |
| Event integrity | `audit.py`, append-only triggers | Event ledger | Hash chain and rollback tests |
| Data quality | `services.RULES`, `find_issues` | Data quality | Seeded issue and repair tests |
| Dashboard honesty | `static/redesign.js`, `redesign.css`, `index.html` | Overview and all main pages | Frontend smoke tests and manual browser checklist |
