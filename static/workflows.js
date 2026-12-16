/* Shared frame components for Classic and Nexus. Data passed to these
   helpers is plain text. Only these functions construct markup. */
const Workflows = (() => {
  const text = value => {
    const node = document.createElement("span");
    node.textContent = String(value ?? "");
    return node.innerHTML;
  };
  function pack(groups = []) {
    const palette = ["#56edbc", "#80b5ff", "#f5c17d", "#9ab1ba"];
    const segments = groups.flatMap((count,i) =>
      Array.from({length: Math.min(30, count)}, () => palette[i]));
    // The plain battery is a decorative mark, never a charge reading.
    const cells = segments.length && groups.reduce((a,b)=>a+b,0)<=30
      ? segments : Array(9).fill(palette[0]);
    const step = 268 / cells.length;
    return `<svg class="wf-pack" viewBox="0 0 308 86" aria-hidden="true">
      <rect width="292" height="86" rx="12" fill="#23615e"/>
      <rect x="297" y="27" width="8" height="32" rx="3" fill="#56edbc"/>
      ${cells.map((color,i)=>`<rect x="${12+i*step}" y="12" width="${step-5}" height="62" rx="4" fill="${color}"/>`).join("")}
    </svg>`;
  }
  function steps(labels) {
    return `<ol class="wf-path">${labels.map((label,i)=>`<li><b>${i+1}</b>${text(label)}</li>`).join("")}</ol>`;
  }
  function banner(label,title,subtitle,graphic=pack()) {
    return `<section class="wf-banner focus"><div><div class="wf-label">${text(label)}</div><h2>${text(title)}</h2><p>${text(subtitle)}</p></div>${graphic}</section>`;
  }
  function trace(report) {
    if(!report) return banner("Batch exposure","Trace a batch","Choose a starting point and a time window.",steps(["Source","Links","Exposure"]));
    const {scope,counts,affected}=report;
    const levels = new Map();
    for(const asset of affected){
      if(!levels.has(asset.depth)) levels.set(asset.depth,new Set());
      levels.get(asset.depth).add(asset.asset_type);
    }
    const format = type => type.toLowerCase().replaceAll("_"," ").replace(/^battery pack$/, "pack");
    const labels = [...levels].sort(([a],[b])=>a-b).map(([,types])=>types.size===1?format([...types][0]):"mixed");
    const detail=Object.entries(counts.by_type).map(([type,n])=>n+" "+format(type)+(n===1?"":"s")).join("   /   ");
    return banner([scope.batch_code||scope.starts.join(", "),scope.direction==="up"?"Upstream":"Downstream",scope.as_of||scope.mode].join("   /   "),
      counts.affected_total+" affected "+(counts.affected_total===1?"asset":"assets"),detail||"No matches",
      steps(labels.length<=5?labels:[...labels.slice(0,3),"…",labels.at(-1)]));
  }
  function distribution(statuses) {
    const total=Object.values(statuses).reduce((a,b)=>a+b,0);
    if (!total) return "<p>No status records.</p>";
    const list=Object.entries(statuses).sort((a,b)=>b[1]-a[1]);
    return `<table class="wf-status"><thead><tr><th>Asset status</th><th>Recorded assets</th><th>Share</th></tr></thead><tbody>${list.map(([key,n])=>{
      const pct=n/total*100;
      return `<tr><td>${text(key.replaceAll("_"," ").toLowerCase())}</td><td><div class="wf-measure">${n}<svg class="bar" width="100%" height="8" aria-hidden="true"><rect width="${pct}%" height="8" rx="4"/></svg></div></td><td>${pct.toFixed(1)}%</td></tr>`;
    }).join("")}</tbody></table>`;
  }
  function architecture(classic) {
    return banner(classic?"Lineage":"Data store",classic?"Recursive SQL":"SQLite",
      classic?"Inspect links before running a trace.":"Read and write through the local API.",steps(["UI","API","SQL","DB"]));
  }
  const boundaries = `<div class="tablewrap"><table><thead><tr><th>Layer</th><th>Function</th><th>Technology</th></tr></thead><tbody><tr><td>Browser</td><td>Navigation and export</td><td>JavaScript</td></tr><tr><td>Service</td><td>Domain validation</td><td>Python</td></tr><tr><td>Storage</td><td>Temporal links</td><td>SQLite</td></tr><tr><td>Integrity</td><td>Event digest</td><td>SHA-256</td></tr></tbody></table></div>`;
  return {boundaries,banner,pack,steps,trace,distribution,architecture};
})();
