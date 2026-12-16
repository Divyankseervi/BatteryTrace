# BatteryTrace Nexus implementation

[Editable workflow frames](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz)

The seven Classic pages and five Nexus pages share the numbered navigation, battery illustration, status distribution, relationship steps and system boundaries in static/workflows.js and static/workflows.css. The server serves both assets from the same origin. Counts, diagnostics, relationships and hashes come from the local database. The plain battery motif is decorative. On the fleet overview the segments group packs by lifecycle.

| Figma node | Local route | Browser capture |
| --- | --- | --- |
| [2:2](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-2) | /nexus.html#/overview | n-overview.png |
| [2:71](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-71) | /nexus.html#/registry | n-registry.png |
| [2:128](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-128) | /nexus.html#/recall | n-recall.png |
| [2:194](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-194) | /nexus.html#/audit | n-audit.png |
| [2:251](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-251) | /nexus.html#/architecture | n-architecture.png |
| [2:317](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-317) | /#/lineage/PACK-1001 | lineage.png |
| [2:387](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-387) | /#/ledger | ledger.png |
| [2:444](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-444) | /#/quality | quality.png |
| [2:501](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-501) | /#/assets | assets.png |
| [2:562](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-562) | /#/recall | recall.png |
| [2:632](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-632) | /#/overview | overview.png |
| [2:705](https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz?node-id=2-705) | /#/lab | lab.png |

Run python scripts/browser_live.py from the repository root after installing Playwright and Chromium. It uses real local API requests against a temporary database. Each main screen is checked for its active route, visible summary, heading and horizontal overflow at phone width. Table containers retain horizontal scrolling on narrow displays. The lab includes additional tabs, and the writable workspace retains its demonstration roles and editing forms.

## Historical five-frame brief

The following notes refer to the earlier design. Use the table above for current routes and frame IDs.

## Editable Figma file

BatteryTrace — Software Engineering Lab UI Design:

https://www.figma.com/design/nNVBJ4zLh15ZXpaeMHGV5j

The baseline file contains five editable frames (native Figma layers, not flattened screenshots): Fleet Overview, Asset & Lineage, Recall Simulation, Event Ledger and Data Quality. Existing frame IDs are listed below. This handoff defines the product content and system tokens that the design should follow when the frames are refined.

| Frame | Node ID | Purpose |
|---|---|---|
| Fleet overview | `3:2` | Actual database summary, data-quality alerts, recent events and role-aware actions |
| Asset & lineage | `3:91` | One asset's identity, passport versions, diagnostics and dated relationships |
| Recall simulation | `3:174` | Batch/asset scope, direction, time mode, depth, warnings and affected paths |
| Event ledger | `3:249` | Append-only event list and chain verification state |
| Data quality | `3:325` | Rule matches, evidence, limitations and supported correction actions |

## Seeded workspace roles

The `AppUser` seed contains `U-MFR` (MANUFACTURER), `U-SVC` (SERVICE), `U-REC` (RECYCLER) and `U-AUD` (AUDITOR). The user selector must use these returned identifiers and must not fabricate tenant names or present role switching as authentication.

## Design direction

The interface should feel like a serious operations tool rather than a futuristic concept. Use a restrained dark navy navigation rail, light neutral workspace, one green accent for actions and state, amber for uncertainty and red only for integrity or high-severity findings. Prefer a small amount of whitespace, clear hierarchy and dense but readable data tables.

Avoid:
- fabricated fleet percentages or capacity figures;
- fake vehicle registrations, customer names or organisation identities;
- “live” or “verified” labels for sample or self-reported data;
- decorative charts without a defined API field behind them;
- generic one-click repair actions for findings without a backend remediation path.

## Tokens

See `figma/DESIGN_SYSTEM.json` for the full token file. Primary values:

- Ink / sidebar: `#101C2E`
- Main text: `#152336`
- Canvas: `#F5F7FA`
- Card: `#FFFFFF`
- Border: `#E4EAF0`
- Accent green: `#237B65`
- Amber / uncertainty: `#A96D20`
- Red / integrity issue: `#B84949`
- Card radius: 15 px; controls: 8 px
- Font: Inter / system sans; monospaced asset IDs and hashes use a system monospace face

## Required screen states

Every page needs a loading state, empty state, API failure state and successful data state. Dialogs need a clear title, labelled fields, validation feedback, disabled submit while saving, and a success announcement after the API responds. Tables should retain labels and action controls on narrow screens.

## Figma values must follow the API

The 22 assets, 9 battery packs and 15 seeded events are starter-data counts, not fixed UI constants. The UI should render the current response from `/api/summary`, `/api/assets`, `/api/events`, `/api/lineage`, `/api/recall`, `/api/issues` and `/api/rules`. If the data changes, the design must not require a Figma content edit.

## Static design values versus runtime data

The Figma frames are editable design artefacts, not connected data views. Any shortened hash strings visible in a frame are visual placeholders and must not be cited as event digests. The running application must bind full predecessor/event hashes from the Event API. Sample counts and asset examples in the frames describe the inspected seed dataset; they are not product constants.
