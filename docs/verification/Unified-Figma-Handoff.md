# Unified BatteryTrace design handoff

Release: 59650fe (merged as 7c01dbb). Live site: https://batterytrace-nexus-divyank.vercel.app/.
Existing Figma: https://www.figma.com/design/AHEZQ8IOfcWPu35KBtPKbz.
Figma editing was attempted but the connected Starter plan View seat exhausted its MCP allowance. This is a source-backed handoff, not a new Figma export.

Design tokens: Inter/system stack; sidebar #102c27; background #f3f6f5; text #17302c; accent #086e55; borders #d9e5e1. Desktop sidebar 248px, topbar 64px, responsive horizontal navigation below 760px. Keep keyboard focus, clear labels, loading/error/empty states, compact tables, native forms, role selector and workspace recovery.

Required editable frames: four role dashboards; registry; passport/lineage; recall; ledger; quality; eight engineering tabs (map, schema, normalization, SQL, ACID, benchmarks, policy, Neo4j); event, diagnostic, transfer, passport, correction and recovery dialogs; seven mobile routes. Match the live captures in GitHub Actions run 50106641289. Preserve original 12 Figma frames as historical model design.
