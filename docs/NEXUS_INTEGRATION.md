# BatteryTrace Nexus integration

Nexus is a second, **read-only analytics frontend** alongside the existing BatteryTrace application, available at **`/nexus.html`**. The original home page, data model, routes, interactive DBMS lab, and write workflows remain unchanged.

## Quick start

Requires Python 3.11+ and **no third-party Python dependencies**.

```bash
python -m unittest discover -s tests -v
python server.py
```

Open http://127.0.0.1:8000/nexus.html (Nexus) or http://127.0.0.1:8000/ (original workspace). Set `PORT` and `BATTERYTRACE_DB` as described in the original README. The Nexus frontend is served by the same server, so its API requests use the same origin by default. No build pipeline is required.

## Implemented screens

- **Overview**: database-derived counts, asset status distribution, battery circularity categories, recorded latest diagnostic average, listed assets, and the chain-verification response.
- **Battery registry**: search, page forward/backward, navigate to existing lineage pages, and download CSV from the original API.
- **Recall war room**: issue recursive recall search by batch, inspect affected assets and uncertainty details, export JSON.
- **Audit evidence**: verify the original SHA-256 chain and export its raw response.
- **Architecture**: explain technical boundaries and link to the existing architecture lab.

The dashboard was designed with editable screens in [Figma](https://www.figma.com/design/4k52LSg4RS3iSJ4a5JGqw6).

## Source of truth and safety

**Every current record is synthetic.** The dashboard only displays values returned by the existing `/api/summary`, `/api/assets`, `/api/recall`, and `/api/audit/verify` endpoints. No live telemetry, health forecast, verified compliance assessment, or blockchain consensus is claimed. Data-quality findings are rule matches, not proof of fraud; recall analysis only traverses relationships recorded in the database.

**Not an Internet-ready production system:** the existing demo user-header / UI role selection is *not real authentication*. The API includes writable endpoints. **Do not expose `HOST=0.0.0.0` to the public Internet** without implementing real authentication and server-side authorization, TLS, safe secret management, database backups, and a security review. The default bind remains `127.0.0.1`.

A previously hardcoded external load balancer was removed from `static/config.js` in favor of same-origin requests. If you use a split frontend/backend deployment, configure and secure a trusted API endpoint intentionally instead of assuming the demo config is production-safe.

## Verification

Run `python -m unittest discover -s tests -v`. The new `tests/test_nexus.py` uses the repository's isolated test server and checks asset delivery, content security policy, and the actual backend response contract. Manual responsive browser testing and deployment-specific security tests are **still needed** before a real launch.

## Scope

This branch is a **functional, additive frontend integration**; it intentionally does not claim that the complete product has real authentication, production security, trained ML, live IoT, or certified compliance. The original app remains available.
