# BatteryTrace on Vercel

[Classic](https://batterytrace-nexus-divyank.vercel.app/) · [Nexus](https://batterytrace-nexus-divyank.vercel.app/nexus.html) · [Health](https://batterytrace-nexus-divyank.vercel.app/api/health)

The public site is a synthetic lab. Never enter personal data or real battery records. Roles are demonstrations. Only the bundled SQL queries and their query plans run online. The live graph lab runs embedded Neo4j Community 5.26.0 on Java 17 without a separate account.

## Reproduce the deployment

1. Install a JDK 17 and set NEO4J_LIB to the lib directory of the Neo4j Community 5.26.0 distribution. Set JAVAC to your compiler if it is outside PATH. Run `python deploy/vercel/build.py ../batterytrace-site` from the repository root with a fresh output directory. This builds a standalone Vercel project and leaves the local server unchanged.
2. In the output directory link your own Vercel project using `vercel link`. Attach a private Vercel Blob store to production. Vercel supplies BLOB_READ_WRITE_TOKEN. Keep environment files outside Git. If deploying under another name, replace the fixed host in hosted.py with your project's public alias.
3. Run `vercel deploy --prod` in that directory. The live deployment is a CLI upload. Git pushes alone do not rebuild it.
4. From the repository root install Playwright and Chromium, then run `python scripts/verify_vercel.py https://YOUR-ALIAS.vercel.app` against your own instance. The test uses a new guest, records six synthetic changes and exports screenshots. Also run `python scripts/verify_graph.py https://YOUR-ALIAS.vercel.app` to test graph traversal and workspace recovery. Review the [recorded run](../../docs/verification/vercel.txt).

## Storage and limits

Every successful change is written to a new private SQLite snapshot in Vercel Blob. The application has no scheduled expiry for saved snapshots. Date fields use Asia/Kolkata. The browser cookie renews for 365 days. Use **Save / restore** in Classic to download a private recovery file before clearing cookies or switching devices. The file selects the newest saved revision. Anyone with it can modify that workspace. Never commit a recovery file.

Reload to pick up changes made in another browser before editing. A concurrent save from a stale revision may be rejected. The application checks for databases over 2 MB before accepting further writes. Monitor private storage and operations. Hobby quotas, deletion of the store, signing token rotation or loss of the recovery file can interrupt access. The key is not a database backup.

## Embedded graph

Open Classic → System & data model → Neo4j Graph Projection. Choose Auditor or Manufacturer to sync. Status, sync and lineage create a transaction from the current SQLite records. The Neo4j engine queries the graph with Cypher and rolls back the transaction before returning results. Separate requests cannot share projected rows. Historical edges are included. Use the recall screen for date-specific results.

The build fetches SHA-256 pinned distributions from Azul and Neo4j, with the desktop browser excluded. The worker starts on demand, so the first graph call can take several seconds. A failed graph query does not affect persisted records. The local HTTP Neo4j integration remains independent.
