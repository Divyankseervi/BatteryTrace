"use strict";
/* Source-backed Nexus read-only workspace. This app makes no real telemetry or compliance claims. */
(function () {
  const root = document.getElementById("root");
  const esc = (x) =>
    String(x === null || x === undefined ? "" : x).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  const fmt = (x) =>
    x === null || x === undefined
      ? "—"
      : typeof x === "number"
        ? x.toLocaleString()
        : esc(x);
  let revision = 0;
  const state = {
    page: "overview",
    summary: null,
    assets: [],
    total: 0,
    offset: 0,
    query: "",
    recall: null,
    recallBatch: "",
    direction: "up",
    mode: "CURRENT",
    date: "",
    error: "",
  };
  const navitems = [
    ["overview", "Overview"],
    ["registry", "Battery registry"],
    ["recall", "Recall war room"],
    ["audit", "Audit evidence"],
    ["architecture", "Architecture lab"],
  ];
  async function api(path) {
    const c = new AbortController(),
      t = setTimeout(() => c.abort(), 12000);
    try {
      const r = await fetch(path, {
        signal: c.signal,
        headers: { Accept: "application/json" },
      });
      const b = await r.json();
      if (!r.ok) throw Error(b.error || "HTTP " + r.status);
      return b;
    } finally {
      clearTimeout(t);
    }
  }
  function download(name, obj) {
    const u = URL.createObjectURL(
        new Blob([JSON.stringify(obj, null, 2)], { type: "application/json" }),
      ),
      a = document.createElement("a");
    a.href = u;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(u), 1000);
  }
  function layout(title, description, content) {
    root.innerHTML =
      '<div class="shell"><aside class="sidebar"><div class="brand">◈ BatteryTrace <span>NEXUS</span></div><div class="subbrand">Lifecycle intelligence platform</div><nav class="nav" aria-label="Main navigation">' +
      navitems
        .map(
          (n) =>
            '<a href="#/' +
            n[0] +
            '"' +
            (state.page === n[0] ? ' aria-current="page"' : "") +
            ">" +
            esc(n[1]) +
            "</a>",
        )
        .join("") +
      '</nav><div class="note"><b>● SYNTHETIC DATASET</b>Demo roles are not authentication. Records are educational examples, not certified real-world measurements.</div></aside><main class="main"><header class="top"><div><div class="eyebrow">Battery intelligence / ' +
      esc(state.page) +
      "</div><h1>" +
      title +
      '</h1><div class="description">' +
      description +
      '</div></div><div class="actions"><span class="badge">SYNTHETIC RECORDS</span><button class="btn" id="refresh">↻ Refresh</button></div></header>' +
      (state.error
        ? '<div role="alert" class="error">' + esc(state.error) + "</div>"
        : "") +
      content +
      '<div class="footer">BatteryTrace Nexus · Database-backed educational prototype · No certified SoH, AI, or live sensor claims. <a href="/">Classic workspace ↗</a></div></main></div>';
    document.getElementById("refresh").onclick = load;
  }
  const stat = (label, v, sub) =>
    '<section class="panel stat"><label>' +
    label +
    "</label><strong>" +
    fmt(v) +
    "</strong><small>" +
    sub +
    "</small></section>";
  function rows(items) {
    return items
      .map(
        (x) =>
          '<tr><td><a href="/#/lineage/' +
          encodeURIComponent(x.asset_code || "") +
          '">' +
          esc(x.asset_code || "—") +
          "</a></td><td>" +
          esc(x.asset_type || "—") +
          "</td><td>" +
          esc(x.manufacturer || "—") +
          "</td><td>" +
          esc(x.batch_code || "—") +
          '</td><td><span class="status ' +
          (x.status === "RECYCLED"
            ? "danger"
            : x.status === "IN_REPAIR"
              ? "warn"
              : "") +
          '">' +
          esc(x.status || "—") +
          "</span></td></tr>",
      )
      .join("");
  }
  function table(items) {
    return (
      '<div class="tablewrap"><table><thead><tr><th>Asset code</th><th>Type</th><th>Manufacturer</th><th>Batch</th><th>Status</th></tr></thead><tbody>' +
      (rows(items) || '<tr><td colspan="5">No records found.</td></tr>') +
      "</tbody></table></div>"
    );
  }
  function overview() {
    const s = state.summary || {},
      c = s.circularity || {},
      by = s.by_status || {},
      keys = Object.keys(by),
      hi = Math.max(1, ...keys.map((k) => Number(by[k]) || 0));
    const chart = keys.length
      ? '<div class="chart" role="img" aria-label="Recorded asset counts by status">' +
        keys
          .map(
            (k) =>
              '<div class="barwrap" title="' +
              esc(k) +
              ": " +
              fmt(by[k]) +
              '"><svg class="bar" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><rect width="100" y="' +
              (100-100*by[k]/hi) + '" height="' + (100*by[k]/hi) + '" rx="3"/></svg><span>' +
              esc(k) +
              " · " +
              fmt(by[k]) +
              "</span></div>",
          )
          .join("") +
        "</div>"
      : '<div class="empty">No status records.</div>';
    const meter = [
      ["Active mobility", c.active_mobility],
      ["Second-life storage", c.second_life_storage],
      ["In repair", c.in_repair],
      ["Recycled", c.recycled],
    ]
      .map(
        ([name, v]) =>
          '<div class="meterline"><span>' +
          name +
          "</span><b>" +
          fmt(v) +
          '</b></div><div class="meter"><svg width="100%" height="8" aria-hidden="true"><rect width="' +
          (s.battery_packs ? 100*Number(v||0)/s.battery_packs : 0) + '%" height="8"/></svg></div>',
      )
      .join("");
    layout(
      "Intelligence overview",
      "Live SQLite-backed lifecycle metrics; no invented telemetry.",
      (s.battery_packs
        ? '<section class="focus"><div class="eyebrow">Pack fleet</div><h2>' +
          fmt(s.battery_packs) +
          ' battery packs</h2><div class="path"><span>' +
          fmt(c.active_mobility) +
          " in mobility</span><span>" +
          fmt(c.second_life_storage) +
          ' in second life</span><a href="/#/quality">' +
          fmt(s.issues_high) +
          " high priority findings →</a></div></section>"
        : "") +
        '<div class="grid kpis">' +
        stat("Registered assets", s.assets, "All recorded asset types") +
        stat("Lifecycle events", s.events, "Persisted lifecycle records") +
        stat("Data quality findings", s.issues, "Rule matches, not fraud") +
        stat(
          "Active passports",
          s.active_passports,
          "Passport status records",
        ) +
        '</div><div class="row"><section class="panel"><h2>Lifecycle distribution</h2><p class="hint">Counts of recorded assets by database status</p>' +
        chart +
        '</section><section class="panel"><h2>Circular economy</h2><p class="hint">Battery pack counts from the database</p><div class="meters">' +
        meter +
        '</div><div class="info">Latest recorded diagnostics average: ' +
        (c.avg_fleet_soh === null || c.avg_fleet_soh === undefined
          ? "Not available"
          : fmt(c.avg_fleet_soh) + "% SoH") +
        '. This is not an ML prediction.</div></section></div><div class="row"><section class="panel"><h2>Recently listed assets</h2>' +
        table(state.assets.slice(0, 8)) +
        '</section><section class="panel"><h2>Integrity evidence</h2><p class="hint">SHA-256 event-chain check as recorded by the API</p><pre class="detail">' +
        esc(s.audit ? JSON.stringify(s.audit, null, 2) : "Not available") +
        '</pre><a href="#/audit" class="btn">Inspect verification →</a></section></div>',
    );
  }
  function registry() {
    layout(
      "Battery registry",
      "Search and export actual stored lifecycle records.",
      '<section class="panel offset"><div class="actions spread"><h2>Source-backed asset register</h2><a class="btn" href="/api/assets.csv?q=' +
        encodeURIComponent(state.query) +
        '" download>Export matches (up to 5,000) ↗</a></div><form class="formrow" id="find"><input class="input" name="q" maxlength="120" aria-label="Search assets" placeholder="Asset, batch, chemistry, manufacturer" value="' +
        esc(state.query) +
        '"><button class="btn primary" type="submit">Search</button></form>' +
        table(state.assets) +
        '<div class="pager"><button class="btn" id="prev" ' +
        (state.offset === 0 ? "disabled" : "") +
        ">← Previous</button><span>" +
        (state.total ? state.offset + 1 : 0) +
        "–" +
        Math.min(state.offset + 50, state.total) +
        " of " +
        state.total +
        '</span><button class="btn" id="next" ' +
        (state.offset + 50 >= state.total ? "disabled" : "") +
        ">Next →</button></div></section>",
    );
    document.getElementById("find").onsubmit = (e) => {
      e.preventDefault();
      state.query = String(new FormData(e.target).get("q") || "").trim();
      state.offset = 0;
      load();
    };
    document.getElementById("prev").onclick = () => {
      state.offset = Math.max(0, state.offset - 50);
      load();
    };
    document.getElementById("next").onclick = () => {
      state.offset += 50;
      load();
    };
  }
  async function runTrace() {
    const ticket = ++revision;
    state.error = "";
    state.recall = null;
    root.innerHTML =
      '<p role="status" class="loading">Tracing recorded links…</p>';
    const params = new URLSearchParams({
      batch: state.recallBatch,
      direction: state.direction,
      mode: state.mode,
    });
    if (state.mode === "AS_OF") params.set("as_of", state.date);
    try {
      const result = await api("/api/recall?" + params);
      if (ticket !== revision) return;
      state.recall = result;
    } catch (err) {
      if (ticket !== revision) return;
      state.error = err.message;
    }
    recall();
  }
  function exposure(report) {
    if (!report) return "";
    const warnings = report.warnings
      .map(
        (w) =>
          '<p class="error">' +
          esc(w.asset_code) +
          " · " +
          esc(w.message) +
          "</p>",
      )
      .join("");
    return (
      '<section class="focus"><div class="eyebrow">' +
      esc(report.scope.batch_code) +
      " / " +
      esc(report.scope.direction) +
      " / " +
      esc(report.scope.as_of || report.scope.mode) +
      "</div><h2>" +
      fmt(report.counts.affected_total) +
      ' affected assets</h2><div class="path">' +
      Object.entries(report.counts.by_type)
        .map(
          ([type, n]) =>
            "<span>" +
            fmt(n) +
            " " +
            esc(type.replaceAll("_", " ")) +
            "</span>",
        )
        .join("") +
      "</div>" +
      warnings +
      "</section>"
    );
  }
  function recall() {
    const report = state.recall,
      affected = Array.isArray(report?.affected) ? report.affected : [];
    layout(
      "Recall war room",
      "Recursive traversal of recorded relationships; missing links may make the results incomplete.",
      '<section class="panel offset"><h2>Batch exposure explorer</h2><div class="hint">This is a database simulation, not an official product recall.</div><form class="formrow" id="trace"><input class="input" name="batch" required maxlength="100" aria-label="Batch code" placeholder="Enter exact batch code" value="' +
        esc(state.recallBatch) +
        '"><select class="input" name="direction" aria-label="Traversal direction"><option value="up">Upstream</option><option value="down">Downstream</option></select><select class="input" name="mode" aria-label="Time window"><option value="CURRENT">Current links</option><option value="AS_OF">On a date</option><option value="ALL">All dates</option></select><input type="date" name="as_of" aria-label="Reference date" class="input"><button class="btn primary" type="submit">Run trace</button></form></section>' +
        exposure(report) +
        '<div class="row"><section class="panel"><h2>Affected assets</h2><p class="hint">' +
        (report ? "Recorded traversal results" : "Run a trace to see results") +
        '</p><div class="tablewrap"><table><thead><tr><th>Asset code</th><th>Type</th><th>Status</th><th>Depth</th></tr></thead><tbody>' +
        affected
          .map(
            (x) =>
              '<tr><td><a href="/#/lineage/' +
              encodeURIComponent(x.asset_code) +
              '">' +
              esc(x.asset_code) +
              "</a></td><td>" +
              esc(x.asset_type) +
              "</td><td>" +
              esc(x.status) +
              "</td><td>" +
              fmt(x.depth) +
              "</td></tr>",
          )
          .join("") +
        (affected.length
          ? ""
          : '<tr><td colspan="4">No traced assets.</td></tr>') +
        '</tbody></table></div></section><section class="panel"><h2>Raw evidence report</h2><p class="hint">Including uncertainty and completeness warnings</p><pre class="detail">' +
        esc(
          report ? JSON.stringify(report, null, 2) : "No trace has been run.",
        ) +
        "</pre>" +
        (report ? '<button class="btn" id="export">Export JSON</button>' : "") +
        "</section></div>",
    );
    const form = document.getElementById("trace"),
      fields = form.elements;
    fields.direction.value = state.direction;
    fields.mode.value = state.mode;
    fields.as_of.value = state.date;
    fields.mode.onchange = () => {
      fields.as_of.hidden = fields.mode.value !== "AS_OF";
      fields.as_of.required = !fields.as_of.hidden;
    };
    fields.mode.onchange();
    fields.batch.pattern = ".*\\S.*";
    form.onsubmit = (e) => {
      e.preventDefault();
      state.recallBatch = fields.batch.value.trim();
      state.direction = fields.direction.value;
      state.mode = fields.mode.value;
      state.date = fields.as_of.value;
      runTrace();
    };
    if (report)
      document.getElementById("export").onclick = () =>
        download("batterytrace-recall.json", report);
  }
  function audit() {
    const data = state.summary?.audit;
    layout(
      "Audit evidence",
      "Inspect the SHA-256 chain without claiming blockchain consensus or real-world truth.",
      (data
        ? '<section class="focus"><div class="eyebrow">SHA-256 / Event chain</div><h2>' +
          (data.ok
            ? "Chain valid"
            : "Mismatch at event " + esc(data.first_bad_event_id)) +
          "</h2>" +
          fmt(data.checked) +
          " records checked</section>"
        : "") +
        '<section class="panel offset"><h2>Recorded ledger verification</h2><p class="hint">Cryptographic verification detects changes to stored records, not inaccurate original observations.</p><pre class="detail">' +
        esc(
          data ? JSON.stringify(data, null, 2) : "Verification not available.",
        ) +
        '</pre><div class="actions"><button class="btn" id="verify">Verify again</button><button class="btn" id="export">Export JSON</button><a class="btn" href="/#/ledger">Classic event ledger →</a></div></section>',
    );
    document.getElementById("verify").onclick = load;
    document.getElementById("export").disabled = !data;
    document.getElementById("export").onclick = () =>
      download("batterytrace-audit.json", data || {});
  }
  function architecture() {
    layout(
      "System architecture",
      "Verified technical boundaries of this educational DBMS project.",
      '<section class="panel offset"><h2>How the system actually works</h2><div class="info"><b>SQLite:</b> relational schema, constraints, indexes, triggers, versioned passports and recursive CTE traversal.</div><div class="info"><b>SHA-256:</b> a tamper-evident event chain; it is not a decentralized blockchain.</div><div class="info"><b>Security:</b> the role switcher is not authentication. Do not expose writable endpoints to the public Internet.</div><div class="info"><b>Data:</b> synthetic records, with no live telemetry or validated AI health predictions.</div><a class="btn" href="/#/lab">Open the existing Architecture Lab →</a></section>',
    );
  }
  async function load() {
    const ticket = ++revision;
    state.page =
      (location.hash.match(
        /^#\/(overview|registry|recall|audit|architecture)/,
      ) || [])[1] || "overview";
    state.error = "";
    root.innerHTML =
      '<p class="loading" role="status">Loading records from SQLite…</p>';
    try {
      if (state.page === "overview") {
        const [s, a] = await Promise.all([
          api('/api/summary'),
          api("/api/assets?limit=8"),
        ]);
        if (ticket !== revision) return;
        state.summary = s;
        state.assets = a.items || [];
        overview();
      } else if (state.page === "registry") {
        const a = await api(
          "/api/assets?limit=50&offset=" +
            state.offset +
            "&q=" +
            encodeURIComponent(state.query),
        );
        if (ticket !== revision) return;
        state.assets = a.items || [];
        state.total = a.total || 0;
        registry();
      } else if (state.page === "audit") {
        const result = await api("/api/audit/verify");
        if (ticket !== revision) return;
        state.summary = { audit: result };
        audit();
      } else if (state.page === "recall") {
        if (state.recall) {
          await runTrace();
        } else recall();
      } else architecture();
    } catch (err) {
      if (ticket !== revision) return;
      state.total = 0;
      state.error =
        err.name === "AbortError"
          ? "Request timed out; confirm backend is running."
          : err.message;
      state.assets = [];
      state.summary = null;
      if (state.page === "registry") registry();
      else if (state.page === "audit") audit();
      else if (state.page === "recall") recall();
      else overview();
    }
  }
  window.addEventListener("hashchange", load);
  load();
})();
