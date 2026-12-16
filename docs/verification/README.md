# Verification | 16 December 2026

The captured results are local runs on Windows with isolated SQLite files and synthetic data. The preview harness under tests/preview is excluded.

- [Unit and integration transcript](unittest.txt) from python -m unittest discover -s tests -v
- [Chromium transcript](browser.txt) from python scripts/browser_live.py with Playwright. The date in the benchmark tab belongs to the stored benchmark.
- [Live graph and HTTP checks](graph.txt) from a separate temporary Neo4j Community 5.26.0 instance. After creating an unrelated RELATED edge, two auditor syncs projected 22 assets and 14 relationships. The unrelated edge remained. Upstream and downstream assertions used CELL-1001-A1, VEH-2048 and PACK-1001. The five graph regression tests in the unittest suite use controlled fixtures.
- [Sizing inputs and scenarios](size.txt) from python scripts/estimate.py
- Download [BatteryTrace.drawio](BatteryTrace.drawio) and open it in diagrams.net. The four pages cover workflow, deliverables, phases and ownership.
- Download [Lab.gantt](Lab.gantt) and open it in Online Gantt. Role names describe a proposed allocation. Zero progress denotes an untracked baseline.

The browser run uses same-origin requests. Test writes are confined to temporary databases. Re-run on a fresh database. Database constraints deliberately reject zero-length intervals, so the transfer fixture precedes recycling by a day.

The [screen map](../FIGMA_HANDOFF.md) lists all 12 frames. [Capture checksums](captures.sha256) identify the original PNG files embedded in the academic report. The graph view is from the separate connected database run.
