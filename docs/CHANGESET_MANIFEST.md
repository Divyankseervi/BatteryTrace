# Change-set manifest

Baseline: `Divyankseervi/BatteryTrace@72d29470c9866d109fb74ca6dfe4be069c0c8258`

## Files to add or replace

| Status | Path | Purpose |
|---|---|---|
| Replace | `index.html` | New app shell, workspace navigation, prototype indicator and script order |
| Add | `static/redesign.css` | Product styling, responsive layout and legacy SQL-lab harmonisation |
| Add | `static/redesign.js` | Data-driven renderers for overview, assets, lineage, recall, event ledger and quality; existing API contract |
| Add | `tests/test_frontend_refresh.py` | Static regression checks for routes, API contract, role mapping and no hard-coded metric fallbacks |
| Add | `docs/PROBLEM_ANALYSIS.md` | Full explanation and solution mapping for all five selected problems |
| Add | `docs/PRODUCT_BLUEPRINT.md` | Product framing and future evidence-aware recall workbench |
| Add | `docs/IMPLEMENTATION_ROADMAP.md` | Staged engineering roadmap and acceptance plan |
| Add | `docs/FIGMA_HANDOFF.md` | Figma screen mapping, content rules and design handoff |
| Add | `figma/DESIGN_SYSTEM.json` | Tokens, component inventory and screen-to-API mapping |
| Add | `diagrams/BatteryTrace_Product_and_Engineering.drawio` | Editable multi-page diagrams.net source |
| Add | `scripts/browser_smoke.py` | Disposable browser preview smoke test (mock API only) |
| Add | `tests/preview/index.html` | Mock API preview harness; never deployed |
| Add | `scripts/generate_diagrams.py` | Rebuilds editable diagrams |
| Add | `scripts/generate_report_figures.py`, `docs/figures/` | Rebuilds report figures |
| Add | `scripts/make_final_report.py` | Rebuilds the report DOCX |
| Add | `assets/vit_logo_from_sample.png` | Cover-page logo asset used by the report generator |

## Intentionally unchanged

`server.py`, `services.py`, `domain.py`, `db.py`, `audit.py`, `recall.py`, `neo4j_graph.py`, `sql/schema.sql`, `sql/triggers.sql`, `sqlguard.py` and the current test suite remain untouched by this frontend release. The current backend API is the contract for the refreshed screens.

## Important integration note

The refresh file `static/redesign.js` references the existing global bindings created by `static/app.js` (`PAGES`, `S`, `api`, `esc`, `flash`, `route`, and `ROUTES`). That is why the replacement `index.html` must load `app.js` before `redesign.js`.
