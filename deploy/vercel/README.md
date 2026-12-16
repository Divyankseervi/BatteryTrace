# BatteryTrace on Vercel

[Classic](https://batterytrace-nexus-divyank.vercel.app/) · [Nexus](https://batterytrace-nexus-divyank.vercel.app/nexus.html) · [Health](https://batterytrace-nexus-divyank.vercel.app/api/health)

The public site is a synthetic lab. Never enter personal data or real battery records. Roles are demonstrations. Only the bundled SQL queries and their query plans run online. Optional Neo4j projection requires the local setup.

## Reproduce the deployment

1. Run `python deploy/vercel/build.py ../batterytrace-site` from the repository root with a fresh output directory. This builds a standalone Vercel project and leaves the local server unchanged.
2. In the output directory link your own Vercel project using `vercel link`. Attach a private Vercel Blob store to production. Vercel supplies BLOB_READ_WRITE_TOKEN. Keep environment files outside Git. If deploying under another name, replace the fixed host in hosted.py with your project's public alias.
3. Run `vercel deploy --prod` in that directory. The live deployment is a CLI upload. Git pushes alone do not rebuild it.
4. From the repository root install Playwright and Chromium, then run `python scripts/verify_vercel.py https://YOUR-ALIAS.vercel.app` against your own instance. The test uses a new guest, records six synthetic changes and exports screenshots. Review the [recorded run](../../docs/verification/vercel.txt).

## Storage and limits

A signed cookie selects a guest and revision for seven days. Each request uses a disposable SQLite copy. Successful writes save a compressed, private snapshot under a new revision before acknowledging the client. Date fields follow Asia/Kolkata. Concurrent writes from the same revision may require a refresh. If the browser loses its cookie, the workspace cannot be recovered through the interface.

The snapshot history is retained separately from cookie expiry. Monitor Hobby usage and remove expired lab snapshots in the private store after the guest period. The timestamp at the start of each lab filename is the guest creation time in Unix seconds. This lab has no account recovery, automatic cleanup or uptime guarantee. Each workspace is capped at 250 saved revisions and a size check before writes.
