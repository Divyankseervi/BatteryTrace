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
    ["architecture", "System architecture"],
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
    window.scrollTo({top:0,behavior:'instant'});
    root.innerHTML =
      '<div class="shell"><aside class="sidebar"><div class="brand"><span class="wf-logo"></span>BatteryTrace</div><div class="subbrand">Nexus</div><nav class="nav" aria-label="Main navigation">' +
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
      '</nav><a class="wf-switch" href="/">Classic workspace ↗</a><div class="note"><b>● SYNTHETIC DATASET</b>Demo roles are not authentication. Records are educational examples, not certified real-world measurements.</div></aside><main class="main"><header class="top"><div><div class="eyebrow">Battery intelligence / ' +
      "Nexus" +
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
    const refresh=document.getElementById("refresh");
    refresh.onclick = load;
    const primary = root.querySelector('a[download], #verify, a[href="/#/lab"]');
    if (primary) {
      if (primary.hasAttribute("download")) {
        primary.title="Export up to 5,000 matching rows";
        primary.textContent="Export CSV";
      }
      if (primary.getAttribute("href")==="/#/lab") primary.textContent="Open lab";
      refresh.replaceWith(primary);
    } else if (state.page==="recall") {
      refresh.replaceWith(Object.assign(document.createElement("button"), {
        className:"btn",textContent:"Run trace",onclick:()=>document.getElementById("trace").requestSubmit()
      }));
    }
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
      chart = Workflows.distribution(s.by_status || {});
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
      ).join("");
    layout(
      "Intelligence overview",
      "Battery pack status and lifecycle records",
      (s.battery_packs != null ? Workflows.banner('Pack fleet',s.battery_packs+' battery packs',
          c.active_mobility+' in mobility   /   '+c.second_life_storage+' in second life',
          Workflows.pack([c.active_mobility,c.second_life_storage,c.in_repair,c.recycled])) : '') +
        '<section class="panel wf-distribution"><h2>Lifecycle distribution</h2>'+chart+'</section>' +
        '<div class="grid kpis">' +
        stat("Registered assets", s.assets, "All recorded asset types") +
        stat("Lifecycle events", s.events, "Persisted lifecycle records") +
        stat("Data quality findings", s.issues, "Rule matches, not fraud") +
        stat(
          "Active passports",
          s.active_passports,
          "Passport status records",
        ) +
        '</div><div class="row"><section class="panel"><h2>Circular economy</h2><p class="hint">Battery pack counts from the database</p><div class="meters">' +
        meter +
        '</div><div class="info">Latest recorded diagnostics average: ' +
        (c.avg_fleet_soh === null || c.avg_fleet_soh === undefined
          ? "Not available"
          : fmt(c.avg_fleet_soh) + "% SoH") +
        '. This is not an ML prediction.</div></section><section class="panel"><h2>Recently listed assets</h2>' +
        table(state.assets.slice(0, 8)) +
        '</section></div><section class="panel offset"><h2>Integrity evidence</h2><p class="hint">SHA-256 event-chain check as recorded by the API</p><pre class="detail">' +
        esc(s.audit ? JSON.stringify(s.audit, null, 2) : "Not available") +
        '</pre><a href="#/audit" class="btn">Inspect verification →</a></section>',
    );
  }
  function registry() {
    const first=state.assets[0];
    const summary=first ? Workflows.banner('Asset detail',first.asset_code,
      [first.capacity_kwh==null?'':first.capacity_kwh+' kWh',first.chemistry,first.current_location].filter(Boolean).join('   /   ') || first.asset_type)
      :Workflows.banner('Registry',state.error?'Unavailable':'No matches','Check your search or refresh the registry.');

    layout(
      "Battery registry",
      "Search and export actual stored lifecycle records.",
      summary+'<section class="panel offset"><div class="actions spread"><h2>Asset records</h2><span class="hint">CSV limit · 5,000 matches</span><a class="btn" href="/api/assets.csv?q=' +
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
    if (!report) return Workflows.trace();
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
    return Workflows.trace(report)+warnings;
  }
  function recall() {
    const report = state.recall,
      affected = Array.isArray(report?.affected) ? report.affected : [];
    layout(
      "Recall war room",
      "Recursive traversal of recorded relationships; missing links may make the results incomplete.",
      exposure(report)+'<section class="panel offset"><form class="formrow" id="trace"><input class="input" name="batch" required maxlength="100" aria-label="Batch code" placeholder="Enter exact batch code" value="' +
        esc(state.recallBatch) +
        '"><select class="input" name="direction" aria-label="Traversal direction"><option value="up">Upstream</option><option value="down">Downstream</option></select><select class="input" name="mode" aria-label="Time window"><option value="CURRENT">Current links</option><option value="AS_OF">On a date</option><option value="ALL">All dates</option></select><input type="date" name="as_of" aria-label="Reference date" class="input"><button class="btn primary" type="submit">Run trace</button></form></section>' +

        '<div class="wf-results"><section class="panel"><h2>Exposure path</h2><p class="hint">' +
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
    form.addEventListener('input', () => {
      if (!state.recall) return;
      state.recall=null;
      root.querySelector('.wf-banner').outerHTML=Workflows.trace();
      root.querySelector('.wf-results')?.remove();
      root.querySelectorAll('.main > .error').forEach(n=>n.remove());
    });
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
      (data ? Workflows.banner("Ledger integrity",data.ok?data.checked+" of "+data.checked+" verified":"Mismatch at event "+data.first_bad_event_id,
        data.ok?"Chain valid · Recompute the chain after each write.":data.reason) : "") +
      `<section class="panel offset"><h2>Chain verification</h2>
      ${data?`<div class="tablewrap"><table><thead><tr><th>Check</th><th>Method</th><th>Outcome</th></tr></thead>
      <tbody><tr><td>Events</td><td>${fmt(data.checked)} checked</td><td>${data.ok?'Valid':'Mismatch'}</td></tr>
      <tr><td>First mismatch</td><td>Event identifier</td><td>${esc(data.first_bad_event_id??'None')}</td></tr>
      <tr><td>Tip hash</td><td class="wf-hash">${esc(data.tip_hash||'Empty chain')}</td><td>SHA-256</td></tr></tbody></table></div>`:'Verification unavailable.'}
      <p class="hint">Verification checks stored hashes. The underlying observations still require independent review.</p>
      <div class="actions"><button class="btn primary" id="verify">Verify again</button><button class="btn" id="export">Export JSON</button><a class="btn" href="/#/ledger">Classic event ledger →</a></div></section>`,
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
      Workflows.architecture(false)+'<section class="panel offset"><h2>System boundaries</h2>'+Workflows.boundaries+'<div class="info"><b>SQLite:</b> relational schema, constraints, indexes, triggers, versioned passports and recursive CTE traversal.</div><div class="info"><b>SHA-256:</b> a tamper-evident event chain; it is not a decentralized blockchain.</div><div class="info"><b>Security:</b> the role switcher is not authentication. Do not expose writable endpoints to the public Internet.</div><div class="info"><b>Data:</b> synthetic records, with no live telemetry or validated AI health predictions.</div><a class="btn" href="/#/lab">Open the existing Architecture Lab →</a></section>',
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
